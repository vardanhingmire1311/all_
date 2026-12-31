from __future__ import annotations

from dataclasses import dataclass

import httpx

WIKIPEDIA_API = "https://en.wikipedia.org/w/api.php"
DUCKDUCKGO = "https://api.duckduckgo.com/"


@dataclass
class SearchHit:
    title: str
    snippet: str
    url: str


def search_web(query: str, *, client: httpx.Client | None = None) -> list[SearchHit]:
    query = query.strip()
    if not query:
        raise ValueError("Search query is required.")

    owns_client = client is None
    http = client or httpx.Client(timeout=20.0, headers={"User-Agent": "research-agent-portfolio/1.0"})
    hits: list[SearchHit] = []
    try:
        wiki = http.get(
            WIKIPEDIA_API,
            params={
                "action": "query",
                "list": "search",
                "srsearch": query,
                "srlimit": 3,
                "format": "json",
                "utf8": 1,
            },
        )
        wiki.raise_for_status()
        for item in wiki.json().get("query", {}).get("search", []):
            title = item.get("title") or query
            snippet = (item.get("snippet") or "").replace("<span class=\"searchmatch\">", "").replace("</span>", "")
            hits.append(
                SearchHit(
                    title=title,
                    snippet=snippet,
                    url=f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}",
                )
            )

        ddg = http.get(
            DUCKDUCKGO,
            params={"q": query, "format": "json", "no_html": 1, "skip_disambig": 1},
        )
        ddg.raise_for_status()
        payload = ddg.json()
        if payload.get("AbstractText"):
            hits.append(
                SearchHit(
                    title=payload.get("Heading") or query,
                    snippet=payload["AbstractText"],
                    url=payload.get("AbstractURL") or "",
                )
            )
    finally:
        if owns_client:
            http.close()
    return hits
