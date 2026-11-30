"""Add distance to the nearest road (OpenStreetMap) to cha_features2.csv.
Output: cha_features3.csv
"""
import http.client
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Transformer
from scipy.spatial import cKDTree

QUERY = """
[out:json][timeout:600];
way["highway"~"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential)(_link)?$"]
  (20.75,91.45,23.75,92.65);
out geom;
"""


SERVERS = ["https://overpass-api.de/api/interpreter",
           "https://overpass.kumi.systems/api/interpreter",
           "https://overpass.private.coffee/api/interpreter"]


def fetch_from_servers(rounds=3):
    """Public servers are often busy, so try each of them a few times."""
    body = urllib.parse.urlencode({"data": QUERY}).encode()
    for attempt in range(rounds):
        for url in SERVERS:
            print("Trying", url, flush=True)
            request = urllib.request.Request(
                url, data=body, headers={"User-Agent": "EDU-CSE466-landslide-student-project"})
            try:
                with urllib.request.urlopen(request, timeout=600) as response:
                    content = response.read()
                data = json.loads(content)
                if data.get("elements") and not data.get("remark"):
                    return content
                print("  incomplete answer", data.get("remark", ""))
            except (OSError, ValueError, http.client.HTTPException) as error:
                print("  failed:", error)
        time.sleep(30 * (attempt + 1))
    raise SystemExit("All servers are busy. Run the script again later.")


def download():
    path = Path("data/osm_roads.json")
    if not path.exists():
        print("Downloading roads from OpenStreetMap (a few minutes)...", flush=True)
        content = fetch_from_servers()
        path.write_bytes(content)
    return json.loads(path.read_bytes())["elements"]


def road_points(roads, step=20):
    """Points every 20 m along each road, in UTM metres (same system as x, y)."""
    to_utm = Transformer.from_crs("EPSG:4326", "EPSG:32646", always_xy=True)
    pieces = []
    for road in roads:
        line = road.get("geometry", [])
        if len(line) < 2:
            continue
        x, y = to_utm.transform([p["lon"] for p in line], [p["lat"] for p in line])
        xy = np.column_stack([x, y])
        for a, b in zip(xy[:-1], xy[1:]):
            n = int(np.linalg.norm(b - a) // step) + 2
            pieces.append(np.linspace(a, b, n))
    return np.vstack(pieces)


def main():
    df = pd.read_csv("data/cha_features2.csv")
    roads = download()
    print("Road segments:", len(roads))
    distance, _ = cKDTree(road_points(roads)).query(df[["x", "y"]].to_numpy())
    df["road_distance"] = distance.round(1)
    df.to_csv("data/cha_features3.csv", index=False)
    print("\nSaved cha_features3.csv")
    print(df.groupby("landslide").road_distance.describe().round(0).T)


if __name__ == "__main__":
    main()
