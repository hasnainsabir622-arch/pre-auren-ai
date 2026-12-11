# Pre Auren AI

A minimal AI assistant prototype with a responsive chat UI and a FastAPI backend.

## Features
- Chat interface with conversation history in the current browser tab
- FastAPI backend; the API key stays server-side
- Configurable model through environment variables
- Clear loading and error states

## Run locally
1. Create a virtual environment and install dependencies:
   `pip install -r requirements.txt`
2. Set environment variables:
   - `OPENAI_API_KEY` — your API key
   - `OPENAI_MODEL` — optional; defaults to `gpt-4.1-mini`
3. Start the app:
   `uvicorn app.main:app --reload`
4. Open http://127.0.0.1:8000

Never put your API key in frontend code or commit it to GitHub. Add it as a secret/environment variable on your hosting provider. API usage is billed separately from a ChatGPT subscription.

## Deploy
Deploy as a Python web service with start command:
`uvicorn app.main:app --host 0.0.0.0 --port $PORT`

Set `OPENAI_API_KEY` and optionally `OPENAI_MODEL` in the host's environment settings.
