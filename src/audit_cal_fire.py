import argparse
import json
import geopandas as gpd
import pandas as pd

def audit(path):
    g = gpd.read_file(path)
    if g.crs is None:
        raise ValueError("Missing coordinate reference system")
    g.columns = [str(c).upper() if c != g.geometry.name else c for c in g.columns]
    date_col = next((c for c in ["ALARM_DATE","START_DATE","DISCOVERY_DATE"] if c in g), None)
    dates = pd.to_datetime(g[date_col], errors="coerce") if date_col else pd.Series(pd.NaT,index=g.index)
    return {"records":len(g),"crs":str(g.crs),"columns":list(g.columns),
            "geometry_types":g.geom_type.value_counts().to_dict(),
            "invalid_geometry":int((~g.geometry.is_valid).sum()),
            "date_field":date_col,"missing_dates":int(dates.isna().sum()),
            "dated_records_by_year":{str(k):int(v) for k,v in dates.dropna().dt.year.value_counts().sort_index().items()},
            "warning":"Perimeters are final burned areas, not ignition points. Do not label every intersecting cell as an ignition."}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("dataset")
    print(json.dumps(audit(p.parse_args().dataset),indent=2))
