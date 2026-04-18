import typer
from typing import Optional
from rich.prompt import Prompt
from requests.exceptions import HTTPError, ConnectionError, Timeout

from weather.api import fetch_weather, fetch_forecast
from weather.config import load_config, save_config, get_api_key, get_default_city, get_default_units
from weather.display import console, display_current, display_hourly, display_forecast, display_error, display_success

app = typer.Typer(
    name="weather",
    help="🌤  A beautiful CLI weather app powered by OpenWeatherMap.",
    add_completion=False,
)


def _resolve(city: Optional[str], units: Optional[str]) -> tuple[str, str, str]:
    """Resolve city, api_key, units from args or config."""
    api_key = get_api_key()
    if not api_key:
        display_error("No API key found. Run: [bold]weather configure[/bold]")
        raise typer.Exit(1)

    city = city or get_default_city()
    if not city:
        display_error("No city provided. Pass a city or set a default: [bold]weather configure[/bold]")
        raise typer.Exit(1)

    units = units or get_default_units()
    return city, api_key, units


@app.command()
def now(
    city: Optional[str] = typer.Argument(None, help="City name (e.g. 'London' or 'New York')"),
    units: Optional[str] = typer.Option(None, "--units", "-u", help="Units: metric | imperial"),
):
    """Show current weather for a city."""
    city, api_key, units = _resolve(city, units)
    try:
        data = fetch_weather(city, api_key, units)
        display_current(data, units)
    except HTTPError as e:
        if e.response.status_code == 404:
            display_error(f"City '[bold]{city}[/bold]' not found. Check the spelling.")
        elif e.response.status_code == 401:
            display_error("Invalid API key. Run [bold]weather configure[/bold] to update it.")
        else:
            display_error(str(e))
    except (ConnectionError, Timeout):
        display_error("Network error. Check your internet connection.")


@app.command()
def forecast(
    city: Optional[str] = typer.Argument(None, help="City name"),
    units: Optional[str] = typer.Option(None, "--units", "-u", help="Units: metric | imperial"),
    hourly: bool = typer.Option(False, "--hourly", "-H", help="Show hourly breakdown (next 24h)"),
):
    """Show 5-day forecast (and optionally hourly breakdown)."""
    city, api_key, units = _resolve(city, units)
    try:
        current = fetch_weather(city, api_key, units)
        fcast = fetch_forecast(city, api_key, units)
        display_current(current, units)
        if hourly:
            display_hourly(fcast, units)
        display_forecast(fcast, units)
    except HTTPError as e:
        if e.response.status_code == 404:
            display_error(f"City '[bold]{city}[/bold]' not found.")
        elif e.response.status_code == 401:
            display_error("Invalid API key. Run [bold]weather configure[/bold] to update it.")
        else:
            display_error(str(e))
    except (ConnectionError, Timeout):
        display_error("Network error. Check your internet connection.")


@app.command()
def configure():
    """Set your API key, default city, and units."""
    console.print("\n[bold cyan]⚙  Weather CLI Configuration[/bold cyan]\n")

    cfg = load_config()

    api_key = Prompt.ask(
        "OpenWeatherMap API key",
        default=cfg.get("api_key", ""),
        password=True,
    )
    city = Prompt.ask("Default city", default=cfg.get("default_city", ""))
    units = Prompt.ask("Units", default=cfg.get("units", "metric"), choices=["metric", "imperial"])

    save_config({"api_key": api_key, "default_city": city, "units": units})
    display_success("Configuration saved to ~/.weather_cli/config.json")


@app.command()
def config_show():
    """Show current configuration (API key is masked)."""
    cfg = load_config()
    if not cfg:
        display_error("No config found. Run [bold]weather configure[/bold] first.")
        return
    key = cfg.get("api_key", "")
    masked = key[:4] + "****" + key[-4:] if len(key) > 8 else "****"
    console.print(f"\n[bold]API Key:[/bold]      {masked}")
    console.print(f"[bold]Default City:[/bold] {cfg.get('default_city', 'not set')}")
    console.print(f"[bold]Units:[/bold]         {cfg.get('units', 'metric')}\n")


def main():
    app()


if __name__ == "__main__":
    main()
