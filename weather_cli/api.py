"""HTTP communication layer for the public Open-Meteo Geocoding and Forecast APIs."""

from __future__ import annotations

from typing import Any
import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
DEFAULT_TIMEOUT = 10

WMO_WEATHER_CODES: dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


class WeatherAPIError(Exception):
    """Raised when an upstream API request fails or returns an invalid payload."""


class CityNotFoundError(WeatherAPIError):
    """Raised when geocoding finds no matching location for the requested city."""


def describe_weather_code(code: int | None) -> str:
    """Translate a WMO weather code into a human-readable description."""
    if code is None:
        return "Unknown"
    return WMO_WEATHER_CODES.get(int(code), f"Code {code}")


def _get_json(url: str, params: dict[str, Any], timeout: int = DEFAULT_TIMEOUT) -> dict[str, Any]:
    """Perform a GET request and return decoded JSON, wrapping network/HTTP errors."""
    try:
        response = requests.get(url, params=params, timeout=timeout)
        response.raise_for_status()
    except requests.Timeout as exc:
        raise WeatherAPIError(f"Request timed out after {timeout}s for {url}") from exc
    except requests.RequestException as exc:
        raise WeatherAPIError(f"Network/API request failed: {exc}") from exc

    try:
        data = response.json()
    except ValueError as exc:
        raise WeatherAPIError("Upstream API returned invalid JSON") from exc

    if not isinstance(data, dict):
        raise WeatherAPIError("Upstream API returned unexpected payload structure")
    return data


def geocode_city(city: str, timeout: int = DEFAULT_TIMEOUT) -> dict[str, Any]:
    """Resolve a city name to coordinates and metadata via Open-Meteo Geocoding."""
    cleaned = city.strip()
    if not cleaned:
        raise CityNotFoundError("City name cannot be empty.")

    payload = _get_json(
        GEOCODING_URL,
        {"name": cleaned, "count": 1, "language": "en", "format": "json"},
        timeout=timeout,
    )
    results = payload.get("results")
    if not results:
        raise CityNotFoundError(f"No location found for city: '{cleaned}'")
    return results[0]


def fetch_daily_forecast_raw(
    latitude: float,
    longitude: float,
    units: str = "metric",
    days: int = 5,
    timeout: int = DEFAULT_TIMEOUT,
) -> dict[str, Any]:
    """Fetch raw multi-day forecast JSON from Open-Meteo."""
    temp_unit = "fahrenheit" if units == "imperial" else "celsius"
    wind_unit = "mph" if units == "imperial" else "kmh"
    payload = _get_json(
        FORECAST_URL,
        {
            "latitude": latitude,
            "longitude": longitude,
            "daily": (
                "weather_code,temperature_2m_max,temperature_2m_min,"
                "relative_humidity_2m_mean,wind_speed_10m_max"
            ),
            "forecast_days": days,
            "timezone": "auto",
            "temperature_unit": temp_unit,
            "wind_speed_unit": wind_unit,
        },
        timeout=timeout,
    )
    if "daily" not in payload or "time" not in payload["daily"]:
        raise WeatherAPIError("Forecast response is missing daily weather fields")
    return payload
