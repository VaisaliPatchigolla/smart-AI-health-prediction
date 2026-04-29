import streamlit as st
import uuid
from database.db import init_db
from database.models import save_user_profile, get_user_profile, save_chat_message, get_chat_history, save_report, get_report, create_session, get_user_sessions
from agents.intake_agent import IntakeAgent
from agents.reasoning_agent import ReasoningAgent
from agents.risk_agent import RiskAgent
from agents.diagnostic_agent import DiagnosticAgent
from agents.budget_agent import BudgetAgent
from rag.vector_store import get_vector_store
from utils.helpers import format_budget

st.set_page_config(page_title="SmartCheck AI", page_icon="🩺", layout="centered")

# Custom minimal CSS for Streamlit
st.markdown("""
    <style>
    .stApp {
        background-color: #FAFAFA;
        color: #333333;
    }
    .main-header {
        font-family: 'Inter', sans-serif;
        color: #2E3A59;
    }
    .report-box {
        background: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin-top: 20px;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize components
@st.cache_resource
def setup():
    init_db()
    get_vector_store() # Ensure FAISS index is built/loaded
    return IntakeAgent(), ReasoningAgent(), RiskAgent(), DiagnosticAgent(), BudgetAgent()

intake_agent, reasoning_agent, risk_agent, diagnostic_agent, budget_agent = setup()

# Session State
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "email" not in st.session_state:
    st.markdown("<p class='main-header'>Welcome to SmartCheck AI. Enter your email to continue.</p>", unsafe_allow_html=True)
    email_input = st.text_input("Email")
    if st.button("Continue"):
        email_str = email_input.strip()
        import re
        email_regex = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
        if not email_str:
            st.error("Email cannot be empty.")
        elif not re.match(email_regex, email_str) or "example.com" in email_str or email_str == "abc@gmail.com":
            st.error("Please enter a valid, realistic email address.")
        else:
            st.session_state.email = email_str
            st.rerun()
    st.stop()

# Once email is set, fetch profile
profile = get_user_profile(st.session_state.email)

if profile is None:
    st.title("Create your profile")
    st.write("Please provide your details to continue.")
    with st.form("new_user_form"):
        name = st.text_input("Name")
        age = st.number_input("Age", min_value=1, max_value=120, value=25)
        gender = st.selectbox("Gender", ["Male", "Female", "Other"])
        submit = st.form_submit_button("Save Profile")
        if submit:
            if not name.strip():
                st.error("Name cannot be empty.")
            else:
                save_user_profile(st.session_state.email, name=name.strip(), age=age, gender=gender, budget=None)
                st.success("Profile created! You can now start chatting.")
                st.rerun()
    st.stop()
else:
    # Profile exists
    if "welcome_shown" not in st.session_state:
        st.success("Welcome back!")
        st.write(f"**Name:** {profile['name']} | **Age:** {profile['age']} | **Gender:** {profile['gender']}")
        st.session_state.welcome_shown = True
        create_session(st.session_state.email, st.session_state.session_id)

if "predict_now" not in st.session_state:
    st.session_state.predict_now = False

st.markdown("<p class='main-header'>Your Personal AI Health Counselor</p>", unsafe_allow_html=True)

# Sidebar for settings
with st.sidebar:
    st.header("Consultation History")
    
    if st.button("➕ Start New Consultation", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        create_session(st.session_state.email, st.session_state.session_id)
        st.session_state.predict_now = False
        st.session_state.messages = []
        st.rerun()
        
    st.markdown("---")
    st.subheader("Recent Sessions")
    
    import datetime
    import pytz
    ist_tz = pytz.timezone('Asia/Kolkata')
    
    sessions = get_user_sessions(st.session_state.email)
    for i, sess in enumerate(sessions):
        # Convert UTC timestamp from DB to IST
        try:
            utc_dt = datetime.datetime.strptime(sess['created_at'], "%Y-%m-%d %H:%M:%S")
            utc_dt = pytz.utc.localize(utc_dt)
            ist_dt = utc_dt.astimezone(ist_tz)
            formatted_time = ist_dt.strftime("%b %d – %I:%M %p IST")
        except Exception:
            formatted_time = sess['created_at'][:16]
            
        if sess['session_id'] == st.session_state.session_id:
            btn_label = "🟢 " + formatted_time
        else:
            btn_label = "● " + formatted_time
            
        if st.button(btn_label, key=f"sess_{sess['session_id']}", use_container_width=True):
            st.session_state.current_session_id = sess['session_id']
            st.session_state.session_id = sess['session_id']
            st.session_state.predict_now = False
            
            # Load messages for the selected session
            history = get_chat_history(st.session_state.email, sess['session_id'])
            st.session_state.messages = history
            st.rerun()
            
    st.markdown("---")
    st.header("Actions")
    
    # Disable predict button if report already exists for this session
    has_report = get_report(st.session_state.session_id) is not None
    if st.button("Predict Diseases Now", use_container_width=True, disabled=has_report):
        st.session_state.predict_now = True
    else:
        st.session_state.predict_now = False

st.title("🩺 SmartCheck AI")

# Chat Interface
if "messages" not in st.session_state or getattr(st.session_state, "current_session_id", None) != st.session_state.session_id:
    st.session_state.messages = get_chat_history(st.session_state.email, st.session_state.session_id)
    st.session_state.current_session_id = st.session_state.session_id

if not st.session_state.messages:
    # First greeting - pass context to user and assistant so it stops asking for age/gender
    greeting = f"Hello {profile['name']}! I am SmartCheck AI. I see from your profile that you are a {profile['age']}-year-old {profile['gender']}. To help you best, could you please describe any symptoms you are experiencing?"
    save_chat_message(st.session_state.email, st.session_state.session_id, "assistant", greeting)
    st.session_state.messages = [{"role": "assistant", "content": greeting}]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

user_input = st.chat_input("Type your response here...")

if user_input:
    # Display and save user msg
    with st.chat_message("user"):
        st.write(user_input)
    save_chat_message(st.session_state.email, st.session_state.session_id, "user", user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Generate response
    with st.spinner("Thinking..."):
        ai_response = intake_agent.generate_response(user_input, st.session_state.messages[:-1])
        
    with st.chat_message("assistant"):
        st.write(ai_response)
    save_chat_message(st.session_state.email, st.session_state.session_id, "assistant", ai_response)
    st.session_state.messages.append({"role": "assistant", "content": ai_response})

# Prediction Logic
existing_report_html = get_report(st.session_state.session_id)

if existing_report_html:
    st.markdown("---")
    st.markdown(existing_report_html, unsafe_allow_html=True)
elif st.session_state.predict_now:
    # Use st.session_state.messages directly for prediction logic context
    full_history = st.session_state.messages
    
    # Check if the AI has signaled that the intake is complete
    ready_to_predict = any("Predict Diseases Now" in msg["content"] for msg in full_history if msg["role"] == "assistant")
    
    if not ready_to_predict:
        st.warning("⚠️ Please complete the full health intake conversation (including your symptoms, lifestyle, and budget) before generating a report. The AI will tell you when it is ready!")
        if st.button("Go Back"):
            st.session_state.predict_now = False
            st.rerun()
    else:
        st.markdown("---")
        st.subheader("📊 Diagnostic Report")
        
        with st.spinner("Analyzing your profile and generating report..."):
            
            # Fetch the actual profile from DB since it was saved via the UI form
            profile = get_user_profile(st.session_state.email)
            if not profile:
                profile = {"budget": None, "age": "Unknown", "gender": "Unknown"}
                
            # Extract budget dynamically from chat history using LLM
            history_text = "\n".join([f"{msg['role'].capitalize()}: {msg['content']}" for msg in full_history])
            extraction_prompt = f"""
            Based on the following chat history, extract ONLY the patient's budget if mentioned.
            If the budget is mentioned as words (e.g. "5k", "three thousand"), convert it to a number.
            If no budget is mentioned at all, set "budget" to null.
            
            Output ONLY valid JSON like this: {{"budget": 3000}} or {{"budget": null}}
            
            Chat History:
            {history_text}
            """
            try:
                from langchain_openai import ChatOpenAI
                from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, DEFAULT_LLM_MODEL
                import json
                extractor_llm = ChatOpenAI(model=DEFAULT_LLM_MODEL, api_key=OPENROUTER_API_KEY, base_url=OPENROUTER_BASE_URL, temperature=0)
                ext_response = extractor_llm.invoke(extraction_prompt).content.strip()
                if ext_response.startswith("```"):
                    ext_response = ext_response.split("```")[1]
                    if ext_response.startswith("json"):
                        ext_response = ext_response[4:]
                extracted_data = json.loads(ext_response.strip())
                
                budget_val = extracted_data.get("budget")
                if budget_val is not None:
                    profile["budget"] = float(budget_val)
                else:
                    profile["budget"] = None
            except Exception as e:
                print(f"Extraction error: {e}")
                profile["budget"] = None
                
            # Update the profile in the DB with the newly discovered budget
            save_user_profile(
                st.session_state.email, 
                name=profile.get("name"),
                age=profile.get("age"), 
                gender=profile.get("gender"), 
                budget=profile.get("budget")
            )
            
            # Reasoning
            reasoning_output = reasoning_agent.analyze_symptoms(profile, full_history)
            
            # Risk Extraction
            diseases = risk_agent.extract_diseases(reasoning_output)
            
            # Diagnostic Mapping
            recommended_tests = diagnostic_agent.get_recommended_tests(diseases)
            
            # Budget Optimization
            budget_summary = budget_agent.optimize_tests(recommended_tests, profile["budget"])
            
            report_html = f"<div class='report-box'>"
        report_html += f"<h3>⚕️ Reasoning Output</h3>"
        
        # Try to parse the JSON and format it beautifully
        try:
            import json
            text = reasoning_output.strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            data = json.loads(text.strip())
            
            report_html += "<h4>Possible Diseases</h4>"
            for i, item in enumerate(data.get("differential_diagnosis", []), 1):
                disease = item.get("disease", "Unknown Disease")
                prob = item.get("probability", "Unknown")
                perc = item.get("percentage", "?")
                reason = item.get("reason", "")
                
                report_html += f"<p><strong>{i}. {disease}</strong><br>"
                report_html += f"Probability: {prob} ({perc}%)<br>"
                report_html += f"Reason: {reason}</p>"
        except Exception as e:
            # Fallback to raw text if parsing fails
            report_html += f"<p style='white-space: pre-wrap;'>{reasoning_output}</p>"

        report_html += "<hr>"
        
        report_html += "<h3>🔬 Optimized Test Recommendations</h3>"
        
        report_html += "<h4>Essential Tests:</h4><ul>"
        if budget_summary["essential"]:
            for t in budget_summary["essential"]:
                report_html += f"<li>{t['name']} - {format_budget(t['cost'])}</li>"
        else:
            report_html += "<li>None that fit the budget.</li>"
        report_html += "</ul>"
            
        report_html += "<h4>Optional Tests:</h4><ul>"
        if budget_summary["optional"]:
            for t in budget_summary["optional"]:
                report_html += f"<li>{t['name']} - {format_budget(t['cost'])}</li>"
        else:
            report_html += "<li>None that fit the remaining budget.</li>"
        report_html += "</ul>"
            
        report_html += f"<p><strong>Total Cost:</strong> {format_budget(budget_summary['total_cost'])}</p>"
        
        if budget_summary['remaining_budget'] is not None:
            report_html += f"<p><strong>Remaining Budget:</strong> {format_budget(budget_summary['remaining_budget'])}</p>"
        else:
            report_html += f"<p><strong>Remaining Budget:</strong> N/A (No budget limit provided)</p>"
            
        report_html += "<hr>"
        report_html += "<p style='font-size: 0.85em; color: #666;'><em><strong>Disclaimer:</strong> This prediction is generated by an AI system based on the symptoms provided and should not be considered a medical diagnosis. Please consult a qualified healthcare professional for proper medical advice.</em></p>"
        report_html += "</div>"
        
        st.markdown(report_html, unsafe_allow_html=True)
        
        save_report(st.session_state.email, st.session_state.session_id, report_html)
        st.session_state.predict_now = False

