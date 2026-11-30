"""Collect the model inputs for one place."""
import ee
import numpy as np
import pandas as pd
from pyproj import Transformer
from scipy.spatial import cKDTree

import extract_features
import extract_more
import extract_roads
from prepare import add_aspect

TO_UTM = Transformer.from_crs("EPSG:4326", "EPSG:32646", always_xy=True)


def road_tree():
    return cKDTree(extract_roads.road_points(extract_roads.download()))


def landslide_tree():
    slides = pd.read_csv("data/cha_landslide_points.csv")
    return cKDTree(slides[["x_utm46n", "y_utm46n"]].to_numpy())


def location_features(lat, lon, roads, slides):
    """Returns (one-row table, distance in metres to the nearest recorded landslide)."""
    ee.Initialize(project=extract_features.PROJECT)
    point = pd.DataFrame([{"point_id": 0, "lat": lat, "lon": lon}])
    values = {}
    # Sampled the same way as the training data
    for image in (extract_features.feature_image(), extract_more.new_features()):
        values.update(extract_features.fetch(point, image)[0])
    x, y = TO_UTM.transform(lon, lat)
    values["road_distance"] = float(roads.query([x, y])[0])
    row = pd.DataFrame([values])
    for name in ["elevation", "slope", "aspect", "landcover", "soil_texture", "mtpi"]:
        if name not in row:
            row[name] = np.nan
    return add_aspect(row), float(slides.query([x, y])[0])
