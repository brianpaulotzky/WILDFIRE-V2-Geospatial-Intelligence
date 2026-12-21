# WILDFIRE V2 — Geospatial Intelligence

Research portfolio project for predicting next-day wildfire occurrence on a spatial grid in California. Not an operational emergency warning system.

## Roadmap

- [x] Define target and evaluation plan
- [ ] Acquire and audit historical fire and weather data
- [ ] Build spatial-temporal features
- [ ] Train baseline and challenger models
- [ ] Evaluate on held-out years and geographic blocks
- [ ] Publish risk maps, metrics and interactive dashboard

Candidate sources: NASA FIRMS active fire detections, NOAA weather and USGS terrain. Verify access, coverage and licenses before use. Satellite detections are imperfect proxies for fire occurrence; absence of detection is not proof of absence. Use only features available before the prediction cutoff. Compare logistic regression and tree-based models against seasonal prevalence; report average precision, ROC-AUC, calibration and recall at a fixed alert budget. No results claimed until measured.

## Verified acquisition progress

The Sacramento ERA5 weather smoke test passed: 31 daily observations for August 2020, with nonmissing maximum temperature. [Workflow evidence](https://github.com/brianpaulotzky/WILDFIRE-V2-Geospatial-Intelligence/actions/runs/50868573871). This is a single-location test, not statewide coverage. Fire data acquisition remains pending. GitHub Pages deployment failed at configure-pages; repository Pages settings require verification.
