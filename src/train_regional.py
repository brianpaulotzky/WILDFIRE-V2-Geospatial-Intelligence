import pandas as pd
import numpy as np
import requests,time,json
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score,roc_auc_score,brier_score_loss
from pathlib import Path
d=pd.read_csv("artifacts/regional.csv",parse_dates=["date"])
results={}
for region,lat,lon in [("north",40.58,-122.39),("central",36.74,-119.79),("south",34.05,-118.24)]:
    for attempt in range(4):
        try:
            r=requests.get("https://archive-api.open-meteo.com/v1/archive",params=dict(latitude=lat,longitude=lon,start_date="1999-12-01",end_date="2025-12-31",daily="temperature_2m_max,precipitation_sum,wind_speed_10m_max",timezone="America/Los_Angeles",models="era5"),timeout=180)
            r.raise_for_status()
            w=pd.DataFrame(r.json()["daily"]).rename(columns={"time":"date"})
            w.date=pd.to_datetime(w.date)
            w=w.set_index("date").sort_index().asfreq("D")
            assert w.notna().all().all()
            break
        except Exception:
            if attempt==3: raise
            time.sleep(15*(attempt+1))
    f=d[d.region==region].set_index("date").sort_index()
    for c in w:
        for lag in [1,3,7]:
            f[f"{c}_{lag}"]=w[c].shift(1).rolling(lag).mean()
    f["sin"]=np.sin(2*np.pi*f.index.day_of_year/365.25)
    f["cos"]=np.cos(2*np.pi*f.index.day_of_year/365.25)
    assert f.notna().all().all()
    cols=[c for c in f if c not in ["region","record_count","recorded_event"]]
    tr=f.loc[:"2018"]; va=f.loc["2019":"2021"]; te=f.loc["2022":"2025"]
    results[region]={}
    for name,m,x in [("seasonal",make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)),["sin","cos"]),("weather_logistic",make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)),cols),("boosting",HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=15,random_state=42),cols)]:
        m.fit(tr[x],tr.recorded_event)
        results[region][name]={}
        for split,z in [("validation",va),("test",te)]:
            y=z.recorded_event
            p=m.predict_proba(z[x])[:,1]
            results[region][name][split]=dict(ap=average_precision_score(y,p),auc=roc_auc_score(y,p),brier=brier_score_loss(y,p),prevalence=float(y.mean()),n=len(y))
report={"target":"regional final-perimeter representative-point association, not ignition","weather":"one city per region, retrospective lagged ERA5","models":results}
Path("artifacts/regional_metrics.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
