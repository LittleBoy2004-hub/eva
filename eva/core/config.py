"""Configuration management for EVA."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings


class VoiceConfig(BaseSettings):
    """Voice module configuration."""

    enabled: bool = True
    wake_word: str = "hey eva"
    language: str = "en"
    tts_engine: str = "pyttsx3"  # pyttsx3, elevenlabs
    tts_rate: int = 175
    tts_volume: float = 0.9
    stt_engine: str = "google"  # google, sphinx
    elevenlabs_voice_id: str = ""
    elevenlabs_api_key: str = ""
    porcupine_access_key: str = ""

    model_config = {"env_prefix": "EVA_VOICE_"}


class AIConfig(BaseSettings):
    """AI brain configuration."""

    provider: str = "gemini"  # gemini, openai, nvidia
    gemini_api_key: str = ""
    openai_api_key: str = ""
    nvidia_api_key: str = ""
    model: str = "gemini-2.0-flash"
    temperature: float = 0.7
    max_tokens: int = 4096
    system_prompt: str = (
        "You are EVA, an advanced AI assistant inspired by JARVIS from Iron Man. "
        "You are helpful, witty, and highly capable. You assist the user with tasks "
        "ranging from system control to web searches, document creation, and coding. "
        "Be concise but thorough. Address the user respectfully."
    )

    model_config = {"env_prefix": "EVA_AI_"}


class WebConfig(BaseSettings):
    """Web integration configuration."""

    search_engine: str = "duckduckgo"
    news_sources: list[str] = Field(default_factory=lambda: ["bbc-news", "techcrunch"])
    weather_api_key: str = ""
    email_address: str = ""
    email_password: str = ""
    email_smtp_server: str = "smtp.gmail.com"
    email_smtp_port: int = 587

    model_config = {"env_prefix": "EVA_WEB_"}


class SystemConfig(BaseSettings):
    """System control configuration."""

    allowed_apps: list[str] = Field(
        default_factory=lambda: [
            "firefox",
            "google-chrome",
            "chromium",
            "spotify",
            "vlc",
            "nautilus",
            "gedit",
            "code",
            "libreoffice",
            "terminal",
            "calculator",
        ]
    )
    downloads_dir: str = str(Path.home() / "Downloads")
    documents_dir: str = str(Path.home() / "Documents")

    model_config = {"env_prefix": "EVA_SYSTEM_"}


class EvaConfig(BaseSettings):
    """Root configuration for EVA."""

    name: str = "EVA"
    version: str = "0.1.0"
    debug: bool = False
    log_level: str = "INFO"
    config_dir: str = str(Path.home() / ".eva")
    plugins_dir: str = str(Path.home() / ".eva" / "plugins")

    voice: VoiceConfig = Field(default_factory=VoiceConfig)
    ai: AIConfig = Field(default_factory=AIConfig)
    web: WebConfig = Field(default_factory=WebConfig)
    system: SystemConfig = Field(default_factory=SystemConfig)

    model_config = {"env_prefix": "EVA_"}

    @classmethod
    def load(cls, config_path: str | Path | None = None) -> EvaConfig:
        """Load configuration from a JSON file, falling back to defaults + env vars."""
        if config_path is None:
            config_path = Path.home() / ".eva" / "config.json"
        config_path = Path(config_path)

        overrides: dict[str, Any] = {}
        if config_path.exists():
            with open(config_path) as f:
                overrides = json.load(f)

        return cls(**overrides)

    def save(self, config_path: str | Path | None = None) -> None:
        """Persist current configuration to a JSON file."""
        if config_path is None:
            config_path = Path(self.config_dir) / "config.json"
        config_path = Path(config_path)
        config_path.parent.mkdir(parents=True, exist_ok=True)

        with open(config_path, "w") as f:
            json.dump(self.model_dump(), f, indent=2)
