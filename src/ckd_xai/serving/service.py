"""Load the trained model and explain one person at a time."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import sklearn

from ckd_xai.config import MODEL_PATH
from ckd_xai.data.features import CLINIC_FEATURES, FEATURES
from ckd_xai.modeling.explain import AdditiveExplainer


class ModelUnavailableError(RuntimeError):
    """The model file is absent or was built with an incompatible library version."""


@dataclass(frozen=True)
class RiskService:
    explainer: AdditiveExplainer
    threshold: float
    ranges: dict[str, tuple[float, float]]
    version: str

    @classmethod
    def load(cls, path: Path = MODEL_PATH) -> "RiskService":
        if not path.exists():
            raise ModelUnavailableError(f"No model at {path}. Run `ckd-xai train`.")
        try:
            bundle = dict(joblib.load(path))
            built = bundle.pop("sklearn")
        except Exception as error:  # a damaged pickle can raise almost anything
            raise ModelUnavailableError(
                f"The model at {path} cannot be read. Run `ckd-xai train`."
            ) from error
        if built.split(".")[:2] != sklearn.__version__.split(".")[:2]:
            raise ModelUnavailableError(
                f"Model built with scikit-learn {built}, but {sklearn.__version__} is installed."
            )
        service = cls(**bundle)
        if list(service.explainer.centre.index) != CLINIC_FEATURES:
            raise ModelUnavailableError(
                "The model was trained on other inputs than this version uses. Run `ckd-xai train`."
            )
        return service

    def assess(self, answers: dict[str, Any]) -> dict[str, Any]:
        """Score one person. Categories are given as their level names."""
        row = {name: self._encode(name, answers.get(name)) for name in CLINIC_FEATURES}
        x = pd.DataFrame([row])
        parts = self.explainer.contributions(x).iloc[0]
        log_odds = self.explainer.base + float(parts.sum())
        risk = 1 / (1 + np.exp(-log_odds))
        ordered = parts.reindex(parts.abs().sort_values(ascending=False).index)
        return {
            "risk": float(risk),
            "threshold": self.threshold,
            "flagged": bool(risk >= self.threshold),
            "average_risk": float(1 / (1 + np.exp(-self.explainer.base))),
            "contributions": [
                {
                    "feature": name,
                    "label": FEATURES[str(name)].label,
                    "log_odds": float(value),
                    "odds_ratio": float(np.exp(value)),
                    "answered": answers.get(str(name)) is not None,
                }
                for name, value in ordered.items()
            ],
            "notes": self._notes(row),
            "model_version": self.version,
        }

    @staticmethod
    def _encode(name: str, value: Any) -> float:
        if value is None:
            return np.nan
        spec = FEATURES[name]
        return float(value) if spec.is_numeric else float(spec.levels.index(value))

    def _notes(self, row: dict[str, float]) -> list[str]:
        notes = []
        for name, (low, high) in self.ranges.items():
            value = row[name]
            if not np.isnan(value) and not low <= value <= high:
                edge = low if value < low else high
                notes.append(
                    f"{FEATURES[name].label}: too few people in the study were "
                    f"{'below' if value < low else 'above'} {edge:g}. It was scored as {edge:g}."
                )
        return notes
