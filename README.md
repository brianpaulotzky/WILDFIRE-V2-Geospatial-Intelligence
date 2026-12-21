# WILDFIRE V2 — Geospatial Intelligence

**[Live dashboard](https://brianpaulotzky.github.io/WILDFIRE-V2-Geospatial-Intelligence/)**

Retrospective next-day statewide recorded wildfire perimeter alarm-day classification using CAL FIRE and lagged ERA5 weather. Not an operational warning system.

## Verified benchmark
[Successful run and downloadable artifacts](https://github.com/brianpaulotzky/WILDFIRE-V2-Geospatial-Intelligence/actions/runs/50870437063)

23,334 source perimeter records; 8,838 retained records, 9,497 days, 3,831 positive days, eight metadata duplicates retained. Train 2000–2018; validation 2019–2021; test 2022–2025 (1,461 days, prevalence 0.4531).

| Model | Test ROC-AUC | Average precision | Brier |
|---|---:|---:|---:|
| Seasonal logistic | .8479 | .7901 | .1604 |
| Weather logistic | .8588 | .7981 | .1546 |
| Gradient boosting | .8565 | .8119 | .1583 |

Weather adds modest discrimination beyond seasonality. Boosting leads on AP; logistic leads on Brier and ROC-AUC. AP is not accuracy. Measured curve generation passed: [run](https://github.com/brianpaulotzky/WILDFIRE-V2-Geospatial-Intelligence/actions/runs/50884565167) · [curve artifact](https://github.com/brianpaulotzky/WILDFIRE-V2-Geospatial-Intelligence/actions/runs/50884565167/artifacts/17473913055). Pages publication is configured to validate and include these coordinates.

## Limitations and next steps
Perimeters are not ignition points; records are not necessarily unique incidents. Missing records do not establish absence. Audit found 408 invalid geometries and 5,384 alarm dates in 1899. Five-city mean weather is not statewide gridded coverage; reanalysis is retrospective and may not be available at prediction time. Regional modeling will use explicitly labeled perimeter-associated regions, not inferred ignition locations. Independent spatial validation and operational forecast evaluation remain pending.

## Regional benchmark
[Successful regional run](https://github.com/brianpaulotzky/WILDFIRE-V2-Geospatial-Intelligence/actions/runs/50884722676). 28,491 region-days and 8,463 retained records (north 3,297; central 2,836; south 2,330). Invalid geometries excluded. Each region has 1,461 test days.

| Region | Model | ROC-AUC | AP | Brier |
|---|---|---:|---:|---:|
| North | Seasonal | 0.8308 | 0.4790 | 0.1279 |
| North | Weather logistic | 0.8485 | 0.5553 | 0.1217 |
| North | Boosting | 0.8285 | 0.5421 | 0.1261 |
| Central | Seasonal | 0.8247 | 0.5976 | 0.1735 |
| Central | Weather logistic | 0.8255 | 0.5783 | 0.1698 |
| Central | Boosting | 0.8197 | 0.5805 | 0.1719 |
| South | Seasonal | 0.7328 | 0.3529 | 0.1396 |
| South | Weather logistic | 0.7620 | 0.3863 | 0.1363 |
| South | Boosting | 0.7591 | 0.3791 | 0.1375 |

Weather logistic improves ROC-AUC and Brier over seasonal baseline in all three regions; central AP declines. Region assignment uses final perimeter representative points and latitude bands (35 and 38 degrees), not ignition coordinates. One weather city per region; no independent geographic transfer test. Historical regional event prevalence is not current risk.
