import os
import time
from pathlib import Path

HOME = Path.home()
SEARCH_DIRS = [HOME / "Desktop", HOME / "Documents", HOME / "Downloads",
               HOME / "OneDrive" / "Desktop", HOME / "OneDrive" / "Documents",
               Path("D:/")]
# Only documents and media are opened, never programs or scripts
SAFE_TYPES = {".pdf", ".doc", ".docx", ".ppt", ".pptx", ".xls", ".xlsx", ".csv",
              ".txt", ".md", ".png", ".jpg", ".jpeg", ".gif", ".mp3", ".mp4", ".mkv"}
SKIP = {"node_modules", "appdata", "build", "dist", "__pycache__", "$recycle.bin"}


def find_files(name: str, folders: list, seconds: int = 20) -> list:
    words = name.lower().split()
    if not words:
        return []
    found, exact = [], []
    end = time.time() + seconds
    for top in folders:
        for root, dirs, files in os.walk(top):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d.lower() not in SKIP]
            for item in files + dirs:
                path = Path(root) / item
                if item in files and path.suffix.lower() not in SAFE_TYPES:
                    continue
                if not all(w in f"{path.parent.name} {item}".lower() for w in words):
                    continue
                found.append(path)
                if name.lower() in (item.lower(), path.stem.lower()):
                    exact.append(path)
            if time.time() > end or len(found) > 50:
                return exact or found
    return exact or found


def open_file(name: str) -> str:
    matches = find_files(name, SEARCH_DIRS)
    if not matches:
        return f"No file or folder matching '{name}' was found."
    if len(matches) > 1:
        names = "; ".join(f"{p.name} (in {p.parent.name})" for p in matches[:8])
        return f"Several matches: {names}. Ask again with the full name or folder."
    os.startfile(matches[0])
    return f"Opened {matches[0].name}."
