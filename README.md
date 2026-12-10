# Predicting clandestine graves in Mexican municipalities

## Description

This project roughly reproduces the random forest by HRDAG, Data Cívica and
PDH Ibero (2017) that predicts which Mexican municipalities are likely to have
clandestine graves (*fosas clandestinas*), using updated data on grave
findings from the
[Plataforma Ciudadana de Fosas](https://plataformaciudadanadefosas.org/)
(2006–2025). Unlike the original, which used expert criteria to choose
municipalities without graves for training, it compares three ways of choosing
those negative municipalities: random selection, selection by a Gemini agent
without tools, and selection by a Gemini agent with tools. It is the final
project for the course *Fundamentos de inteligencia artificial* (CentroGeo).

## Main notebook

> **[`model/src/1_model_fosas.ipynb`](model/src/1_model_fosas.ipynb)** has the
> whole analysis, with its results and figures. To run it, clone the
> repository and run `make` from its root (see
> [Reproducing / updating the data](#reproducing--updating-the-data)).

The notebook builds a table of predictors by municipality, chooses the
negatives with each of the three methods, trains one random forest per method
and evaluates each against the graves found in 2025 (geographic ROC AUC,
agreement between the methods, maps). All model settings are in its "Model
settings" and "Gemini settings" cells. Each agent's answer is saved in
`model/output/`, so the notebook runs without calling Gemini or needing an
API key.

## Data sources

Each source is handled by an import script, a clean script or both, named
`<number>_<task>_<source>`: for example `import/src/1_import_fosas.py` and
`clean/src/1_clean_fosas.py`. The same number means the same source in both
tasks; the two sources with no import script come last in `clean/` (8 and
9). Each script's output has the same name in its task's `output/`. The
model reads the nine clean outputs.

| Scripts | What it gives the model | Source |
|---|---|---|
| `1_*_fosas` | grave findings by municipality and year, 2006–2025, from the press, state prosecutors and the federal prosecutor: the response `fosa` and the predictors `fosa_previous_year`, `fosa_ever` | [Plataforma Ciudadana de Fosas](https://plataformaciudadanadefosas.org/) |
| `2_*_census` | population, average years of schooling | [INEGI, Censo de Población y Vivienda 2020 (ITER)](https://www.inegi.org.mx/contenidos/programas/ccpv/2020/datosabiertos/iter/iter_00_cpv2020_csv.zip) |
| `3_*_homicides` | homicides: count, rate per 100,000 and standard deviation | [INEGI, death records (EDR), 2012–2025](https://www.inegi.org.mx/programas/edr/#datos_abiertos) |
| `4_*_urban_area` | share of each municipality's area that is urban | [INEGI, Marco Geoestadístico 2020](https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=889463807469) |
| `5_*_neighbors` | neighboring municipalities (polygons that touch), for the `*_neighbors` averages | [INEGI, Marco Geoestadístico 2020](https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=889463807469) |
| `6_*_border_distance` | distance (km) to the United States and to Guatemala or Belize | [INEGI, Marco Geoestadístico 2020](https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=889463807469) and [Natural Earth 1:10m admin-0 countries](https://naciscdn.org/naturalearth/10m/cultural/ne_10m_admin_0_countries.zip) |
| `7_*_boundaries` | simplified municipal polygons, for the maps | [INEGI, Marco Geoestadístico 2020](https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=889463807469) |
| `8_clean_seizures` (no import script: the csv in `clean/input/` is already clean) | kg of drugs seized by federal authorities, 2018–2022 (only marijuana is a predictor) | [México Unido Contra la Delincuencia, *Acciones antidrogas*](https://datosabiertosdrogas.mucd.org.mx/descarga) |
| `9_clean_disappearances` (no import script: the json files in `clean/input/estados/` were scraped by hand with [reqrnpdno](https://github.com/irvingfisica/reqrnpdno), status 7, dates 1900-01-01 to 2024-12-31) | people disappeared up to 2024 and not located (all; men) | [RNPDNO (national registry of disappeared and missing persons)](https://versionpublicarnpdno.segob.gob.mx/Dashboard/Index) |

`import/src/0_download_raw.py` downloads every raw file the import scripts
read; their urls and sha256 hashes are in `import/hand/`.

### Municipalities in 2020 and 2025

The predictors describe the 2,469 municipalities of the 2020 census, but the
grave data uses the 2,478 municipalities that exist today. The 9 municipalities
created after 2020 are listed in `clean/hand/municipalities_2020.yaml` with the
2020 municipality each was split from. `clean/output/1_clean_fosas.csv` keeps
the current code in `cvegeo` and adds that parent in `cvegeo_2020` (equal to
`cvegeo` for every other municipality), so the grave panel can be joined to
2020 predictors.

## How tasks are organized

The project has four tasks, run in this order:

* `import`: reads each raw source and reshapes it into a plain table,
  without dropping or recoding anything.
* `clean`: turns each imported source into variables by 2020 municipality.
* `model`: the main notebook (see above).
* `write`: the article, [`write/src/1_fosas_report.Rmd`](write/src/1_fosas_report.Rmd),
  knitted to `write/output/1_fosas_report.pdf` in the IEEE conference format.
  Every number and figure in it comes from `model/output/`.

Each task is a self-contained folder with some or all of these subdirectories:

* `input/`: files the task reads. Data from an earlier task is a symbolic link
  ("symlink") to that task's `output/`; for example,
  `clean/input/1_import_fosas.csv` links to `import/output/1_import_fosas.csv`.
  Raw downloads go in `import/input/`. Nothing in `input/` is edited by hand
  or by code.
* `src/`: the code that turns `input/` into `output/`: Python scripts in
  `import/` and `clean/`, and a Jupyter notebook in `model/`. They are
  numbered in the order they run (`src/1_...`, then `src/2_...`), and each
  output file starts with the number and name of the script or notebook that
  made it. Scripts find their task folder from their own location, so they
  can be run from any folder; the model notebook must be run from
  `model/src/` (Jupyter and VS Code do this by default).
* `output/`: everything the code generates. Deleting it and re-running the
  scripts and the notebook regenerates it completely.
* `hand/`: hand-maintained yaml files (download details, definitions, lists of
  years) that the scripts read, so these values are never hard-coded. For
  example, `clean/hand/fosa.yaml` sets the minimum number of graves for
  `fosa = 1` and the years in the panel.

* `Makefile`: each task has one that runs its code in order, and the
  `Makefile` at the root runs the tasks. Each output is a make target that
  depends on its script, the `hand/` files it reads and its inputs, so `make`
  reruns only what changed.

Data is stored locally in the repository. Raw downloads (`*.zip`, about
650 MB) are not tracked by git (see `.gitignore`); `make rebuild` downloads
them again (see below).

## Reproducing / updating the data

Requirements: Python 3.12 or newer, `make`, and an internet connection (the
first run installs the packages in `requirements.txt` in a virtual
environment, `.venv/`, which takes a minute or two).

From the root of the repository:

```bash
make
```

runs the main notebook, **`model/src/1_model_fosas.ipynb`**, from start to
finish and saves it with its outputs (under a minute after the install). It
reads the `clean/` outputs already in the repository and the agents' saved
answers in `model/output/`, so it needs neither the raw data nor an API key.

To rebuild the data from the raw sources as well:

```bash
make rebuild
```

deletes the import and clean outputs, downloads the raw files into
`import/input/` (`import/src/0_download_raw.py`, using the urls and sha256
hashes in `import/hand/`; files already there are not downloaded again),
reruns every import and clean script and then the model (about two minutes
plus the download).

After changing a script, a `hand/` file or an input, run

```bash
make data
```

instead: it reruns only the import and clean scripts affected by the change,
then the model. (Right after a `git clone` every file has the same
timestamp, so `make data` finds nothing to rerun; use `make rebuild`.)

`make clean_output` deletes every generated file except the agents' saved
answers, which a new Gemini run would not reproduce.

`make write` knits the article from the model outputs. It needs R (with
`rmarkdown`, `rticles`, `knitr`, `dplyr`, `tidyr` and `jsonlite`) and LaTeX
(for example TinyTeX), so it is not part of `make`.

Within each task the Makefiles run the scripts in the order of their
numbers: `import/src/0_...` to `7_...`, then `clean/src/1_...` to `9_...`,
then the notebook.

Each import script also checks its files' sha256 hashes against the ones in
`import/hand/` and stops if they differ.

To add a census predictor, add its ITER mnemonic and a column name to
`clean/hand/census.yaml` (mnemonics are in the ITER data dictionary inside the
zip) and run `make data`.

To update to a new release of the Plataforma Ciudadana de Fosas:

1. Download the new zip into `import/input/`.
2. In `import/hand/pcdf.yaml`, update `url`, `zip_file`, `downloaded`,
   `sha256` (run `shasum -a 256 import/input/<file>.zip`) and the csv names
   under `sources`. Check that the grave columns (`graves_column`) still exist.
3. In `clean/hand/fosa.yaml`, update `last_year` if a new year was added.
4. Run `make data`.

## API key

The Gemini agent reads its API key from the `GEMINI_API_KEY` environment
variable. Copy `.env.example` to `.env` and paste your key there; `.env` is
ignored by git.

## License and contact

This project is licensed under the MIT License; see `LICENSE`.

For questions about this repository, contact Sierra Wells.
