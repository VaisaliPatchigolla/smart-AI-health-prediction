import json
from config import KNOWLEDGE_DIR

def load_tests_data():
    """Load the mock test pricing data."""
    tests_file = KNOWLEDGE_DIR / "tests.json"
    with open(tests_file, "r") as f:
        return json.load(f)

def format_budget(budget: float) -> str:
    """Format float into currency string."""
    return f"₹{budget:,.2f}"
