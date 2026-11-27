from pathlib import Path
from config import MAX_OUTPUT_CHARS
from safety import is_allowed
def read_file(path_text: str) -> str:
    path = Path(path_text)
    if not is_allowed(path):
        return "Blocked: that file is outside the allowed folder."
    if not path.is_file():
        return f"No file found at {path}."
    text = path.read_text(encoding="utf-8", errors="replace")
    return text[:MAX_OUTPUT_CHARS]