"""Triage, research, and editor agents for a cited research report."""

from __future__ import annotations

from typing import Callable

from research_agent.llm import ChatModel, parse_json_model
from research_agent.models import ResearchPlan, ResearchReport
from research_agent.search import SearchHit, search_web

SearchTool = Callable[[str], list[SearchHit]]

TRIAGE_SYSTEM = """
You coordinate research. Return JSON only:
{"topic":"...","search_queries":["..."],"focus_areas":["..."]}
Use 3 to 5 search queries and 3 to 5 focus areas.
""".strip()

RESEARCH_SYSTEM = """
You are a research assistant. Summarize the search hits in 2 short paragraphs.
Capture the main points and keep source titles. No extra commentary.
""".strip()

EDITOR_SYSTEM = """
You are a senior researcher. Return JSON only:
{"title":"...","outline":["..."],"report":"...","sources":["..."],"word_count":123}
Write a structured markdown report grounded in the research notes.
""".strip()


def run_research(
    model: ChatModel,
    topic: str,
    search: SearchTool = search_web,
) -> tuple[ResearchPlan, list[str], ResearchReport]:
    if not topic.strip():
        raise ValueError("Research topic is required.")

    plan = parse_json_model(
        model.complete(TRIAGE_SYSTEM, f"Research this topic thoroughly: {topic.strip()}"),
        ResearchPlan,
    )

    summaries: list[str] = []
    sources: list[str] = []
    for query in plan.search_queries:
        hits = search(query)
        packed = "\n".join(f"- {hit.title}: {hit.snippet} ({hit.url})" for hit in hits) or "No hits."
        summary = model.complete(RESEARCH_SYSTEM, f"Query: {query}\n\nHits:\n{packed}")
        summaries.append(f"## {query}\n{summary}")
        sources.extend(hit.url for hit in hits if hit.url)

    report = parse_json_model(
        model.complete(
            EDITOR_SYSTEM,
            "Original topic: {topic}\n\nPlan:\n{plan}\n\nResearch notes:\n{notes}".format(
                topic=topic.strip(),
                plan=plan.model_dump_json(),
                notes="\n\n".join(summaries),
            ),
        ),
        ResearchReport,
    )
    if not report.sources:
        report.sources = sorted(set(sources))
    return plan, summaries, report
