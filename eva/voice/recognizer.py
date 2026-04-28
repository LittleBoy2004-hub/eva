"""Speech recognition — converts spoken audio to text."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


class SpeechRecognizer:
    """Handles speech-to-text conversion using various engines."""

    def __init__(self, engine: str = "google", language: str = "en") -> None:
        self.engine = engine
        self.language = language
        self._recognizer = None

    def _get_recognizer(self):
        """Lazy-init the recognizer."""
        if self._recognizer is None:
            import speech_recognition as sr

            self._recognizer = sr.Recognizer()
            self._recognizer.dynamic_energy_threshold = True
        return self._recognizer

    def listen(self, timeout: float = 5.0, phrase_time_limit: float = 15.0) -> str | None:
        """Listen for speech and return recognized text."""
        import speech_recognition as sr

        recognizer = self._get_recognizer()

        try:
            with sr.Microphone() as source:
                logger.debug("Adjusting for ambient noise...")
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                logger.info("Listening...")
                audio = recognizer.listen(
                    source, timeout=timeout, phrase_time_limit=phrase_time_limit
                )
                return self._recognize(audio)
        except sr.WaitTimeoutError:
            logger.debug("Listening timed out")
            return None
        except Exception:
            logger.exception("Error during listening")
            return None

    def _recognize(self, audio) -> str | None:
        """Recognize speech from audio data using the configured engine."""
        import speech_recognition as sr

        recognizer = self._get_recognizer()

        try:
            if self.engine == "google":
                text = recognizer.recognize_google(audio, language=self.language)
            elif self.engine == "sphinx":
                text = recognizer.recognize_sphinx(audio)
            else:
                logger.error("Unknown STT engine: %s", self.engine)
                return None

            logger.info("Recognized: %s", text)
            return str(text)
        except sr.UnknownValueError:
            logger.debug("Could not understand audio")
            return None
        except sr.RequestError as e:
            logger.error("STT service error: %s", e)
            return None

    def recognize_from_file(self, file_path: str) -> str | None:
        """Recognize speech from an audio file."""
        import speech_recognition as sr

        recognizer = self._get_recognizer()

        try:
            with sr.AudioFile(file_path) as source:
                audio = recognizer.record(source)
                return self._recognize(audio)
        except Exception:
            logger.exception("Error recognizing from file: %s", file_path)
            return None
