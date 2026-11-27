import logging
from safety import setup_logging
from tools.apps import open_app
from tools.files import read_file
from tools.git_tools import git_status
HELP = "Commands: open <app>, read <file>, status, exit"
def handle(request: str) -> str:
    parts = request.split(maxsplit=1)
    command = parts[0].lower()
    arg = parts[1] if len(parts) > 1 else ""
    if command == "open":
        return open_app(arg)
    if command == "read":
        return read_file(arg)
    if command == "status":
        return git_status()
    return HELP
def main() -> None:
    setup_logging()
    print("agent ready. " + HELP)
    while True:
        try:
            request = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if request.lower() in {"exit", "quit"}:
            break
        if not request:
            continue
        result = handle(request)
        logging.info("request=%r result=%r", request, result[:200])
        print(result)
if __name__ == "__main__":
    main()