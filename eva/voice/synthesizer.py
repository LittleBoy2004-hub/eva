"""Text-to-speech synthesis — converts text to spoken audio."""

from __future__ import annotations

import logging
import threading

logger = logging.getLogger(__name__)


class SpeechSynthesizer:
    """Handles text-to-speech using pyttsx3 or ElevenLabs."""

    def __init__(
        self,
        engine: str = "pyttsx3",
        rate: int = 175,
        volume: float = 0.9,
        elevenlabs_api_key: str = "",
        elevenlabs_voice_id: str = "",
    ) -> None:
        self.engine_name = engine
        self.rate = rate
        self.volume = volume
        self.elevenlabs_api_key = elevenlabs_api_key
        self.elevenlabs_voice_id = elevenlabs_voice_id
        self._tts_engine = None
        self._lock = threading.Lock()

    def _get_pyttsx3_engine(self):
        """Lazy-init the pyttsx3 engine."""
        if self._tts_engine is None:
            import pyttsx3

            self._tts_engine = pyttsx3.init()
            self._tts_engine.setProperty("rate", self.rate)
            self._tts_engine.setProperty("volume", self.volume)

            # Try to set a natural-sounding voice
            voices = self._tts_engine.getProperty("voices")
            if voices:
                # Prefer a female voice for EVA
                for voice in voices:
                    if "female" in voice.name.lower() or "zira" in voice.name.lower():
                        self._tts_engine.setProperty("voice", voice.id)
                        break
        return self._tts_engine

    def speak(self, text: str) -> None:
        """Speak the given text aloud."""
        if not text:
            return

        logger.info("Speaking: %s", text[:60])

        if self.engine_name == "pyttsx3":
            self._speak_pyttsx3(text)
        elif self.engine_name == "elevenlabs":
            self._speak_elevenlabs(text)
        else:
            logger.error("Unknown TTS engine: %s", self.engine_name)

    def _speak_pyttsx3(self, text: str) -> None:
        """Speak using pyttsx3."""
        with self._lock:
            try:
                engine = self._get_pyttsx3_engine()
                engine.say(text)
                engine.runAndWait()
            except Exception:
                logger.exception("pyttsx3 TTS error")

    def _speak_elevenlabs(self, text: str) -> None:
        """Speak using ElevenLabs API."""
        try:
            from elevenlabs import ElevenLabs

            client = ElevenLabs(api_key=self.elevenlabs_api_key)
            audio = client.text_to_speech.convert(
                text=text,
                voice_id=self.elevenlabs_voice_id or "Rachel",
                model_id="eleven_multilingual_v2",
            )

            # Play the audio
            import tempfile

            from pydub import AudioSegment
            from pydub.playback import play

            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=True) as f:
                for chunk in audio:
                    f.write(chunk)
                f.flush()
                sound = AudioSegment.from_mp3(f.name)
                play(sound)
        except ImportError:
            logger.error("ElevenLabs not installed. Run: pip install elevenlabs")
        except Exception:
            logger.exception("ElevenLabs TTS error")

    def speak_async(self, text: str) -> threading.Thread:
        """Speak in a background thread."""
        thread = threading.Thread(target=self.speak, args=(text,), daemon=True)
        thread.start()
        return thread

    def set_rate(self, rate: int) -> None:
        """Update speech rate."""
        self.rate = rate
        if self._tts_engine is not None:
            self._tts_engine.setProperty("rate", rate)

    def set_volume(self, volume: float) -> None:
        """Update speech volume."""
        self.volume = max(0.0, min(1.0, volume))
        if self._tts_engine is not None:
            self._tts_engine.setProperty("volume", self.volume)
