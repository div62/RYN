import json
import time
import urllib.error
import urllib.request
from config import GEMINI_MODEL, GEMINI_URL, get_api_key
from tools.apps import open_app
from tools.open_files import open_file
from tools.files import read_file
from tools.git_tools import git_status
MAX_STEPS = 4
SYSTEM_PROMPT = (
    "You are RYN, a laptop assistant. Your only abilities are: opening apps "
    "installed on this laptop, opening files and folders, reading text files inside the project folder, "
    "and showing git status. When asked what you can do, name only these. "
    "Never claim other abilities or describe planned features. "
    "If several apps match, ask the user which one. "
    "Keep answers to one to three sentences unless the user asks for more detail."
)
TOOL_DECLARATIONS = [
    {
        "functionDeclarations": [
            {
                "name": "open_app",
                "description": "Open any app from this laptop's Start menu, by its name.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {"name": {"type": "STRING", "description": "App name"}},
                    "required": ["name"],
                },
            },
            {
                "name": "read_file",
                "description": "Read a text file. Only files inside the project folder are allowed.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {"path": {"type": "STRING", "description": "File path"}},
                    "required": ["path"],
                },
            },
            {
                "name": "open_file",
                "description": "Find a file or folder by name and open it on the laptop screen.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {"name": {"type": "STRING", "description": "Words from the file name"}},
                    "required": ["name"],
                },
            },
            {
                "name": "git_status",
                "description": "Show which files in the project have changed since the last commit.",
            },
        ]
    }
]
def run_tool(name: str, args: dict) -> str:
    try:
        if name == "open_app":
            return open_app(args["name"])
        if name == "open_file":
            return open_file(args["name"])
        if name == "read_file":
            return read_file(args["path"])
        if name == "git_status":
            return git_status()
    except KeyError as missing:
        return f"Missing argument: {missing}"
    return f"Unknown tool: {name}"
def call_gemini(contents: list) -> dict:
    api_key = get_api_key()
    body = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": contents,
        "tools": TOOL_DECLARATIONS,
    }
    data = json.dumps(body).encode("utf-8")
    last_error = None
    for attempt in range(3):
        request = urllib.request.Request(
            GEMINI_URL.format(model=GEMINI_MODEL),
            data=data,
            headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.loads(response.read())
        except urllib.error.HTTPError as error:
            detail = error.read().decode()
            if error.code in {429, 500, 503} and attempt < 2:
                last_error = f"Gemini error {error.code}"
                time.sleep(5)
                continue
            raise RuntimeError(f"Gemini error {error.code}: {detail}") from error
        except (urllib.error.URLError, OSError) as error:
            last_error = error
            time.sleep(2)

    raise RuntimeError(
        f"Could not reach Gemini after 3 tries ({last_error}). Check your internet and try again."
    )
def run_agent(request: str) -> str:
    contents = [{"role": "user", "parts": [{"text": request}]}]
    for _ in range(MAX_STEPS):
        data = call_gemini(contents)
        candidates = data.get("candidates")
        if not candidates:
            return "Gemini returned no answer. The request may have been blocked."
        model_turn = candidates[0]["content"]
        contents.append(model_turn)
        calls = [part["functionCall"] for part in model_turn["parts"] if "functionCall" in part]
        if not calls:
            return "".join(part.get("text", "") for part in model_turn["parts"]).strip()
        results = []
        for call in calls:
            output = run_tool(call["name"], call.get("args", {}))
            results.append(
                {"functionResponse": {"name": call["name"], "response": {"result": output}}}
            )
        contents.append({"role": "user", "parts": results})
    return "Stopped: the agent needed too many steps for this request."