#
# Authors:     SW
# Maintainers: SW
# Copyright:   2026, Sierra Wells, MIT License
# ===============================================
# Task: clean
# Targets are listed from the last step to the first.
# Each target depends on its script (first, so $< runs it), the hand/ files
# it reads, and the input/ files (or earlier outputs) it reads.

PYTHON ?= python3

.PHONY: all \
	clean

all: output/9_clean_disappearances.csv \
	output/8_clean_seizures.csv \
	output/7_clean_boundaries.gpkg \
	output/6_clean_border_distance.csv \
	output/5_clean_neighbors.csv \
	output/4_clean_urban_area.csv \
	output/3_clean_homicides.csv \
	output/2_clean_census.csv \
	output/1_clean_fosas.csv

clean:
	rm -rf output/*

output/9_clean_disappearances.csv: src/9_clean_disappearances.py \
	hand/disappearances.yaml \
	hand/municipalities_2020.yaml \
	$(wildcard input/estados/*.json) \
	output/1_clean_fosas.csv \
	output/2_clean_census.csv
	$(PYTHON) $<

output/8_clean_seizures.csv: src/8_clean_seizures.py \
	hand/seizures.yaml \
	input/antidrog_1990-2022_062023.csv \
	output/2_clean_census.csv
	$(PYTHON) $<

output/7_clean_boundaries.gpkg: src/7_clean_boundaries.py \
	input/7_import_boundaries.gpkg
	$(PYTHON) $<

output/6_clean_border_distance.csv: src/6_clean_border_distance.py \
	input/6_import_border_distance.csv \
	output/2_clean_census.csv
	$(PYTHON) $<

output/5_clean_neighbors.csv: src/5_clean_neighbors.py \
	input/5_import_neighbors.csv \
	output/2_clean_census.csv
	$(PYTHON) $<

output/4_clean_urban_area.csv: src/4_clean_urban_area.py \
	hand/urban_area.yaml \
	input/4_import_urban_area_municipalities.csv \
	input/4_import_urban_area_localities.csv
	$(PYTHON) $<

output/3_clean_homicides.csv: src/3_clean_homicides.py \
	hand/homicides.yaml \
	hand/municipalities_2020.yaml \
	input/3_import_homicides.csv \
	output/2_clean_census.csv
	$(PYTHON) $<

output/2_clean_census.csv: src/2_clean_census.py \
	hand/census.yaml \
	input/2_import_census.csv
	$(PYTHON) $<

output/1_clean_fosas.csv: src/1_clean_fosas.py \
	hand/fosa.yaml \
	hand/municipalities_2020.yaml \
	input/1_import_fosas.csv
	$(PYTHON) $<

# done.
