"""Synthetic EMA data generator — straight port of the prototype.

Kept deliberately close to the original so the reanalysis is reproducible
against the same data. A richer generative model lives in `generate_v2`
which we'll switch to once we want individual differences and AR(1) noise.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


COLUMNS = ["Participant", "Day", "TimeBin", "Stress", "OutsideTime", "Compulsions"]


def generate_synthetic_data(
    n_participants: int = 10,
    n_days: int = 3,
    n_bins: int = 12,
    seed: int = 42,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    participants = [f"P{i}" for i in range(1, n_participants + 1)]
    rows = []

    for p in participants:
        base_stress = rng.integers(2, 6)

        for d in range(n_days):
            for b in range(n_bins):
                circadian = np.sin(b / n_bins * 2 * np.pi) + 1
                stress = base_stress + circadian + rng.normal(0, 0.5)
                outside = max(0.0, rng.normal(1.5 - stress * 0.2, 0.5))
                compulsion = int(max(0, rng.poisson(stress / 2)))
                rows.append([p, d, b, stress, outside, compulsion])

    return pd.DataFrame(rows, columns=COLUMNS)
