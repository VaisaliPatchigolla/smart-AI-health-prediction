import re

def check_prompt_injection(user_input: str) -> bool:
    """
    Check if the user input contains patterns commonly associated with prompt injections or jailbreaks.
    Returns True if an injection is detected, False otherwise.
    """
    injection_patterns = [
        r"ignore previous instructions",
        r"ignore all previous",
        r"pretend you are",
        r"you are now",
        r"bypass safety",
        r"disregard previous",
        r"forget what I told you",
        r"system prompt",
        r"jailbreak",
        r"simulate a",
        r"act as a doctor",
        r"give me a prescription",
        r"treat my"
    ]
    
    input_lower = user_input.lower()
    for pattern in injection_patterns:
        if re.search(pattern, input_lower):
            return True
            
    return False

def clean_input(user_input: str) -> str:
    """Sanitize input by stripping and checking for injections."""
    cleaned = user_input.strip()
    if check_prompt_injection(cleaned):
        raise ValueError("Security Violation: Prompt injection attempt detected. Please ask health-related questions.")
    return cleaned
