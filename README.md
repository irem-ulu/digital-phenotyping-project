# digital-phenotyping-mock

Reanalysis sandbox for a small EMA-style synthetic dataset on stress,
outside-time, and compulsive behaviour. Builds on an earlier prototype but
swaps the naive OLS pipeline for multilevel models that respect the
within-person nesting (which the prototype ignored).

Work in progress — see TODO at bottom.

## Background

The original prototype simulated 10 participants × 3 days × 12 time bins of
self-reported stress, time spent outside, and compulsive behaviour counts,
then fit a sequence of OLS regressions and reported the coefficients as
if they were independent observations. That's the standard EMA pitfall: the
data are nested (observations within person, days within person) and
ignoring it inflates Type-I error and produces misleading effect sizes.

This repo redoes the analysis the way you'd actually report it:

- proper multilevel / mixed-effects models (random intercepts per person)
- within / between person decomposition of time-varying predictors
- multi-lag dynamic structure rather than a single lag-1 slope
- cluster bootstrap for inference robust to the small N
- simulation-based power analysis for the next study

## Layout

```
src/dpm/             package
  data/              data generation + IO
  analysis/          models
  viz/               plotting
tests/
results/             generated outputs (git-ignored)
```

## Running

TODO — CLI is being wired up.

## TODO

- [ ] mixed-effects models
- [ ] within/between decomposition
- [ ] bootstrap CIs
- [ ] power analysis
- [ ] CLI + report generation
- [ ] tests + CI
