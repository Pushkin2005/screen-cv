import os
from dotenv import load_dotenv

load_dotenv()

# System Configurations
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
DATABASE_PATH = os.getenv("DATABASE_PATH", "resumes_database.db")
SHORTLIST_SCORE_THRESHOLD = float(os.getenv("SHORTLIST_SCORE_THRESHOLD", "7.0"))