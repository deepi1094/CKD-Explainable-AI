"""Download and merge the NHANES August 2021 - August 2023 public files."""

import hashlib
import logging
import shutil
import time
import urllib.request
from functools import reduce
from pathlib import Path

import pandas as pd

from ckd_xai.config import RAW_DIR

log = logging.getLogger(__name__)

BASE_URL = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles"
# SHA-256 of each file as published when the model was trained.
FILES = {
    "DEMO_L": "ca4374a158b493b8b0163e1388da21d57a18d1b9cecff2aa4e2fa2bec494fe23",
    "ALB_CR_L": "6f34b5fec046488bea4d4fd1af3b0ce79be47c69bfb5ad251f4206ec9146815f",
    "BIOPRO_L": "912b345aad6b71d53a3bc299a7f3bb0d5530e9fa5b6e76d2d00103979861a476",
    "BMX_L": "44440c416d9ad709e8b1708a5975378ab4d5b18edc39eb5015c2ae7186500170",
    "BPQ_L": "0acde3af0526c375942fe0735e3bf69a0422bcbc606f98a478209d2f47baa4b5",
    "DIQ_L": "9535a023673ae869afae19d842d8679e06f6a464606ac15900686b41ef05090f",
    "BPXO_L": "189aa9bed689d2c69cf8d780b01de85073276fea5694dd52cdf696229f9054a6",
    "SMQ_L": "abbefebfa5585b1e19c079fa14be20c113a4649318070197214b258d05b93c50",
    "MCQ_L": "0889bb3eaa5adedf1a11c4af2d4776fc4c4c3cfdeea24fcedb77c4636b478f61",
    "KIQ_U_L": "2f114aeee6e9c7bc9381729b95a6685e28f35c3fbc26558ca8b9458bf4bf3437",
}
XPT_MAGIC = b"HEADER RECORD*******LIBRARY HEADER RECORD"


def download(raw_dir: Path = RAW_DIR, *, force: bool = False) -> None:
    """Fetch each missing file. The CDC site answers unknown paths with an HTML page and
    status 200, so the content is checked before it replaces anything."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        target = raw_dir / f"{name}.xpt"
        if target.exists() and not force:
            continue
        partial = target.with_suffix(".part")
        log.info("Downloading %s", name)
        try:
            _fetch(f"{BASE_URL}/{name}.xpt", partial)
            with partial.open("rb") as handle:
                if handle.read(len(XPT_MAGIC)) != XPT_MAGIC:
                    raise ValueError(f"{name}: the server did not return a SAS transport file")
            partial.replace(target)
        finally:
            partial.unlink(missing_ok=True)


def _fetch(url: str, target: Path, attempts: int = 3) -> None:
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(url, timeout=60) as response, target.open("wb") as handle:
                shutil.copyfileobj(response, handle)
            return
        except OSError as error:
            if attempt == attempts:
                raise OSError(f"Could not download {url}: {error}") from error
            log.warning("Attempt %d failed (%s). Trying again.", attempt, error)
            time.sleep(2**attempt)


def changed_files(raw_dir: Path = RAW_DIR) -> list[str]:
    """Files that differ from the ones the published results were made with."""
    return [
        name
        for name, expected in FILES.items()
        if hashlib.sha256((raw_dir / f"{name}.xpt").read_bytes()).hexdigest() != expected
    ]


def read_file(path: Path) -> pd.DataFrame:
    """Read one transport file and repair zeros.

    pandas decodes the SAS transport zero as 5.4e-79. No NHANES variable is that small,
    so anything below 1e-70 is a zero.
    """
    frame = pd.read_sas(path, format="xport", encoding="ISO-8859-1")
    numbers = frame.select_dtypes("number")
    frame[numbers.columns] = numbers.mask(numbers.abs() < 1e-70, 0.0)
    return frame


def load_merged(raw_dir: Path = RAW_DIR) -> pd.DataFrame:
    """Join all files on the participant number, one row per person."""
    missing = [name for name in FILES if not (raw_dir / f"{name}.xpt").exists()]
    if missing:
        raise FileNotFoundError(
            f"Missing NHANES files in {raw_dir}: {', '.join(missing)}. Run `ckd-xai download`."
        )
    frames = [read_file(raw_dir / f"{name}.xpt") for name in FILES]
    # Survey weights repeat across the laboratory files: keep the first copy of each column.
    seen: set[str] = set()
    for i, frame in enumerate(frames):
        frames[i] = frame.drop(columns=[c for c in frame if c in seen and c != "SEQN"])
        seen |= set(frame.columns)
    return reduce(
        lambda left, right: left.merge(right, on="SEQN", how="outer", validate="one_to_one"),
        frames,
    )
