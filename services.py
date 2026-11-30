"""Place search, rain forecast and simple comparisons for the dashboard."""
import json
import threading
import time
import urllib.parse
import urllib.request

import pandas as pd

AGENT = "EDU-CSE466-landslide-student-project"
# Rain amounts (mm) used by the Geological Survey of Bangladesh for early warning in the
# Chittagong region: https://dialogue.earth/en/climate/sms-landslide-warning-system-saves-lives-in-bangladesh/
THRESHOLDS = {3: 100, 24: 200, 72: 350}
_lock = threading.Lock()
_last_search = [0.0]


def _get(url, params):
    request = urllib.request.Request(url + "?" + urllib.parse.urlencode(params),
                                     headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read())


def search_place(name, language="en"):
    """Search with OpenStreetMap Nominatim. Policy: one request per second, no autocomplete.
    https://operations.osmfoundation.org/policies/nominatim/"""
    with _lock:
        time.sleep(max(0.0, 1.1 - (time.time() - _last_search[0])))
        try:
            found = _get("https://nominatim.openstreetmap.org/search", {
                "q": name, "format": "jsonv2", "limit": 5, "countrycodes": "bd",
                "viewbox": "91.45,23.75,92.65,20.75", "bounded": 1,
                "accept-language": language})
        finally:
            _last_search[0] = time.time()
    return [(item["display_name"], float(item["lat"]), float(item["lon"])) for item in found]


def rain_summary(times, values, now):
    """Largest 3, 24 and 72 hour rain totals ending from now on, and daily totals."""
    rain = pd.Series(values, index=pd.to_datetime(times), dtype=float)
    totals = {}
    for hours in THRESHOLDS:
        window = rain.rolling(hours, min_periods=hours).sum()
        window = window[window.index >= now.floor("h")].dropna()
        totals[hours] = None if window.empty else float(window.max())
    daily = rain.resample("D").sum(min_count=1)
    exceeded = [h for h, limit in THRESHOLDS.items()
                if totals[h] is not None and totals[h] >= limit]
    return {"totals": totals, "daily": daily, "exceeded": exceeded}


def rain_forecast(lat, lon):
    """Past 3 days and next 3 days of hourly rain from Open-Meteo.com (CC BY 4.0)."""
    data = _get("https://api.open-meteo.com/v1/forecast", {
        "latitude": lat, "longitude": lon, "hourly": "precipitation",
        "past_days": 3, "forecast_days": 3, "timezone": "Asia/Dhaka"})
    now = pd.Timestamp.now(tz="Asia/Dhaka").tz_localize(None)
    return rain_summary(data["hourly"]["time"], data["hourly"]["precipitation"], now)


def typical_values(table):
    """Median values of landslide points and other points in the training data."""
    names = ["slope", "road_distance", "ndvi", "height_above_drainage"]
    return table.groupby("landslide")[names].median()
