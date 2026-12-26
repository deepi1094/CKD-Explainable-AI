"""Export the additive model as plain numbers.

The dashboard scores people in the browser from this table, so no health answers leave the
page. Each numeric feature becomes its contribution at every step of its range; each category
becomes one number per level. Adding the base and one entry per feature gives the log-odds.
"""

from typing import Any

import numpy as np
import pandas as pd

from ckd_xai.data.features import FEATURES
from ckd_xai.modeling.explain import AdditiveExplainer


def _grid(values: pd.Series, step: float) -> np.ndarray:
    first, last = np.ceil(values.min() / step - 1e-9), np.floor(values.max() / step + 1e-9)
    return np.arange(first, last + 1) * step + 0.0  # turns -0.0 into 0.0


def scored_range(explainer: AdditiveExplainer, name: str) -> list[float]:
    """Values past these ends score like the end itself, because so few people are there."""
    block = explainer.pipeline.named_steps["prepare"].named_transformers_[name]
    return [round(float(v), 1) for v in block.named_steps["percentileclipper"].bounds_.ravel()]


def build_scorecard(explainer: AdditiveExplainer, x_train: pd.DataFrame) -> dict[str, Any]:
    blank = pd.DataFrame([dict.fromkeys(x_train.columns, np.nan)])
    missing = explainer.contributions(blank).iloc[0]
    features = []
    for name in x_train.columns:
        spec, column = FEATURES[name], x_train[name].dropna()
        grid = _grid(column, spec.step) if spec.is_numeric else np.arange(float(len(spec.levels)))
        rows = pd.DataFrame(np.nan, index=range(len(grid)), columns=x_train.columns)
        rows[name] = grid
        entry: dict[str, Any] = {
            "name": name,
            "label": spec.label,
            "group": spec.group,
            "missing": round(float(missing[name]), 6),
            "points": explainer.contributions(rows)[name].round(6).tolist(),
        }
        if spec.is_numeric:
            counts, edges = np.histogram(column, bins=24)
            entry |= {
                "kind": "number",
                "unit": spec.unit,
                "step": spec.step,
                "min": round(float(grid[0]), 6),
                "max": round(float(grid[-1]), 6),
                "scored": scored_range(explainer, name),
                "limits": list(spec.limits or ()),
                "median": round(float(round(column.median() / spec.step) * spec.step), 6),
                "p05": float(column.quantile(0.05)),
                "p95": float(column.quantile(0.95)),
                "histogram": {
                    "counts": counts.tolist(),
                    "edges": np.round(edges, 3).tolist(),
                },
            }
        else:
            shares = column.value_counts(normalize=True)
            entry |= {
                "kind": "choice",
                "levels": list(spec.levels),
                "shares": [round(float(shares.get(float(i), 0)), 4) for i in range(len(grid))],
            }
        features.append(entry)
    return {"base": round(explainer.base, 6), "features": features}
