"""Productivity plugin — document creation and code assistance."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from eva.core.plugin import Plugin
from eva.productivity import code_assistant, documents

if TYPE_CHECKING:
    from eva.core.engine import EvaEngine

logger = logging.getLogger(__name__)


class ProductivityPlugin(Plugin):
    """Plugin for productivity tasks like document creation and coding."""

    name = "productivity"
    description = "Create documents, spreadsheets, presentations, and run code"
    version = "0.1.0"

    def initialize(self) -> None:
        logger.info("Productivity plugin initialized")

    def get_commands(self) -> dict[str, Any]:
        return {
            "create document ": self._create_document,
            "create spreadsheet ": self._create_spreadsheet,
            "create presentation ": self._create_presentation,
            "create html ": self._create_html,
            "create file ": self._create_file,
            "run python ": self._run_python,
            "run command ": self._run_command,
            "save code ": self._save_code,
            "analyze ": self._analyze,
        }

    def _create_document(self, args: str) -> str:
        # Parse: create document <filename> | <title> | <content>
        parts = args.split("|")
        filename = parts[0].strip()
        title = parts[1].strip() if len(parts) > 1 else filename
        content = parts[2].strip() if len(parts) > 2 else ""
        return documents.create_word_document(filename, title, content)

    def _create_spreadsheet(self, args: str) -> str:
        # Parse: create spreadsheet <filename> | <headers comma-sep> | <data rows>
        parts = args.split("|")
        filename = parts[0].strip()
        headers = [h.strip() for h in parts[1].split(",")] if len(parts) > 1 else None
        return documents.create_spreadsheet(filename, headers=headers)

    def _create_presentation(self, args: str) -> str:
        # Parse: create presentation <filename> | <title>
        parts = args.split("|")
        filename = parts[0].strip()
        title = parts[1].strip() if len(parts) > 1 else filename
        return documents.create_presentation(filename, title=title)

    def _create_html(self, args: str) -> str:
        # Parse: create html <filename> | <title> | <body>
        parts = args.split("|")
        filename = parts[0].strip()
        title = parts[1].strip() if len(parts) > 1 else "Page"
        body = parts[2].strip() if len(parts) > 2 else ""
        return documents.create_html_page(filename, title, body)

    def _create_file(self, args: str) -> str:
        # Parse: create file <filename> | <content>
        parts = args.split("|", 1)
        filename = parts[0].strip()
        content = parts[1].strip() if len(parts) > 1 else ""
        return documents.create_text_file(filename, content)

    def _run_python(self, args: str) -> str:
        return code_assistant.run_python_code(args)

    def _run_command(self, args: str) -> str:
        return code_assistant.run_shell_command(args)

    def _save_code(self, args: str) -> str:
        # Parse: save code <filename> | <code>
        parts = args.split("|", 1)
        if len(parts) < 2:
            return "Usage: save code <filename> | <code>"
        return code_assistant.save_code_to_file(parts[0].strip(), parts[1].strip())

    def _analyze(self, args: str) -> str:
        return code_assistant.analyze_python_file(args.strip())


def create_plugin(engine: EvaEngine) -> ProductivityPlugin:
    return ProductivityPlugin(engine)
