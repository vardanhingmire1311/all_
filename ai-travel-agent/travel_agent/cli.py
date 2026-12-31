from __future__ import annotations

import argparse
from datetime import date, timedelta
from pathlib import Path

from travel_agent.llm import OpenAIChatModel
from travel_agent.planner import plan_trip, to_ics


def main() -> None:
    parser = argparse.ArgumentParser(description="Plan a trip with a tool-using travel agent.")
    parser.add_argument("destination")
    parser.add_argument("--days", type=int, default=3)
    parser.add_argument("--start", default=(date.today() + timedelta(days=30)).isoformat())
    parser.add_argument("--interests", default="")
    parser.add_argument("--ics", default="itinerary.ics")
    args = parser.parse_args()

    research, plan = plan_trip(
        OpenAIChatModel(),
        args.destination,
        args.days,
        date.fromisoformat(args.start),
        args.interests,
    )
    print(plan.summary)
    for index, day in enumerate(plan.days, start=1):
        print(f"\nDay {index}: {day.title}")
        print(f"  Morning: {day.morning}")
        print(f"  Afternoon: {day.afternoon}")
        print(f"  Evening: {day.evening}")
    Path(args.ics).write_bytes(to_ics(plan, date.fromisoformat(args.start)))
    print(f"\nWrote {args.ics}")
    print("\nResearch notes:\n" + research)


if __name__ == "__main__":
    main()
