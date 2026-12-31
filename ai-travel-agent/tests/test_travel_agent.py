from datetime import date
from unittest.mock import Mock

import httpx
import pytest

from travel_agent.models import DayPlan, Itinerary
from travel_agent.planner import plan_trip, to_ics
from travel_agent.tools import search_wikivoyage


class FakeModel:
    def __init__(self, replies: list[str]) -> None:
        self.replies = list(replies)
        self.calls: list[tuple[str, str]] = []

    def complete(self, system: str, user: str) -> str:
        self.calls.append((system, user))
        return self.replies.pop(0)


def test_search_wikivoyage_extracts_useful_sections():
    payload = {
        "query": {
            "pages": [
                {
                    "fullurl": "https://en.wikivoyage.org/wiki/Lisbon",
                    "extract": "Lisbon is the capital of Portugal.\n== See ==\nBelém Tower.\n== Eat ==\nPastéis de nata.\n== Stay safe ==\nWatch pickpockets.",
                }
            ]
        }
    }
    transport = httpx.MockTransport(lambda request: httpx.Response(200, json=payload))
    with httpx.Client(transport=transport) as client:
        guide = search_wikivoyage("Lisbon", client=client)
    assert "Belém Tower" in guide
    assert "Pastéis de nata" in guide
    assert "Stay safe" not in guide
    assert "https://en.wikivoyage.org/wiki/Lisbon" in guide


def test_search_requires_place_name():
    with pytest.raises(ValueError):
        search_wikivoyage("  ")


def test_plan_trip_uses_search_tool_and_mocked_llm():
    model = FakeModel(
        [
            "Visit Belém Tower and eat pastéis de nata.",
            """
            {
              "summary": "Two easy days in Lisbon.",
              "days": [
                {"title": "Belém", "morning": "Tower", "afternoon": "Monastery", "evening": "River walk"},
                {"title": "Alfama", "morning": "Castle", "afternoon": "Tram", "evening": "Fado"}
              ]
            }
            """,
        ]
    )
    search = Mock(return_value="Source: wiki\nSee Belém Tower.")
    research, plan = plan_trip(
        model,
        "Lisbon",
        2,
        date(2026, 5, 1),
        "food",
        search=search,
    )
    search.assert_called_once_with("Lisbon")
    assert "pastéis" in research
    assert plan.days[0].title == "Belém"
    assert "Guide notes" in model.calls[0][1]
    assert "Research notes" in model.calls[1][1]


def test_plan_trip_rejects_wrong_day_count():
    model = FakeModel(
        [
            "notes",
            '{"summary":"x","days":[{"title":"A","morning":"m","afternoon":"a","evening":"e"}]}',
        ]
    )
    with pytest.raises(RuntimeError, match="Asked for 2 days"):
        plan_trip(model, "Lisbon", 2, date(2026, 5, 1), search=lambda place: "guide")


def test_ics_export_contains_one_event_per_day():
    plan = Itinerary(
        summary="Weekend",
        days=[
            DayPlan(title="Old town", morning="Walk", afternoon="Museum", evening="Dinner"),
            DayPlan(title="Coast", morning="Train", afternoon="Beach", evening="Seafood"),
        ],
    )
    ics = to_ics(plan, date(2026, 6, 1)).decode()
    assert ics.count("BEGIN:VEVENT") == 2
    assert "Day 1: Old town" in ics
    assert "Day 2: Coast" in ics
