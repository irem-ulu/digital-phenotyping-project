"""Bootstrap CIs for the mixed-effect coefficients."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pandas as pd


def bootstrap_coefficients(
    df: pd.DataFrame,
    fit_fn: Callable[[pd.DataFrame], pd.Series],
    n_iter: int = 500,
    seed: int = 0,
) -> pd.DataFrame:
    """Row-bootstrap CIs for whatever ``fit_fn(df)`` returns."""
    rng = np.random.default_rng(seed)
    samples = []
    for _ in range(n_iter):
        idx = rng.integers(0, len(df), size=len(df))
        sub = df.iloc[idx]
        try:
            samples.append(fit_fn(sub))
        except Exception:
            continue

    boot = pd.concat(samples, axis=1).T
    out = pd.DataFrame(
        {
            "beta_mean": boot.mean(),
            "ci_lo": boot.quantile(0.025),
            "ci_hi": boot.quantile(0.975),
        }
    )
    return out
