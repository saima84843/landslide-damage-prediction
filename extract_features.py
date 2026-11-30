"""Step 2-3: landslide / non-landslide points and their features from Google Earth Engine.
Output: cha_features.csv
"""
import time
from pathlib import Path

import ee
import numpy as np
import pandas as pd
from pyproj import Transformer

PROJECT = "landslide-cht"
RNG = np.random.default_rng(42)


def thin(xy, size=90):
    """Keep one landslide point per 90 m cell."""
    _, keep = np.unique(np.floor(xy / size), axis=0, return_index=True)
    return xy[np.sort(keep)]


def non_landslide_points(slides, count):
    """Random points 0.5-3 km from recorded landslides (not verified safe places)."""
    points = []
    while len(points) < count:
        centre = slides[RNG.integers(len(slides))]
        angle = RNG.uniform(0, 2 * np.pi)
        radius = np.sqrt(RNG.uniform(500 ** 2, 3000 ** 2))
        p = centre + radius * np.array([np.cos(angle), np.sin(angle)])
        if np.sqrt(((slides - p) ** 2).sum(axis=1)).min() >= 500:
            points.append(p)
    return np.array(points)


def make_points():
    inventory = pd.read_csv("data/cha_landslide_points.csv")
    slides = thin(inventory[["x_utm46n", "y_utm46n"]].to_numpy())
    others = non_landslide_points(slides, len(slides))
    xy = np.vstack([slides, others])
    df = pd.DataFrame(xy, columns=["x", "y"])
    df["landslide"] = [1] * len(slides) + [0] * len(others)
    to_latlon = Transformer.from_crs("EPSG:32646", "EPSG:4326", always_xy=True)
    df["lon"], df["lat"] = to_latlon.transform(df.x.to_numpy(), df.y.to_numpy())
    df.insert(0, "point_id", range(len(df)))
    return df


def landsat_indices():
    """NDVI, NDWI, NDBI from 1999-2000, before the first recorded landslide (2001)."""
    def clean(image):
        clear = image.select("QA_PIXEL").bitwiseAnd(0b11010).eq(0)  # cloud and shadow
        bands = image.select(["SR_B2", "SR_B3", "SR_B4", "SR_B5"],
                             ["green", "red", "nir", "swir"])
        return bands.multiply(0.0000275).add(-0.2).updateMask(clear)

    images = (ee.ImageCollection("LANDSAT/LT05/C02/T1_L2")
              .merge(ee.ImageCollection("LANDSAT/LE07/C02/T1_L2"))
              .filterBounds(ee.Geometry.Rectangle([91.3, 20.6, 92.8, 23.8]))
              .filterDate("1999-01-01", "2001-01-01")
              .map(clean)
              .median())
    return ee.Image.cat(
        images.normalizedDifference(["nir", "red"]).rename("ndvi"),
        images.normalizedDifference(["green", "nir"]).rename("ndwi"),
        images.normalizedDifference(["swir", "nir"]).rename("ndbi"))


def feature_image():
    dem = ee.Image("USGS/SRTMGL1_003")
    terrain = ee.Terrain.products(dem).select(["elevation", "slope", "aspect", "hillshade"])

    rain = (ee.ImageCollection("UCSB-CHG/CHIRPS/DAILY")
            .filterDate("2001-01-01", "2018-01-01")
            .select("precipitation"))
    rain_mean = rain.sum().divide(17).rename("rain_annual_mean")
    rain_max = rain.max().rename("rain_daily_max")

    landform = ee.Image("CSP/ERGo/1_0/Global/ALOS_landforms").select([0], ["landform"])
    mtpi = ee.Image("CSP/ERGo/1_0/Global/ALOS_mTPI").select([0], ["mtpi"])
    soil = (ee.Image("OpenLandMap/SOL/SOL_TEXTURE-CLASS_USDA-TT_M/v02")
            .select(["b0"], ["soil_texture"]))
    # Land cover only exists from mid-2015, so it is later than many landslides
    landcover = (ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1")
                 .filterBounds(ee.Geometry.Rectangle([91.3, 20.6, 92.8, 23.8]))
                 .filterDate("2015-07-01", "2017-01-01")
                 .select("label")
                 .mode()
                 .rename("landcover"))
    return ee.Image.cat(terrain, rain_mean, rain_max, landsat_indices(),
                        landform, mtpi, soil, landcover)


def fetch(part, image):
    """Sample one batch; if Earth Engine fails, split the batch and try again."""
    points = ee.FeatureCollection([
        ee.Feature(ee.Geometry.Point([r.lon, r.lat]), {"point_id": int(r.point_id)})
        for r in part.itertuples()])
    for attempt in range(1, 4):
        try:
            result = image.reduceRegions(collection=points, reducer=ee.Reducer.first(),
                                         scale=30, tileScale=4).getInfo()
            return [f["properties"] for f in result["features"]]
        except ee.EEException as error:
            print(f"  Earth Engine error: {error} (try {attempt})")
            if len(part) > 10:
                half = len(part) // 2
                return fetch(part.iloc[:half], image) + fetch(part.iloc[half:], image)
            time.sleep(20 * attempt)
    raise SystemExit("Still failing. Run the script again; finished batches are saved.")


def sample(df, image, size=50):
    """Each finished batch is saved in parts/, so a rerun continues where it stopped."""
    folder = Path("parts")
    folder.mkdir(exist_ok=True)
    tables = []
    for start in range(0, len(df), size):
        path = folder / f"batch_{start:04d}.csv"
        if not path.exists():
            rows = fetch(df.iloc[start:start + size], image)
            pd.DataFrame(rows).to_csv(path, index=False)
        tables.append(pd.read_csv(path))
        print(f"{min(start + size, len(df))} / {len(df)} points done", flush=True)
    return pd.concat(tables, ignore_index=True)


def main():
    ee.Initialize(project=PROJECT)
    df = make_points()
    values = sample(df, feature_image())
    out = df.merge(values, on="point_id", how="left")
    out.to_csv("data/cha_features.csv", index=False)
    print("\nSaved cha_features.csv")
    print("Rows:", len(out), out.landslide.value_counts().to_dict())
    print("Columns:", list(out.columns))
    print("\nMissing values:")
    print(out.isna().sum()[lambda s: s > 0])


if __name__ == "__main__":
    main()
