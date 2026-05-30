# digital-phenotyping-mock

[![CI](https://github.com/irem-ulu/digital-phenotyping-mock/actions/workflows/ci.yml/badge.svg)](https://github.com/irem-ulu/digital-phenotyping-mock/actions/workflows/ci.yml)

Practice project. I took a small EMA-style synthetic dataset (stress, time spent
outside, compulsive behaviour) that I'd previously messed around with using
plain OLS, and redid the analysis with mixed-effects models. The data is nested
— observations within people, days within people — and pooled OLS pretends it
isn't, which I wanted to actually fix and not just hand-wave about.

Everything is synthetic. No participants, no clinical claim. I'm using it as a
sandbox for the kind of pipeline I'd actually want to run on real EMA data
later, plus the engineering around it (CLI, tests, CI, a report).

## If you only look at one thing

Run `dpm compare`. It fits the original OLS models and the new mixed ones on
the same dataset and prints them side by side. The lag analysis is the funniest
case: pooled OLS gives `PrevStress → Compulsions` at p < .001, which sounds
great. The within-person mixed model on the same rows gives p ≈ .60. The whole
thing was between-person variance — anxious people just compulse more, so when
you pool everyone you get a slope that doesn't actually exist within any
individual. Standard story in EMA-land, but it's nice to see it land
numerically on a dataset that's small enough to read.

## Running it

```bash
git clone …
cd digital-phenotyping-mock
make setup       # venv + install
make run         # full pipeline, writes results/
make compare     # OLS vs Mixed side-by-side
make dashboard   # streamlit thing for poking at params
make test
```

Without make:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,dashboard]"
dpm run
```

After `dpm run`, `results/REPORT.md` ties everything together. There's also
plain text + CSVs + PNGs in `results/` if you want individual pieces.

## Layout

- `src/dpm/data/` — the original generator (kept verbatim so the legacy
  numbers still reproduce) and a richer one with person-level random effects
  and AR(1) stress
- `src/dpm/preprocess.py` — cleaning, time features, group assignment,
  within/between centering of the time-varying variables
- `src/dpm/analysis/` — mixed-effects models, multi-lag analysis, descriptive
  stats and ICCs, cluster bootstrap, leave-one-out, simulation-based power
- `src/dpm/viz/` — plots that save to disk, and the DAG drawing for the
  simulator's causal structure
- `src/dpm/legacy.py` — the side-by-side comparison module
- `src/dpm/pipeline.py`, `src/dpm/cli.py` — pipeline + `dpm` CLI
- `dashboard/app.py` — streamlit playground
- `tests/` — pytest suite
- `.github/workflows/ci.yml` — runs lint, tests, and the pipeline on push

## CLI

```
dpm simulate    write a synthetic dataset
dpm describe    pooled correlations + ICC for an existing CSV
dpm run         the full pipeline
dpm compare     prototype OLS vs new mixed model on the same data
dpm power       just the power grid (slow)
dpm report      rebuild REPORT.md from existing results/
```

`dpm <command> --help` for options. `python -m dpm` works the same as `dpm`
if the entry point isn't on your PATH.

## Some honest caveats

A few things I won't pretend are perfect:

- The power analysis uses the same DGP the analysis was written against, so
  the numbers are calibrated against my own simulator, not reality. Read them
  as a sanity check on the inferential machinery, not as something you'd put
  in a grant.
- `statsmodels.MixedLM` is REML-only and doesn't natively do Poisson, which
  is what you'd really want for the compulsion counts. For real data I'd
  probably reach for `lme4` or `glmmTMB` in R. I stayed in Python here because
  it kept things in one language and the continuous-ish outcomes (stress,
  outside-time) carry most of the story anyway.
- Cluster bootstrap with small N has known coverage issues. Wild cluster
  bootstrap would be a strict improvement. I didn't get there.
- The original prototype had a couple of Jupyter notebooks. I didn't port
  them — the saved figures and the generated report cover the same ground
  and are easier to keep in sync.

## License

MIT — see `LICENSE`.
