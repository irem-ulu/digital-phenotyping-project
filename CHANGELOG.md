# Changelog

All notable changes to this project will be documented here. Format
inspired by [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- `dpm describe` — quick pooled correlations + ICC table for a CSV.
- `dpm --version` / `-V` flag.
- `python -m dpm` entry point (parallel to the installed `dpm` script).
- Streamlit dashboard (`dashboard/app.py`) — live mixed-effect refit
  on simulator slider changes. Install with `pip install -e .[dashboard]`.
- `dpm compare` CLI command — runs the prototype's OLS and the new
  MixedLM on the same legacy seed and prints the deltas.
- Auto-generated `REPORT.md` from pipeline outputs.
- Simulation-based power grid (`dpm power`) reporting separate within
  and between-person power.
- Cluster bootstrap for coefficient CIs (resamples participants).
- Leave-one-participant-out sensitivity check.
- Multi-lag bidirectional dynamic regression (stress ↔ compulsions).
- DAG renderer that reads `CAUSAL_DAG` from the simulator so the
  picture cannot drift from the code.
- pytest suite, GitHub Actions CI, ruff config, pre-commit hooks.
- Makefile with `setup / test / lint / run / report / compare / power
  / dashboard / clean` targets.

### Changed
- Pooled OLS replaced with mixed-effects models (random intercept per
  participant) across the whole pipeline.
- Time-varying predictors split into within- and between-person
  components (Hamaker centering).
- Visualisations save to `results/figures/` instead of `plt.show()`.
- Prototype `main.py` replaced with `dpm.pipeline` + typer CLI.

### Preserved from the prototype
- `dpm.data.generate.generate_synthetic_data` — the original generator,
  kept verbatim so legacy results stay reproducible.

## [0.1.0] — Initial commit

- Initial scaffolding from the prototype project.
