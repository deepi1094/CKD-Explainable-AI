"""Metrics, uncertainty, calibration and subgroup checks."""

from typing import Any

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    precision_recall_curve,
    roc_auc_score,
    roc_curve,
)

from ckd_xai.config import SEED

SCORES = {"pr_auc": average_precision_score, "roc_auc": roc_auc_score, "brier": brier_score_loss}


def threshold_for_sensitivity(y: np.ndarray, p: np.ndarray, sensitivity: float) -> float:
    """Highest threshold (flag when p >= t) that still finds the requested share of positives."""
    positives = np.sort(np.asarray(p)[np.asarray(y) == 1])[::-1]
    if not len(positives):
        raise ValueError("no positive cases")
    needed = int(np.ceil(sensitivity * len(positives) - 1e-9))
    return float(positives[max(needed, 1) - 1])


def _ratio(numerator: int, denominator: int) -> float | None:
    return numerator / denominator if denominator else None


def confusion_at(y: np.ndarray, p: np.ndarray, threshold: float) -> dict[str, Any]:
    """Counts and rates. A rate with nobody in its denominator is None, not zero."""
    actual, flagged = np.asarray(y).astype(bool), np.asarray(p) >= threshold
    tp, fp = int((flagged & actual).sum()), int((flagged & ~actual).sum())
    fn, tn = int((~flagged & actual).sum()), int((~flagged & ~actual).sum())
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "sensitivity": _ratio(tp, tp + fn),
        "specificity": _ratio(tn, tn + fp),
        "precision": _ratio(tp, tp + fp),
        "npv": _ratio(tn, tn + fn),
        "accuracy": (tp + tn) / len(actual),
        "f1": _ratio(2 * tp, 2 * tp + fp + fn),
    }


def _resamples(y: np.ndarray, n_boot: int) -> list[np.ndarray]:
    """Bootstrap within each class, so every resample has both."""
    rng = np.random.default_rng(SEED)
    groups = [np.flatnonzero(y == c) for c in (0, 1)]
    return [
        np.concatenate([rng.choice(g, len(g), replace=True) for g in groups]) for _ in range(n_boot)
    ]


def scores_with_intervals(y: np.ndarray, p: np.ndarray, n_boot: int = 1000) -> dict[str, Any]:
    y, p = np.asarray(y), np.asarray(p)
    resamples = _resamples(y, n_boot)
    result = {}
    for name, score in SCORES.items():
        low, high = np.percentile([score(y[i], p[i]) for i in resamples], [2.5, 97.5])
        result[name] = {"value": float(score(y, p)), "low": float(low), "high": float(high)}
    return result


def paired_bootstrap(
    y: np.ndarray, p_old: np.ndarray, p_new: np.ndarray, n_boot: int = 2000
) -> dict[str, Any]:
    """Difference (new - old) on the same people, with a 95% interval."""
    y, p_old, p_new = map(np.asarray, (y, p_old, p_new))
    resamples = _resamples(y, n_boot)
    result = {}
    for name in ("pr_auc", "roc_auc"):
        score = SCORES[name]
        deltas = [score(y[i], p_new[i]) - score(y[i], p_old[i]) for i in resamples]
        low, high = np.percentile(deltas, [2.5, 97.5])
        result[name] = {
            "delta": float(score(y, p_new) - score(y, p_old)),
            "low": float(low),
            "high": float(high),
        }
    return result


def curves(y: np.ndarray, p: np.ndarray, points: int = 120) -> dict[str, list[list[float]]]:
    """ROC and precision-recall curves, thinned for drawing."""
    fpr, tpr, _ = roc_curve(y, p)
    precision, recall, _ = precision_recall_curve(y, p)

    def thin(x: np.ndarray, v: np.ndarray) -> list[list[float]]:
        keep = np.unique(np.linspace(0, len(x) - 1, points).astype(int))
        return [[round(float(x[i]), 4), round(float(v[i]), 4)] for i in keep]

    return {"roc": thin(fpr, tpr), "pr": thin(recall[::-1], precision[::-1])}


def calibration_bins(y: np.ndarray, p: np.ndarray, bins: int = 8) -> list[dict[str, float]]:
    """Predicted against observed risk in equal-sized groups."""
    frame = pd.DataFrame({"y": np.asarray(y), "p": np.asarray(p)})
    groups = frame.groupby(pd.qcut(frame["p"], bins, duplicates="drop"), observed=True)
    return [
        {"predicted": float(g["p"].mean()), "observed": float(g["y"].mean()), "n": len(g)}
        for _, g in groups
    ]


def calibration_fit(y: np.ndarray, p: np.ndarray) -> dict[str, float]:
    """Slope 1 and intercept 0 are perfect. A slope below 1 means risks are too extreme."""
    logit = np.log(p / (1 - p)).reshape(-1, 1)
    fit = LogisticRegression(alpha=0, max_iter=1000).fit(logit, y)
    return {"slope": float(fit.coef_[0][0]), "intercept": float(fit.intercept_[0])}


def weighted_rates(
    y: np.ndarray, p: np.ndarray, weights: np.ndarray, threshold: float
) -> dict[str, float]:
    """Rates with survey weights: what to expect among US adults, not among those sampled."""
    actual, flagged, w = np.asarray(y) == 1, np.asarray(p) >= threshold, np.nan_to_num(weights)
    return {
        "sensitivity": float(w[actual & flagged].sum() / w[actual].sum()),
        "specificity": float(w[~actual & ~flagged].sum() / w[~actual].sum()),
        "held": float(w[flagged].sum() / w.sum()),
    }


def wilson(successes: int, total: int, z: float = 1.96) -> list[float] | None:
    """95% range for a share. Stays inside 0 to 1 and works for small groups."""
    if not total:
        return None
    share, scale = successes / total, 1 + z**2 / total
    middle = (share + z**2 / (2 * total)) / scale
    reach = z / scale * np.sqrt(share * (1 - share) / total + z**2 / (4 * total**2))
    return [float(max(0.0, middle - reach)), float(min(1.0, middle + reach))]


def subgroup_report(
    y: np.ndarray, p: np.ndarray, groups: dict[str, pd.Series], threshold: float
) -> list[dict[str, Any]]:
    y, p = np.asarray(y), np.asarray(p)
    rows = []
    for attribute, labels in groups.items():
        for level in sorted(labels.dropna().unique()):
            mask = (labels == level).to_numpy()
            both_classes = len(np.unique(y[mask])) == 2
            rates = confusion_at(y[mask], p[mask], threshold)
            rows.append(
                {
                    "attribute": attribute,
                    "level": str(level),
                    "n": int(mask.sum()),
                    "positives": int(y[mask].sum()),
                    "roc_auc": float(roc_auc_score(y[mask], p[mask])) if both_classes else None,
                    "sensitivity_range": wilson(rates["tp"], rates["tp"] + rates["fn"]),
                    "specificity_range": wilson(rates["tn"], rates["tn"] + rates["fp"]),
                    **rates,
                }
            )
    return rows
