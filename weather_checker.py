"""
Weather Checker - Python CLI Tool
Uses the Open-Meteo API (free, no API key required!)
"""

import urllib.request
import json
import sys

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=en&format=json"
WEATHER_URL = (
    "https://api.open-meteo.com/v1/forecast"
    "?latitude={lat}&longitude={lon}"
    "&current=temperature_2m,relative_humidity_2m,apparent_temperature,"
    "weather_code,wind_speed_10m,wind_direction_10m,precipitation"
    "&daily=temperature_2m_max,temperature_2m_min,weather_code,precipitation_sum"
    "&timezone=auto&forecast_days=5"
)

WEATHER_CODES = {
    0: ("Clear sky", "☀️"),
    1: ("Mainly clear", "🌤️"),
    2: ("Partly cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Foggy", "🌫️"),
    48: ("Icy fog", "🌫️"),
    51: ("Light drizzle", "🌦️"),
    53: ("Drizzle", "🌦️"),
    55: ("Heavy drizzle", "🌧️"),
    61: ("Light rain", "🌧️"),
    63: ("Rain", "🌧️"),
    65: ("Heavy rain", "🌧️"),
    71: ("Light snow", "🌨️"),
    73: ("Snow", "❄️"),
    75: ("Heavy snow", "❄️"),
    80: ("Light showers", "🌦️"),
    81: ("Showers", "🌧️"),
    82: ("Heavy showers", "⛈️"),
    95: ("Thunderstorm", "⛈️"),
    99: ("Thunderstorm with hail", "⛈️"),
}

WIND_DIRS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def fetch_json(url):
    try:
        with urllib.request.urlopen(url, timeout=10) as res:
            return json.loads(res.read().decode())
    except urllib.error.URLError as e:
        print(f"\n  ✗ Network error: {e.reason}")
        sys.exit(1)
    except Exception as e:
        print(f"\n  ✗ Error: {e}")
        sys.exit(1)


def geocode(city):
    data = fetch_json(GEOCODE_URL.format(city=urllib.parse.quote(city)))
    results = data.get("results")
    if not results:
        print(f"\n  ✗ City '{city}' not found. Try a more specific name (e.g. 'Mumbai, India').")
        sys.exit(1)
    r = results[0]
    return r["latitude"], r["longitude"], r["name"], r.get("country", "")


def wind_direction(degrees):
    idx = round(degrees / 45) % 8
    return WIND_DIRS[idx]


def get_condition(code):
    for key in sorted(WEATHER_CODES.keys(), reverse=True):
        if code >= key:
            return WEATHER_CODES[key]
    return ("Unknown", "❓")


def display_weather(city, country, data):
    cur = data["current"]
    daily = data["daily"]

    temp = cur["temperature_2m"]
    feels = cur["apparent_temperature"]
    humidity = cur["relative_humidity_2m"]
    wind_spd = cur["wind_speed_10m"]
    wind_dir = wind_direction(cur["wind_direction_10m"])
    precip = cur["precipitation"]
    condition, icon = get_condition(cur["weather_code"])

    print()
    print("─" * 50)
    print(f"  📍 {city}, {country}")
    print("─" * 50)
    print(f"  {icon}  {condition}")
    print(f"  🌡️   Temperature : {temp}°C  (feels like {feels}°C)")
    print(f"  💧  Humidity    : {humidity}%")
    print(f"  💨  Wind        : {wind_spd} km/h {wind_dir}")
    print(f"  🌧️   Precipitation: {precip} mm")
    print("─" * 50)
    print("  5-Day Forecast:")
    print("─" * 50)

    from datetime import datetime
    for i in range(5):
        date_str = daily["time"][i]
        day_name = datetime.strptime(date_str, "%Y-%m-%d").strftime("%A")
        hi = daily["temperature_2m_max"][i]
        lo = daily["temperature_2m_min"][i]
        rain = daily["precipitation_sum"][i]
        cond, ico = get_condition(daily["weather_code"][i])
        print(f"  {ico}  {day_name:<10}  ↑{hi}°C  ↓{lo}°C  🌧 {rain}mm  {cond}")

    print("─" * 50)
    print()


def main():
    print("\n  🌤️  Weather Checker (powered by Open-Meteo)")
    print("  ─────────────────────────────────────────")

    if len(sys.argv) > 1:
        city = " ".join(sys.argv[1:])
    else:
        city = input("\n  Enter city name: ").strip()
        if not city:
            print("  ✗ Please enter a city name.")
            sys.exit(1)

    import urllib.parse
    print(f"\n  Fetching weather for '{city}'...")

    lat, lon, name, country = geocode(city)
    url = WEATHER_URL.format(lat=lat, lon=lon)
    data = fetch_json(url)
    display_weather(name, country, data)


if __name__ == "__main__":
    main()
