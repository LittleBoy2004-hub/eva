"""General utility functions."""

from __future__ import annotations

import re
from datetime import datetime


def sanitize_filename(name: str) -> str:
    """Remove invalid characters from a filename."""
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    return name.strip(". ")


def timestamp() -> str:
    """Return a formatted timestamp string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def truncate(text: str, max_length: int = 100) -> str:
    """Truncate text to a maximum length."""
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."


def parse_key_value(text: str, separator: str = "=") -> dict[str, str]:
    """Parse key=value pairs from text."""
    result = {}
    for line in text.strip().split("\n"):
        if separator in line:
            key, _, value = line.partition(separator)
            result[key.strip()] = value.strip()
    return result
