# Production Handoff Checklist — Weather CLI (`weather-cli`)

## 1. Environment Variables
- **Required:** None. Open-Meteo is a free public API requiring no API key or secret token.
- **Optional (future/proxy environments):** `HTTP_PROXY` / `HTTPS_PROXY` (honored automatically by `requests`), and `NO_COLOR=1` (honored by `rich`).

## 2. Dependencies
- **Runtime:** `requests>=2.31`, `rich>=13.7` (Python `>=3.11`).
- **Development/Test:** `pytest>=8.0`.
- Manifests provided in both `pyproject.toml` and `requirements.txt`.

## 3. Installation
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Or install as an editable CLI package:
pip install -e .
```

## 4. Usage
```bash
python3 -m weather_cli.cli --city Mumbai
python3 -m weather_cli.cli --city Mumbai --units metric
python3 -m weather_cli.cli --city London --units imperial
```

## 5. Testing
All unit tests mock network calls (`unittest.mock.patch`) so CI runs offline deterministically:
```bash
pytest -v
```

## 6. Deployment & Distribution
- Package as a wheel/sdist with `poetry build` or `python -m build` and publish to an internal PyPI or install via `pipx install .` to expose the `weather-cli` console script globally.
- Can be containerized with `python:3.12-slim` using `ENTRYPOINT ["weather-cli"]`.

## 7. Error Handling & Exit Codes
- `0`: Forecast retrieved and rendered cleanly.
- `1`: Invalid CLI input / unsupported unit value.
- `2`: Empty city name or no geocoding match (`CityNotFoundError`).
- `3`: Network failure, HTTP 4xx/5xx, timeout (`10s`), or malformed JSON (`WeatherAPIError`).

## 8. Security Considerations
- No secrets or API keys stored in code or environment.
- City names are passed via `requests` query parameters (`params={...}`) so URL encoding prevents query injection.
- Fixed `10s` HTTP timeout prevents hung processes.

## 9. Maintenance & Roadmap
- Monitor Open-Meteo API schema updates (`daily` field names and WMO codes).
- Future enhancements: response caching (TTL 15 min), `--json` machine-readable output flag, and GitHub Actions CI running `pytest` + `pylint`.
