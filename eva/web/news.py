"""News aggregation — fetch headlines from RSS feeds."""

from __future__ import annotations

import logging

import feedparser

logger = logging.getLogger(__name__)

# Default RSS feeds for news
RSS_FEEDS: dict[str, str] = {
    "bbc": "http://feeds.bbci.co.uk/news/rss.xml",
    "bbc-tech": "http://feeds.bbci.co.uk/news/technology/rss.xml",
    "reuters": "https://feeds.reuters.com/reuters/topNews",
    "techcrunch": "https://techcrunch.com/feed/",
    "hackernews": "https://hnrss.org/frontpage",
    "ars-technica": "https://feeds.arstechnica.com/arstechnica/index",
}


def get_news(source: str = "bbc", count: int = 10) -> list[dict[str, str]]:
    """Fetch news headlines from an RSS feed."""
    feed_url = RSS_FEEDS.get(source.lower())
    if feed_url is None:
        # Try treating it as a direct URL
        if source.startswith("http"):
            feed_url = source
        else:
            return [{"error": f"Unknown source: {source}. Available: {', '.join(RSS_FEEDS)}"}]

    try:
        feed = feedparser.parse(feed_url)
        articles = []

        for entry in feed.entries[:count]:
            articles.append(
                {
                    "title": entry.get("title", "No title"),
                    "link": entry.get("link", ""),
                    "summary": entry.get("summary", "")[:200],
                    "published": entry.get("published", ""),
                }
            )

        return articles
    except Exception:
        logger.exception("Failed to fetch news from %s", source)
        return []


def format_news(articles: list[dict[str, str]], source: str = "") -> str:
    """Format news articles for display."""
    if not articles:
        return "No news articles found."

    if articles and "error" in articles[0]:
        return articles[0]["error"]

    header = f"=== News{f' from {source}' if source else ''} ===\n"
    lines = [header]

    for i, article in enumerate(articles, 1):
        lines.append(f"{i}. {article['title']}")
        if article.get("published"):
            lines.append(f"   Published: {article['published']}")
        if article.get("summary"):
            # Strip HTML tags from summary
            from html import unescape

            summary = unescape(article["summary"])
            lines.append(f"   {summary[:150]}")
        lines.append(f"   {article['link']}")
        lines.append("")

    return "\n".join(lines)


def list_sources() -> list[str]:
    """Return available news sources."""
    return list(RSS_FEEDS.keys())
