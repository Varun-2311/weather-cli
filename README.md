# 🌤 Weather CLI

A fast, beautiful terminal weather app with caching, 5-day forecasts, and hourly breakdowns — powered by OpenWeatherMap.

## Features

- **Current weather** — temperature, feels like, humidity, wind, visibility, sunrise/sunset
- **5-day forecast** — daily highs/lows, conditions, rain chance
- **Hourly breakdown** — next 24 hours in 3h intervals
- **Smart caching** — results cached for 10 minutes, no unnecessary API calls
- **Config file** — save your API key and default city once, use forever
- **Unit toggle** — metric (°C) or imperial (°F)

## Setup

### 1. Get a free API key
Sign up at [openweathermap.org](https://openweathermap.org/api) → free tier gives 1,000 calls/day.

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure
```bash
python main.py configure
```
Enter your API key, default city, and preferred units. Saved to `~/.weather_cli/config.json`.

## Usage

```bash
# Current weather for your default city
python main.py now

# Current weather for a specific city
python main.py now "Tokyo"
python main.py now "New York"

# 5-day forecast
python main.py forecast
python main.py forecast "London"

# 5-day forecast + hourly breakdown for next 24h
python main.py forecast --hourly
python main.py forecast "Berlin" --hourly

# Override units on the fly
python main.py now "Chicago" --units imperial

# Show saved config
python main.py config-show
```

## Project Structure

```
weather-cli/
├── main.py           # CLI entry point (Typer commands)
├── weather/
│   ├── api.py        # API calls + caching logic
│   ├── config.py     # Config read/write (~/.weather_cli/)
│   └── display.py    # Rich formatting and display
├── requirements.txt
└── README.md
```

## How Caching Works

Responses are cached in `~/.weather_cli/cache/` as JSON files with a timestamp. If the same city is requested within 10 minutes, the cached result is returned instantly — no API call made. Cached results show a `(cached)` indicator in the output.
