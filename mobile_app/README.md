# RYN

RYN is a laptop assistant written in Python. It uses Gemini function calling to choose a tool, and it has a FastAPI backend so requests can be sent from another device.

## What it can do

- Open VS Code, Notepad or File Explorer
- Read text files inside the project folder (`.env` files are blocked)
- Show the project's git status

## Setup

You need Python, Git and a Gemini API key.

```
git clone https://github.com/div62/RYN.git
cd RYN
pip install -r requirements.txt
```

On first run, RYN asks for your Gemini key and saves it in `.agent/gemini_key.txt` in your user folder.

## Run

In the terminal:

```
python main.py
```

As a server, on port 8000:

```
python server.py
```

The server saves an access token in `.agent/server_token.txt` in your user folder. Send it in the `X-Agent-Token` header:

| Method | Path | Body | Token needed |
| --- | --- | --- | --- |
| GET | `/health` | none | No |
| POST | `/ask` | `{"request": "show git status"}` | Yes |

The server uses plain HTTP, so use it only on a network you trust.

## Tests

```
python -m pytest
```