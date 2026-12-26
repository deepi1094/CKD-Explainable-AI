"""The written results have to match the trained report. Retraining must update both."""

import json

import pytest

from ckd_xai.config import REPORT_PATH, ROOT

REPORT = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
SERVED = REPORT["models"][REPORT["served"]]


@pytest.mark.parametrize("document", ["README.md", "docs/model-card.md"])
def test_written_results_match_the_report(document):
    text = (ROOT / document).read_text(encoding="utf-8")
    at_cut_off = SERVED["test_at_threshold"]
    young = next(g for g in REPORT["subgroups"] if g["level"] == "18 to 39")
    for expected in (
        f"{SERVED['test']['pr_auc']['value']:.3f}",
        f"{SERVED['test']['roc_auc']['value']:.3f}",
        f"{SERVED['cv_pr_auc']:.3f}",
        f"{SERVED['threshold']:.1%}",
        f"{at_cut_off['sensitivity']:.0%}",
        f"{young['sensitivity']:.0%}",
        f"{REPORT['cohort']['eligible']:,}",
    ):
        assert expected in text, f"{document} does not contain {expected}"
