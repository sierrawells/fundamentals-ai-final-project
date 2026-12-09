#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------

# Clean: municipal boundaries for maps
#
# Input: `input/7_import_boundaries.gpkg` (symlink to `import/output/`)
# Output: `output/7_clean_boundaries.gpkg`

# ---- Imports ----

from pathlib import Path

import geopandas as gpd

# ---- Read data ----

TASK = Path(__file__).resolve().parents[1]  # this script is in <task>/src/

boundaries = gpd.read_file(TASK / "input" / "7_import_boundaries.gpkg")

# ---- Constants ----

OUTPUT_FILE = TASK / "output" / "7_clean_boundaries.gpkg"

# ---- Check and rename ----

boundaries = boundaries.rename(columns={"CVEGEO": "cvegeo"})[["cvegeo", "geometry"]]

assert len(boundaries) == 2469 and boundaries["cvegeo"].is_unique
assert boundaries["cvegeo"].str.fullmatch(r"\d{5}").all()
assert boundaries.is_valid.all() and not boundaries.is_empty.any()
print(boundaries.crs.name)
print(boundaries.head())

# ---- Write output ----

OUTPUT_FILE.unlink(missing_ok=True)  # a GeoPackage can hold several layers: start from an empty file
boundaries.to_file(OUTPUT_FILE, driver="GPKG")
print(f"Wrote {len(boundaries):,} polygons to {OUTPUT_FILE.relative_to(TASK)}")

# done.
