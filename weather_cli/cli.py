"""Command-line interface entry point for Weather CLI."""

from __future__ import annotations

import argparse
import sys
from rich.console import Console
from weather_cli.api import CityNotFoundError, WeatherAPIError
from weather_cli.formatting import render_weather_report
from weather_cli.weather import get_five_day_forecast


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser for the weather CLI."""
    parser = argparse.ArgumentParser(
        prog="weather-cli",
        description="Fetch a 5-day weather forecast from Open-Meteo.",
    )
    parser.add_argument(
        "--city",
        required=True,
        help="Target city name (e.g., Mumbai, London, Tokyo).",
    )
    parser.add_argument(
        "--units",
        choices=("metric", "imperial"),
        default="metric",
        help="Measurement system: 'metric' (°C, km/h) or 'imperial' (°F, mph).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Parse CLI arguments, fetch forecast, and print formatted output."""
    parser = build_parser()
    args = parser.parse_args(argv)
    err_console = Console(stderr=True)

    try:
        report = get_five_day_forecast(city=args.city, units=args.units)
    except CityNotFoundError as exc:
        err_console.print(f"[bold red]City Error:[/bold red] {exc}")
        return 2
    except WeatherAPIError as exc:
        err_console.print(f"[bold red]API Error:[/bold red] {exc}")
        return 3
    except ValueError as exc:
        err_console.print(f"[bold red]Input Error:[/bold red] {exc}")
        return 1

    render_weather_report(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
