from __future__ import annotations

import argparse
from pathlib import Path

from research_agent.llm import OpenAIChatModel
from research_agent.pipeline import run_research


def main() -> None:
    parser = argparse.ArgumentParser(description="Research a topic and write a cited report.")
    parser.add_argument("topic")
    parser.add_argument("--out", default="report.md")
    args = parser.parse_args()

    plan, summaries, report = run_research(OpenAIChatModel(), args.topic)
    print("Plan:", plan.model_dump())
    print("\n".join(summaries))
    Path(args.out).write_text(report.report, encoding="utf-8")
    print(f"\nWrote {args.out}")
    print("Sources:")
    for source in report.sources:
        print("-", source)


if __name__ == "__main__":
    main()
