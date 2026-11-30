"""Add terrain shape and river features to the same points in cha_features.csv.
Output: cha_features2.csv
"""
from pathlib import Path

import ee
import pandas as pd

from extract_features import PROJECT, fetch


def new_features():
    dem = ee.Image("USGS/SRTMGL1_003").select("elevation")
    slope = ee.Terrain.slope(dem)
    window = ee.Kernel.circle(150, "meters")  # 300 m wide

    slope_mean = slope.reduceNeighborhood(ee.Reducer.mean(), window).rename("slope_mean_300m")
    low_high = dem.reduceNeighborhood(ee.Reducer.minMax(), window)
    relief = (low_high.select("elevation_max")
              .subtract(low_high.select("elevation_min")).rename("relief_300m"))
    position = dem.subtract(dem.reduceNeighborhood(ee.Reducer.mean(), window)).rename("position_300m")
    curvature = dem.convolve(ee.Kernel.laplacian8()).rename("curvature")

    hydro = ee.Image("MERIT/Hydro/v1_0_1")
    area = hydro.select("upa")  # upstream area, km2
    hand = hydro.select(["hnd"], ["height_above_drainage"])
    tan_slope = slope.multiply(3.14159265 / 180).tan().max(0.001)
    wetness = area.multiply(1e6 / 90).divide(tan_slope).log().rename("wetness_index")
    river = area.gt(1).selfMask()  # streams draining more than 1 km2
    river_distance = (river.distance(ee.Kernel.euclidean(3000, "meters"))
                      .unmask(3000).rename("river_distance"))

    return ee.Image.cat(slope_mean, relief, position, curvature, hand, wetness, river_distance)


def main():
    ee.Initialize(project=PROJECT)
    df = pd.read_csv("data/cha_features.csv")
    image = new_features()
    folder = Path("parts2")
    folder.mkdir(exist_ok=True)
    tables = []
    for start in range(0, len(df), 50):
        path = folder / f"batch_{start:04d}.csv"
        if not path.exists():
            pd.DataFrame(fetch(df.iloc[start:start + 50], image)).to_csv(path, index=False)
        tables.append(pd.read_csv(path))
        print(f"{min(start + 50, len(df))} / {len(df)} points done", flush=True)
    out = df.merge(pd.concat(tables, ignore_index=True), on="point_id", how="left")
    out.to_csv("data/cha_features2.csv", index=False)
    print("\nSaved cha_features2.csv")
    print("Rows:", len(out), "Columns:", len(out.columns))
    print("\nMissing values:")
    print(out.isna().sum()[lambda s: s > 0])


if __name__ == "__main__":
    main()
