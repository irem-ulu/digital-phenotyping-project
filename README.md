# digital-phenotyping-mock

[![CI](https://github.com/kursadacar/digital-phenotyping-mock/actions/workflows/ci.yml/badge.svg)](https://github.com/kursadacar/digital-phenotyping-mock/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

A reanalysis of a small synthetic EMA-style dataset on **stress**,
**time spent outside**, and **compulsive behaviour**. Built on top of an
earlier prototype, but with the methodology rewritten the way you would
actually want it for nested, person-day-bin observational data.

The headline change is **swapping pooled OLS for multilevel
mixed-effects models with within / between person decomposition**. On the
same synthetic data the prototype used, that single change flips one of
the prototype's "significant" findings to non-significant — see the
*Why this matters* section below.

> Synthetic data only. No real participants, no clinical claim. The
> point is the methodology and the engineering around it.

---

## What's in here

- **`dpm/data/`** — the original prototype's generator (preserved for
  reproducibility) plus a richer multilevel generator with person-level
  random intercepts, AR(1) within-person stress dynamics, and an
  explicit causal DAG that drives every downstream check.
- **`dpm/preprocess.py`** — cleaning, time features, high/low compulsion
  grouping, and Hamaker-style within/between decomposition of every
  time-varying predictor.
- **`dpm/analysis/`** — descriptives + ICCs, mixed-effects equivalents
  for every model the prototype ran, multi-lag dynamic regression in
  both directions, cluster bootstrap CIs, leave-one-participant-out
  sensitivity, and simulation-based power.
- **`dpm/viz/`** — saved-to-disk plots (circadian, group comparison,
  scatter, coefficient forest, lag profile, power heatmap) plus a DAG
  renderer that reads the same causal-graph constant the simulator
  uses, so the picture can never drift from the code.
- **`dpm/legacy.py`** — re-runs the prototype's OLS *and* the new mixed
  models on the same legacy seed and prints the deltas. The most
  honest summary of what this rewrite changed.
- **`dpm/report.py`** — assembles a single `REPORT.md` from every
  artefact the pipeline produces.
- **`dashboard/app.py`** — Streamlit dashboard that refits the mixed
  models live as you drag sliders on the simulator config.
- **`tests/`** — pytest suite covering data shape, preprocessing
  invariants, descriptive stats, and that the mixed models recover the
  signs the DGP specifies.
- **`.github/workflows/ci.yml`** — lints, tests, and runs the whole
  pipeline end-to-end on every push; uploads the `results/` folder as
  an artifact.

---

## Why this matters

The prototype's lag analysis fits a pooled OLS:

```
Compulsions ~ PrevStress
```

with `PrevStress` being each person's lag-1 stress, treated as a
single 360-row IID dataset. On the original seed it reports:

```
                    beta     se      p
Intercept          0.337  0.285  0.238
PrevStress         0.441  0.057  0.000   ← "highly significant"
```

But the same legacy data, fit as a within-centred mixed model with a
random intercept per participant, gives:

```
                    beta     se      p
Intercept          2.461  0.256  0.000
Stress_within      0.391  0.121  0.001
PrevStress_within -0.064  0.121  0.595   ← gone
```

The "previous stress predicts compulsions" effect was almost entirely
between-person variance: stressy people compulse more, so a pooled
slope picks up the cross-section even though there's no within-person
lag dynamic. Once you let each person be their own baseline, the
prediction disappears. That's the standard EMA failure mode the
prototype was reproducing, and it's exactly what this repo fixes.

Run `dpm compare` to reproduce that table on your machine.

---

## Quickstart

```bash
git clone …/digital-phenotyping-mock
cd digital-phenotyping-mock
make setup        # creates .venv, installs the package + dev deps
make run          # simulate -> preprocess -> models -> bootstrap -> figures -> REPORT.md
make compare      # prototype OLS vs new MixedLM on legacy data
make dashboard    # streamlit playground
make test
```

Or without make:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,dashboard]"
dpm run --n 30 --days 7 --boot 500 --power
```

After `dpm run`, open `results/REPORT.md` for the assembled analysis.

---

## CLI

```
dpm simulate   write synthetic dataset (v2 generator)
dpm describe   quick pooled correlations + ICC table for an existing CSV
dpm run        full reanalysis pipeline; writes results/ + REPORT.md
dpm compare    side-by-side prototype OLS vs new MixedLM on legacy seed
dpm power      run only the simulation-based power grid
dpm report     re-stitch REPORT.md from existing results/ files
dpm --version  print the package version and exit
```

`dpm run --help` (or `python -m dpm run --help`) for all options.

---

## Methodology

### Data-generating model

The v2 simulator has an explicit multilevel structure (see
`CAUSAL_DAG` in `dpm/data/generate.py`):

- A correlated person-level latent "anxious-trait" pushes stress up,
  outside-time down, and compulsions up.
- Each outcome also has its own residual person intercept.
- Stress within a person follows an AR(1) circadian process.
- Compulsions are Poisson with mean depending on current stress,
  lag-1 stress, and outside-time, all relative to the person's own
  baseline.

The DAG is rendered automatically (`results/figures/dag.png`) and
embedded in the auto-generated report.

### Models

For every model the prototype ran with pooled OLS, the reanalysis fits
a `statsmodels.MixedLM` with a random intercept per participant and
splits every time-varying predictor into within- and between-person
components. The within coefficient is the actual within-person effect
(the one a longitudinal claim should be based on); the between
coefficient is the cross-sectional relationship.

For inference, slopes are accompanied by a **cluster bootstrap**
(resampling participants, not rows) — the right CI when N (people) is
small and within-person observations are correlated. Sensitivity to
individual participants is checked with leave-one-out refits.

### Power

`dpm.analysis.power.run_power_grid` re-runs the same generative process
across a grid of `(N participants, days, true slope)` and records the
proportion of fits that detect the effect at α=.05 — separately for
the within and between coefficients. Closes the loop between the
simulator and the inferential machinery and gives a defensible
prospective number for a follow-up real study.

---

## Tests + CI

```
tests/test_data.py         shape, determinism, between-person variance
tests/test_preprocess.py   within/between split invariants
tests/test_analysis.py     ICC bounds, sign-recovery for mixed models, lag-feature creation
```

GitHub Actions runs `ruff check`, the test suite, and the end-to-end
pipeline on every push, uploading `results/` as a downloadable
artifact.

---

## What was wrong with the prototype

The prototype is **not** terrible — it's a reasonable first pass for
someone learning statsmodels. The issues are:

1. **Independence assumption.** 360 observations from 10 people are
   not 360 independent rows; pooled OLS understates uncertainty for
   any effect that varies between people.
2. **No within/between decomposition.** A pooled slope on a
   time-varying predictor mixes the cross-sectional and longitudinal
   effects; they can have different signs.
3. **`plt.show()` everywhere.** Notebook-only — nothing to commit, no
   record of what was plotted.
4. **Single-lag, single-direction lag analysis.** Lag-1 OLS doesn't
   detect anything except a small AR effect, and doesn't sanity-check
   the implied causal direction.
5. **No tests, no CI, no config, no report.** Hard to reproduce, hard
   to verify, hard to change without breaking.

The rewrite addresses all five.

---

## Limitations

- Synthetic only. The whole exercise is "do I trust the inference
  machinery given a known DGP?", not "is this clinically true?".
- MixedLM via `statsmodels` is REML-only and doesn't natively give
  Poisson / binomial families. For real compulsion-count data,
  GLMM (lme4 in R or `glmmTMB`) would be a better fit.
- Cluster bootstrap with very small N (e.g. 5) has known coverage
  issues. Wild cluster bootstrap would be a strict improvement.
- The power analysis re-uses the same DGP that the analysis was
  developed against, so its numbers are best read as "for *this*
  generative model" rather than as oracle truth.

---

## License

MIT — see `LICENSE`.
