"""Shared fixtures: a small synthetic NHANES-shaped table, so tests need no download."""

import numpy as np
import pandas as pd
import pytest


def synthetic_nhanes() -> pd.DataFrame:
    """Merged raw columns for 600 synthetic adults with a learnable signal."""
    rng = np.random.default_rng(7)
    n = 600
    age = rng.integers(18, 81, n).astype(float)
    sbp = rng.normal(122, 16, n)
    creatinine = np.clip(rng.normal(0.7 + age / 200, 0.2, n), 0.3, None)
    frame = pd.DataFrame(
        {
            "SEQN": np.arange(1, n + 1, dtype=float),
            "WTPH2YR": rng.uniform(5_000, 60_000, n),
            "RIDAGEYR": age,
            "RIAGENDR": rng.choice([1.0, 2.0], n),
            "KIQ022": rng.choice([1.0, 2.0, np.nan], n, p=[0.04, 0.9, 0.06]),
            "RIDEXPRG": rng.choice([1.0, 2.0, np.nan], n, p=[0.02, 0.2, 0.78]),
            "RIDRETH1": rng.choice([1.0, 2.0, 3.0, 4.0, 5.0], n),
            "INDFMPIR": rng.uniform(0, 5, n),
            "URDACT": np.exp(rng.normal(1.5 + age / 60, 1.0, n)),
            "LBXSCR": creatinine,
            "BMXBMI": rng.normal(29, 6, n),
            "BMXWAIST": rng.normal(99, 15, n),
            "BPQ020": rng.choice([1.0, 2.0], n),
            "BPQ080": rng.choice([1.0, 2.0], n),
            "BPQ101D": rng.choice([1.0, 2.0], n),
            "DIQ010": rng.choice([1.0, 2.0, 3.0], n, p=[0.15, 0.8, 0.05]),
            "SMQ020": rng.choice([1.0, 2.0], n),
            "MCQ160B": 2.0,
            "MCQ160C": 2.0,
            "MCQ160D": 2.0,
            "MCQ160E": 2.0,
            "MCQ160F": rng.choice([1.0, 2.0], n, p=[0.05, 0.95]),
        }
    )
    frame["SMQ040"] = np.where(frame["SMQ020"] == 1, rng.choice([1.0, 2.0, 3.0], n), np.nan)
    for i in (1, 2, 3):
        frame[f"BPXOSY{i}"] = sbp + rng.normal(0, 3, n)
        frame[f"BPXODI{i}"] = sbp * 0.6 + rng.normal(0, 3, n)
        frame[f"BPXOPLS{i}"] = rng.normal(72, 10, n)
    frame.loc[::9, "INDFMPIR"] = np.nan
    return frame


@pytest.fixture
def raw() -> pd.DataFrame:
    return synthetic_nhanes()
