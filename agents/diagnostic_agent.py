import json
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, DEFAULT_LLM_MODEL
from utils.helpers import load_tests_data

class DiagnosticAgent:
    def __init__(self):
        self.tests_db = load_tests_data()
        self.llm = ChatOpenAI(
            model=DEFAULT_LLM_MODEL,
            api_key=OPENROUTER_API_KEY,
            base_url=OPENROUTER_BASE_URL,
            max_tokens=300,
            temperature=0.1
        )
        
    def get_recommended_tests(self, diseases: list) -> list:
        """Map extracted diseases to relevant tests. Uses LLM if not in local DB."""
        recommended = []
        added_test_names = set()
        
        for d in diseases:
            disease_name = d["name"]
            found_in_db = False
            
            # Find tests for this disease
            for entry in self.tests_db:
                if entry["disease"].lower() in disease_name.lower() or disease_name.lower() in entry["disease"].lower():
                    found_in_db = True
                    for test in entry["tests"]:
                        if test["name"] not in added_test_names:
                            recommended.append(test)
                            added_test_names.add(test["name"])
                            
            if not found_in_db and disease_name != "Unknown":
                # Fallback to LLM for dynamic test generation
                dynamic_tests = self.generate_dynamic_tests(disease_name)
                for test in dynamic_tests:
                    if test["name"] not in added_test_names:
                        recommended.append(test)
                        added_test_names.add(test["name"])
                        
        return recommended
        
    def generate_dynamic_tests(self, disease_name: str) -> list:
        """Use LLM to generate tests for an unknown disease."""
        prompt = PromptTemplate(
            input_variables=["disease"],
            template="""You are a medical diagnostic assistant. 
Suggest 3 to 4 realistic diagnostic lab tests reflecting standard clinical practice for a patient who might have: {disease}.
For example, for a respiratory illness, recommend CBC, CRP, Chest X-ray, or COVID/Flu test.
For each test, estimate a realistic cost in Indian Rupees (INR) between ₹200 and ₹4000.
Classify each test as either "essential" or "optional".

Output ONLY valid JSON in this exact format, with no other text or explanation:
[
    {{"name": "Test Name 1", "cost": 500, "type": "essential"}},
    {{"name": "Test Name 2", "cost": 1200, "type": "optional"}}
]
"""
        )
        chain = prompt | self.llm
        try:
            response = chain.invoke({"disease": disease_name})
            text = response.content.strip()
            # Clean up markdown code blocks if the LLM adds them
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            
            tests = json.loads(text.strip())
            return tests
        except Exception as e:
            print(f"Error generating dynamic tests: {e}")
            return []
