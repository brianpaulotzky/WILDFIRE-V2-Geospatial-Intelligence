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

Weather adds modest discrimination beyond seasonality. Boosting leads on AP; logistic leads on Brier and ROC-AUC. AP is not accuracy. Curve coordinates are being generated in a subsequent run.

## Limitations and next steps
Perimeters are not ignition points; records are not necessarily unique incidents. Missing records do not establish absence. Audit found 408 invalid geometries and 5,384 alarm dates in 1899. Five-city mean weather is not statewide gridded coverage; reanalysis is retrospective and may not be available at prediction time. Regional modeling will use explicitly labeled perimeter-associated regions, not inferred ignition locations. Independent spatial validation and operational forecast evaluation remain pending.
