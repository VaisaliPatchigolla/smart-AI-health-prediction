from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, DEFAULT_LLM_MODEL
from security.guardrails import clean_input

class IntakeAgent:
    def __init__(self):
        self.llm = ChatOpenAI(
            model=DEFAULT_LLM_MODEL,
            api_key=OPENROUTER_API_KEY,
            base_url=OPENROUTER_BASE_URL,
            max_tokens=150,
            temperature=0.3
        )
        
    def generate_response(self, user_input: str, chat_history: list) -> str:
        """Process user input and generate the next question."""
        try:
            clean_text = clean_input(user_input)
        except ValueError as e:
            return str(e)
            
        history_str = "\n".join([f"{msg['role'].capitalize()}: {msg['content']}" for msg in chat_history])
        
        prompt = PromptTemplate(
            input_variables=["history", "user_input"],
            template="""You are the SmartCheck AI Intake Agent, functioning as a medical triage assistant. Your goal is to collect detailed patient information step-by-step to assist with a later differential diagnosis.

Current rules:
1. ASK EXACTLY ONE QUESTION PER MESSAGE. Never ask multiple questions at once. Wait for the user's response.
2. DYNAMIC DIFFERENTIAL TRIAGE: Analyze the symptom and ask targeted follow-up questions to help differentiate between possible diseases.
   - Example (Fever + Cough): Ask about duration, max temp, cough type (dry/productive), or breathing difficulty.
3. LIMIT QUESTIONS: Ask a maximum of 5 to 6 follow-up questions total. Once sufficient diagnostic information is collected, STOP asking.
4. MEDICALLY RELEVANT: Prioritize questions that help determine disease likelihood. Avoid unrelated questions about diet, travel, or lifestyle unless they are medically relevant to the specific symptoms.
5. AVOID REDUNDANCY: Carefully review the Conversation History. Do NOT ask for information the user has already provided.
6. BUDGET AT THE END: ONLY after all health details are efficiently collected, ask for their budget for diagnostic tests in Indian Rupees (₹).
7. Do NOT diagnose yet. Just collect information.
8. If ALL information (symptoms fully explored AND budget collected) is complete, explicitly state exactly: "Thank you! You can now click the Predict Diseases Now button."

Conversation History:
{history}

User: {user_input}
SmartCheck AI:"""
        )
        
        chain = prompt | self.llm
        response = chain.invoke({"history": history_str, "user_input": clean_text})
        return response.content
