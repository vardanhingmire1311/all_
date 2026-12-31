"""Two-step travel agent: research with a tool, then plan a day-by-day itinerary."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from uuid import uuid4

from icalendar import Calendar, Event

from travel_agent.llm import ChatModel, parse_itinerary
from travel_agent.models import Itinerary
from travel_agent.tools import SearchTool, search_wikivoyage

RESEARCH_SYSTEM = """
You are a travel researcher. Use the supplied destination notes.
Return short notes covering sights, food, neighborhoods, and practical tips.
Mention only places that appear in the notes.
""".strip()

PLANNER_SYSTEM = """
You are a travel planner. Using only the research notes, return JSON with:
{"summary": "...", "days": [{"title": "...", "morning": "...", "afternoon": "...", "evening": "..."}]}
Return exactly one day object per requested day, in order.
""".strip()


def plan_trip(
    model: ChatModel,
    destination: str,
    num_days: int,
    start: date,
    interests: str = "",
    search: SearchTool = search_wikivoyage,
) -> tuple[str, Itinerary]:
    if not destination.strip():
        raise ValueError("Destination is required.")
    if num_days < 1 or num_days > 14:
        raise ValueError("Days must be between 1 and 14.")

    notes = search(destination)
    trip = (
        f"Destination: {destination.strip()}\n"
        f"Start date: {start.isoformat()}\n"
        f"Days: {num_days}\n"
        f"Interests: {interests.strip() or 'any'}"
    )
    research = model.complete(RESEARCH_SYSTEM, f"{trip}\n\nGuide notes:\n{notes}")
    raw_plan = model.complete(
        PLANNER_SYSTEM,
        f"{trip}\n\nResearch notes:\n{research}\n\nReturn JSON only.",
    )
    itinerary = parse_itinerary(raw_plan)
    if len(itinerary.days) != num_days:
        raise RuntimeError(
            f"Asked for {num_days} days but the planner returned {len(itinerary.days)}."
        )
    return research, itinerary


def to_ics(plan: Itinerary, start: date) -> bytes:
    calendar = Calendar()
    calendar.add("prodid", "-//AI Travel Agent//EN")
    calendar.add("version", "2.0")
    for offset, day in enumerate(plan.days):
        current = start + timedelta(days=offset)
        event = Event()
        event.add("uid", str(uuid4()))
        event.add("dtstamp", datetime.now(timezone.utc))
        event.add("dtstart", current)
        event.add("dtend", current + timedelta(days=1))
        event.add("summary", f"Day {offset + 1}: {day.title}")
        event.add(
            "description",
            f"Morning: {day.morning}\n\nAfternoon: {day.afternoon}\n\nEvening: {day.evening}",
        )
        calendar.add_component(event)
    return calendar.to_ical()
