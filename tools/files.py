from pathlib import Path
from config import MAX_OUTPUT_CHARS, PROJECT_DIR
from safety import is_allowed
def read_file(path_text: str) -> str:
    path = Path(path_text)
    if not path.is_absolute():
        path = PROJECT_DIR / path
    path = path.resolve()
    if path.name.lower().startswith(".env") or not is_allowed(path):
        return "Blocked: that file can't be read."
    if not path.is_file():
        return f"No file found at {path}."
    text = path.read_text(encoding="utf-8", errors="replace")
    return text[:MAX_OUTPUT_CHARS]