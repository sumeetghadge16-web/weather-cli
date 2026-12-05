"""Mocked CLI behavior and exit-code tests."""

from unittest.mock import patch
from weather_cli.api import CityNotFoundError, WeatherAPIError
from weather_cli.cli import main
from weather_cli.weather import DailyForecast, Location, WeatherReport


def _sample_report(units: str = "metric") -> WeatherReport:
    return WeatherReport(
        location=Location("London", "United Kingdom", 51.51, -0.13, "Europe/London"),
        units=units,  # type: ignore[arg-type]
        days=[
            DailyForecast(f"2026-12-0{i}", "Partly cloudy", 6.0, 11.5, 78, 16.0)
            for i in range(4, 9)
        ],
    )


@patch("weather_cli.cli.get_five_day_forecast")
def test_cli_success_imperial(mock_fetch, capsys) -> None:
    mock_fetch.return_value = _sample_report("imperial")
    code = main(["--city", "London", "--units", "imperial"])
    assert code == 0
    out = capsys.readouterr().out
    assert "London, United Kingdom" in out
    assert "°F" in out


@patch("weather_cli.cli.get_five_day_forecast", side_effect=CityNotFoundError("No location found"))
def test_cli_city_not_found_returns_2(_mock_fetch, capsys) -> None:
    code = main(["--city", "ZzzNoSuchCity"])
    assert code == 2
    assert "City Error" in capsys.readouterr().err


@patch("weather_cli.cli.get_five_day_forecast", side_effect=WeatherAPIError("Timeout"))
def test_cli_api_failure_returns_3(_mock_fetch, capsys) -> None:
    code = main(["--city", "Mumbai"])
    assert code == 3
    assert "API Error" in capsys.readouterr().err
