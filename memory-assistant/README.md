# Memory Assistant

A chat assistant that stores conversation history in SQLite. After a restart it can still recall facts the user shared earlier, such as a name or preference. Each user id has a separate memory.

Adapted from awesome-llm-apps by Shubham Saboo (Apache-2.0):
[ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent](https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent)

The original tutorial uses Google ADK `DatabaseSessionService` with SQLite. This port keeps the same persistent-memory behavior with a small Python store and OpenAI chat completions.

## What it does

- Saves every user and assistant turn to SQLite
- Reloads recent history on the next message
- Survives process restarts
- Isolates memory by user id

## Tech

- Python 3.12
- SQLite
- OpenAI chat completions

## Run

```bash
cd memory-assistant
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
export $(grep -v '^#' .env | xargs)
python -m memory_assistant.cli --user demo
```

Try:

```
You: My name is Bob
You: What's my name?
```

Restart the CLI and ask again. The assistant still has the earlier turns.

## Tests

Tests use a temporary SQLite database and a mocked LLM. No API key is required.

```bash
cd memory-assistant
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```
