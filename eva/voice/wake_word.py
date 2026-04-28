"""Wake-word detection — listens for activation phrases like 'Hey EVA'."""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable

logger = logging.getLogger(__name__)


class WakeWordDetector:
    """Detects a wake word using keyword spotting.

    Supports two modes:
    - Porcupine: Uses Picovoice Porcupine for accurate wake-word detection (requires API key)
    - Simple: Falls back to continuous speech recognition and keyword matching
    """

    def __init__(
        self,
        wake_word: str = "hey eva",
        porcupine_access_key: str = "",
        on_detected: Callable[[], None] | None = None,
    ) -> None:
        self.wake_word = wake_word.lower()
        self.porcupine_access_key = porcupine_access_key
        self.on_detected = on_detected
        self._running = False
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        """Start listening for the wake word in a background thread."""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()
        logger.info("Wake word detector started (listening for '%s')", self.wake_word)

    def stop(self) -> None:
        """Stop the wake word listener."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=2.0)
            self._thread = None
        logger.info("Wake word detector stopped")

    def _listen_loop(self) -> None:
        """Main listening loop using simple keyword matching."""
        import speech_recognition as sr

        recognizer = sr.Recognizer()
        recognizer.dynamic_energy_threshold = True

        while self._running:
            try:
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.3)
                    audio = recognizer.listen(source, timeout=3, phrase_time_limit=3)

                try:
                    text = recognizer.recognize_google(audio).lower()
                    if self.wake_word in text:
                        logger.info("Wake word detected!")
                        if self.on_detected:
                            self.on_detected()
                except sr.UnknownValueError:
                    pass
                except sr.RequestError as e:
                    logger.error("STT error during wake word detection: %s", e)
            except sr.WaitTimeoutError:
                continue
            except Exception:
                logger.exception("Wake word detection error")

    @property
    def is_running(self) -> bool:
        """Check if the detector is currently running."""
        return self._running
