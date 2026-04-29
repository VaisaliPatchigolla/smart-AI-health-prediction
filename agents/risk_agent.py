import json
import re

class RiskAgent:
    def extract_diseases(self, reasoning_output: str) -> list:
        """Parse the structured reasoning output to extract diseases and risk levels."""
        diseases = []
        try:
            # Clean markdown code blocks if present
            text = reasoning_output.strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            
            data = json.loads(text.strip())
            for item in data.get("differential_diagnosis", []):
                diseases.append({
                    "name": item.get("disease", "Unknown"), 
                    "risk": item.get("probability", "Unknown")
                })
            return diseases
        except Exception as e:
            print(f"JSON Parsing failed, falling back to legacy regex: {e}")
            # Fallback to legacy regex parsing
            lines = reasoning_output.split('\n')
            for i, line in enumerate(lines):
                if "Probability:" in line:
                    if i > 0:
                        disease_line = lines[i-1].strip()
                        disease_line = re.sub(r'^\d+\.\s*', '', disease_line)
                        disease_line = disease_line.replace('Possible Diseases:', '').strip()
                        disease_line = disease_line.replace('*', '').strip()
                        
                        if disease_line:
                            prob = line.split(":", 1)[1].strip() if ":" in line else "Unknown"
                            diseases.append({"name": disease_line, "risk": prob})
                            
            return diseases
