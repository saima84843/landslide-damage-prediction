# Landslide Susceptibility Mapping of Chittagong Hilly Areas using Machine Learning

CSE-466 Python Based Project, East Delta University.

The model scores how susceptible a place is to landslides and shows it as Low, Medium or High.

## Dataset
- Landslide points: Rabby and Li inventory (Data 2020, 5, 4; doi 10.3390/data5010004; CC BY), 730 records, 2001-2017.
- Points are thinned to one per 90 m. The same number of non-landslide points is drawn randomly
  0.5-3 km from landslides. They are places without a record, not verified safe places.
- After removing water and places without map data: 1138 points (595 landslide, 543 other).

| Features | Source |
|---|---|
| Elevation, slope, aspect, hillshade, curvature, relief | SRTM 30 m |
| Landform, mTPI | ALOS (Earth Engine) |
| Annual and daily maximum rainfall, 2001-2017 | CHIRPS |
| NDVI, NDWI, NDBI, 1999-2000 | Landsat 5 and 7 |
| Soil texture | OpenLandMap |
| Height above drainage, wetness index, river distance | MERIT Hydro |
| Road distance (current roads) | OpenStreetMap contributors |

## Results (average of 10 repeats of 5-fold testing; Random Forest unless stated)

| Model | Test | Accuracy | Precision | Recall | F1 | AUC |
|---|---|---|---|---|---|---|
| Random Forest, with road distance | Spatial blocks | 0.799 | 0.822 | 0.787 | 0.802 | 0.882 |
| Random Forest, without road distance | Spatial blocks | 0.731 | 0.748 | 0.733 | 0.739 | 0.810 |
| Decision Tree, with road distance | Spatial blocks | 0.741 | 0.772 | 0.718 | 0.742 | 0.811 |
| Random Forest, with road distance | Random (for comparison) | 0.827 | 0.824 | 0.850 | 0.837 | 0.904 |

All eight combinations are in `results/metrics.csv`. Simple comparisons (`baselines.py`, spatial blocks):
always guessing the larger class 0.523 accuracy, road distance alone 0.615, Logistic Regression 0.665.
Scores of all points together (unseen blocks, threshold 0.5) are in `results/pooled_metrics.csv`,
and the confusion matrix is `results/confusion_matrix.png`.

Graphs for the report are in `results/figures/`; `results/sample_records.csv` and
`results/dataset_summary.csv` describe the data.

- Area map: `python make_area_map.py` colours 500 m squares within 3 km of recorded landslides
  (one sample per square; a prototype whose accuracy has not been measured).
- "Why this risk": plain sentences about slope, road, plants and stream height (descriptive only).
- Report download: a Bangla or English HTML page that can be printed or saved as PDF.
- Emergency numbers (Bangladesh): 999, 16163, 1090, 333.

## Limitations
- Landslides are much closer to roads (median 57 m) than the other points (306 m). Road cutting
  can cause landslides, but records may also have been collected near roads. The share of each
  effect is unknown.
- Roads are from today, so some are newer than the landslides.
- Non-landslide points and results apply near recorded landslides (within 3 km).
- It does not predict when a landslide will happen.
- Feature sets were chosen after comparing test results, so scores may be slightly optimistic.

## Dashboard
- English and Bangla
- Choose a place by name, map click or coordinates
- Low / Medium / High alert, with a comparison to typical values in the data
- Rain forecast compared with 100 mm in 3 h, 200 mm in 24 h and 350 mm in 72 h, the amounts
  [used by the Geological Survey of Bangladesh](https://dialogue.earth/en/climate/sms-landslide-warning-system-saves-lives-in-bangladesh/).
  The forecast alert has not been validated and is not an official warning.
- Services: [Open-Meteo.com](https://open-meteo.com/) weather data (CC BY 4.0, non-commercial use) and
  OpenStreetMap Nominatim search ([usage policy](https://operations.osmfoundation.org/policies/nominatim/)).

## How to Run
```
python -m pip install -r requirements.txt
python select_model.py
python -m streamlit run app.py
```
To rebuild the results and graphs for the report (a few minutes each):
```
python select_model.py
python baselines.py
python make_figures.py
```
"Check a location" needs internet and Google Earth Engine access
(`python -c "import ee; ee.Authenticate()"`; set `PROJECT` in `extract_features.py`).

To rebuild the data (optional): `extract_features.py`, `extract_more.py`, `extract_roads.py`, in that order.
Delete the `parts` and `parts2` folders first for a fresh download.

## Team
- Saima Ajim (233032112): data and model
- Kazi Elin Sanjida (233015912): dashboard and documents
