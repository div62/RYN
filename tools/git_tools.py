import subprocess
from config import PROJECT_DIR
def git_status() -> str:
    result = subprocess.run(
        ["git", "status", "--short"],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return f"Git error: {result.stderr.strip()}"
    return result.stdout.strip() or "Working tree clean."