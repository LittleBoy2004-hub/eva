"""LLM provider implementations — Gemini, OpenAI, NVIDIA NIM."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class LLMProvider(ABC):
    """Base class for LLM providers."""

    @abstractmethod
    def generate(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> str:
        """Generate a response from the LLM."""

    @abstractmethod
    def is_available(self) -> bool:
        """Check if the provider is properly configured."""


class GeminiProvider(LLMProvider):
    """Google Gemini provider."""

    def __init__(self, api_key: str, model: str = "gemini-2.0-flash") -> None:
        self.api_key = api_key
        self.model = model
        self._client = None

    def _get_client(self):
        if self._client is None:
            import google.generativeai as genai

            genai.configure(api_key=self.api_key)
            self._client = genai.GenerativeModel(self.model)
        return self._client

    def generate(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> str:
        try:
            client = self._get_client()

            # Convert messages to Gemini format
            history = []
            system_instruction = ""
            for msg in messages:
                if msg["role"] == "system":
                    system_instruction = msg["content"]
                elif msg["role"] == "user":
                    history.append({"role": "user", "parts": [msg["content"]]})
                elif msg["role"] == "assistant":
                    history.append({"role": "model", "parts": [msg["content"]]})

            # Start chat with history (excluding the last user message)
            chat = client.start_chat(history=history[:-1] if len(history) > 1 else [])

            # Send the last message
            last_msg = history[-1]["parts"][0] if history else ""
            if system_instruction:
                last_msg = f"[System: {system_instruction}]\n\n{last_msg}"

            response = chat.send_message(
                last_msg,
                generation_config={
                    "temperature": temperature,
                    "max_output_tokens": max_tokens,
                },
            )
            return response.text
        except Exception as e:
            logger.exception("Gemini generation error")
            return f"Gemini error: {e}"

    def is_available(self) -> bool:
        return bool(self.api_key)


class OpenAIProvider(LLMProvider):
    """OpenAI-compatible provider (also works with NVIDIA NIM)."""

    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4o-mini",
        base_url: str | None = None,
    ) -> None:
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        self._client = None

    def _get_client(self):
        if self._client is None:
            from openai import OpenAI

            kwargs = {"api_key": self.api_key}
            if self.base_url:
                kwargs["base_url"] = self.base_url
            self._client = OpenAI(**kwargs)
        return self._client

    def generate(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> str:
        try:
            client = self._get_client()
            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.exception("OpenAI generation error")
            return f"OpenAI error: {e}"

    def is_available(self) -> bool:
        return bool(self.api_key)


class NvidiaProvider(OpenAIProvider):
    """NVIDIA NIM provider — uses the OpenAI-compatible API."""

    def __init__(self, api_key: str, model: str = "meta/llama-3.1-70b-instruct") -> None:
        super().__init__(
            api_key=api_key,
            model=model,
            base_url="https://integrate.api.nvidia.com/v1",
        )


def create_provider(
    provider_name: str,
    api_key: str,
    model: str = "",
    **kwargs,
) -> LLMProvider:
    """Factory to create the appropriate LLM provider."""
    if provider_name == "gemini":
        return GeminiProvider(api_key=api_key, model=model or "gemini-2.0-flash")
    elif provider_name == "openai":
        return OpenAIProvider(api_key=api_key, model=model or "gpt-4o-mini", **kwargs)
    elif provider_name == "nvidia":
        return NvidiaProvider(api_key=api_key, model=model or "meta/llama-3.1-70b-instruct")
    else:
        raise ValueError(f"Unknown provider: {provider_name}")
