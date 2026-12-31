from __future__ import annotations

import argparse
from pathlib import Path

from legal_team.documents import extract_text
from legal_team.llm import OpenAIChatModel
from legal_team.team import review_document


def main() -> None:
    parser = argparse.ArgumentParser(description="Review a contract with a multi-agent legal team.")
    parser.add_argument("document", help="Path to a .txt or .pdf contract")
    parser.add_argument("--question", default="Review this contract for key risks and next steps.")
    args = parser.parse_args()

    path = Path(args.document)
    text = extract_text(path.name, path.read_bytes())
    report = review_document(OpenAIChatModel(), text, args.question)
    print("=== Team briefing ===")
    print(report.briefing)
    print("\n=== Researcher ===")
    print(report.research)
    print("\n=== Contract analyst ===")
    print(report.analysis)
    print("\n=== Strategist ===")
    print(report.strategy)


if __name__ == "__main__":
    main()
