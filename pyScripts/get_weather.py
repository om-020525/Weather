import requests
from datetime import datetime, timedelta

# Coordinates (Bangalore, India)
lat, lon = 12.989026, 77.683641

# Current weather + hourly (for last hour)
url = (
    f"https://api.open-meteo.com/v1/forecast?"
    f"latitude={lat}&longitude={lon}"
    f"&current_weather=true"
    f"&hourly=temperature_2m,relative_humidity_2m,surface_pressure,windspeed_10m"
    f"&timezone=auto"
)

resp = requests.get(url).json()

# Current weather
current = resp["current_weather"]
current_temp = current["temperature"]
current_wind = current["windspeed"]
current_winddir = current["winddirection"]
current_code = current["weathercode"]
is_day = current["is_day"]
current_time = current["time"]

dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
current_winddir_cardinal = dirs[int(((current_winddir + 22.5) % 360) / 45)]

# Hourly data (for last hour)
times = resp["hourly"]["time"]
temps = resp["hourly"]["temperature_2m"]

now = datetime.now()
last_hour = (now - timedelta(hours=1)).strftime("%Y-%m-%dT%H:00")

if last_hour in times:
    idx = times.index(last_hour)
    last_hour_temp = temps[idx]
else:
    last_hour_temp = "Not available"

# Weather code mapping (simplified)
weather_codes = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm (slight or moderate)",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail"
}

condition = weather_codes.get(current_code, "Unknown")
condition = condition + f"|Code : ({current_code})"

# Print results
for key, value in resp.items():
    if key == "hourly":
        print(value.keys())
    else:
        print(key, value)
print("📍 Location:", lat, lon)
print("⏳ Time:", current_time)
print("🌡️ Current Temp:", current_temp, "°C")
print("🌬️ Wind:", current_wind, "m/s from", current_winddir, "°", current_winddir_cardinal)
print("☁️ Condition:", condition)
print("🌞 Daytime" if is_day == 1 else "🌙 Nighttime")
print("⏳ Last Hour Temp:", last_hour_temp, "°C")

