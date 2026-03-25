from __future__ import annotations

import aiohttp
from datetime import datetime
from zoneinfo import ZoneInfo
from typing import Any

WEATHER_CODES = {
    0: ('Clear sky', '☀️'),
    1: ('Mainly clear', '🌤'),
    2: ('Partly cloudy', '⛅️'),
    3: ('Overcast', '☁️'),
    45: ('Fog', '🌫'),
    48: ('Rime fog', '🌫'),
    51: ('Light drizzle', '🌦'),
    53: ('Drizzle', '🌦'),
    55: ('Dense drizzle', '🌧'),
    56: ('Freezing drizzle', '🌧'),
    57: ('Freezing drizzle', '🌧'),
    61: ('Light rain', '🌦'),
    63: ('Rain', '🌧'),
    65: ('Heavy rain', '🌧'),
    66: ('Freezing rain', '🌧'),
    67: ('Freezing rain', '🌧'),
    71: ('Light snow', '🌨'),
    73: ('Snow', '🌨'),
    75: ('Heavy snow', '❄️'),
    77: ('Snow grains', '🌨'),
    80: ('Light showers', '🌦'),
    81: ('Showers', '🌧'),
    82: ('Violent showers', '⛈'),
    85: ('Light snow showers', '🌨'),
    86: ('Heavy snow showers', '❄️'),
    95: ('Thunderstorm', '⛈'),
    96: ('Thunderstorm with hail', '⛈'),
    99: ('Thunderstorm with hail', '⛈'),
}

PRECIP_CODES = {51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 71, 73, 75, 77, 80, 81, 82, 85, 86, 95, 96, 99}
SNOW_CODES = {71, 73, 75, 77, 85, 86}
RAIN_CODES = {51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99}


def weather_desc(code: int) -> tuple[str, str]:
    return WEATHER_CODES.get(code, ('Unknown', '🌡'))


async def fetch_json(session: aiohttp.ClientSession, url: str, params: dict[str, Any]) -> dict[str, Any]:
    async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=20)) as resp:
        resp.raise_for_status()
        return await resp.json()


async def reverse_geocode(session: aiohttp.ClientSession, lat: float, lon: float, lang: str) -> str:
    url = 'https://geocoding-api.open-meteo.com/v1/reverse'
    data = await fetch_json(session, url, {'latitude': lat, 'longitude': lon, 'language': lang, 'count': 1, 'format': 'json'})
    results = data.get('results') or []
    if not results:
        return f'{lat:.4f}, {lon:.4f}'
    first = results[0]
    parts = [first.get('name'), first.get('admin1'), first.get('country')]
    return ', '.join([p for p in parts if p]) or f'{lat:.4f}, {lon:.4f}'


async def get_weather_bundle(session: aiohttp.ClientSession, lat: float, lon: float, unit: str = 'C') -> dict[str, Any]:
    temp_unit = 'celsius' if unit == 'C' else 'fahrenheit'
    url = 'https://api.open-meteo.com/v1/forecast'
    params = {
        'latitude': lat,
        'longitude': lon,
        'timezone': 'auto',
        'forecast_hours': 24,
        'current': 'temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m',
        'hourly': 'temperature_2m,weather_code,precipitation_probability,precipitation,relative_humidity_2m,wind_speed_10m,apparent_temperature',
        'temperature_unit': temp_unit,
    }
    return await fetch_json(session, url, params)


def _current_index(times: list[str], now: datetime) -> int:
    stamp = now.replace(minute=0, second=0, microsecond=0)
    target = stamp.strftime('%Y-%m-%dT%H:00')
    if target in times:
        return times.index(target)
    return 0


async def get_hourly_forecast(session: aiohttp.ClientSession, lat: float, lon: float, unit: str = 'C') -> dict[str, Any]:
    return await get_weather_bundle(session, lat, lon, unit)


def classify_alert(current_temp: float, next_temp: float, current_code: int, next_code: int) -> str | None:
    if next_code in SNOW_CODES and current_code not in SNOW_CODES:
        return 'snow'
    if next_code in RAIN_CODES and current_code not in RAIN_CODES:
        return 'rain'
    delta = next_temp - current_temp
    if abs(delta) >= 8:
        return 'warmup' if delta > 0 else 'cooldown'
    return None


def format_time_str(time_str: str, tz_name: str) -> str:
    dt = datetime.fromisoformat(time_str)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=ZoneInfo(tz_name))
    return dt.astimezone(ZoneInfo(tz_name)).strftime('%H:%M')
