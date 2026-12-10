# Report outline: `write/src/1_fosas_report.Rmd`

Working draft, 2026-12-08 (updated 2026-12-09 with the negatives-per-cluster analysis). Assumes the article is in **English** (like the
notebook) and in the **first-person singular** ("I trained…"), as in the
notebook. Both still to confirm.

## What the article has to be

From the project statement (S23, 26 Nov 2026):

* IEEE conference template, two columns, **4 to 6 pages including
  references**, Spanish or English.
* Submitted in Classroom before class on 10 Dec, with the code (which must
  run start to finish with no intervention and no API key in it).
* Rubric (100 points; the project is 30% of the course grade):

| Criterion | Points | Where the article earns it |
|---|---|---|
| Problem and data | 10 | I, II |
| Agent design | 20 | III-B, III-C |
| Course technique | 25 | III-C (k-means, exact optimization), III-D (random forest) |
| Code that runs | 15 | repository; one line in the article |
| Evaluation: where the agent succeeds and fails | 10 | IV, V |
| Article | 10 | the whole thing |
| Live presentation | 10 | (separate) |

* Course rule: declare the LLM help with code and writing (the professor's
  own credits do this in one sentence).

## The argument (what the article has to make clear)

Which municipalities a supervised model learns as "no grave" is a modeling
decision, not a detail, and the most obvious way to make it (pick the
municipalities that look *safest*) produces the worst model. The agent
without tools chose 239 negatives where no grave was found the following
year, the best possible score on that measure, and its forest ranked the test
municipalities worst (geographic ROC AUC 0.734 on its own test set, 0.745 on
the shared one, against about 0.81 for the others). Negatives that extreme
teach the forest to separate violence from no violence, not graves from no
graves. Giving the agent k-means and an exact optimization as tools kept it
from that shortcut, but its forest did no better than one trained with
random negatives (0.825 vs. 0.815 on each method's own test set; 0.809 vs.
0.814 on the shared one), and its advantage is within the range of random
selection across 30 seeds (0.799 to 0.823). The reason is built into the
tools: the agent only chose how many negatives to take from each cluster, and
the tool drew them at random inside each one. Only 59 of its 239 negatives
ended up in different clusters than a random draw would put them in, so its
selection was a random draw with a small tilt away from clusters with many
positives.

This links the two priorities: for the thesis, it shows that negatives
change what the model learns and that random selection from the pool is a
hard baseline to beat; for the course, it is an honest evaluation of where
an LLM agent helps (tools stop it from a plausible but harmful shortcut) and
where it doesn't (it didn't find better negatives than chance).

## Prioritization: what goes in, what gets cut

| Notebook part | In the article | Why |
|---|---|---|
| Problem: negatives in fosa models, HRDAG design | **Full** (I, II) | thesis core; rubric "problem" |
| Predictors table | **Compressed** to one table or one paragraph | needed, but not the contribution |
| 2020 vs. 2025 municipalities, data pipeline, Makefiles | **Cut** (one sentence + repo link) | engineering, not argument |
| Method 2 (agent without tools): prompt, JSON answer | **Medium** | it's the contrast that makes method 3 meaningful |
| Method 3 (agent with tools): tools, Safety/Diversity/J, agent loop | **Full** | 45 of the rubric's points |
| What the agent tried (C1–C4, S1–S6) | **Two sentences** | shows the agent's reasoning (agent design); the cluster table does more for the argument |
| Choosing *K* (silhouette, variance explained) | **Two sentences** | supports the "continuum, not clusters" point |
| Random forest settings | **One paragraph** | standard; Breiman |
| 2.4 negatives per cluster | **Full** (key table) | explains why method 3 ≈ random, and shows method 2's shortcut in one number |
| 4.1 negatives' medians | **One sentence** | the cluster table shows the shortcut more directly |
| 4.1 negatives with a 2025 finding | **Full** (in Table II) | the safety measure |
| 4.2 geographic ROC, seed check | **Full** (key figure + table) | the main result |
| 4.3 score correlations | **Medium**: *r* values in text, figure only if space | explains why AUCs match |
| 4.4 variable importance | **Cut** or one sentence | descriptive, doesn't change the argument |
| 4.5 maps | **Cut**, or one small map if page 6 allows | the maps look alike; costs a lot of space |
| Limits (single test year; found ≠ exist) | **Full** | rubric "evaluation and limits"; thesis-relevant |

