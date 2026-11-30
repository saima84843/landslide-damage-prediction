"""Colour the area around the recorded landslides: one model score per grid square.
Run:  python make_area_map.py
Output: results/area_map.csv. Finished batches are saved, so a rerun continues where it stopped.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import ee
import joblib
import numpy as np
import pandas as pd
from pyproj import Transformer
from scipy.spatial import cKDTree

import extract_features
import extract_more
import extract_roads
from evaluate import risk_level
from prepare import add_aspect, columns, usable

SPACING = 500   # metres between square centres
REACH = 3000    # the model was trained within 3 km of recorded landslides
BATCH = 50
WORKERS = 4     # batches requested at the same time


def grid(slides, spacing=SPACING, reach=REACH):
    """Square centres (UTM 46N) no farther than `reach` from a recorded landslide."""
    low = (slides.min(axis=0) - reach) // spacing * spacing + spacing / 2
    high = slides.max(axis=0) + reach
    x, y = np.meshgrid(np.arange(low[0], high[0], spacing), np.arange(low[1], high[1], spacing))
    xy = np.column_stack([x.ravel(), y.ravel()])
    distance, _ = cKDTree(slides).query(xy)
    df = pd.DataFrame(xy[distance <= reach], columns=["x", "y"])
    to_latlon = Transformer.from_crs("EPSG:32646", "EPSG:4326", always_xy=True)
    df["lon"], df["lat"] = to_latlon.transform(df.x.to_numpy(), df.y.to_numpy())
    df.insert(0, "point_id", range(len(df)))
    return df


def one_batch(part, images, path):
    table = part[["point_id"]]
    for image in images:
        values = pd.DataFrame(extract_features.fetch(part, image))
        table = table.merge(values, on="point_id", how="left")
    table.to_csv(path, index=False)


def collect(df):
    folder = Path(f"parts_map_{SPACING}")
    folder.mkdir(exist_ok=True)
    jobs = [(df.iloc[i:i + BATCH], folder / f"batch_{i:06d}.csv") for i in range(0, len(df), BATCH)]
    missing = [job for job in jobs if not job[1].exists()]
    print(f"{len(jobs) - len(missing)} of {len(jobs)} batches already saved", flush=True)
    if missing:
        ee.Initialize(project=extract_features.PROJECT)
        images = (extract_features.feature_image(), extract_more.new_features())
        with ThreadPoolExecutor(WORKERS) as pool:
            running = [pool.submit(one_batch, part, images, path) for part, path in missing]
            try:
                for done, job in enumerate(as_completed(running), 1):
                    job.result()
                    print(f"{len(jobs) - len(missing) + done} / {len(jobs)} batches done", flush=True)
            except BaseException:
                pool.shutdown(cancel_futures=True)
                raise
    return pd.concat([pd.read_csv(path) for _, path in jobs], ignore_index=True)


def main():
    if not Path("model.joblib").exists():
        raise SystemExit("model.joblib not found. Run first: python select_model.py")
    slides = pd.read_csv("data/cha_landslide_points.csv")[["x_utm46n", "y_utm46n"]].to_numpy()
    df = grid(slides)
    print("Squares:", len(df))
    table = df.merge(collect(df), on="point_id", how="left")
    for name in ["elevation", "slope", "aspect", "hillshade", "rain_annual_mean",
                 "rain_daily_max", "ndvi", "ndwi", "ndbi", "mtpi", "slope_mean_300m",
                 "relief_300m", "position_300m", "curvature", "height_above_drainage",
                 "wetness_index", "river_distance", "landform", "soil_texture", "landcover"]:
        if name not in table:
            table[name] = np.nan
    roads = cKDTree(extract_roads.road_points(extract_roads.download()))
    table["road_distance"] = roads.query(table[["x", "y"]].to_numpy())[0]
    table = add_aspect(table[usable(table)])
    table["score"] = joblib.load("model.joblib").predict_proba(table[columns()])[:, 1]
    table["level"] = table.score.map(risk_level)
    Path("results").mkdir(exist_ok=True)
    table[["x", "y", "lat", "lon", "score", "level"]].to_csv("results/area_map.csv", index=False)
    print("\nSaved results/area_map.csv")
    print("Squares with data:", len(table), "(water and empty squares removed)")
    print(table.level.value_counts().to_dict())


if __name__ == "__main__":
    main()
