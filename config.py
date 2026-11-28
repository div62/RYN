from pathlib import Path 
GEMINI_MODEL = "gemini-3.5-flash-lite"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
PROJECT_DIR = Path(__file__).resolve().parent
ALLOWED_DIRS = [PROJECT_DIR]
LOG_FILE = PROJECT_DIR / "logs" / "actions.log"
MAX_OUTPUT_CHARS = 2000
