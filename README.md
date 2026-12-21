# Landslide Susceptibility Mapping of Chittagong Hilly Areas using Machine Learning

CSE-466 Python Based Project, East Delta University (Section 05).

A Random Forest model scores how similar a place in the Chittagong hilly areas is to places where
landslides have been recorded, and a web application shows the score as **Low**, **Medium** or **High**
with plain-language reasons, a rain forecast warning and a printable report.

The score compares places. It is not the probability that a landslide will happen and it does not say when one will happen.

![Bangla interface](docs/screenshots/interface_bn_high.jpg)

## Contents
1. [Screenshots](#screenshots)
2. [Technologies](#technologies)
3. [Dataset](#dataset)
4. [Results](#results)
5. [Limitations](#limitations)
6. [Setup](#setup)
7. [How to use the application](#how-to-use-the-application)
8. [Folder structure](#folder-structure)
9. [Team](#team)

## Screenshots

| English, Medium place | English, Low place |
|---|---|
| ![Medium](docs/screenshots/interface_en_medium.jpg) | ![Low](docs/screenshots/interface_en_low.jpg) |

| Comparison with typical values | Downloaded report |
|---|---|
| ![Comparison](docs/screenshots/comparison_table.jpg) | ![Report](docs/screenshots/downloaded_report.jpg) |

| Area map (500 m squares) | Study points by level |
|---|---|
| ![Area map](docs/screenshots/area_map.jpg) | ![Study points](docs/screenshots/study_points.jpg) |

## Technologies
- **Language and tools:** Python, Git and GitHub, VS Code
- **Machine learning and data:** pandas, NumPy, scikit-learn (Decision Tree, Random Forest, Logistic Regression), SciPy, pyproj, matplotlib, joblib
- **Application:** Streamlit, folium and streamlit-folium (place picker map), pydeck (area map)
- **Data sources:** Google Earth Engine (SRTM, ALOS, CHIRPS, Landsat, OpenLandMap, MERIT Hydro, Dynamic World), OpenStreetMap (roads, Nominatim search)
- **Weather:** [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0, non-commercial use)

## Dataset
- Landslide points: Rabby and Li inventory (Data 2020, 5, 4; doi 10.3390/data5010004; CC BY), 730 records, 2001-2017.
- Points are thinned to one per 90 m. The same number of non-landslide points is drawn randomly
  0.5-3 km from landslides. They are places without a record, not verified safe places.
- After removing water and places without map data: **1138 points (595 landslide, 543 other)**, 20 factors
  (21 model columns).

| Features | Source |
|---|---|
| Elevation, slope, aspect, hillshade, curvature, relief | SRTM 30 m |
| Landform, mTPI | ALOS (Earth Engine) |
| Annual and daily maximum rainfall, 2001-2017 | CHIRPS |
| NDVI, NDWI, NDBI, 1999-2000 | Landsat 5 and 7 |
| Soil texture | OpenLandMap |
| Height above drainage, wetness index, river distance | MERIT Hydro |
| Road distance (current roads) | OpenStreetMap contributors |

## Results
Average of 10 repeats of 5-fold testing, Random Forest unless stated. In the spatial test, whole 5 km blocks are unseen during training.

| Model | Test | Accuracy | Precision | Recall | F1 | AUC |
|---|---|---|---|---|---|---|
| Random Forest, with road distance | Spatial blocks | 0.799 | 0.822 | 0.787 | 0.802 | 0.882 |
| Random Forest, without road distance | Spatial blocks | 0.731 | 0.748 | 0.733 | 0.739 | 0.810 |
| Decision Tree, with road distance | Spatial blocks | 0.741 | 0.772 | 0.718 | 0.742 | 0.811 |
| Random Forest, with road distance | Random (for comparison) | 0.827 | 0.824 | 0.850 | 0.837 | 0.904 |

All eight combinations are in `results/metrics.csv`. Simple comparisons (`baselines.py`, spatial blocks):
always guessing the larger class 0.523 accuracy, road distance alone 0.615, Logistic Regression 0.665.
Scores of all points together (unseen blocks, threshold 0.5) are in `results/pooled_metrics.csv`.

| Confusion matrix | Top features | Low / Medium / High |
|---|---|---|
| ![Confusion matrix](results/confusion_matrix.png) | ![Feature importance](results/figures/feature_importance.png) | ![Levels](results/figures/levels.png) |

More graphs are in `results/figures/`. `results/sample_records.csv` and `results/dataset_summary.csv` describe the data.

## Limitations
- Landslides are much closer to roads (median 57 m) than the other points (306 m). Road cutting
  can cause landslides, but records may also have been collected near roads. The share of each
  effect is unknown.
- Roads are from today, so some are newer than the landslides.
- Non-landslide points and results apply near recorded landslides (within 3 km).
- It does not predict when a landslide will happen.
- Feature sets were chosen after comparing test results, so scores may be slightly optimistic.
- The area map is a prototype (one sample per square) and its accuracy has not been measured.
- The rain warning uses amounts [reported for the Geological Survey of Bangladesh](https://dialogue.earth/en/climate/sms-landslide-warning-system-saves-lives-in-bangladesh/).
  It has not been validated and is not an official warning.

## Setup
1. Install Python 3.10 or newer.
2. Download the project and open a terminal in its folder:
   ```
   git clone https://github.com/saima84843/landslide-susceptibility-chittagong.git
   cd landslide-susceptibility-chittagong
   ```
3. Install the packages and build the model (a few minutes):
   ```
   python -m pip install -r requirements.txt
   python select_model.py
   ```
4. Start the application:
   ```
   python -m streamlit run app.py
   ```
   It opens at `http://localhost:8501`. Press `Ctrl + C` in the terminal to stop it.

"Check a location" needs internet and Google Earth Engine access
(`python -c "import ee; ee.Authenticate()"`; set `PROJECT` in `extract_features.py`).
The Risk map tab works without it.

To rebuild the results and graphs for the report (a few minutes each):
```
python select_model.py
python baselines.py
python make_figures.py
```
To rebuild the area map: `python make_area_map.py`.
To rebuild the data (optional): `extract_features.py`, `extract_more.py`, `extract_roads.py`, in that order.
Delete the `parts` and `parts2` folders first for a fresh download.

## How to use the application
1. Choose the language (English or Bangla) at the top right.
2. On **Check a location**, choose a place in one of four ways: type a name and press Search,
   click on the map, pick an example, or type the latitude and longitude.
3. Press **Check this place** and wait a few seconds while the place's features are collected.
4. Read the **Result**: the level (Low, Medium or High), advice, the model score on its scale and
   "Why this risk?" in simple words.
5. Look at the **Rain forecast** and, if you want, open **About this place** to compare the place with typical landslide and non-landslide points.
6. Press **Download report** to get a page that can be printed or saved as PDF. Emergency numbers
   for Bangladesh (999, 16163, 1090, 333) are shown on the right.
7. Open the **Risk map** tab for the area map (500 m squares) or the tested study points, and the
   **About** tab for what the application can and cannot claim.

## Folder structure
```
.
├── app.py                 Streamlit application
├── text.py                English and Bangla texts
├── location.py            collects the features of a chosen place (Earth Engine, OpenStreetMap)
├── services.py            place search and rain forecast
├── explain.py             plain-language reasons
├── report.py              downloadable report
├── area.py                area map drawing
├── prepare.py             loads and cleans the data, selects the model columns
├── evaluate.py            spatial block testing and metrics
├── train_dt.py            Decision Tree
├── train_rf.py            Random Forest
├── select_model.py        compares the models, saves model.joblib and results/
├── baselines.py           simple baselines and the learning curve
├── make_figures.py        graphs and tables for the report
├── make_area_map.py       builds results/area_map.csv
├── extract_features.py    feature extraction from Earth Engine (part 1)
├── extract_more.py        feature extraction from Earth Engine (part 2)
├── extract_roads.py       road distance from OpenStreetMap
├── requirements.txt
├── data/                  landslide points and the feature table
├── results/               metrics, tables, area map and figures/
├── docs/                  flowchart and screenshots
└── .streamlit/            Streamlit settings
```
`model.joblib`, `parts*` and `data/osm_roads.json` are made locally and are not stored in Git.

## Services used
[Open-Meteo.com](https://open-meteo.com/) weather data (CC BY 4.0, non-commercial use) and
OpenStreetMap Nominatim search ([usage policy](https://operations.osmfoundation.org/policies/nominatim/)).

## Team
- Saima Ajim (233032112): data and model
- Kazi Elin Sanjida (233015912): dashboard and documents
