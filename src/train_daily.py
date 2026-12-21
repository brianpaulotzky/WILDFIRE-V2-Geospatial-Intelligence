import pandas as pd
import numpy as np
import requests, time, json
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score, roc_auc_score, brier_score_loss, roc_curve, precision_recall_curve
from pathlib import Path

d=pd.read_csv("artifacts/daily.csv",parse_dates=["date"]).set_index("date")
weather=[]
for lat,lon in [(40.58,-122.39),(38.58,-121.49),(36.74,-119.79),(34.05,-118.24),(32.72,-117.16)]:
    params=dict(latitude=lat,longitude=lon,start_date="1999-12-01",end_date="2025-12-31",daily="temperature_2m_max,precipitation_sum,wind_speed_10m_max",timezone="America/Los_Angeles",models="era5")
    for attempt in range(4):
        try:
            r=requests.get("https://archive-api.open-meteo.com/v1/archive",params=params,timeout=180)
            r.raise_for_status()
            w=pd.DataFrame(r.json()["daily"]).rename(columns={"time":"date"})
            w["date"]=pd.to_datetime(w.date)
            weather.append(w.set_index("date"))
            break
        except Exception:
            if attempt==3: raise
            time.sleep(15*(attempt+1))
w=pd.concat(weather,keys=range(len(weather))).groupby(level=1).mean()
assert w.notna().all().all()
# Prior-day retrospective weather, not archived operational forecasts.
for col in w:
    for lag in [1,3,7]:
        d[f"{col}_{lag}"]=w[col].shift(1).rolling(lag).mean()
d["sin"]=np.sin(2*np.pi*d.index.dayofyear/365.25)
d["cos"]=np.cos(2*np.pi*d.index.dayofyear/365.25)
d=d.dropna()
features=[c for c in d if c not in ["record_count","recorded_event"]]
train=d.loc[:"2018"]; val=d.loc["2019":"2021"]; test=d.loc["2022":"2025"]
y="recorded_event"
results={}
curves={}
for name,model,cols in [
("seasonal_logistic",make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)),["sin","cos"]),
("weather_logistic",make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)),features),
("weather_boosting",HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=15,random_state=42),features)]:
    t=time.perf_counter()
    model.fit(train[cols],train[y])
    out={"fit_seconds":time.perf_counter()-t}
    for split,frame in [("validation",val),("test",test)]:
        p=model.predict_proba(frame[cols])[:,1]
        out[split]={"ap":average_precision_score(frame[y],p),"roc_auc":roc_auc_score(frame[y],p),"brier":brier_score_loss(frame[y],p),"prevalence":float(frame[y].mean()),"n":len(frame)}
        if split=="test":
            fpr,tpr,_=roc_curve(frame[y],p)
            precision,recall,_=precision_recall_curve(frame[y],p)
            curves[name]={"fpr":fpr.tolist(),"tpr":tpr.tolist(),"precision":precision.tolist(),"recall":recall.tolist()}
    results[name]=out
report={"target":"statewide day with retained perimeter alarm record","weather":"five-city mean, lagged ERA5 reanalysis, not operational forecast","models":results}
Path("artifacts/metrics.json").write_text(json.dumps(report,indent=2))
Path("artifacts/curves.json").write_text(json.dumps(curves))
d.to_csv("artifacts/features.csv")
print(json.dumps(report,indent=2))
