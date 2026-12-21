"""Retrieve a historical FIRMS area CSV using a user-provided MAP_KEY."""
import argparse
import csv
import io
import os
import urllib.request
from pathlib import Path
from datetime import date

def fetch(day, output):
    date.fromisoformat(day)
    key = os.environ.get("FIRMS_MAP_KEY")
    if not key:
        raise SystemExit("FIRMS_MAP_KEY is required")
    url = f"https://firms.modaps.eosdis.nasa.gov/api/area/csv/{key}/VIIRS_SNPP_SP/-124.5,32.5,-114,42.1/1/{day}"
    try:
        with urllib.request.urlopen(url, timeout=90) as response:
            content = response.read().decode("utf-8-sig")
    except Exception:
        raise SystemExit("FIRMS request failed; check key, source and date") from None
    reader = csv.DictReader(io.StringIO(content))
    if not {"latitude","longitude","acq_date"}.issubset(reader.fieldnames or []):
        raise SystemExit("Unexpected FIRMS response")
    rows = list(reader)
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    Path(output).write_text(content)
    print(f"Retrieved {len(rows)} detection records")
if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--date",required=True)
    p.add_argument("--output",required=True)
    a=p.parse_args()
    fetch(a.date,a.output)
