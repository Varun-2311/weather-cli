import json
from pathlib import Path

CONFIG_PATH = Path.home() / ".weather_cli" / "config.json"


def load_config() -> dict:
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text())
    return {}


def save_config(data: dict):
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    existing = load_config()
    existing.update(data)
    CONFIG_PATH.write_text(json.dumps(existing, indent=2))


def get_api_key() -> str | None:
    return load_config().get("api_key") or None


def get_default_city() -> str | None:
    return load_config().get("default_city") or None


def get_default_units() -> str:
    return load_config().get("units", "metric")
