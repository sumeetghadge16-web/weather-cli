"""Domain models and forecast transformation logic."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal
from weather_cli.api import (
    describe_weather_code,
    fetch_daily_forecast_raw,
    geocode_city,
)

UnitSystem = Literal["metric", "imperial"]


@dataclass(frozen=True)
class Location:
    """Resolved geographic coordinates and display name."""

    name: str
    country: str
    latitude: float
    longitude: float
    timezone: str


@dataclass(frozen=True)
class DailyForecast:
    """Single day forecast summary."""

    date: str
    condition: str
    temp_min: float
    temp_max: float
    humidity_pct: int | None
    wind_speed_max: float | None


@dataclass(frozen=True)
class WeatherReport:
    """Complete five-day weather forecast report."""

    location: Location
    units: UnitSystem
    days: list[DailyForecast]


def get_five_day_forecast(city: str, units: UnitSystem = "metric") -> WeatherReport:
    """Geocode a city and transform Open-Meteo daily arrays into a WeatherReport."""
    if units not in ("metric", "imperial"):
        raise ValueError(f"Unsupported units '{units}'. Choose 'metric' or 'imperial'.")

    geo = geocode_city(city)
    raw = fetch_daily_forecast_raw(
        latitude=float(geo["latitude"]),
        longitude=float(geo["longitude"]),
        units=units,
        days=5,
    )

    location = Location(
        name=str(geo.get("name", city)),
        country=str(geo.get("country", "")),
        latitude=float(geo["latitude"]),
        longitude=float(geo["longitude"]),
        timezone=str(raw.get("timezone", geo.get("timezone", "UTC"))),
    )

    daily = raw["daily"]
    dates = daily.get("time", [])
    codes = daily.get("weather_code", [])
    t_min = daily.get("temperature_2m_min", [])
    t_max = daily.get("temperature_2m_max", [])
    humidity = daily.get("relative_humidity_2m_mean", [])
    wind = daily.get("wind_speed_10m_max", [])

    forecasts: list[DailyForecast] = []
    for idx, date_str in enumerate(dates[:5]):
        hum_val = humidity[idx] if idx < len(humidity) and humidity[idx] is not None else None
        wind_val = wind[idx] if idx < len(wind) and wind[idx] is not None else None
        forecasts.append(
            DailyForecast(
                date=str(date_str),
                condition=describe_weather_code(codes[idx] if idx < len(codes) else None),
                temp_min=float(t_min[idx]),
                temp_max=float(t_max[idx]),
                humidity_pct=int(round(hum_val)) if hum_val is not None else None,
                wind_speed_max=round(float(wind_val), 1) if wind_val is not None else None,
            )
        )

    return WeatherReport(location=location, units=units, days=forecasts)
