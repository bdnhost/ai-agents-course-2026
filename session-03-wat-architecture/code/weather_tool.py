"""
Session 3 — WAT Architecture: First Tool in Python
Agent Factory Course | BDNHOST Academy

This is the "Tool" layer in WAT architecture:
- Workflow = WHAT to do (markdown instructions)
- Agent = HOW to decide (LLM reasoning)
- Tool = EXECUTE deterministically (this Python code)

A simple weather tool that Claude Code can call via MCP.
"""

import httpx
import json
from typing import Optional


def get_weather(city: str, units: str = "metric") -> dict:
    """
    Get current weather for a city using Open-Meteo API (free, no key needed).

    Args:
        city: City name (e.g., "Tel Aviv", "Jerusalem")
        units: "metric" (Celsius) or "imperial" (Fahrenheit)

    Returns:
        dict with temperature, humidity, wind_speed, description
    """
    # Step 1: Geocode city name to coordinates
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    geo_resp = httpx.get(geo_url, params={"name": city, "count": 1, "language": "he"})
    geo_resp.raise_for_status()

    results = geo_resp.json().get("results", [])
    if not results:
        return {"error": f"City '{city}' not found"}

    lat = results[0]["latitude"]
    lon = results[0]["longitude"]
    city_name = results[0].get("name", city)

    # Step 2: Get weather data
    weather_url = "https://api.open-meteo.com/v1/forecast"
    temp_unit = "celsius" if units == "metric" else "fahrenheit"
    weather_resp = httpx.get(weather_url, params={
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
        "temperature_unit": temp_unit,
    })
    weather_resp.raise_for_status()

    current = weather_resp.json().get("current", {})

    # Step 3: Map weather code to description
    weather_codes = {
        0: "שמיים בהירים",
        1: "בעיקר בהיר", 2: "מעונן חלקית", 3: "מעונן",
        45: "ערפל", 48: "ערפל קפוא",
        51: "טפטוף קל", 53: "טפטוף", 55: "טפטוף כבד",
        61: "גשם קל", 63: "גשם", 65: "גשם כבד",
        80: "ממטר קל", 81: "ממטר", 82: "ממטר כבד",
        95: "סופת רעמים",
    }

    code = current.get("weather_code", 0)
    description = weather_codes.get(code, f"קוד מזג אוויר: {code}")

    return {
        "city": city_name,
        "temperature": current.get("temperature_2m"),
        "unit": "°C" if units == "metric" else "°F",
        "humidity": current.get("relative_humidity_2m"),
        "wind_speed": current.get("wind_speed_10m"),
        "description": description,
    }


if __name__ == "__main__":
    # Quick test
    result = get_weather("תל אביב")
    print(json.dumps(result, ensure_ascii=False, indent=2))
