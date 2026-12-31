from __future__ import annotations

import httpx

DUCKDUCKGO = "https://api.duckduckgo.com/"


def search_web(query: str, *, client: httpx.Client | None = None) -> str:
    """Lightweight public search using DuckDuckGo Instant Answer API."""
    query = query.strip()
    if not query:
        raise ValueError("Search query is required.")
    owns_client = client is None
    http = client or httpx.Client(timeout=20.0, headers={"User-Agent": "legal-agent-team/1.0"})
    try:
        response = http.get(
            DUCKDUCKGO,
            params={"q": query, "format": "json", "no_html": 1, "skip_disambig": 1},
        )
        response.raise_for_status()
        payload = response.json()
    finally:
        if owns_client:
            http.close()

    bits: list[str] = []
    if payload.get("AbstractText"):
        bits.append(payload["AbstractText"])
        if payload.get("AbstractURL"):
            bits.append(f"Source: {payload['AbstractURL']}")
    for topic in payload.get("RelatedTopics") or []:
        if isinstance(topic, dict) and topic.get("Text"):
            bits.append(topic["Text"])
        if len(bits) >= 6:
            break
    return "\n".join(bits) if bits else f"No instant-answer results for {query!r}."
