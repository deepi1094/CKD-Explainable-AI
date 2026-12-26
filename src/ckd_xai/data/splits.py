"""Train, validation and test split."""

import pandas as pd

from ckd_xai.config import SEED, TARGET


def stratified_split(cohort: pd.DataFrame, seed: int = SEED) -> dict[str, pd.DataFrame]:
    """70/15/15 split within each class.

    The procedure is the one the first version used, step for step, because it puts the same
    834 people in the test set. That is what makes old and new results comparable.
    """
    parts: dict[str, list[pd.DataFrame]] = {"train": [], "validation": [], "test": []}
    for _, group in cohort.reset_index(drop=True).groupby(TARGET):
        shuffled = group.sample(frac=1, random_state=seed)
        n_train = round(len(shuffled) * 0.70)
        n_validation = round((len(shuffled) - n_train) * 0.50)
        parts["train"].append(shuffled.iloc[:n_train])
        parts["validation"].append(shuffled.iloc[n_train : n_train + n_validation])
        parts["test"].append(shuffled.iloc[n_train + n_validation :])
    return {
        name: pd.concat(frames).sample(frac=1, random_state=seed) for name, frames in parts.items()
    }
