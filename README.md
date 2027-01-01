
# RYN

A laptop assistant written in Python. It uses Gemini function calling, has a FastAPI backend and a Flutter phone app (in `mobile_app/`).

## What it can do

- Open any app from the Start menu
- Open documents, media files and folders by name
- Use it away from home with Tailscale
- Read text files inside the project folder (`.env` files are blocked)
- Show the project's git status

## Setup

    pip install -r requirements.txt

On first run, RYN asks for your Gemini API key.

## Run

In the terminal: `python main.py`

As a server on port 8000: `python server.py`

The server saves an access token in `.agent/server_token.txt` in your user folder. The app sends it in the `X-Agent-Token` header. The server uses plain HTTP, so use it only on a network you trust.

## Tests

    python -m pytest
