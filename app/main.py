import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from openai import APIConnectionError, APIError, AuthenticationError, OpenAI
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

app = FastAPI(title="Pre Auren AI", version="0.1.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


class ChatMessage(BaseModel):
    role: str = Field(pattern="^(user|assistant)$")
    content: str = Field(min_length=1, max_length=12000)


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1, max_length=40)


@app.get("/")
async def home():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/api/health")
async def health():
    return {"status": "ok", "configured": bool(os.getenv("OPENAI_API_KEY"))}


@app.post("/api/chat")
async def chat(payload: ChatRequest):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="AI is not configured yet. Add OPENAI_API_KEY in your environment settings.",
        )

    # Keep only recent conversation turns to limit request size.
    conversation = [
        {"role": message.role, "content": message.content}
        for message in payload.messages[-24:]
    ]

    try:
        client = OpenAI(api_key=api_key)
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            instructions=(
                "You are Pre Auren, a helpful, clear, and thoughtful AI assistant. "
                "Answer accurately. If you are unsure, say so. Use concise formatting "
                "and ask a focused follow-up only when necessary."
            ),
            input=conversation,
        )
        answer = response.output_text
        if not answer:
            raise HTTPException(status_code=502, detail="The AI returned an empty response.")
        return {"reply": answer}
    except AuthenticationError:
        raise HTTPException(status_code=502, detail="The API key was rejected. Check the server configuration.")
    except APIConnectionError:
        raise HTTPException(status_code=502, detail="Could not connect to the AI provider. Try again.")
    except APIError:
        raise HTTPException(status_code=502, detail="The AI provider returned an error. Try again shortly.")
