"""Tool definitions for AI-driven autonomous actions."""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class Tool:
    """A tool the AI can invoke to perform actions."""

    name: str
    description: str
    parameters: dict[str, Any]
    handler: Callable[..., str]


class ToolRegistry:
    """Registry of tools available to the AI brain."""

    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        """Register a tool."""
        self._tools[tool.name] = tool
        logger.debug("Registered tool: %s", tool.name)

    def get_tool(self, name: str) -> Tool | None:
        """Get a tool by name."""
        return self._tools.get(name)

    def execute(self, name: str, **kwargs) -> str:
        """Execute a tool by name with arguments."""
        tool = self._tools.get(name)
        if tool is None:
            return f"Unknown tool: {name}"

        try:
            return tool.handler(**kwargs)
        except Exception as e:
            logger.exception("Tool execution error: %s", name)
            return f"Tool error ({name}): {e}"

    def get_tool_descriptions(self) -> list[dict[str, Any]]:
        """Get tool descriptions in a format suitable for LLM function calling."""
        descriptions = []
        for tool in self._tools.values():
            descriptions.append(
                {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.parameters,
                }
            )
        return descriptions

    def get_tools_prompt(self) -> str:
        """Generate a text description of available tools for the system prompt."""
        if not self._tools:
            return ""

        lines = ["Available tools:"]
        for tool in self._tools.values():
            params = ", ".join(tool.parameters.get("properties", {}).keys())
            lines.append(f"  - {tool.name}({params}): {tool.description}")

        return "\n".join(lines)

    @property
    def tools(self) -> dict[str, Tool]:
        return dict(self._tools)
