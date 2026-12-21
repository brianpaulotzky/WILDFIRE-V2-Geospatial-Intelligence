"""Audit a locally supplied NASA FIRMS CSV; no credentials or fabricated data."""
import argparse
import json
import pandas as pd

def audit(path):
    df = pd.read_csv(path)
    required = {"latitude", "longitude", "acq_date"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    lat = pd.to_numeric(df.latitude, errors="coerce")
    lon = pd.to_numeric(df.longitude, errors="coerce")
    date = pd.to_datetime(df.acq_date, errors="coerce")
    valid = lat.between(-90,90) & lon.between(-180,180) & date.notna()
    # Bounding box is a preliminary screen, not the California state boundary.
    region = valid & lat.between(32.5,42.1) & lon.between(-124.5,-114.0)
    selected = df.loc[region].copy()
    selected["acq_date"] = date[region]
    return {"input_rows": len(df), "invalid_rows": int((~valid).sum()),
            "bounding_box_rows": len(selected),
            "exact_duplicate_rows": int(selected.duplicated().sum()),
            "first_date": str(selected.acq_date.min()),
            "last_date": str(selected.acq_date.max()),
            "detections_by_year": {str(k): int(v) for k,v in selected.groupby(selected.acq_date.dt.year).size().items()},
            "warning": "Detections are not unique fires; bounding box includes neighboring areas."}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("csv")
    args = parser.parse_args()
    print(json.dumps(audit(args.csv), indent=2))
