import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "database"
DB_PATH = DB_DIR / "smartcheck.db"
KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"
FAISS_INDEX_PATH = BASE_DIR / "rag" / "faiss_index"

# Ensure directories exist
DB_DIR.mkdir(exist_ok=True)
FAISS_INDEX_PATH.mkdir(exist_ok=True, parents=True)

# API Keys
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")

# LLM Config
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
# We use a standard instructed model via OpenRouter for reasoning
DEFAULT_LLM_MODEL = "openai/gpt-4o-mini"