"""Weather information using Open-Meteo (free, no API key required)."""

from __future__ import annotations

import logging

import requests

logger = logging.getLogger(__name__)

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


def get_weather(location: str = "London") -> dict:
    """Get current weather for a location."""
    # First, geocode the location
    coords = _geocode(location)
    if coords is None:
        return {"error": f"Could not find location: {location}"}

    lat, lon, display_name = coords

    try:
        params = {
            "latitude": lat,
            "longitude": lon,
            "current_weather": True,
            "hourly": (
                "temperature_2m,relative_humidity_2m,"
                "precipitation_probability,wind_speed_10m"
            ),
            "forecast_days": 1,
            "timezone": "auto",
        }
        resp = requests.get(WEATHER_URL, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        current = data.get("current_weather", {})
        return {
            "location": display_name,
            "temperature_c": current.get("temperature"),
            "wind_speed_kmh": current.get("windspeed"),
            "wind_direction": current.get("winddirection"),
            "weather_code": current.get("weathercode"),
            "description": _weather_code_to_text(current.get("weathercode", 0)),
            "is_day": current.get("is_day", 1) == 1,
        }
    except Exception:
        logger.exception("Weather fetch failed for %s", location)
        return {"error": "Failed to fetch weather data"}


def format_weather(weather: dict) -> str:
    """Format weather data for display."""
    if "error" in weather:
        return weather["error"]

    return (
        f"Weather in {weather['location']}:\n"
        f"  {weather['description']}\n"
        f"  Temperature: {weather['temperature_c']}°C\n"
        f"  Wind: {weather['wind_speed_kmh']} km/h\n"
        f"  {'Day' if weather['is_day'] else 'Night'} time"
    )


def _geocode(location: str) -> tuple[float, float, str] | None:
    """Convert location name to coordinates."""
    try:
        resp = requests.get(
            GEOCODE_URL,
            params={"name": location, "count": 1, "language": "en"},
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()

        results = data.get("results", [])
        if not results:
            return None

        r = results[0]
        display = f"{r.get('name', location)}, {r.get('country', '')}"
        return r["latitude"], r["longitude"], display
    except Exception:
        logger.exception("Geocoding failed for %s", location)
        return None


def _weather_code_to_text(code: int) -> str:
    """Convert WMO weather code to human-readable text."""
    codes = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Foggy",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        85: "Slight snow showers",
        86: "Heavy snow showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail",
    }
    return codes.get(code, f"Unknown ({code})")
