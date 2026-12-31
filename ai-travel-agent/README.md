# AI Travel Agent

A tool-using travel agent. It looks up a Wikivoyage guide for the destination, asks a researcher model to turn those notes into trip research, then asks a planner model for a day-by-day itinerary and a calendar file.

Adapted from awesome-llm-apps by Shubham Saboo (Apache-2.0):
[starter_ai_agents/ai_travel_agent](https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/starter_ai_agents/ai_travel_agent)

## What it does

- Calls a Wikivoyage search tool for the destination
- Researches sights, food, and neighborhoods from the guide
- Builds a structured itinerary with morning, afternoon, and evening plans
- Exports the plan as an `.ics` calendar

## Tech

- Python 3.12
- OpenAI chat completions
- Wikivoyage MediaWiki API
- Pydantic itinerary schema

## Run

```bash
cd ai-travel-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
export $(grep -v '^#' .env | xargs)
python -m travel_agent.cli "Lisbon" --days 3 --interests "food, architecture"
```

## Tests

Tests mock the LLM and the Wikivoyage HTTP call. No API key is required.

```bash
cd ai-travel-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```
