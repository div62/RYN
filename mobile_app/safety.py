import logging
from pathlib import Path
from config import ALLOWED_DIRS, LOG_FILE
def setup_logging() -> None:
    LOG_FILE.parent.mkdir(exist_ok=True)
    logging.basicConfig(
        filename=LOG_FILE,
        level=logging.INFO,
        format="%(asctime)s %(message)s",
    )
def is_allowed(path: Path) -> bool:
    resolved = path.resolve()
    return any(resolved.is_relative_to(d.resolve()) for d in ALLOWED_DIRS)
def confirm(question: str) -> bool:
    answer = input(f"{question} [y/N] ").strip().lower()
    return answer == "y"