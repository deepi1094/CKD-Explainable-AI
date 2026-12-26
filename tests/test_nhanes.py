import io

import pandas as pd
import pytest

from ckd_xai.data import nhanes


def test_download_rejects_an_html_page_and_leaves_nothing_behind(tmp_path, monkeypatch):
    monkeypatch.setattr(
        nhanes.urllib.request, "urlopen", lambda *a, **k: io.BytesIO(b"<html>Not found</html>")
    )
    with pytest.raises(ValueError, match="SAS transport"):
        nhanes.download(tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_sas_zero_artifact_becomes_zero(tmp_path, monkeypatch):
    frame = pd.DataFrame({"SEQN": [1.0, 2.0], "A": [5.397605346934028e-79, 0.01]})
    monkeypatch.setattr(nhanes.pd, "read_sas", lambda *a, **k: frame)
    assert nhanes.read_file(tmp_path)["A"].tolist() == [0.0, 0.01]


def test_missing_files_are_named(tmp_path):
    with pytest.raises(FileNotFoundError, match="DEMO_L"):
        nhanes.load_merged(tmp_path)


def test_a_dropped_connection_is_tried_again(tmp_path, monkeypatch):
    calls = []

    def flaky(url, timeout):
        calls.append(url)
        if len(calls) == 1:
            raise OSError("connection reset")
        return io.BytesIO(nhanes.XPT_MAGIC)

    monkeypatch.setattr(nhanes.urllib.request, "urlopen", flaky)
    monkeypatch.setattr(nhanes.time, "sleep", lambda _: None)
    nhanes.download(tmp_path)
    assert len(calls) == len(nhanes.FILES) + 1


def test_a_revised_file_is_noticed(tmp_path):
    for name in nhanes.FILES:
        (tmp_path / f"{name}.xpt").write_bytes(b"revised")
    assert nhanes.changed_files(tmp_path) == list(nhanes.FILES)
