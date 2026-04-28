"""Voice plugin — integrates speech recognition, TTS, and wake-word detection."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from eva.core.plugin import Plugin

if TYPE_CHECKING:
    from eva.core.engine import EvaEngine

logger = logging.getLogger(__name__)


class VoicePlugin(Plugin):
    """Plugin that provides voice interaction capabilities."""

    name = "voice"
    description = "Speech recognition, text-to-speech, and wake-word detection"
    version = "0.1.0"

    def __init__(self, engine: EvaEngine) -> None:
        super().__init__(engine)
        self.recognizer = None
        self.synthesizer = None
        self.wake_detector = None

    def initialize(self) -> None:
        """Set up voice components based on configuration."""
        voice_cfg = self.config.voice

        if not voice_cfg.enabled:
            logger.info("Voice module is disabled")
            return

        from eva.voice.recognizer import SpeechRecognizer
        from eva.voice.synthesizer import SpeechSynthesizer

        self.recognizer = SpeechRecognizer(
            engine=voice_cfg.stt_engine,
            language=voice_cfg.language,
        )
        self.synthesizer = SpeechSynthesizer(
            engine=voice_cfg.tts_engine,
            rate=voice_cfg.tts_rate,
            volume=voice_cfg.tts_volume,
            elevenlabs_api_key=voice_cfg.elevenlabs_api_key,
            elevenlabs_voice_id=voice_cfg.elevenlabs_voice_id,
        )

        # Subscribe to events
        self.events.subscribe("response.ready", self._on_response)

        logger.info(
            "Voice plugin initialized (STT: %s, TTS: %s)",
            voice_cfg.stt_engine,
            voice_cfg.tts_engine,
        )

    def _on_response(self, event) -> None:
        """Speak responses when voice is active."""
        if self.synthesizer and event.data.get("speak", False):
            text = event.data.get("text", "")
            if text:
                self.synthesizer.speak(text)

    def listen(self) -> str | None:
        """Listen for speech and return text."""
        if self.recognizer:
            return self.recognizer.listen()
        return None

    def speak(self, text: str) -> None:
        """Speak text aloud."""
        if self.synthesizer:
            self.synthesizer.speak(text)

    def start_wake_word(self, on_detected: Callable[[], None] | None = None) -> None:
        """Start wake-word detection."""
        from eva.voice.wake_word import WakeWordDetector

        voice_cfg = self.config.voice
        self.wake_detector = WakeWordDetector(
            wake_word=voice_cfg.wake_word,
            porcupine_access_key=voice_cfg.porcupine_access_key,
            on_detected=on_detected,
        )
        self.wake_detector.start()

    def stop_wake_word(self) -> None:
        """Stop wake-word detection."""
        if self.wake_detector:
            self.wake_detector.stop()

    def get_commands(self) -> dict[str, Any]:
        return {
            "listen": lambda _: self.listen(),
            "speak ": lambda args: self.speak(args),
            "voice on": lambda _: self._enable_voice(),
            "voice off": lambda _: self._disable_voice(),
        }

    def _enable_voice(self) -> str:
        self.config.voice.enabled = True
        self.initialize()
        return "Voice interaction enabled."

    def _disable_voice(self) -> str:
        self.stop_wake_word()
        self.config.voice.enabled = False
        return "Voice interaction disabled."

    def shutdown(self) -> None:
        self.stop_wake_word()


def create_plugin(engine: EvaEngine) -> VoicePlugin:
    """Factory function for the plugin manager."""
    return VoicePlugin(engine)
