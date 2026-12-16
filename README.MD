# Pure Python Agent

An AI agent built from scratch in Python, using only the Google Gen AI
SDK (`google-genai`) and no agent frameworks like LangChain.

**Goal:** understand how an agent works from the bottom up: how requests
are sent, how memory is kept, and how failures show up.

## Features (v1.0)
- Answers questions through the Gemini API
- Short-term memory (conversation history)
- Model fallback and a hard timeout on every API call

## Setup
```
python -m venv virgin
source .virgin/bin/activate
pip install google-genai
export GOOGLE_API_KEY="your-key"   # never commit this
```

## Run
```
python main.py
```

## Bugs I hit and how I solved them
**Symptom:** the program froze with an empty terminal.
**How I diagnosed it:**
- A minimal API call outside the agent worked, so the API and network were fine.
- HTTP debug logging showed the request was sent, then silence.
- Ctrl+C showed the program asleep in `time.sleep()` inside the SDK's `retries.py`.
- The log showed `429 Too Many Requests` with a very long `Retry-After`.

**Root cause:** a quota error on one model, and the SDK silently retrying with long waits.

**Fixes:**
1. [your words: model fallback loop, and why `except ValueError` couldn't catch a 429]
2. [your words: `attempts=1` did not stop retries on this endpoint]
3. [your words: a `signal.alarm` deadline, and one `_ask()` helper for every API call]

## Credits
Based on [this tutorial](https://www.leoniemonigatti.com/blog/ai-agent-from-scratch-in-python.html#component-2-conversation-memory).
