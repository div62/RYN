from pathlib import Path 
PROJECT_DIR = Path(__file__).resolve().parent
ALLOWED_DIRS = [PROJECT_DIR]
LOG_FILE = PROJECT_DIR / "logs" / "actions.log"
MAX_OUTPUT_CHARS = 2000