"""Load the data and prepare the model inputs."""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

DATA = "data/cha_features3.csv"
TARGET = "landslide"
NUMBER = ["elevation", "slope", "aspect_sin", "aspect_cos", "hillshade",
          "rain_annual_mean", "rain_daily_max", "ndvi", "ndwi", "ndbi", "mtpi",
          "slope_mean_300m", "relief_300m", "position_300m", "curvature",
          "height_above_drainage", "wetness_index", "river_distance"]
ROAD = ["road_distance"]
CATEGORY = ["landform", "soil_texture"]


def add_aspect(df):
    """Aspect is a compass angle, so use its sine and cosine."""
    df = df.copy()
    df["aspect_sin"] = np.sin(np.radians(df["aspect"]))
    df["aspect_cos"] = np.cos(np.radians(df["aspect"]))
    return df


def usable(df):
    """False for water and places without map data."""
    return ~((df["landcover"] == 0) | df["soil_texture"].isna() | df["mtpi"].isna())


def load_data():
    df = pd.read_csv(DATA)
    return add_aspect(df[usable(df)].reset_index(drop=True))


def blocks(df):
    """5 km squares. A square is never in both training and testing."""
    return (df.x // 5000).astype(int).astype(str) + "_" + (df.y // 5000).astype(int).astype(str)


def columns(road=True):
    return NUMBER + (ROAD if road else []) + CATEGORY


def preprocessor(road=True):
    category = Pipeline([("fill", SimpleImputer(strategy="most_frequent")),
                         ("onehot", OneHotEncoder(handle_unknown="ignore"))])
    return ColumnTransformer([
        ("number", SimpleImputer(strategy="median"), NUMBER + (ROAD if road else [])),
        ("category", category, CATEGORY)])
