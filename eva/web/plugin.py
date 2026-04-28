"""Web integration plugin — search, news, weather, email."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from eva.core.plugin import Plugin
from eva.web import news, search, weather
from eva.web.email_client import EmailClient

if TYPE_CHECKING:
    from eva.core.engine import EvaEngine

logger = logging.getLogger(__name__)


class WebPlugin(Plugin):
    """Plugin for web-based services."""

    name = "web"
    description = "Web search, news, weather, and email"
    version = "0.1.0"

    def __init__(self, engine: EvaEngine) -> None:
        super().__init__(engine)
        self.email_client: EmailClient | None = None

    def initialize(self) -> None:
        web_cfg = self.config.web

        if web_cfg.email_address and web_cfg.email_password:
            self.email_client = EmailClient(
                address=web_cfg.email_address,
                password=web_cfg.email_password,
                smtp_server=web_cfg.email_smtp_server,
                smtp_port=web_cfg.email_smtp_port,
            )

        logger.info("Web plugin initialized")

    def get_commands(self) -> dict[str, Any]:
        return {
            "search ": self._search,
            "google ": self._search,
            "open website ": self._open_website,
            "news": self._news,
            "weather": self._weather,
            "email ": self._send_email,
            "news sources": lambda _: f"Available: {', '.join(news.list_sources())}",
        }

    def _search(self, query: str) -> str:
        results = search.web_search(query)
        return search.format_search_results(results)

    def _open_website(self, url: str) -> str:
        import webbrowser

        if not url.startswith("http"):
            url = f"https://{url}"
        webbrowser.open(url)
        return f"Opening: {url}"

    def _news(self, args: str) -> str:
        source = args.strip() if args.strip() else "bbc"
        articles = news.get_news(source)
        return news.format_news(articles, source)

    def _weather(self, args: str) -> str:
        location = args.strip() if args.strip() else "London"
        data = weather.get_weather(location)
        return weather.format_weather(data)

    def _send_email(self, args: str) -> str:
        if not self.email_client or not self.email_client.is_configured():
            return "Email not configured. Set EVA_WEB_EMAIL_ADDRESS and EVA_WEB_EMAIL_PASSWORD."

        # Parse: email <to> <subject> | <body>
        parts = args.split("|", 1)
        if len(parts) < 2:
            return "Usage: email <to> <subject> | <body>"

        header = parts[0].strip().split(maxsplit=1)
        if len(header) < 2:
            return "Usage: email <to> <subject> | <body>"

        to_addr = header[0]
        subject = header[1]
        body = parts[1].strip()

        return self.email_client.send(to_addr, subject, body)


def create_plugin(engine: EvaEngine) -> WebPlugin:
    return WebPlugin(engine)
