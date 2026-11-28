# Healthcare Chat Box

A simple AI health assistant: a chat page (`static/index.html`) talking to a Python API (`app.py`) that forwards questions to an AI model.

## How it works
1. You type a question in the chat page.
2. The page sends it to the API at `POST /api/chat`.
3. The API checks for emergency words (e.g. "chest pain") and replies with emergency advice if found.
4. Otherwise it sends the conversation, plus safety instructions (`SYSTEM_PROMPT`), to the AI and returns the answer.
5. With no API key set, it runs in **demo mode** with a few canned answers.

## Run it
```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export OPENAI_API_KEY=sk-...     # optional; Windows: set OPENAI_API_KEY=sk-...
uvicorn app:app --reload
```
Open http://localhost:8000.

## Test it
```bash
pytest
```

## Ideas to try next
- Edit `SYSTEM_PROMPT` in `app.py` to change the assistant's personality.
- Add more words to `EMERGENCY_WORDS`.
- Change the colours in `static/index.html`.

**Disclaimer:** for general information only, not medical advice.
