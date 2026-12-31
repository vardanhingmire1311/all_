# LLM Application Portfolio

A set of self-contained LLM apps adapted from [awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps) by Shubham Saboo (Apache-2.0). Two projects are Java ports with Spring Boot and Spring AI. The others are cleaned-up Python apps. Each folder has runnable code, `.env.example`, tests that mock the LLM, and a README with source attribution.

See [NOTICE](NOTICE) for the full credit list.

## Projects

| Folder | Description | Tech |
| --- | --- | --- |
| [rag-chatbot](rag-chatbot/) | Answers pharmaceutical research questions from uploaded PDFs using retrieval-augmented generation. | Java, Spring Boot, Spring AI, OpenAI |
| [chat-with-pdf](chat-with-pdf/) | Chats with an uploaded PDF, cites pages, and remembers follow-up turns. | Java, Spring Boot, Spring AI, OpenAI |
| [ai-travel-agent](ai-travel-agent/) | Plans a trip with a Wikivoyage search tool and a day-by-day itinerary. | Python, OpenAI, Wikivoyage API |
| [legal-agent-team](legal-agent-team/) | Reviews a contract with researcher, analyst, strategist, and team-lead agents. | Python, OpenAI, DuckDuckGo, pypdf |
| [research-agent](research-agent/) | Plans a topic, searches the web, and writes a cited research report. | Python, OpenAI, Wikipedia, DuckDuckGo |
| [memory-assistant](memory-assistant/) | Remembers conversation facts across restarts with SQLite session memory. | Python, OpenAI, SQLite |

## Run a project

Java apps need JDK 21 and Maven. Python apps need Python 3.12.

```bash
# Java
cd rag-chatbot
export OPENAI_API_KEY=your-key
mvn spring-boot:run

# Python
cd ai-travel-agent
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY=your-key
python -m travel_agent.cli "Lisbon" --days 3
```

Copy each project's `.env.example` to `.env` for local keys. Do not commit `.env`.

## Tests

Tests stub the model and do not need API keys.

```bash
cd rag-chatbot && mvn -q test
cd chat-with-pdf && mvn -q test
cd ai-travel-agent && pytest -q
cd legal-agent-team && pytest -q
cd research-agent && pytest -q
cd memory-assistant && pytest -q
```

## Attribution

Adapted from awesome-llm-apps by Shubham Saboo (Apache-2.0):
https://github.com/Shubhamsaboo/awesome-llm-apps
