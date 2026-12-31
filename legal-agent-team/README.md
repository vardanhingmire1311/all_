# AI Legal Agent Team

A multi-agent legal review team. A researcher, contract analyst, and strategist each produce a specialist memo, then a team lead combines them into one briefing. The researcher can use a DuckDuckGo search tool for public background.

This is a demonstration, not legal advice.

Adapted from awesome-llm-apps by Shubham Saboo (Apache-2.0):
[advanced_ai_agents/multi_agent_apps/agent_teams/ai_legal_agent_team](https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/advanced_ai_agents/multi_agent_apps/agent_teams/ai_legal_agent_team)

## What it does

- Reads a `.txt` or `.pdf` contract
- Runs three specialist agents with distinct roles
- Lets the researcher consult public web notes
- Has a team lead synthesize the final briefing

## Tech

- Python 3.12
- OpenAI chat completions
- pypdf for contract text
- DuckDuckGo Instant Answer API

## Run

```bash
cd legal-agent-team
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
export $(grep -v '^#' .env | xargs)
python -m legal_team.cli sample-contract.txt --question "What should we negotiate?"
```

## Tests

Tests mock the LLM and web search. No API key is required.

```bash
cd legal-agent-team
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```
