"""Mocked unit tests for five-day forecast transformation."""

from unittest.mock import patch
import pytest
from weather_cli.weather import get_five_day_forecast

SAMPLE_GEO = {
    "name": "Mumbai",
    "country": "India",
    "latitude": 19.0728,
    "longitude": 72.8826,
    "timezone": "Asia/Kolkata",
}

SAMPLE_FORECAST = {
    "timezone": "Asia/Kolkata",
    "daily": {
        "time": ["2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08"],
        "weather_code": [0, 1, 2, 61, 3],
        "temperature_2m_min": [22.1, 21.8, 22.0, 21.5, 22.3],
        "temperature_2m_max": [32.4, 33.0, 31.8, 29.9, 31.2],
        "relative_humidity_2m_mean": [61, 64, 68, 79, 66],
        "wind_speed_10m_max": [14.2, 12.6, 15.0, 19.4, 13.8],
    },
}


@patch("weather_cli.weather.fetch_daily_forecast_raw", return_value=SAMPLE_FORECAST)
@patch("weather_cli.weather.geocode_city", return_value=SAMPLE_GEO)
def test_get_five_day_forecast_metric(_geo, _fc) -> None:
    report = get_five_day_forecast("Mumbai", units="metric")
    assert report.location.name == "Mumbai"
    assert report.units == "metric"
    assert len(report.days) == 5
    assert report.days[0].condition == "Clear sky"
    assert report.days[3].condition == "Slight rain"
    assert report.days[0].humidity_pct == 61


def test_get_five_day_forecast_invalid_units() -> None:
    with pytest.raises(ValueError, match="Unsupported units"):
        get_five_day_forecast("Mumbai", units="kelvin")  # type: ignore[arg-type]
