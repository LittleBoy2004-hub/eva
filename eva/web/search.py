"""Web search — query search engines and return results."""

from __future__ import annotations

import logging
import webbrowser
from urllib.parse import quote_plus

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
}


def web_search(query: str, num_results: int = 5) -> list[dict[str, str]]:
    """Search DuckDuckGo and return results."""
    url = "https://html.duckduckgo.com/html/"
    params = {"q": query}

    try:
        resp = requests.post(url, data=params, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        results = []
        for result_div in soup.select(".result__body")[:num_results]:
            title_tag = result_div.select_one(".result__title a")
            snippet_tag = result_div.select_one(".result__snippet")

            if title_tag:
                results.append(
                    {
                        "title": title_tag.get_text(strip=True),
                        "url": title_tag.get("href", ""),
                        "snippet": snippet_tag.get_text(strip=True) if snippet_tag else "",
                    }
                )

        return results
    except Exception:
        logger.exception("Web search failed for: %s", query)
        return []


def search_and_open(query: str) -> str:
    """Search the web and open the first result in the browser."""
    results = web_search(query, num_results=1)
    if results:
        webbrowser.open(results[0]["url"])
        return f"Opening: {results[0]['title']}"
    # Fallback: open DuckDuckGo search
    webbrowser.open(f"https://duckduckgo.com/?q={quote_plus(query)}")
    return f"Searching for: {query}"


def format_search_results(results: list[dict[str, str]]) -> str:
    """Format search results for display."""
    if not results:
        return "No results found."

    lines = []
    for i, r in enumerate(results, 1):
        lines.append(f"{i}. {r['title']}")
        if r.get("snippet"):
            lines.append(f"   {r['snippet']}")
        lines.append(f"   {r['url']}")
        lines.append("")

    return "\n".join(lines)
