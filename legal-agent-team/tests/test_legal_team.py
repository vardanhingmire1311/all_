from io import BytesIO
from unittest.mock import Mock

import httpx
import pytest
from pypdf import PdfWriter

from legal_team.documents import extract_text
from legal_team.search import search_web
from legal_team.team import review_document


class FakeModel:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    def complete(self, system: str, user: str) -> str:
        self.calls.append((system, user))
        if "Legal Researcher" in system:
            return "Research memo: indemnity is one-sided."
        if "Contract Analyst" in system:
            return "Analysis: termination clause is missing notice period."
        if "Legal Strategist" in system:
            return "Strategy: negotiate mutual indemnity and 30-day notice."
        return "Briefing: proceed only after revising indemnity and termination."


def test_extract_text_from_plain_file():
    text = extract_text("nda.txt", b"The receiving party shall keep information confidential.")
    assert "confidential" in text


def test_extract_text_rejects_empty_pdf():
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    buffer = BytesIO()
    writer.write(buffer)
    with pytest.raises(ValueError, match="No readable text"):
        extract_text("blank.pdf", buffer.getvalue())


def test_search_web_reads_instant_answer():
    payload = {
        "AbstractText": "An NDA protects confidential information.",
        "AbstractURL": "https://example.com/nda",
        "RelatedTopics": [{"Text": "Mutual NDAs bind both parties."}],
    }
    transport = httpx.MockTransport(lambda request: httpx.Response(200, json=payload))
    with httpx.Client(transport=transport) as client:
        notes = search_web("NDA", client=client)
    assert "confidential information" in notes
    assert "Mutual NDAs" in notes


def test_team_runs_specialists_then_lead():
    model = FakeModel()
    search = Mock(return_value="Public note about indemnity clauses.")
    report = review_document(
        model,
        "Vendor may terminate at any time. Customer indemnifies vendor for all claims.",
        "What should we negotiate?",
        search=search,
    )
    search.assert_called_once()
    assert len(model.calls) == 4
    assert "indemnity" in report.research
    assert "notice period" in report.analysis
    assert "30-day" in report.strategy
    assert report.briefing.startswith("Briefing:")
    assert "Research memo" in model.calls[-1][1]


def test_team_requires_question():
    with pytest.raises(ValueError, match="Question"):
        review_document(FakeModel(), "Some contract text", "  ", search=lambda q: "notes")
