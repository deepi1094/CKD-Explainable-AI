"""The model inputs: how each is derived from NHANES, and how it is described to people.

This registry is the only place that lists features. Training, the API schema, the exported
scorecard and the dashboard form all read it.
"""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import pandas as pd

# Columns that define the target, or are kidney-function laboratory results in their own right.
LEAKY_COLUMNS = {"URDACT", "URXUMA", "URXUCR", "LBXSCR", "LBXSBU", "LBXSUA", "eGFR"}


@dataclass(frozen=True)
class Feature:
    name: str
    label: str
    group: str
    sources: tuple[str, ...]
    derive: Callable[[pd.DataFrame], pd.Series]
    unit: str = ""
    step: float = 1.0
    # Physically plausible limits for input validation, wider than the training range.
    limits: tuple[float, float] | None = None
    levels: tuple[str, ...] = ()

    @property
    def is_numeric(self) -> bool:
        return not self.levels


def _number(column: str) -> Callable[[pd.DataFrame], pd.Series]:
    return lambda raw: raw[column]


def _codes(column: str, mapping: dict[int, int]) -> Callable[[pd.DataFrame], pd.Series]:
    """Codes outside the mapping (7 refused, 9 don't know) become missing."""
    return lambda raw: raw[column].map(mapping).astype(float)


def _mean_of(prefix: str) -> Callable[[pd.DataFrame], pd.Series]:
    return lambda raw: raw[[f"{prefix}{i}" for i in (1, 2, 3)]].mean(axis=1)


def _smoking(raw: pd.DataFrame) -> pd.Series:
    ever, now = raw["SMQ020"], raw["SMQ040"]
    values = np.select([ever == 2, now == 3, now.isin([1, 2])], [0.0, 1.0, 2.0], np.nan)
    return pd.Series(values, index=raw.index)


HEART_COLUMNS = ("MCQ160B", "MCQ160C", "MCQ160D", "MCQ160E")


def _heart_disease(raw: pd.DataFrame) -> pd.Series:
    answers = raw[list(HEART_COLUMNS)]
    any_yes, all_no = (answers == 1).any(axis=1), (answers == 2).all(axis=1)
    return pd.Series(np.select([any_yes, all_no], [1.0, 0.0], np.nan), index=raw.index)


YES_NO = {1: 1, 2: 0}
NO_YES_LEVELS = ("No", "Yes")

_ALL = (
    Feature("age", "Age", "About", ("RIDAGEYR",), _number("RIDAGEYR"), "years", 1, (18, 120)),
    Feature(
        "sex",
        "Sex",
        "About",
        ("RIAGENDR",),
        _codes("RIAGENDR", {1: 0, 2: 1}),
        levels=("Male", "Female"),
    ),
    Feature(
        "income_ratio",
        "Income to poverty ratio",
        "About",
        ("INDFMPIR",),
        _number("INDFMPIR"),
        "times the poverty line",
        0.1,
        (0, 5),
    ),
    Feature(
        "smoking",
        "Smoking",
        "About",
        ("SMQ020", "SMQ040"),
        _smoking,
        levels=("Never", "Former", "Current"),
    ),
    Feature(
        "bmi",
        "Body mass index",
        "Measured",
        ("BMXBMI",),
        _number("BMXBMI"),
        "kg/m²",
        0.1,
        (10, 100),
    ),
    Feature("waist", "Waist", "Measured", ("BMXWAIST",), _number("BMXWAIST"), "cm", 1, (40, 220)),
    Feature(
        "systolic",
        "Systolic pressure",
        "Measured",
        tuple(f"BPXOSY{i}" for i in (1, 2, 3)),
        _mean_of("BPXOSY"),
        "mmHg",
        1,
        (60, 260),
    ),
    Feature(
        "diastolic",
        "Diastolic pressure",
        "Measured",
        tuple(f"BPXODI{i}" for i in (1, 2, 3)),
        _mean_of("BPXODI"),
        "mmHg",
        1,
        (30, 160),
    ),
    Feature(
        "pulse",
        "Resting pulse",
        "Measured",
        tuple(f"BPXOPLS{i}" for i in (1, 2, 3)),
        _mean_of("BPXOPLS"),
        "beats/min",
        1,
        (30, 200),
    ),
    Feature(
        "hypertension",
        "Told of high blood pressure",
        "History",
        ("BPQ020",),
        _codes("BPQ020", YES_NO),
        levels=NO_YES_LEVELS,
    ),
    Feature(
        "diabetes",
        "Diabetes",
        "History",
        ("DIQ010",),
        _codes("DIQ010", {2: 0, 3: 1, 1: 2}),
        levels=("No", "Borderline", "Yes"),
    ),
    Feature(
        "high_cholesterol",
        "Told of high cholesterol",
        "History",
        ("BPQ080",),
        _codes("BPQ080", YES_NO),
        levels=NO_YES_LEVELS,
    ),
    Feature(
        "cholesterol_medicine",
        "Takes cholesterol medicine",
        "History",
        ("BPQ101D",),
        _codes("BPQ101D", YES_NO),
        levels=NO_YES_LEVELS,
    ),
    Feature(
        "heart_disease",
        "Heart disease or heart attack",
        "History",
        HEART_COLUMNS,
        _heart_disease,
        levels=NO_YES_LEVELS,
    ),
    Feature(
        "stroke", "Stroke", "History", ("MCQ160F",), _codes("MCQ160F", YES_NO), levels=NO_YES_LEVELS
    ),
    Feature(
        "ethnicity",
        "Race and ethnicity",
        "Audit only",
        ("RIDRETH1",),
        _codes("RIDRETH1", {i: i - 1 for i in range(1, 6)}),
        levels=("Mexican American", "Other Hispanic", "White", "Black", "Other or multiracial"),
    ),
)

FEATURES: dict[str, Feature] = {f.name: f for f in _ALL}

# Everything a clinic can ask or measure without a needle or a urine sample. Race and
# ethnicity is kept out of the model and used only to audit it.
CLINIC_FEATURES = [f.name for f in _ALL if f.name != "ethnicity"]

# The eight inputs of the first version of this project, for the like-for-like comparison.
ORIGINAL_FEATURES = [
    "ethnicity",
    "diabetes",
    "hypertension",
    "high_cholesterol",
    "cholesterol_medicine",
    "income_ratio",
    "bmi",
    "waist",
]


def build_features(raw: pd.DataFrame) -> pd.DataFrame:
    """Derive every registered feature. Raises KeyError naming absent source columns."""
    needed = {c for f in _ALL for c in f.sources}
    if absent := sorted(needed - set(raw.columns)):
        raise KeyError(f"Source columns not found: {', '.join(absent)}")
    return pd.DataFrame({f.name: f.derive(raw).astype(float) for f in _ALL})
