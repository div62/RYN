import logging
from llm import run_agent
from safety import setup_logging
def main() -> None:
    setup_logging()
    print("agent ready. Type a request in plain English, or 'exit'.")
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
        try:
            result = run_agent(request)
        except RuntimeError as error:
            result = f"Error: {error}"
        logging.info("request=%r result=%r", request, result[:200])
        print(result)
if __name__ == "__main__":
    main()