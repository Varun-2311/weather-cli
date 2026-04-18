from datetime import datetime
from collections import defaultdict
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.columns import Columns
from rich import box
from rich.text import Text

console = Console()

WEATHER_ICONS = {
    "Clear": "☀️",
    "Clouds": "☁️",
    "Rain": "🌧️",
    "Drizzle": "🌦️",
    "Thunderstorm": "⛈️",
    "Snow": "❄️",
    "Mist": "🌫️",
    "Fog": "🌫️",
    "Haze": "🌫️",
    "Smoke": "🌫️",
    "Dust": "🌪️",
    "Sand": "🌪️",
    "Tornado": "🌪️",
}

WIND_DIRS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]


def _icon(condition: str) -> str:
    return WEATHER_ICONS.get(condition, "🌡️")


def _wind_dir(deg: float) -> str:
    return WIND_DIRS[round(deg / 45) % 8]


def _unit_label(units: str) -> tuple[str, str]:
    """Returns (temp_unit, speed_unit)"""
    if units == "imperial":
        return "°F", "mph"
    return "°C", "m/s"


def display_current(data: dict, units: str = "metric"):
    temp_u, speed_u = _unit_label(units)
    main = data["main"]
    wind = data["wind"]
    weather = data["weather"][0]
    city = data["name"]
    country = data["sys"]["country"]
    condition = weather["main"]
    desc = weather["description"].capitalize()
    icon = _icon(condition)
    cached_note = " [dim](cached)[/dim]" if data.get("_cached") else ""

    sunrise = datetime.fromtimestamp(data["sys"]["sunrise"]).strftime("%H:%M")
    sunset = datetime.fromtimestamp(data["sys"]["sunset"]).strftime("%H:%M")

    title = Text()
    title.append(f"{icon} {city}, {country}", style="bold cyan")
    title.append(cached_note)

    panel_content = (
        f"[bold white]{main['temp']:.1f}{temp_u}[/bold white]  [dim]{desc}[/dim]\n"
        f"Feels like [yellow]{main['feels_like']:.1f}{temp_u}[/yellow]   "
        f"H:[green]{main['temp_max']:.1f}{temp_u}[/green]  L:[blue]{main['temp_min']:.1f}{temp_u}[/blue]\n\n"
        f"💧 Humidity: [cyan]{main['humidity']}%[/cyan]    "
        f"🔵 Pressure: [cyan]{main['pressure']} hPa[/cyan]\n"
        f"💨 Wind: [cyan]{wind['speed']}{speed_u}[/cyan] {_wind_dir(wind.get('deg', 0))}    "
        f"👁  Visibility: [cyan]{data.get('visibility', 0) // 1000} km[/cyan]\n"
        f"🌅 Sunrise: [yellow]{sunrise}[/yellow]    🌇 Sunset: [yellow]{sunset}[/yellow]"
    )

    console.print()
    console.print(Panel(panel_content, title=title, border_style="cyan", padding=(1, 2)))


def display_hourly(forecast_data: dict, units: str = "metric"):
    temp_u, speed_u = _unit_label(units)
    items = forecast_data["list"][:8]  # next 24 hours (3h intervals)

    table = Table(
        title="⏱  Next 24 Hours",
        box=box.ROUNDED,
        border_style="dim",
        header_style="bold magenta",
        show_lines=False,
    )
    table.add_column("Time", style="cyan", justify="center")
    table.add_column("", justify="center")
    table.add_column(f"Temp ({temp_u})", justify="center")
    table.add_column("Feels", justify="center")
    table.add_column("Humidity", justify="center")
    table.add_column(f"Wind ({speed_u})", justify="center")
    table.add_column("Rain %", justify="center")

    for item in items:
        dt = datetime.fromtimestamp(item["dt"]).strftime("%a %H:%M")
        icon = _icon(item["weather"][0]["main"])
        temp = f"{item['main']['temp']:.1f}"
        feels = f"{item['main']['feels_like']:.1f}"
        hum = f"{item['main']['humidity']}%"
        wind = f"{item['wind']['speed']:.1f}"
        rain = f"{int(item.get('pop', 0) * 100)}%"
        table.add_row(dt, icon, temp, feels, hum, wind, rain)

    console.print()
    console.print(table)


def display_forecast(forecast_data: dict, units: str = "metric"):
    temp_u, _ = _unit_label(units)
    items = forecast_data["list"]

    # Group by day
    daily = defaultdict(list)
    for item in items:
        day = datetime.fromtimestamp(item["dt"]).strftime("%A, %b %d")
        daily[day].append(item)

    table = Table(
        title="📅  5-Day Forecast",
        box=box.ROUNDED,
        border_style="dim",
        header_style="bold magenta",
    )
    table.add_column("Day", style="cyan")
    table.add_column("", justify="center")
    table.add_column("Condition")
    table.add_column(f"High ({temp_u})", justify="center", style="green")
    table.add_column(f"Low ({temp_u})", justify="center", style="blue")
    table.add_column("Humidity", justify="center")
    table.add_column("Rain Chance", justify="center")

    for day, readings in list(daily.items())[:5]:
        temps = [r["main"]["temp"] for r in readings]
        humidities = [r["main"]["humidity"] for r in readings]
        pops = [r.get("pop", 0) for r in readings]
        conditions = [r["weather"][0]["main"] for r in readings]
        main_condition = max(set(conditions), key=conditions.count)
        desc = readings[len(readings) // 2]["weather"][0]["description"].capitalize()

        table.add_row(
            day,
            _icon(main_condition),
            desc,
            f"{max(temps):.1f}",
            f"{min(temps):.1f}",
            f"{sum(humidities) // len(humidities)}%",
            f"{int(max(pops) * 100)}%",
        )

    console.print()
    console.print(table)


def display_error(msg: str):
    console.print(f"\n[bold red]✗ Error:[/bold red] {msg}\n")


def display_success(msg: str):
    console.print(f"\n[bold green]✓[/bold green] {msg}\n")
