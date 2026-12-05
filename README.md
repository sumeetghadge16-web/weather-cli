# Assignment 7 — CO4: Project (Vibe Coding — 5-Day Weather CLI)

A modular Python CLI tool built through an AI-assisted ("vibe coding") workflow and refactored with clean separation of concerns:
- `weather_cli/api.py`: Open-Meteo Geocoding + Forecast HTTP requests and error wrapping
- `weather_cli/weather.py`: Typed dataclasses (`Location`, `DailyForecast`, `WeatherReport`) and 5-day forecast transformation
- `weather_cli/formatting.py`: Rich panel and table terminal output
- `weather_cli/cli.py`: `argparse` CLI accepting `--city` and `--units` (`metric` | `imperial`)

## Quick Start
```bash
python3 -m weather_cli.cli --city Mumbai
python3 -m weather_cli.cli --city London --units imperial
pytest -v
```
