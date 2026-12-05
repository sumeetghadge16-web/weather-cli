"""Mocked unit tests for Open-Meteo API client helpers."""

from unittest.mock import Mock, patch
import pytest
import requests
from weather_cli.api import (
    CityNotFoundError,
    WeatherAPIError,
    describe_weather_code,
    geocode_city,
)


def test_describe_weather_code() -> None:
    assert describe_weather_code(0) == "Clear sky"
    assert describe_weather_code(95) == "Thunderstorm"
    assert describe_weather_code(None) == "Unknown"


def test_geocode_city_empty_raises() -> None:
    with pytest.raises(CityNotFoundError):
        geocode_city("   ")


@patch("weather_cli.api.requests.get")
def test_geocode_city_no_results(mock_get: Mock) -> None:
    resp = Mock()
    resp.json.return_value = {"generationtime_ms": 0.3}
    resp.raise_for_status.return_value = None
    mock_get.return_value = resp

    with pytest.raises(CityNotFoundError, match="No location found"):
        geocode_city("AtlantisFakeCityXYZ")


@patch("weather_cli.api.requests.get", side_effect=requests.Timeout("timed out"))
def test_geocode_city_timeout_raises_weather_api_error(_mock_get: Mock) -> None:
    with pytest.raises(WeatherAPIError, match="timed out"):
        geocode_city("Mumbai")
