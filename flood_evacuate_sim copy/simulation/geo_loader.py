# import json
# from pathlib import Path

# DATA_DIR = Path(__file__).parent / "data"

# def load_geojson(filename):
#     path = DATA_DIR / filename
#     with open(path, "r", encoding="utf-8") as f:
#         return json.load(f)

# def load_all_geojson():
#     return {
#         "boundary": load_geojson("boundary.geojson"),
#         "buildings": load_geojson("buildings.geojson"),
#         "culvert": load_geojson("culvert.geojson"),
#         "evac": load_geojson("evac.geojson"),
#         "highway": load_geojson("highway.geojson"),
#         "waterway": load_geojson("waterway.geojson")
#     }
import json

def load_geojson(path):
    with open(path, "r") as f:
        return json.load(f)

def extract_coords(geojson):
    coords = []
    for feature in geojson["features"]:
        geom = feature["geometry"]
        if geom["type"] == "Point":
            coords.append(tuple(geom["coordinates"]))
        elif geom["type"] in ["LineString", "MultiLineString"]:
            if geom["type"] == "LineString":
                coords.extend([tuple(c) for c in geom["coordinates"]])
            else:
                for line in geom["coordinates"]:
                    coords.extend([tuple(c) for c in line])
    return coords
