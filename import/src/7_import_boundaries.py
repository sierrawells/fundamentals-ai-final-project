#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Import: municipal boundaries for maps
#
# Input: `input/mg_2020_integrado.zip`, `hand/mg2020.yaml`
# Output: `output/7_import_boundaries.gpkg` (INEGI's Lambert conformal projection, meters)

# ---- Imports ----

import hashlib
from pathlib import Path

import geopandas as gpd
import shapely
import yaml

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/

with open(TASK / "hand" / "mg2020.yaml") as f:
    mg_config = yaml.safe_load(f)

ZIP_PATH = TASK / "input" / mg_config["zip_file"]
zip_hash = hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest()
assert zip_hash == mg_config["sha256"], "The zip differs from the one in hand/mg2020.yaml"

municipalities = gpd.read_file(f"/vsizip/{ZIP_PATH}/{mg_config['municipalities_layer']}")
print(f"{len(municipalities):,} municipalities")

# ---- Constants ----

TOLERANCE_M = mg_config["boundaries_simplify_tolerance_m"]
OUTPUT_FILE = TASK / "output" / "7_import_boundaries.gpkg"

# ---- Simplify the polygons ----

boundaries = municipalities[["CVEGEO", "geometry"]].copy()
boundaries["geometry"] = shapely.coverage_simplify(boundaries.geometry.values, tolerance=TOLERANCE_M)

assert len(boundaries) == len(municipalities)
assert boundaries.is_valid.all() and not boundaries.is_empty.any()
vertices_before = shapely.get_num_coordinates(municipalities.geometry.values).sum()
vertices_after = shapely.get_num_coordinates(boundaries.geometry.values).sum()
print(f"Vertices: {vertices_before:,} -> {vertices_after:,}")

# ---- Write output ----

OUTPUT_FILE.unlink(missing_ok=True)  # a GeoPackage can hold several layers: start from an empty file
boundaries.to_file(OUTPUT_FILE, driver="GPKG")
print(f"Wrote {len(boundaries):,} polygons to {OUTPUT_FILE.relative_to(TASK)}")

# done.
