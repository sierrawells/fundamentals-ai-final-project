#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Import: distance from each municipality to Mexico's borders
#
# Input: `input/mg_2020_integrado.zip`, `input/ne_10m_admin_0_countries.zip`,
# `hand/mg2020.yaml`, `hand/borders.yaml`
# Output: `output/6_import_border_distance.csv`

# ---- Imports ----

import hashlib
from pathlib import Path

import geopandas as gpd
import yaml
from shapely.geometry import box

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/

with open(TASK / "hand" / "mg2020.yaml") as f:
    mg_config = yaml.safe_load(f)
with open(TASK / "hand" / "borders.yaml") as f:
    borders_config = yaml.safe_load(f)

for config in (mg_config, borders_config):
    zip_path = TASK / "input" / config["zip_file"]
    assert hashlib.sha256(zip_path.read_bytes()).hexdigest() == config["sha256"], \
        f"{zip_path.name} differs from the one in hand/"

municipalities = gpd.read_file(
    f"/vsizip/{TASK / 'input' / mg_config['zip_file']}/{mg_config['municipalities_layer']}")
countries = gpd.read_file(
    f"/vsizip/{TASK / 'input' / borders_config['zip_file']}/{borders_config['layer']}",
    columns=["ADM0_A3", "NAME"])
print(f"{len(municipalities):,} municipalities, {len(countries)} countries")

# ---- Constants ----

US_BORDER = borders_config["us_border"]
SOUTH_BORDER = borders_config["south_border"]
CLIP_BOX = box(*borders_config["clip_box"])
METERS_PER_KM = 1000
OUTPUT_FILE = TASK / "output" / "6_import_border_distance.csv"

# ---- Functions ----

def neighbor_country(codes):
    """The countries' polygons near Mexico, merged into one shape, in INEGI's projection."""
    selected = countries[countries["ADM0_A3"].isin(codes)]
    assert len(selected) == len(codes), f"Missing countries: {codes}"
    near_mexico = selected.clip(CLIP_BOX)  # drop distant territories first
    return near_mexico.to_crs(municipalities.crs).union_all()


def distance_km(polygons, shape):
    """Shortest distance (km) from each polygon to a shape; 0 if they touch."""
    return polygons.distance(shape) / METERS_PER_KM

# ---- Distances ----

distances = municipalities[["CVEGEO", "NOMGEO"]].rename(columns={"CVEGEO": "cvegeo", "NOMGEO": "nom_mun"})
distances["dist_us_border_km"] = distance_km(municipalities.geometry, neighbor_country(US_BORDER))
distances["dist_south_border_km"] = distance_km(municipalities.geometry, neighbor_country(SOUTH_BORDER))

assert distances[["dist_us_border_km", "dist_south_border_km"]].notna().all().all()
print(distances.describe().round(1))

# Municipalities touching or within 5 km of each border (Natural Earth is simplified)
for column in ("dist_us_border_km", "dist_south_border_km"):
    near = distances[distances[column] < 5]
    print(f"{column}: {len(near)} municipalities within 5 km, e.g. {near['nom_mun'].head(6).tolist()}")

# ---- Write output ----

distances.to_csv(OUTPUT_FILE, index=False)
print(f"Wrote {len(distances):,} rows to {OUTPUT_FILE.relative_to(TASK)}")

# done.
