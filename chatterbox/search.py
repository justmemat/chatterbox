"""Web search integration for ChatterBox."""

from __future__ import annotations

from dataclasses import dataclass

from ddgs import DDGS


class SearchError(RuntimeError):
    """Raised when the search provider cannot return results."""


@dataclass(frozen=True, slots=True)
class SearchResult:
    title: str
    url: str
    snippet: str


def search_web(query: str, *, max_results: int = 5) -> list[SearchResult]:
    """Search the public web and normalize provider results."""
    clean_query = query.strip()
    if not clean_query:
        return []

    try:
        raw_results = DDGS().text(clean_query, max_results=max_results)
        return [
            SearchResult(
                title=str(item.get("title") or "Web result"),
                url=str(item.get("href") or ""),
                snippet=str(item.get("body") or ""),
            )
            for item in raw_results
            if item.get("href")
        ]
    except Exception as exc:
        raise SearchError("Web search is currently unavailable") from exc
