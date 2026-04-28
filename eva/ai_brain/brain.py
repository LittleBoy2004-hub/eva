"""AI Brain — manages conversation context and LLM interactions."""

from __future__ import annotations

import logging
from typing import Any

from eva.ai_brain.providers import LLMProvider

logger = logging.getLogger(__name__)


class AIBrain:
    """Manages the AI conversation, context, and tool-use capabilities."""

    def __init__(
        self,
        provider: LLMProvider,
        system_prompt: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> None:
        self.provider = provider
        self.system_prompt = system_prompt
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._context: list[dict[str, str]] = []
        self._max_context_length = 20

    def think(self, user_input: str, context: dict[str, Any] | None = None) -> str:
        """Process user input and generate a response."""
        if not self.provider.is_available():
            return self._fallback_response(user_input)

        # Build messages
        messages = self._build_messages(user_input, context)

        # Generate response
        response = self.provider.generate(
            messages=messages,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )

        # Update context
        self._context.append({"role": "user", "content": user_input})
        self._context.append({"role": "assistant", "content": response})

        # Trim context if too long
        if len(self._context) > self._max_context_length * 2:
            self._context = self._context[-self._max_context_length * 2 :]

        return response

    def _build_messages(
        self, user_input: str, context: dict[str, Any] | None = None
    ) -> list[dict[str, str]]:
        """Build the message list for the LLM."""
        messages = []

        # System prompt
        system = self.system_prompt
        if context:
            system += f"\n\nCurrent context:\n{self._format_context(context)}"
        messages.append({"role": "system", "content": system})

        # Conversation history
        messages.extend(self._context)

        # Current user input
        messages.append({"role": "user", "content": user_input})

        return messages

    def _format_context(self, context: dict[str, Any]) -> str:
        """Format additional context for the system prompt."""
        lines = []
        for key, value in context.items():
            lines.append(f"- {key}: {value}")
        return "\n".join(lines)

    def _fallback_response(self, user_input: str) -> str:
        """Provide a basic response when no LLM is available."""
        lower = user_input.lower()

        if any(w in lower for w in ("hello", "hi", "hey")):
            return "Hello! I'm EVA, your AI assistant. How can I help you today?"
        if any(w in lower for w in ("thank", "thanks")):
            return "You're welcome! Anything else I can help with?"
        if "time" in lower:
            from datetime import datetime

            return f"The current time is {datetime.now().strftime('%I:%M %p')}."
        if "date" in lower:
            from datetime import datetime

            return f"Today's date is {datetime.now().strftime('%B %d, %Y')}."

        return (
            "I'd like to help, but no AI provider is configured. "
            "Please set up an API key for Gemini, OpenAI, or NVIDIA NIM. "
            "Type 'help' to see available commands."
        )

    def clear_context(self) -> None:
        """Clear conversation context."""
        self._context.clear()

    def set_provider(self, provider: LLMProvider) -> None:
        """Switch to a different LLM provider."""
        self.provider = provider
        logger.info("Switched AI provider to %s", type(provider).__name__)

    @property
    def context_length(self) -> int:
        """Return the current context length."""
        return len(self._context)