## Structure and page budget (target: 5 pages + references)

Approximate word counts for the text alone; figures and tables are on top.

### Title

*Where to search? Random selection vs. Gemini agents for choosing the
negatives of a clandestine-grave model* (or keep the notebook's title).

### Abstract (~150 words) and Index Terms

One paragraph: problem (no reliable absences), what I compare (three ways of
choosing negatives), how (forest trained on 2024, evaluated on 2025 with the
geographic ROC), main result (numbers above) and its mechanism ("…because
its tools reduced its choice to a lightly tilted random draw"), one-line
implication.

Index Terms: clandestine graves, Mexico, positive-unlabeled learning,
pseudo-absences, random forest, LLM agents, tool calling, k-means.

### I. Introduction (~450 words)

* **Opening anchor** (from the notebook and her CentroGeo proposal): "Behind
  every clandestine grave there is a disappeared person and a family
  searching for them." More than 130,000 disappeared (Data Cívica, 2025);
  families search with few resources.
* **The problem in plain terms:** a supervised model contrasts positives
  with negatives; positives are known findings, but reliable negatives barely
  exist: a search with no finding can miss the remains by meters (Congram,
  2010), and most places have never been searched.
* **How it's been handled:** HRDAG, Data Cívica and PDH Ibero (2017) chose
  100 negatives by expert judgment. Other fosa models avoid absences
  (presence-only MaxEnt, Silván-Cárdenas et al., 2019, from the thesis
  proposal). Explain the benefits/advantages of a supervised model vs. unsupervised (this can come from research proposal as well). The same problem of modeling negatives appears as *pseudo-absences* in species
  distribution models and *positive-unlabeled learning* in machine learning
  [verify and cite: Barbet-Massin et al., 2012; Elkan and Noto, 2008; Bekker
  and Davis, 2020].
* **Gap:** no study compares how the choice of negatives changes a fosa
  model's predictions (her proposal states this gap).
* **Roadmap, first person:** "In this paper, I compare three ways of
  choosing…; I first…, then…, and finally…". End with the research question:
  can an LLM agent, with or without tools, choose better negatives than
  chance?

### II. Problem and data (~350 words + Table I)

* Unit: 2,469 municipalities (2020 boundaries). Response `fosa`: a grave
  found that year by any source (Plataforma Ciudadana de Fosas, 2006–2025).
* Design (borrowed from HRDAG, moved to 2024/2025): label 1 = grave found
  in 2024 (239); pool = no finding in 2024 (2,230); each method picks 239
  negatives (label 0); the rest of the pool (1,991) is the test set, scored
  against 2025 findings. The notebook's three-row label table fits here.
* **Table I (compressed):** predictor groups and sources in one table:
  grave history, census, homicides, seizures, disappearances, urban area,
  border distance, six neighbor averages.

### III. Methods (~1,100 words; the longest section)

**A. Three ways of choosing negatives** (~100 words). One sentence each;
random is the baseline.

**B. Agent without tools** (~200 words). Gemini (model and thinking level
from the notebook) reads anonymized tables of the positives and the pool and
returns 239 ids as JSON. What is sent (aggregated public statistics, no names
or codes) and why that matters with the free tier.

**C. Agent with tools** (~550 words + **Fig. 1**).
* Fig. 1: the agent loop (Gemini decides → tool call → result → next call
  → submit), including the tool's last step: draw municipalities at random
  within each cluster. Built from the system instruction and the two tools.
* Tool 1, `cluster_municipalities`: k-means on standardized predictors,
  returning cluster profiles, not municipalities. Why k-means: the agent can
  reason about (TODO: change wording) a few groups, not 2,230 rows (course technique, S20).
* Tool 2, the exact optimization: how many negatives to take from each
  cluster, maximizing J = (1 − w)·Safety + w·Diversity (formulas from the
  notebook). Why Diversity: to stop the shortcut of method 2 (course
  technique, S22).
  * **How it picks municipalities:** it sets the counts per cluster, then
    draws municipalities at random inside each cluster (stratified random
    sampling, with the counts chosen by the optimization).
  * **What Diversity means:** evenness across clusters, not
    representativeness of the pool. It rewards equal counts per cluster,
    which is why the agent over-sampled two small clusters and
    under-sampled the largest, safest one (cluster 7: 62 vs. 72
    proportional).
* The agent chooses K and w. Two sentences on what it tried (K = 6, 8, 10,
  15; w = 0.10 to 0.20) and what it submitted (K = 10, w = 0.15, 8 clusters
  used), with its justification. Two sentences
  on the silhouette check: K = 10 is close to the best K ≥ 6 (0.158 vs.
  0.161), but the silhouette is low everywhere, so k-means splits a
  continuum into strata.
* Reproducibility: saved answers, replay check that each tool result is
  identical, no key needed.

**D. Random forest and evaluation** (~250 words).
* 500 trees, `max_features = sqrt`, not tuned (same settings for the three
  methods, so differences come from the negatives).
* Geographic ROC AUC: share of 2025 findings covered when searching the top
  *x*% of municipalities by probability; 0.5 = no better than chance.
* Two test sets: each method's own (1,991) and the shared one (1,578; no
  method trained on them).
* Seed check: random selection with 30 other seeds, as the yardstick for
  "better than random".
* Second measure: share of each method's negatives with a 2025 finding.

### IV. Results (~700 words + **Fig. 2** + **Table II** + **Table III**)

* **Table II (main results):** per method: negatives with a 2025 finding
  (random 11/239, 4.6%; no tools 0, 0%; with tools 10, 4.2%; pool 4.9%;
  random seeds 2.5–7.5%), AUC own test set, AUC shared test set, random
  seed range.
* **Table III (negatives per cluster):** the 2.4 table: the agent with
  tools' 10 clusters, sorted by share of positives; proportional, random,
  agent without tools and agent with tools; subtotals for clusters with
  ≥ 10% and < 10% positives; sum of difference vs. proportional. Caption
  must say the clusters are the agent with tools' and the other two methods'
  negatives are counted in them afterwards.
* **A. The safest negatives make the worst forest.** 229 of its 239
  negatives come from one cluster (the one with 0.1% positives), and none
  from the five clusters with ≥ 10% positives (Table III); in one sentence,
  the medians from 4.1 (no graves ever, no homicides, no disappearances).
  58% of its test municipalities at probability ≥ 0.9 (30% exactly 1), AUC
  0.734 / 0.745.
* **B. Tools prevent the shortcut but don't beat chance.** 0.825 vs. 0.815
  (own), 0.809 vs. 0.814 (shared), within the 0.799–0.823 seed range.
  **Fig. 2:** geographic ROC curves, shared test set.
* **C. Why the two good forests agree.** Start with the allocation
  (Table III): the agent with tools took 20 negatives instead of 69 from the
  clusters with ≥ 10% positives; 59 of its negatives changed cluster and the
  other 180 are where a random draw would put them, drawn at random inside
  each cluster. (TODO: explain where this 59/180 comes from, as well as the proportion of all negatives selected by the method that this represents. The part about where it comes from can go in a footnote.) Sums of difference vs. proportional: 26 random, 118 with
  tools, 314 without tools. Then the consequence: *r* = 0.95 between the
  agent with tools and random (0.63 and 0.64 with the agent without tools),
  and AUCs within the seed range. Optional **Fig. 3:** the score
  scatterplots, if there's room.

### V. Discussion: where the agent succeeds and fails (~450 words)

Prose, not bullets (this is the rubric's "evaluation" criterion):
* **Succeeds:** follows the instructions, explores K and w, justifies its
  choice, avoids the shortcut once diversity is in the objective. Without
  tools, it does what an LLM does best, produce a plausible answer, and
  that answer is the shortcut.
* **Fails:** doesn't find negatives safer than chance (4.2% vs. 4.6%),
  because clusters with few 2024 positives still hold 2025 findings; the
  objective rewards what the agent can see (2024), not what matters (2025).
  Why it couldn't do better:
  * its only lever (TODO: what does this mean?) was the count per cluster, and at w = 0.15 the tilt was
    small (TODO: explain what the tilt here means);
  * its tools gave it no information beyond the 2024 predictors the forest
    already uses;
  * the hidden positives that "safety" guards against barely affect the
    ranking: a classifier trained on known positives vs. unlabeled examples
    ranks like one trained on the true labels, if the known positives are a
    random sample of all positives (positive-unlabeled learning, Elkan and
    Noto, 2008, to verify). That assumption fails for fosas (findings depend
    on who searches), which links to the limits.
* **For the thesis:** "safe" is not the same as "informative"; random
  selection from the pool is a strong baseline, because random negatives are
  *representative*: a miniature of the test population, which matters more
  than how safe they are. Safety and informativeness pull in opposite
  directions (the most informative negatives look like positives). Any
  comparison of negatives needs a seed distribution, not one draw.
* **Limits:** one test year; tools and instructions are mine (these results
  don't show that an agent *can't* beat random; a tool that chose individual
  municipalities, or a different w, could behave differently); the model predicts where
  graves are *found*, not where they *exist* (depends on who searches and
  reports).

### VI. Conclusion (~200 words)

Land on a position, no recap: in this setting, the agent's value was
avoiding a harmful choice rather than finding a better one. Close with the
open question for the thesis (what information about absences would let
any method, agent or not, beat chance?).

### Code availability and use of AI (~60 words)

Repository link and `make`; the Gemini model, dates of the saved answers.
Declaration of LLM help, in the style of the professor's credits: what it
was used for (e.g., code and editing), and that the design, decisions and
final review are mine.

### References (~12–15, IEEE numeric style)

Already in the notebook: HRDAG, Data Cívica and PDH Ibero (2017); Congram
(2010); Data Cívica (2025). From the thesis proposal: Silván-Cárdenas et
al. (2019). To add and verify: Breiman (2001) random forest; Rousseeuw
(1987) silhouette; Russell and Norvig (course reading); Gemini API
function-calling docs; Barbet-Massin et al. (2012); Elkan and Noto (2008);
Bekker and Davis (2020); the data sources (Plataforma Ciudadana de Fosas,
INEGI, RNPDNO, MUCD).

## Figures and tables (budget: 3 figures, 3 tables)

| | Content | Source |
|---|---|---|
| Fig. 1 | agent loop with the two tools | new (draw in the Rmd or as a simple diagram) |
| Fig. 2 | geographic ROC, shared test set | `model/output/1_model_fosas_groc_shared_test_set.png` |
| Fig. 3 (optional) | score scatterplots | `model/output/1_model_fosas_score_correlation.png` |
| Table I | predictors and sources | README / notebook table, compressed |
| Table II | main results | `model/output/1_model_fosas_metrics.csv` + notebook 4.1, seed check |
| Table III | negatives per cluster: three methods vs. proportional | `model/output/1_model_fosas_negatives_by_cluster.csv` |

Numbers in the Rmd should come from the model outputs with inline R where
possible, not typed by hand. The negatives-per-cluster csv already exists;
that leaves two more small csv files to save from the notebook (negatives
with a 2025 finding; seed check), plus the agent's attempts (for the numbers
in III-C).

## Setting up the task

* `write/input/`: symlinks to the model figures and csv files.
* `write/src/1_fosas_report.Rmd`, rendered with `rticles::ieee_article`
  (IEEEtran class, `conference` option). Needs `install.packages("rticles")`.
  R, rmarkdown and TinyTeX are already installed.
* `write/output/1_fosas_report.pdf`.
* `write/Makefile`, plus a `write` target at the top level, kept out of the
  default `make` so the professor doesn't need R.
