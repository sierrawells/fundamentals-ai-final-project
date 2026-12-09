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

The repository is organized into three tasks: `import`, `clean` and `model`.

## Main directories

* `import`: reads each raw data source and stacks or reshapes it into a
  plain table, without dropping or recoding anything. One notebook per source.
  * `src/1_import_fosas.ipynb`: the Plataforma Ciudadana de Fosas database
    (one csv per source: press, state prosecutors, federal prosecutor), stacked
    into one long table with a `graves` count per source and municipality-year.
  * `src/2_import_census.ipynb`: the 2020 Population and Housing Census
    (INEGI, ITER), keeping the municipality total rows with all columns.
  * `src/3_import_homicides.ipynb`: INEGI's death records (EDR open data,
    one zip per registration year, 2012–2025), keeping every presumed
    homicide with its place and date of occurrence.
  * `src/4_import_urban_area.ipynb`: INEGI's Marco Geoestadístico 2020
    (integrated national version). Intersects the locality polygons (urban
    and rural with city blocks) with the 2,469 municipal polygons and
    measures each municipality's area and each locality piece's area in an
    equal-area projection.
  * `src/5_import_neighbors.ipynb`: from the same municipal polygons, the
    list of neighboring municipalities by queen contiguity (polygons that
    touch, even at one point, within the tolerance in `import/hand/mg2020.yaml`).
  * `src/6_import_border_distance.ipynb`: the shortest distance (km) from
    each municipal polygon of the Marco Geoestadístico 2020 to the United
    States and to Guatemala or Belize, using Natural Earth's 1:10m country
    polygons (settings in `import/hand/borders.yaml`).
  * `src/7_import_boundaries.ipynb`: the same municipal polygons, simplified
    (tolerance in `import/hand/mg2020.yaml`, shared borders kept together) to
    a ~4 MB file for maps.
