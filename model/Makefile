#
# Authors:     SW
# Maintainers: SW
# Copyright:   2026, Sierra Wells, MIT License
# ===============================================
# Task: model
# Runs the notebook from start to finish and saves it with its outputs. It
# always runs (it takes under a minute): after a git clone every file has
# the same timestamp, so make couldn't tell whether the notebook's outputs
# are up to date.
#
# As set in the notebook (USE_SAVED_ANSWERS = True), it uses the Gemini
# agents' saved answers in output/ and needs no API key.

PYTHON ?= python3

.PHONY: all \
	clean

all:
	$(PYTHON) -m nbconvert --to notebook --execute --inplace src/1_model_fosas.ipynb

# Removes the files the notebook regenerates. Keeps the agents' saved
# answers (output/*_response.json): asking Gemini again would give different
# answers.
clean:
	find output -type f ! -name '*_response.json' -delete

# done.
