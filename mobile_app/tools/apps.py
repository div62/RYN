import subprocess
APPS = {
    "vscode": "code",
    "notepad": "notepad",
    "explorer": "explorer",
}
def open_app(name: str) -> str:
    command = APPS.get(name.lower())
    if command is None:
        return f"Unknown app '{name}'. Known apps: {', '.join(APPS)}"
    subprocess.Popen(command, shell=True)
    return f"Opened {name}."