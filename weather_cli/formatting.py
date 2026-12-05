"""Rich terminal formatting for five-day weather reports."""

from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from weather_cli.weather import WeatherReport


def render_weather_report(report: WeatherReport, console: Console | None = None) -> None:
    """Render a five-day forecast table to the terminal using Rich."""
    out = console or Console()
    temp_sym = "°F" if report.units == "imperial" else "°C"
    wind_unit = "mph" if report.units == "imperial" else "km/h"

    loc = report.location
    place = f"{loc.name}, {loc.country}" if loc.country else loc.name
    header = (
        f"[bold cyan]{place}[/bold cyan] "
        f"({loc.latitude:.2f}, {loc.longitude:.2f}) | "
        f"TZ: {loc.timezone} | Units: [bold]{report.units}[/bold]"
    )
    out.print(Panel(header, title="5-Day Weather Forecast (Open-Meteo)", expand=False))

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Date", style="cyan", no_wrap=True)
    table.add_column("Condition", style="white")
    table.add_column(f"Min ({temp_sym})", justify="right", style="blue")
    table.add_column(f"Max ({temp_sym})", justify="right", style="red")
    table.add_column("Humidity", justify="right", style="green")
    table.add_column(f"Max Wind ({wind_unit})", justify="right", style="yellow")

    for day in report.days:
        hum_text = f"{day.humidity_pct}%" if day.humidity_pct is not None else "N/A"
        wind_text = f"{day.wind_speed_max:.1f}" if day.wind_speed_max is not None else "N/A"
        table.add_row(
            day.date,
            day.condition,
            f"{day.temp_min:.1f}{temp_sym}",
            f"{day.temp_max:.1f}{temp_sym}",
            hum_text,
            wind_text,
        )

    out.print(table)
