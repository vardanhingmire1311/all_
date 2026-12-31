import json
from unittest.mock import Mock

import httpx
import pytest

from research_agent.pipeline import run_research
from research_agent.search import SearchHit, search_web


class FakeModel:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def complete(self, system: str, user: str) -> str:
        self.calls.append(system)
        if "coordinate research" in system:
            return json.dumps(
                {
                    "topic": "solid-state batteries",
                    "search_queries": ["solid-state battery safety", "solid-state battery cost"],
                    "focus_areas": ["safety", "cost"],
                }
            )
        if "research assistant" in system:
            return "Solid-state cells replace liquid electrolyte and may improve safety."
        return json.dumps(
            {
                "title": "Solid-state batteries",
                "outline": ["Safety", "Cost"],
                "report": "# Solid-state batteries\n\nThey may improve safety.",
                "sources": ["https://en.wikipedia.org/wiki/Solid-state_battery"],
                "word_count": 42,
            }
        )


def test_search_web_combines_wikipedia_and_duckduckgo():
    def handler(request: httpx.Request) -> httpx.Response:
        if "wikipedia.org" in str(request.url):
            return httpx.Response(
                200,
                json={"query": {"search": [{"title": "Solid-state battery", "snippet": "A battery with solid electrolyte."}]}},
            )
        return httpx.Response(
            200,
            json={
                "Heading": "Solid-state battery",
                "AbstractText": "Uses a solid electrolyte.",
                "AbstractURL": "https://example.com/ssb",
            },
        )

    transport = httpx.MockTransport(handler)
    with httpx.Client(transport=transport) as client:
        hits = search_web("solid-state battery", client=client)
    assert len(hits) == 2
    assert hits[0].url.endswith("Solid-state_battery")
    assert "solid electrolyte" in hits[1].snippet.lower()


def test_search_requires_query():
    with pytest.raises(ValueError):
        search_web(" ")


def test_pipeline_plans_searches_and_writes_report():
    model = FakeModel()
    search = Mock(
        return_value=[
            SearchHit("Solid-state battery", "Safer cells.", "https://en.wikipedia.org/wiki/Solid-state_battery")
        ]
    )
    plan, summaries, report = run_research(model, "solid-state batteries", search=search)
    assert plan.search_queries == ["solid-state battery safety", "solid-state battery cost"]
    assert search.call_count == 2
    assert len(summaries) == 2
    assert report.title == "Solid-state batteries"
    assert report.sources
    assert len(model.calls) == 4  # triage + 2 research + editor


def test_pipeline_requires_topic():
    with pytest.raises(ValueError, match="topic"):
        run_research(FakeModel(), "  ", search=lambda q: [])
