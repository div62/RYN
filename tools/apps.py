import functools
import json
import subprocess
ALIASES = {
    "vscode": "visual studio code",
    "vs code": "visual studio code",
    "explorer": "file explorer",
    "chrome": "google chrome",
}
@functools.lru_cache(maxsize=1)
def list_apps() -> list:
    """Ask Windows for the apps in the Start menu of this laptop."""
    command = (
        "[Console]::OutputEncoding = [Text.Encoding]::UTF8; "
        "Get-StartApps | ConvertTo-Json"
    )
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )
    if result.returncode != 0 or not result.stdout.strip():
        return []
    apps = json.loads(result.stdout)
    if isinstance(apps, dict):
        apps = [apps]
    return [app for app in apps if "uninstall" not in app["Name"].lower()]


def find_apps(name: str, apps: list) -> list:
    """An exact name wins. Otherwise return every app containing the words."""
    wanted = name.strip().lower()
    wanted = ALIASES.get(wanted, wanted)
    if not wanted:
        return []
    exact = [app for app in apps if app["Name"].lower() == wanted]
    if exact:
        return exact[:1]
    return [app for app in apps if wanted in app["Name"].lower()]

def open_app(name: str) -> str:
    matches = find_apps(name, list_apps())
    if not matches:
        return f"No app called '{name}' was found on this laptop."
    if len(matches) > 1:
        names = ", ".join(app["Name"] for app in matches[:8])
        return f"Several apps match '{name}': {names}. Which one?"
    subprocess.Popen(["explorer.exe", "shell:AppsFolder\\" + matches[0]["AppID"]])
    return f"Opened {matches[0]['Name']}."
