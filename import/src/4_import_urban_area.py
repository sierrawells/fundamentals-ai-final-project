#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Import: urban areas from INEGI's Marco Geoestadístico 2020
#
# Input: `input/mg_2020_integrado.zip` (257 MB), `hand/mg2020.yaml`
# Output:
# * `output/4_import_urban_area_municipalities.csv`: one row per municipality
#   with its area in km² and the coordinates of its centroid (center of mass
#   of its polygon), in km in the same projection, used to measure distances
#   between municipalities.
# * `output/4_import_urban_area_localities.csv`: one row per piece of a
#   locality inside a municipality, with the locality's code, `AMBITO` and the
#   piece's area in km².

# ---- Imports ----

import hashlib
from pathlib import Path

import geopandas as gpd
import yaml

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/

with open(TASK / "hand" / "mg2020.yaml") as f:
    mg_config = yaml.safe_load(f)

ZIP_PATH = TASK / "input" / mg_config["zip_file"]
zip_hash = hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest()
assert zip_hash == mg_config["sha256"], "The zip differs from the one in hand/mg2020.yaml"

municipalities_raw = gpd.read_file(f"/vsizip/{ZIP_PATH}/{mg_config['municipalities_layer']}")
localities_raw = gpd.read_file(f"/vsizip/{ZIP_PATH}/{mg_config['localities_layer']}")

print(f"{len(municipalities_raw):,} municipalities, {len(localities_raw):,} localities")
print(localities_raw["AMBITO"].value_counts())

# ---- Constants ----

EQUAL_AREA_CRS = mg_config["equal_area_crs"]
SQUARE_METERS_PER_KM2 = 1_000_000
MUNICIPALITIES_FILE = TASK / "output" / "4_import_urban_area_municipalities.csv"
LOCALITIES_FILE = TASK / "output" / "4_import_urban_area_localities.csv"

# ---- Functions ----

def area_km2(geodataframe):
    """Area of each polygon in km², measured in the equal-area projection."""
    return geodataframe.to_crs(EQUAL_AREA_CRS).area / SQUARE_METERS_PER_KM2


def locality_pieces(localities, municipalities):
    """Split each locality at municipal borders; one row per piece."""
    pieces = gpd.overlay(
        localities[["CVEGEO", "NOMGEO", "AMBITO", "geometry"]].rename(
            columns={"CVEGEO": "locality_cvegeo", "NOMGEO": "locality_name"}),
        municipalities[["CVEGEO", "geometry"]].rename(columns={"CVEGEO": "cvegeo"}),
        how="intersection",
        keep_geom_type=True,  # keep only polygons, not lines where borders touch
    )
    return pieces

# ---- Municipal areas and centroids ----

municipalities = municipalities_raw[["CVEGEO", "NOMGEO"]].rename(
    columns={"CVEGEO": "cvegeo", "NOMGEO": "nom_mun"})
municipalities["area_km2"] = area_km2(municipalities_raw)

# Centroids in the equal-area projection, in km
centroids = municipalities_raw.to_crs(EQUAL_AREA_CRS).centroid
municipalities["centroid_x_km"] = centroids.x / 1000
municipalities["centroid_y_km"] = centroids.y / 1000

assert municipalities["cvegeo"].is_unique and len(municipalities) == 2469
# Mexico's land area is about 1.96 million km²
print(f"Total area: {municipalities['area_km2'].sum():,.0f} km²")

# ---- Locality pieces by municipality ----

pieces = locality_pieces(localities_raw, municipalities_raw)
pieces["area_km2"] = area_km2(pieces)

# Pieces should add up to the localities' own areas (up to tiny slivers)
total_localities = area_km2(localities_raw).sum()
print(f"Localities: {total_localities:,.1f} km²; pieces: {pieces['area_km2'].sum():,.1f} km²")
assert abs(pieces["area_km2"].sum() - total_localities) / total_localities < 0.001

split = pieces.groupby("locality_cvegeo")["cvegeo"].nunique()
print(f"Localities split across two or more municipalities: {(split > 1).sum()}")
pieces = pieces.drop(columns="geometry")
print(pieces.head())

# ---- Write output ----

municipalities.to_csv(MUNICIPALITIES_FILE, index=False)
pieces.to_csv(LOCALITIES_FILE, index=False)
print(f"Wrote {len(municipalities):,} rows to {MUNICIPALITIES_FILE.relative_to(TASK)}")
print(f"Wrote {len(pieces):,} rows to {LOCALITIES_FILE.relative_to(TASK)}")

# done.
