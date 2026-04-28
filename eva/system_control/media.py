"""Media control — play, pause, stop music and video; YouTube integration."""

from __future__ import annotations

import logging
import subprocess
import webbrowser

logger = logging.getLogger(__name__)


def play_media(file_path: str) -> str:
    """Play an audio or video file using the default player."""
    try:
        subprocess.Popen(
            ["xdg-open", file_path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return f"Playing: {file_path}"
    except Exception as e:
        return f"Failed to play media: {e}"


def media_control(action: str) -> str:
    """Control media playback via playerctl (MPRIS).

    Supports: play, pause, play-pause, stop, next, previous, volume-up, volume-down
    """
    valid_actions = {
        "play",
        "pause",
        "play-pause",
        "stop",
        "next",
        "previous",
    }

    if action not in valid_actions:
        return f"Unknown action: {action}. Valid: {', '.join(sorted(valid_actions))}"

    try:
        result = subprocess.run(
            ["playerctl", action],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            return f"Media: {action}"
        return f"playerctl error: {result.stderr.strip() or 'No active player'}"
    except FileNotFoundError:
        return "playerctl is not installed. Install with: sudo apt install playerctl"
    except Exception as e:
        return f"Media control error: {e}"


def set_volume(level: int) -> str:
    """Set system volume (0-100) using pactl."""
    level = max(0, min(100, level))
    try:
        subprocess.run(
            ["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{level}%"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        return f"Volume set to {level}%"
    except FileNotFoundError:
        return "pactl is not available."
    except Exception as e:
        return f"Volume control error: {e}"


def mute_toggle() -> str:
    """Toggle system mute."""
    try:
        subprocess.run(
            ["pactl", "set-sink-mute", "@DEFAULT_SINK@", "toggle"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        return "Mute toggled."
    except Exception as e:
        return f"Mute toggle error: {e}"


def play_youtube(query: str) -> str:
    """Search and play a YouTube video in the browser."""
    search_url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
    try:
        webbrowser.open(search_url)
        return f"Searching YouTube for: {query}"
    except Exception as e:
        return f"Failed to open YouTube: {e}"


def get_now_playing() -> str:
    """Get info about currently playing media."""
    try:
        result = subprocess.run(
            ["playerctl", "metadata", "--format", "{{artist}} - {{title}} ({{status}})"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0 and result.stdout.strip():
            return f"Now playing: {result.stdout.strip()}"
        return "Nothing is currently playing."
    except FileNotFoundError:
        return "playerctl is not installed."
    except Exception as e:
        return f"Error getting media info: {e}"
