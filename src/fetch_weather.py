"""Fetch historical daily weather for an explicitly supplied grid point."""
import argparse
import json
import urllib.parse
import urllib.request
from pathlib import Path

def fetch(lat, lon, start, end, output):
    params = dict(latitude=lat, longitude=lon, start_date=start, end_date=end,
                  daily="temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
                  timezone="UTC", models="era5")
    url = "https://archive-api.open-meteo.com/v1/archive?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=90) as response:
        data = json.load(response)
    if not data.get("daily", {}).get("time"):
        raise ValueError("No daily observations returned")
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    Path(output).write_text(json.dumps({"source_url":url,"data":data}, indent=2))
    print("Days returned:", len(data["daily"]["time"]))

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--lat", type=float, required=True)
    p.add_argument("--lon", type=float, required=True)
    p.add_argument("--start", required=True)
    p.add_argument("--end", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    fetch(a.lat,a.lon,a.start,a.end,a.output)
