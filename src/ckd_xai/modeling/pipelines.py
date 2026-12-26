"""Model definitions. All preprocessing lives in the pipeline, so it is refitted per fold."""

import numpy as np
from sklearn.base import BaseEstimator, OneToOneFeatureMixin, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, SplineTransformer, StandardScaler

from ckd_xai.config import SEED
from ckd_xai.data.features import FEATURES


class PercentileClipper(OneToOneFeatureMixin, TransformerMixin, BaseEstimator):
    """Limit values to the training percentiles.

    Splines swing at the ends, where a handful of people decide the curve. Clipping keeps the
    outermost one percent on each side from getting its own, unsupported, effect.
    """

    def __init__(self, low: float = 1.0, high: float = 99.0):
        self.low = low
        self.high = high

    def fit(self, X, y=None):
        X = np.asarray(X, dtype=float)
        self.n_features_in_ = X.shape[1]
        self.bounds_ = np.nanpercentile(X, [self.low, self.high], axis=0)
        return self

    def transform(self, X):
        return np.clip(np.asarray(X, dtype=float), *self.bounds_)


def _category_encoder(name: str) -> Pipeline:
    levels = [float(i) for i in range(len(FEATURES[name].levels))]
    return make_pipeline(
        SimpleImputer(strategy="most_frequent"),
        OneHotEncoder(categories=[levels], drop="first", sparse_output=False),
    )


def _numeric_spline() -> Pipeline:
    # Constant extrapolation: a value past the training range scores like the nearest edge.
    return make_pipeline(
        SimpleImputer(strategy="median"),
        PercentileClipper(),
        SplineTransformer(n_knots=4, degree=3, knots="quantile", extrapolation="constant"),
        StandardScaler(),
    )


def additive_logistic(features: list[str], alpha: float = 20.0) -> Pipeline:
    """Logistic regression on per-feature curves.

    One transformer per feature keeps the model additive, which is what lets each prediction
    be split exactly into one contribution per feature.
    """
    blocks = [
        (name, _numeric_spline() if FEATURES[name].is_numeric else _category_encoder(name), [name])
        for name in features
    ]
    return Pipeline(
        [
            ("prepare", ColumnTransformer(blocks)),
            ("model", LogisticRegression(alpha=alpha, max_iter=5000)),
        ]
    )


def original_logistic(features: list[str], alpha: float = 1.0) -> Pipeline:
    """The first version's logistic regression: straight lines, one-hot categories."""
    blocks = [
        (
            name,
            make_pipeline(SimpleImputer(strategy="median"), StandardScaler())
            if FEATURES[name].is_numeric
            else _category_encoder(name),
            [name],
        )
        for name in features
    ]
    return Pipeline(
        [
            ("prepare", ColumnTransformer(blocks)),
            ("model", LogisticRegression(alpha=alpha, max_iter=5000)),
        ]
    )


def random_forest(min_samples_leaf: int = 12, max_features: float = 0.35) -> Pipeline:
    return Pipeline(
        [
            ("prepare", SimpleImputer(strategy="median")),
            (
                "model",
                RandomForestClassifier(
                    n_estimators=400,
                    min_samples_leaf=min_samples_leaf,
                    max_features=max_features,
                    random_state=SEED,
                ),
            ),
        ]
    )


def gradient_boosting(max_depth: int = 3, n_estimators: int = 150) -> Pipeline:
    return Pipeline(
        [
            ("prepare", SimpleImputer(strategy="median")),
            (
                "model",
                GradientBoostingClassifier(
                    n_estimators=n_estimators,
                    max_depth=max_depth,
                    learning_rate=0.04,
                    subsample=0.6,
                    max_features=0.5,
                    min_samples_leaf=25,
                    random_state=SEED,
                ),
            ),
        ]
    )
