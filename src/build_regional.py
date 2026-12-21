"""Regional association by representative point of final perimeter, NOT ignition."""
import geopandas as gpd
import pandas as pd
import numpy as np
import argparse
p=argparse.ArgumentParser()
p.add_argument("source")
p.add_argument("output")
a=p.parse_args()
g=gpd.read_file(a.source)
d=pd.to_datetime(g.ALARM_DATE,errors="coerce",utc=True).dt.tz_convert(None).dt.normalize()
valid=d.dt.year.eq(pd.to_numeric(g.YEAR_,errors="coerce")) & d.between("2000-01-01","2025-12-31") & g.STATE.astype(str).str.upper().eq("CA") & g.geometry.notna() & g.geometry.is_valid & ~g.geometry.is_empty
g=g.loc[valid].to_crs(3310)
lat=g.geometry.representative_point().to_crs(4326).y
g["region"]=pd.cut(lat,[-90,35,38,90],labels=["south","central","north"])
g["date"]=d[valid]
counts=g.groupby(["region","date"],observed=True).size()
idx=pd.MultiIndex.from_product([["south","central","north"],pd.date_range("2000-01-01","2025-12-31")],names=["region","date"])
out=counts.reindex(idx,fill_value=0).rename("record_count").reset_index()
out["recorded_event"]=(out.record_count>0).astype(int)
assert out.record_count.sum()==len(g)
out.to_csv(a.output,index=False)
print(out.groupby("region").record_count.agg(["sum","size"]))
