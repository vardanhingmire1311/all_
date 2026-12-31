"""Travel research tools used by the agent."""

from __future__ import annotations

import re
from typing import Callable

import httpx

WIKIVOYAGE_API = "https://en.wikivoyage.org/w/api.php"
USER_AGENT = "ai-travel-agent-portfolio/1.0"


def search_wikivoyage(
    place: str,
    *,
    client: httpx.Client | None = None,
) -> str:
    """Return a shortened Wikivoyage guide for a city or region."""
    place = place.strip()
    if not place:
        raise ValueError("Provide a place name to search on Wikivoyage.")

    owns_client = client is None
    http = client or httpx.Client(timeout=20.0, headers={"User-Agent": USER_AGENT})
    try:
        response = http.get(
            WIKIVOYAGE_API,
            params={
                "action": "query",
                "format": "json",
                "formatversion": 2,
                "generator": "search",
                "gsrsearch": place,
                "gsrlimit": 1,
                "prop": "extracts|info",
                "explaintext": 1,
                "inprop": "url",
            },
        )
        response.raise_for_status()
        pages = response.json().get("query", {}).get("pages", [])
    finally:
        if owns_client:
            http.close()

    extract = (pages[0].get("extract") or "").strip() if pages else ""
    if not extract:
        raise ValueError(f"Wikivoyage has no guide for {place!r}.")

    intro, *parts = re.split(r"^== ([^=]+) ==$", extract, flags=re.MULTILINE)
    sections = [f"Source: {pages[0].get('fullurl', '')}", intro[:2000]]
    for heading, text in zip(parts[::2], parts[1::2]):
        heading = heading.strip()
        if heading in {"Districts", "See", "Do", "Eat", "Sleep"}:
            sections.append(f"{heading}\n{text[:5000]}")
    return "\n\n".join(sections)


SearchTool = Callable[[str], str]
