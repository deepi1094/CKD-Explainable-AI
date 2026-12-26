import json
import math

import pytest
from fastapi.testclient import TestClient

from ckd_xai.modeling import pipelines, train
from ckd_xai.serving.api import create_app
from ckd_xai.serving.service import ModelUnavailableError, RiskService
from conftest import synthetic_nhanes


@pytest.fixture(scope="module")
def artifacts(tmp_path_factory):
    """One quick end-to-end run on synthetic people, with a single setting per model."""
    folder = tmp_path_factory.mktemp("artifacts")
    forest = pipelines.random_forest().set_params(model__n_estimators=20)
    quick = {
        "additive_logistic": train.GRIDS["additive_logistic"],
        "random_forest": (forest, {"model__max_features": [0.35]}),
        "gradient_boosting": (pipelines.gradient_boosting(), {"model__n_estimators": [20]}),
    }
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(train, "GRIDS", quick)
        train.train(synthetic_nhanes(), folder, n_boot=20)
    return folder


@pytest.fixture
def client(artifacts, tmp_path):
    app = create_app(artifacts / "model.joblib", artifacts / "report.json", tmp_path)
    with TestClient(app) as c:
        yield c


def test_assess_explains_itself(client):
    body = client.post(
        "/api/v1/assess", json={"age": 70, "sex": "Female", "systolic": 150, "diastolic": 80}
    ).json()
    assert 0 < body["risk"] < 1
    assert body["flagged"] == (body["risk"] >= body["threshold"])
    answered = {c["feature"] for c in body["contributions"] if c["answered"]}
    assert answered == {"age", "sex", "systolic", "diastolic"}


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"age": 40},
        {"age": 17, "sex": "Male"},
        {"age": 40, "sex": "Other"},
        {"age": 40, "sex": "Male", "systolic": 80, "diastolic": 90},
        {"age": 40, "sex": "Male", "bmi": -1},
        {"age": 40, "sex": "Male", "creatinine": 1.1},
        {"age": "NaN", "sex": "Male"},
        {"age": "74", "sex": "Male"},
        {"age": 40, "sex": "Male", "income_ratio": True},
    ],
)
def test_bad_input_is_refused(client, payload):
    assert client.post("/api/v1/assess", json=payload).status_code == 422


def test_out_of_range_input_is_scored_at_the_edge_and_says_so(client):
    body = client.post("/api/v1/assess", json={"age": 95, "sex": "Male"}).json()
    at_edge = client.post("/api/v1/assess", json={"age": 80, "sex": "Male"}).json()
    assert body["risk"] == pytest.approx(at_edge["risk"])
    assert "Age: too few people in the study were above" in body["notes"][0]


def test_missing_model_degrades_instead_of_crashing(tmp_path):
    app = create_app(tmp_path / "none.joblib", tmp_path / "none.json", tmp_path)
    with TestClient(app) as c:
        health = c.get("/api/v1/health")
        assert (health.status_code, health.json()["status"]) == (503, "degraded")
        assert c.post("/api/v1/assess", json={"age": 40, "sex": "Male"}).status_code == 503
        assert c.get("/api/v1/report").status_code == 503
    with pytest.raises(ModelUnavailableError):
        RiskService.load(tmp_path / "none.joblib")


def test_scorecard_reproduces_the_model(artifacts):
    """The browser adds up table entries. The sum has to equal the Python model."""
    card = json.loads((artifacts / "report.json").read_text())["scorecard"]
    for case in json.loads((artifacts / "golden.json").read_text()):
        total = card["base"]
        for f in card["features"]:
            value = case["input"][f["name"]]
            if value is None:
                total += f["missing"]
            else:
                offset = (value - f["min"]) / f["step"] if f["kind"] == "number" else value
                total += f["points"][round(offset)]
        assert 1 / (1 + math.exp(-total)) == pytest.approx(case["risk"], abs=1e-4)


@pytest.mark.parametrize("number", ["NaN", "Infinity", "-Infinity", "1e999"])
def test_numbers_json_cannot_carry_are_refused_not_a_crash(client, number):
    response = client.post(
        "/api/v1/assess",
        content=f'{{"age": {number}, "sex": "Male"}}',
        headers={"content-type": "application/json"},
    )
    assert response.status_code == 422


def test_refusals_do_not_repeat_the_answers(client):
    response = client.post("/api/v1/assess", json={"age": 40, "sex": "Male", "bmi": 987.5})
    assert "987.5" not in response.text


def test_every_clipped_value_is_reported(client):
    """The model limits numbers to the 1st to 99th percentile. A note has to say when."""
    base = {"age": 40, "sex": "Male"}
    ranges = client.app.state.service.ranges
    low, high = ranges["bmi"]
    inside = client.post("/api/v1/assess", json={**base, "bmi": high}).json()
    outside = client.post("/api/v1/assess", json={**base, "bmi": high + 5}).json()
    assert inside["notes"] == []
    assert len(outside["notes"]) == 1
    assert outside["risk"] == pytest.approx(inside["risk"], abs=1e-3)
    assert low < high


@pytest.mark.parametrize("content", [b"", b"garbage", b"<html></html>"])
def test_damaged_model_degrades_instead_of_crashing(tmp_path, content):
    path = tmp_path / "model.joblib"
    path.write_bytes(content)
    with TestClient(create_app(path, tmp_path / "none.json", tmp_path)) as c:
        assert c.get("/api/v1/health").status_code == 503


def test_model_trained_on_other_inputs_is_refused(artifacts, monkeypatch):
    monkeypatch.setattr("ckd_xai.serving.service.CLINIC_FEATURES", ["age", "sex"])
    with pytest.raises(ModelUnavailableError, match="other inputs"):
        RiskService.load(artifacts / "model.joblib")


def test_page_is_locked_down_and_answers_are_not_cached(artifacts, tmp_path):
    (tmp_path / "index.html").write_text("<html></html>")
    app = create_app(artifacts / "model.joblib", artifacts / "report.json", tmp_path)
    with TestClient(app) as c:
        assert "default-src 'none'" in c.get("/").headers["content-security-policy"]
        answer = c.post("/api/v1/assess", json={"age": 40, "sex": "Male"})
        assert answer.headers["cache-control"] == "no-store"


def test_nobody_out_of_scope_reaches_the_report(artifacts):
    from ckd_xai.data.cohort import build_cohort, in_scope

    report = json.loads((artifacts / "report.json").read_text())
    cohort = build_cohort(synthetic_nhanes())
    assert report["cohort"]["eligible"] == int(in_scope(cohort).sum()) < len(cohort)
    assert sum(report["cohort"]["split"].values()) == report["cohort"]["eligible"]
    assert len(report["people"]) == report["cohort"]["split"]["test"]


def test_training_leaves_no_partial_files(artifacts):
    assert {p.name for p in artifacts.iterdir()} == {"model.joblib", "report.json", "golden.json"}
