"""AI brain plugin — integrates LLM providers for intelligent responses."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from eva.ai_brain.brain import AIBrain
from eva.ai_brain.providers import create_provider
from eva.ai_brain.tools import Tool, ToolRegistry
from eva.core.plugin import Plugin

if TYPE_CHECKING:
    from eva.core.engine import EvaEngine

logger = logging.getLogger(__name__)


class AIBrainPlugin(Plugin):
    """Plugin that provides AI-powered reasoning and conversation."""

    name = "ai_brain"
    description = "LLM-powered reasoning with Gemini, OpenAI, and NVIDIA NIM"
    version = "0.1.0"

    def __init__(self, engine: EvaEngine) -> None:
        super().__init__(engine)
        self.brain: AIBrain | None = None
        self.tools = ToolRegistry()

    def initialize(self) -> None:
        ai_cfg = self.config.ai

        # Determine which provider to use and create it
        provider = self._create_provider(ai_cfg)
        if provider is None:
            logger.warning(
                "No AI provider configured. Set an API key for Gemini, OpenAI, or NVIDIA."
            )

        from eva.ai_brain.providers import LLMProvider

        # Create a dummy provider that returns fallback responses
        class FallbackProvider(LLMProvider):
            def generate(self, messages, temperature=0.7, max_tokens=4096):
                return ""

            def is_available(self):
                return False

        self.brain = AIBrain(
            provider=provider or FallbackProvider(),
            system_prompt=ai_cfg.system_prompt,
            temperature=ai_cfg.temperature,
            max_tokens=ai_cfg.max_tokens,
        )

        # Register built-in tools
        self._register_builtin_tools()

        logger.info("AI brain initialized (provider: %s)", ai_cfg.provider)

    def _create_provider(self, ai_cfg):
        """Create the appropriate LLM provider based on config."""
        try:
            if ai_cfg.provider == "gemini" and ai_cfg.gemini_api_key:
                return create_provider("gemini", ai_cfg.gemini_api_key, ai_cfg.model)
            elif ai_cfg.provider == "openai" and ai_cfg.openai_api_key:
                return create_provider("openai", ai_cfg.openai_api_key, ai_cfg.model)
            elif ai_cfg.provider == "nvidia" and ai_cfg.nvidia_api_key:
                return create_provider("nvidia", ai_cfg.nvidia_api_key, ai_cfg.model)

            # Try to find any available provider
            if ai_cfg.gemini_api_key:
                return create_provider("gemini", ai_cfg.gemini_api_key)
            if ai_cfg.openai_api_key:
                return create_provider("openai", ai_cfg.openai_api_key)
            if ai_cfg.nvidia_api_key:
                return create_provider("nvidia", ai_cfg.nvidia_api_key)
        except Exception:
            logger.exception("Failed to create AI provider")

        return None

    def _register_builtin_tools(self) -> None:
        """Register tools from other plugins."""
        self.tools.register(
            Tool(
                name="web_search",
                description="Search the web for information",
                parameters={
                    "type": "object",
                    "properties": {"query": {"type": "string", "description": "Search query"}},
                    "required": ["query"],
                },
                handler=self._tool_web_search,
            )
        )
        self.tools.register(
            Tool(
                name="get_weather",
                description="Get current weather for a location",
                parameters={
                    "type": "object",
                    "properties": {
                        "location": {"type": "string", "description": "City name"}
                    },
                    "required": ["location"],
                },
                handler=self._tool_weather,
            )
        )
        self.tools.register(
            Tool(
                name="get_time",
                description="Get the current date and time",
                parameters={"type": "object", "properties": {}},
                handler=self._tool_time,
            )
        )

    def _tool_web_search(self, query: str) -> str:
        from eva.web.search import format_search_results, web_search

        results = web_search(query)
        return format_search_results(results)

    def _tool_weather(self, location: str) -> str:
        from eva.web.weather import format_weather, get_weather

        data = get_weather(location)
        return format_weather(data)

    def _tool_time(self) -> str:
        from datetime import datetime

        now = datetime.now()
        return f"Current date and time: {now.strftime('%A, %B %d, %Y at %I:%M %p')}"

    def get_commands(self) -> dict[str, Any]:
        return {
            "think": lambda text: self._think(text),
            "clear context": lambda _: self._clear_context(),
            "switch provider ": lambda args: self._switch_provider(args),
            "ai status": lambda _: self._ai_status(),
        }

    def _think(self, text: str) -> str:
        if self.brain is None:
            return "AI brain is not initialized."

        # Add tool descriptions to context
        context = {}
        tools_prompt = self.tools.get_tools_prompt()
        if tools_prompt:
            context["available_tools"] = tools_prompt

        return self.brain.think(text, context=context)

    def _clear_context(self) -> str:
        if self.brain:
            self.brain.clear_context()
            return "Conversation context cleared."
        return "AI brain not initialized."

    def _switch_provider(self, provider_name: str) -> str:
        ai_cfg = self.config.ai
        provider_name = provider_name.strip().lower()

        key_map = {
            "gemini": ai_cfg.gemini_api_key,
            "openai": ai_cfg.openai_api_key,
            "nvidia": ai_cfg.nvidia_api_key,
        }

        api_key = key_map.get(provider_name)
        if not api_key:
            return f"No API key configured for {provider_name}"

        try:
            provider = create_provider(provider_name, api_key)
            if self.brain:
                self.brain.set_provider(provider)
            return f"Switched to {provider_name} provider."
        except Exception as e:
            return f"Failed to switch provider: {e}"

    def _ai_status(self) -> str:
        if self.brain is None:
            return "AI brain: Not initialized"

        provider_type = type(self.brain.provider).__name__
        available = self.brain.provider.is_available()
        ctx_len = self.brain.context_length

        return (
            f"AI Brain Status:\n"
            f"  Provider: {provider_type}\n"
            f"  Available: {available}\n"
            f"  Context messages: {ctx_len}\n"
            f"  Tools: {len(self.tools.tools)}"
        )

    def shutdown(self) -> None:
        if self.brain:
            self.brain.clear_context()


def create_plugin(engine: EvaEngine) -> AIBrainPlugin:
    return AIBrainPlugin(engine)
