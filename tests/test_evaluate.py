import numpy as np
import pytest

from ckd_xai.modeling.evaluate import calibration_fit, weighted_rates, wilson


def test_wilson_matches_a_published_example_and_handles_the_edges():
    # Newcombe 1998: 81 of 263.
    assert wilson(81, 263) == pytest.approx([0.2553, 0.3662], abs=5e-4)
    assert wilson(0, 10)[0] == 0
    assert wilson(10, 10)[1] == 1
    assert wilson(0, 0) is None


def test_calibration_fit_is_one_and_zero_for_true_risks():
    rng = np.random.default_rng(0)
    p = rng.uniform(0.05, 0.95, 20_000)
    fit = calibration_fit(rng.uniform(size=p.size) < p, p)
    assert fit["slope"] == pytest.approx(1, abs=0.05)
    assert fit["intercept"] == pytest.approx(0, abs=0.05)


def test_weighted_rates_follow_the_weights():
    y, p = np.array([1, 1, 0, 0]), np.array([0.9, 0.1, 0.9, 0.1])
    rates = weighted_rates(y, p, np.array([3.0, 1.0, 1.0, 4.0]), 0.5)
    assert rates == {
        "sensitivity": pytest.approx(0.75),
        "specificity": pytest.approx(0.8),
        "held": pytest.approx(4 / 9),
    }
