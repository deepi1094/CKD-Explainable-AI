"""Paths and constants shared by every stage."""

import os
from pathlib import Path


def _project_root() -> Path:
    """The checkout this package sits in, or the working folder for a plain pip install."""
    if chosen := os.environ.get("CKD_XAI_ROOT"):
        return Path(chosen).expanduser().resolve()
    checkout = Path(__file__).resolve().parents[2]
    return checkout if (checkout / "pyproject.toml").exists() else Path.cwd()


ROOT = _project_root()
RAW_DIR = ROOT / "data" / "raw" / "2021-2023"
ARTIFACT_DIR = ROOT / "artifacts"
MODEL_PATH = ARTIFACT_DIR / "model.joblib"
REPORT_PATH = ARTIFACT_DIR / "report.json"
STATIC_DIR = ROOT / "dashboard" / "static"

SEED = 42
TARGET = "ckd_pattern"
# The kidney markers come from the fasting/phlebotomy files, so their weight applies.
WEIGHT = "WTPH2YR"
TARGET_SENSITIVITY = 0.80