* `clean`: turns each imported source into municipality-level variables. One
  notebook per source.
  * `src/1_clean_fosas.ipynb`: drops findings whose municipality is unknown,
    sums duplicate rows, puts the three sources side by side, and adds the
    binary variable `fosa` (1 if any source reports a grave in that
    municipality-year), the INEGI code `cvegeo`, and `cvegeo_2020`.
  * `src/2_clean_census.ipynb`: one row per 2020 municipality with the census
    predictors listed in `clean/hand/census.yaml` (for now, population and
    average years of schooling).
  * `src/3_clean_homicides.ipynb`: one row per 2020 municipality and year of
    occurrence (2012–2025) with HRDAG's four homicide variables: number of
    homicides, rate per 100,000 inhabitants, and the standard deviation of
    each over a rolling window of years (`clean/hand/homicides.yaml`). Reads
    the population from `clean/output/2_clean_census.csv`.
  * `src/4_clean_seizures.ipynb`: one row per 2020 municipality with the
    total kilograms of cocaine, heroin and marijuana seized by any federal
    authority (Policía Federal, Guardia Nacional, SEDENA, SEMAR) over
    2018–2022 (years set in `clean/hand/seizures.yaml`),
    from México Unido Contra la Delincuencia's *Acciones antidrogas* database
    ([Micrositio de Datos Abiertos sobre Acciones Antidrogas](https://datosabiertosdrogas.mucd.org.mx/descarga)).
    This source has no import notebook: its csv
    (`clean/input/antidrog_1990-2022_062023.csv`) comes from MUCD
    already cleaned and matched to 2020 municipalities, and is read directly.
  * `src/5_clean_disappearances.ipynb`: one row per 2020 municipality with
    the number of people the RNPDNO lists as disappeared and not located
    (status 7), in total and men only, for disappearances up to 2024-12-31.
    The input (`clean/input/estados/*.json`, one file per state) was scraped
    by hand from the RNPDNO public site with
    [reqrnpdno](https://github.com/irvingfisica/reqrnpdno)
    (`extraer_por_estados`, status 7, dates 1900-01-01 to 2024-12-31); it has
    no import notebook. Municipality names are matched to INEGI codes, with
    hand fixes in `clean/hand/disappearances.yaml`.
  * `src/6_clean_urban_area.ipynb`: one row per 2020 municipality with its
    area, the area covered by urban localities (the `AMBITO` values listed in
    `clean/hand/urban_area.yaml`) and the percentage of its area that is
    urban (`urban_area_pct`). INEGI counts every municipal seat as urban, so
    every municipality has some urban area.
  * `src/7_clean_neighbors.ipynb`: checks the neighbor list (2020
    municipalities, pairs in both directions, every municipality with at
    least one neighbor). The model averages six predictors over each
    municipality's neighbors.
  * `src/8_clean_border_distance.ipynb`: one row per 2020 municipality with
    `dist_us_border_km` and `dist_south_border_km`, checked (no missing or
    negative values; known border municipalities within 5 km of the border).
  * `src/9_clean_boundaries.ipynb`: checks the simplified municipal
    polygons (2,469 valid, unique 2020 codes) and names the code `cvegeo`.
    Used only for the model's maps.

* `model`: one notebook, `src/1_model_fosas.ipynb`, that joins the predictors
  and grave findings by 2020 municipality and follows HRDAG's (2017) design,
  standing at the end of 2024: municipalities with a grave found in 2024 are
  labeled 1, negatives chosen among those with no finding in 2024 (the pool)
  are labeled 0, and the rest of the pool is the test set (−1). Predictors
  are the variables from the `clean/` notebooks, whether a grave was found in
  2023 and in any year before 2024, and the average of six of them over each
  municipality's neighbors. All model settings (years, seed, negatives per
  positive, predictors, random forest parameters) are in the notebook's
  "Model settings" cell.
  Negatives are chosen in three ways: random, a Gemini
  agent without tools (it reads anonymized tables of the positives and the
  pool and returns its choice as JSON), and a Gemini agent with tools (it
  sees only summary statistics and calls Python tools: k-means clustering
  of all municipalities, then an exact optimization of how many negatives to
  take from each cluster, balancing safety (clusters with few positives) and
  diversity (spread over clusters) with a weight the agent chooses).
  The Gemini model and thinking level are set in the notebook; each agent's
  answer is saved in `model/output/` and reused unless the request changes,
  so re-running the notebook does not call Gemini again. Each set trains a
  random forest, and its test
  municipalities are evaluated against grave findings in 2025 with the
  geographic ROC AUC, and mapped with the simplified municipal polygons. The
  notebook also checks the agent's number of clusters with the silhouette
  score and the share of variance explained for every number of clusters. Its
  inputs are symlinks to the nine `clean/output/` files. Cocaine
  and heroin seizures are cleaned but not used as predictors.

### Municipalities in 2020 and 2025

The predictors describe the 2,469 municipalities of the 2020 census, but the
grave data uses the 2,478 municipalities that exist today. The 9 municipalities
created after 2020 are listed in `clean/hand/municipalities_2020.yaml` with the
2020 municipality each was split from. `clean/output/1_clean_fosas.csv` keeps
the current code in `cvegeo` and adds that parent in `cvegeo_2020` (equal to
`cvegeo` for every other municipality), so the grave panel can be joined to
2020 predictors.

## How tasks are organized

Each task is a self-contained folder with some or all of these subdirectories:

* `input/`: files the task reads. Data from an earlier task is a symbolic link
  ("symlink") to that task's `output/`; for example,
  `clean/input/1_import_fosas.csv` links to `import/output/1_import_fosas.csv`.
  Raw downloads go in `import/input/`. Nothing in `input/` is edited by hand
  or by code.
* `src/`: Jupyter notebooks that turn `input/` into `output/`. They are
  numbered in the order they run (`src/1_...`, then `src/2_...`), and each
  output file starts with the number and name of the notebook that made it.
  Notebooks must be run from their own `src/` folder (Jupyter and VS Code do
  this by default).
* `output/`: everything the notebooks generate. Deleting it and re-running the
  notebooks regenerates it completely.
* `hand/`: hand-maintained yaml files (download details, definitions, lists of
  years) that the notebooks read, so these values are never hard-coded. For
  example, `clean/hand/fosa.yaml` sets the minimum number of graves for
  `fosa = 1` and the years in the panel.

Data is stored locally in the repository. Raw downloads (`*.zip`) are not
tracked by git (see `.gitignore`), so they must be downloaded again after
cloning (see below).

## Reproducing / updating the data

Requirements: Python 3.12 or newer and the packages in `requirements.txt`:

```bash
pip install -r requirements.txt
```

To run only the model, skip the steps below: its inputs (`clean/output/`)
are already in the repository, and it uses the agents' saved answers, so it
needs no API key (see "How to run" at the top of the notebook).

1. Download the raw data into `import/input/`:
   ```bash
   curl -o import/input/bases_pcdf-2025.zip https://plataformaciudadanadefosas.org/assets/bases_pcdf-2025.zip
   curl -o import/input/iter_00_cpv2020_csv.zip https://www.inegi.org.mx/contenidos/programas/ccpv/2020/datosabiertos/iter/iter_00_cpv2020_csv.zip
   curl -o import/input/mg_2020_integrado.zip https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/marcogeo/889463807469/mg_2020_integrado.zip
   curl -o import/input/ne_10m_admin_0_countries.zip https://naciscdn.org/naturalearth/10m/cultural/ne_10m_admin_0_countries.zip
   ```
   The 14 death-record zips (377 MB) go in `import/input/edr/`; their URLs
   are in `import/hand/edr.yaml`:
   ```bash
   mkdir -p import/input/edr && python3 -c "import yaml; [print(f['url']) for f in yaml.safe_load(open('import/hand/edr.yaml'))['files'].values()]" | (cd import/input/edr && xargs -n 1 curl -O)
   ```
   Each import notebook checks its files' sha256 hashes against the ones in
   `import/hand/` (`pcdf.yaml`, `census.yaml`, `edr.yaml`, `mg2020.yaml`, `borders.yaml`) and
   stops if they differ.
2. Optionally, delete the contents of every `output/` folder to rebuild from
   scratch.
3. Run the notebooks in this order, each from start to finish (the homicide
   and urban-area imports take a minute or two each):
   1. `import/src/1_import_fosas.ipynb`
   2. `import/src/2_import_census.ipynb`
   3. `import/src/3_import_homicides.ipynb`
   4. `import/src/4_import_urban_area.ipynb`
   5. `import/src/5_import_neighbors.ipynb`
   6. `import/src/6_import_border_distance.ipynb`
   7. `import/src/7_import_boundaries.ipynb`
   8. `clean/src/1_clean_fosas.ipynb`
   9. `clean/src/2_clean_census.ipynb`
   10. `clean/src/3_clean_homicides.ipynb`
   11. `clean/src/4_clean_seizures.ipynb`
   12. `clean/src/5_clean_disappearances.ipynb`
   13. `clean/src/6_clean_urban_area.ipynb`
   14. `clean/src/7_clean_neighbors.ipynb`
   15. `clean/src/8_clean_border_distance.ipynb`
   16. `clean/src/9_clean_boundaries.ipynb`
   17. `model/src/1_model_fosas.ipynb`

To add a census predictor, add its ITER mnemonic and a column name to
`clean/hand/census.yaml` (mnemonics are in the ITER data dictionary inside the
zip) and re-run `clean/src/2_clean_census.ipynb`.

To update to a new release of the Plataforma Ciudadana de Fosas:

1. Download the new zip into `import/input/`.
2. In `import/hand/pcdf.yaml`, update `url`, `zip_file`, `downloaded`,
   `sha256` (run `shasum -a 256 import/input/<file>.zip`) and the csv names
   under `sources`. Check that the grave columns (`graves_column`) still exist.
3. In `clean/hand/fosa.yaml`, update `last_year` if a new year was added.
4. Re-run the notebooks in the order above.

## API key

The Gemini agent reads its API key from the `GEMINI_API_KEY` environment
variable. Copy `.env.example` to `.env` and paste your key there; `.env` is
ignored by git.

## License and contact

This project is licensed under the MIT License; see `LICENSE`.

For questions about this repository, contact Sierra Wells.
