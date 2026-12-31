"""Coordinate specialist legal agents and a team lead."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from legal_team.documents import excerpt
from legal_team.llm import ChatModel
from legal_team.search import search_web

SearchTool = Callable[[str], str]

RESEARCHER_SYSTEM = """
You are a Legal Researcher. Find relevant issues, cite the uploaded document,
and use the web notes when they help. Return a concise research memo.
""".strip()

ANALYST_SYSTEM = """
You are a Contract Analyst. Identify key terms, obligations, missing clauses,
and risky language. Quote short passages from the document.
""".strip()

STRATEGIST_SYSTEM = """
You are a Legal Strategist. Recommend a practical strategy, including risks
and next steps. Stay grounded in the document and the specialist memos.
This is not a substitute for licensed legal advice.
""".strip()

LEAD_SYSTEM = """
You are the Legal Team Lead. Combine the specialist memos into one briefing
with sections for research, contract analysis, strategy, and open questions.
""".strip()


@dataclass
class TeamReport:
    research: str
    analysis: str
    strategy: str
    briefing: str


def review_document(
    model: ChatModel,
    document_text: str,
    question: str,
    search: SearchTool = search_web,
) -> TeamReport:
    if not document_text.strip():
        raise ValueError("Document text is required.")
    if not question.strip():
        raise ValueError("Question is required.")

    doc = excerpt(document_text)
    web_notes = search(question)
    research = model.complete(
        RESEARCHER_SYSTEM,
        f"Question: {question}\n\nDocument:\n{doc}\n\nWeb notes:\n{web_notes}",
    )
    analysis = model.complete(
        ANALYST_SYSTEM,
        f"Question: {question}\n\nDocument:\n{doc}",
    )
    strategy = model.complete(
        STRATEGIST_SYSTEM,
        f"Question: {question}\n\nDocument:\n{doc}\n\nResearch memo:\n{research}\n\nContract analysis:\n{analysis}",
    )
    briefing = model.complete(
        LEAD_SYSTEM,
        (
            f"Question: {question}\n\nResearch memo:\n{research}\n\n"
            f"Contract analysis:\n{analysis}\n\nStrategy:\n{strategy}"
        ),
    )
    return TeamReport(research=research, analysis=analysis, strategy=strategy, briefing=briefing)
