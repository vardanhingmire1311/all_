# AI Research Agent

A research agent that plans a topic, searches the web, summarizes each query, and writes a cited markdown report. Three roles share the work: a triage planner, a research assistant with a search tool, and an editor.

Adapted from awesome-llm-apps by Shubham Saboo (Apache-2.0):
[starter_ai_agents/openai_research_agent](https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/starter_ai_agents/openai_research_agent)

## What it does

- Builds a research plan with search queries and focus areas
- Searches Wikipedia and DuckDuckGo for each query
- Summarizes hits into research notes
- Writes a structured report with sources

## Tech

- Python 3.12
- OpenAI chat completions
- Wikipedia and DuckDuckGo public APIs
- Pydantic plan and report schemas

## Run

```bash
cd research-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
export $(grep -v '^#' .env | xargs)
python -m research_agent.cli "solid-state batteries" --out report.md
```

## Tests

Tests mock the LLM and HTTP search. No API key is required.

```bash
cd research-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```
