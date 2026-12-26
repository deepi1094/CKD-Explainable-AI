"""Exact explanations for the additive model, and SHAP values for the tree models."""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline


@dataclass(frozen=True)
class AdditiveExplainer:
    """Splits the log-odds into one contribution per feature.

    For an additive model the Shapley value of a feature is its own term minus that term's
    average over the background, so no sampling or approximation is involved.
    """

    pipeline: Pipeline
    centre: pd.Series
    base: float

    @classmethod
    def from_pipeline(cls, pipeline: Pipeline, background: pd.DataFrame) -> "AdditiveExplainer":
        terms = _terms(pipeline, background)
        centre = terms.mean()
        base = float(pipeline.named_steps["model"].intercept_[0] + centre.sum())
        return cls(pipeline, centre, base)

    def contributions(self, x: pd.DataFrame) -> pd.DataFrame:
        return _terms(self.pipeline, x) - self.centre


def _terms(pipeline: Pipeline, x: pd.DataFrame) -> pd.DataFrame:
    prepare, model = pipeline.named_steps["prepare"], pipeline.named_steps["model"]
    weighted = np.asarray(prepare.transform(x)) * model.coef_[0]
    return pd.DataFrame(
        {
            name: weighted[:, columns].sum(axis=1)
            for name, columns in prepare.output_indices_.items()
            if name != "remainder"
        },
        index=x.index,
    )


def tree_importance(pipeline: Pipeline, x: pd.DataFrame) -> pd.Series:
    """Mean absolute SHAP value per feature for a tree ensemble."""
    import shap  # heavy, and only training needs it

    prepared = pipeline.named_steps["prepare"].transform(x)
    values = np.asarray(shap.TreeExplainer(pipeline.named_steps["model"]).shap_values(prepared))
    if values.ndim == 3:  # forests return one slice per class
        values = values[..., 1]
    return pd.Series(np.abs(values).mean(axis=0), index=x.columns)
