import os
import sys
from pathlib import Path
GEMINI_MODEL = "gemini-3.5-flash-lite"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
if getattr(sys, "frozen", False):
    PROJECT_DIR = Path(sys.executable).resolve().parent
else:
    PROJECT_DIR = Path(__file__).resolve().parent
ALLOWED_DIRS = [PROJECT_DIR]
LOG_FILE = PROJECT_DIR / "logs" / "actions.log"
MAX_OUTPUT_CHARS = 2000
KEY_FILE = Path.home() / ".agent" / "gemini_key.txt"
def looks_like_key(key: str) -> bool:
    """Gemini keys start with AQ. or AIza, are long, and contain no spaces."""
    return (
        len(key) >= 30
        and (key.startswith("AQ.") or key.startswith("AIza"))
        and not any(ch.isspace() for ch in key)
    )
def describe_key(key: str) -> str:
    """Show only safe details about, never the key itself."""
    if not key:
        return "Nothing was pasted."
    return f"Received {len(key)} characters, starting with '{key[:3]}'."
def get_api_key() -> str:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if looks_like_key(key):
        return key
    if KEY_FILE.is_file():
        saved = KEY_FILE.read_text(encoding="utf-8").strip()
        if looks_like_key(saved):
            return saved
    print("Paste your Gemini API key and press Enter.")
    print("You will see it as you type. The screen clears after you press Enter.")
    key = input("Key: ").strip()

    if os.name == "nt":
        os.system("cls")  
    print(describe_key(key))
    if not looks_like_key(key):
        raise RuntimeError("That doesn't look like a Gemini key. Nothing was saved.")
    KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
    KEY_FILE.write_text(key, encoding="utf-8")
    return key