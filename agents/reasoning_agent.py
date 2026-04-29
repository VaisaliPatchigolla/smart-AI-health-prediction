from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from rag.retriever import retrieve_disease_knowledge
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, DEFAULT_LLM_MODEL

class ReasoningAgent:
    def __init__(self):
        self.llm = ChatOpenAI(
            model=DEFAULT_LLM_MODEL,
            api_key=OPENROUTER_API_KEY,
            base_url=OPENROUTER_BASE_URL,
            max_tokens=500,
            temperature=0.1
        )
        
    def analyze_symptoms(self, profile: dict, chat_history: list) -> str:
        """Use LLM and RAG to predict diseases based on the collected profile."""
        
        history_str = "\n".join([f"{msg['role'].capitalize()}: {msg['content']}" for msg in chat_history])
        
        # Retrieve context from vector store based on history
        context = retrieve_disease_knowledge(history_str)
        
        prompt = PromptTemplate(
            input_variables=["age", "gender", "budget", "history", "context"],
            template="""You are a medical reasoning agent. Perform a comprehensive clinical differential diagnosis based on the user's profile and conversation history.

Medical Knowledge Context (Use ONLY as supporting reference, do NOT limit your diagnosis to this list):
{context}

User Profile:
Age: {age}
Gender: {gender}
Budget: {budget}

Conversation History:
{history}

Task:
1. Analyze the symptoms, duration, age, and gender. Return a list of ALL medically plausible diseases (even if they are not in the Context). Use your broad medical knowledge.
2. For each possible disease, identify symptoms that SUPPORT the diagnosis and symptoms that CONTRADICT the diagnosis.
3. PEDIATRIC SAFETY: If the patient's age is under 5 years, apply strict pediatric reasoning (e.g., high fever is highly concerning; include viral URI, bronchiolitis, pneumonia, or influenza for respiratory symptoms).

Output strictly valid JSON in exactly this format, with no other text or explanation:
{{
  "differential_diagnosis": [
    {{
      "disease": "Disease Name",
      "probability": "High/Medium/Low",
      "percentage": 85,
      "reason": "Explanation including supporting and contradicting symptoms based on clinical reasoning."
    }}
  ]
}}
"""
        )
        
        chain = prompt | self.llm
        response = chain.invoke({
            "age": profile.get("age", "Unknown"),
            "gender": profile.get("gender", "Unknown"),
            "budget": profile.get("budget", "Unknown"),
            "history": history_str,
            "context": context
        })
        return response.content
