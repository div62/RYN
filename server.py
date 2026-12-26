import hmac
import logging
import secrets
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from config import get_api_key
from llm import run_agent
from safety import setup_logging
TOKEN_FILE = Path.home() / ".agent" / "server_token.txt"
MAX_REQUEST_CHARS = 1000
TOKEN = ""
def load_or_create_token() -> str:
    if TOKEN_FILE.is_file():
        return TOKEN_FILE.read_text(encoding="utf-8").strip()
    TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    token = secrets.token_urlsafe(32)
    TOKEN_FILE.write_text(token, encoding="utf-8")
    return token
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Runs on every start, with "python server.py" or "uvicorn server:app"."""
    global TOKEN
    setup_logging()
    get_api_key()
    TOKEN = load_or_create_token()
    print(f"Server token is saved in: {TOKEN_FILE}")
    print("Open that file to copy the token into your phone app. Keep it private.")
    yield


app = FastAPI(title="agent backend", lifespan=lifespan)


class AskRequest(BaseModel):
    request: str = Field(min_length=1, max_length=MAX_REQUEST_CHARS)
class AskResponse(BaseModel):
    answer: str
def check_token(x_agent_token: str = Header(default="")) -> None:
    if not TOKEN or not hmac.compare_digest(x_agent_token, TOKEN):
        raise HTTPException(status_code=401, detail="Invalid or missing token.")
@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
@app.post("/ask", response_model=AskResponse, dependencies=[Depends(check_token)])
def ask(body: AskRequest) -> AskResponse:
    try:
        answer = run_agent(body.request)
    except RuntimeError as error:
        answer = f"Error: {error}"
    logging.info("remote request=%r result=%r", body.request, answer[:200])
    return AskResponse(answer=answer)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)