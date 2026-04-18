import requests
import json
import time
import os
from pathlib import Path

CACHE_DIR = Path.home() / ".weather_cli" / "cache"
CACHE_TTL = 600  # 10 minutes


def _cache_path(key: str) -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    return CACHE_DIR / f"{key}.json"


def _get_cache(key: str):
    path = _cache_path(key)
    if path.exists():
        data = json.loads(path.read_text())
        if time.time() - data["timestamp"] < CACHE_TTL:
            return data["payload"]
    return None


def _set_cache(key: str, payload):
    _cache_path(key).write_text(json.dumps({"timestamp": time.time(), "payload": payload}))


def fetch_weather(city: str, api_key: str, units: str = "metric") -> dict:
    cache_key = f"current_{city}_{units}"
    cached = _get_cache(cache_key)
    if cached:
        cached["_cached"] = True
        return cached

    url = "https://api.openweathermap.org/data/2.5/weather"
    resp = requests.get(url, params={"q": city, "appid": api_key, "units": units}, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    _set_cache(cache_key, data)
    data["_cached"] = False
    return data


def fetch_forecast(city: str, api_key: str, units: str = "metric") -> dict:
    cache_key = f"forecast_{city}_{units}"
    cached = _get_cache(cache_key)
    if cached:
        cached["_cached"] = True
        return cached

    url = "https://api.openweathermap.org/data/2.5/forecast"
    resp = requests.get(url, params={"q": city, "appid": api_key, "units": units, "cnt": 40}, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    _set_cache(cache_key, data)
    data["_cached"] = False
    return data
