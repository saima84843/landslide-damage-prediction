"""Draw the square grid made by make_area_map.py."""
import pandas as pd
import pydeck as pdk
from pyproj import Transformer

from make_area_map import SPACING

COLOURS = {"High": [215, 48, 31, 170], "Medium": [242, 194, 0, 150], "Low": [46, 157, 79, 130]}


def squares(table):
    """Adds the four corners (longitude, latitude) and a colour to every square."""
    to_latlon = Transformer.from_crs("EPSG:32646", "EPSG:4326", always_xy=True)
    half = SPACING / 2
    corners = []
    for dx, dy in [(-half, -half), (half, -half), (half, half), (-half, half)]:
        lon, lat = to_latlon.transform(table.x.to_numpy() + dx, table.y.to_numpy() + dy)
        corners.append(list(zip(lon.round(6).tolist(), lat.round(6).tolist())))
    return pd.DataFrame({
        "polygon": [[list(point) for point in square] for square in zip(*corners)],
        "colour": [COLOURS[level] for level in table.level],
        "level": table.level.to_numpy(),
        "percent": (table.score * 100).round().astype(int).to_numpy()})


def deck(shapes, names, score_word):
    shapes = shapes.assign(name=shapes.level.map(names))
    layer = pdk.Layer("PolygonLayer", shapes, get_polygon="polygon", get_fill_color="colour",
                      stroked=False, pickable=True)
    corners = [point for square in shapes.polygon for point in square]
    lons, lats = zip(*corners) if corners else ((92.05,), (22.2,))
    view = pdk.ViewState(latitude=(min(lats) + max(lats)) / 2,
                         longitude=(min(lons) + max(lons)) / 2, zoom=7.2)
    return pdk.Deck(layers=[layer], initial_view_state=view, map_style=None,
                    tooltip={"text": "{name}\n" + score_word + ": {percent}%"})
