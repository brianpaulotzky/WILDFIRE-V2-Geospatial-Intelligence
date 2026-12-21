"""Statewide daily recorded perimeter alarm counts, not ignition locations."""
import argparse
import pandas as pd
import geopandas as gpd
import json
import hashlib
from pathlib import Path

def build(path, output):
    g = gpd.read_file(path)
    dates = pd.to_datetime(g["ALARM_DATE"], errors="coerce", utc=True).dt.tz_convert(None).dt.normalize()
    years = pd.to_numeric(g["YEAR_"], errors="coerce")
    valid = dates.dt.year.eq(years) & dates.between("2000-01-01","2025-12-31") & g["STATE"].astype(str).str.upper().eq("CA")
    # Statewide count does not require valid polygon geometry.
    selected = g.loc[valid, ["IRWINID","INC_NUM","UNIT_ID","FIRE_NAME"]].copy()
    selected["date"] = dates[valid]
    # Count records, not unique incidents; report exact metadata duplicates.
    dup = int(selected.duplicated().sum())
    counts = selected.groupby("date").size()
    daily = counts.reindex(pd.date_range("2000-01-01","2025-12-31"), fill_value=0).rename("record_count").rename_axis("date").reset_index()
    daily["recorded_event"] = (daily.record_count > 0).astype(int)
    assert len(selected) == daily.record_count.sum() and len(selected)>0
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    daily.to_csv(output,index=False)
    print(json.dumps({"source_sha256":hashlib.file_digest(open(path,"rb"),"sha256").hexdigest(),"retained_records":len(selected),"excluded_records":len(g)-len(selected),"metadata_duplicates":dup,"days":len(daily),"positive_days":int(daily.recorded_event.sum()),"target":"statewide recorded perimeter alarm day, not unique ignition; zero means no retained record"},indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("source")
    p.add_argument("output")
    a=p.parse_args()
    build(a.source,a.output)
