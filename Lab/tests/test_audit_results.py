import json

import numpy as np
import pytest

from app.api import results
from app.core.config import settings


def test_curves_group_ties_and_preserve_area_conventions():
    curves = results._compute_roc_pr_curves(
        np.array([3.0, 3.0, 2.0, 1.0]), np.array([1, 0, 1, 0])
    )
    assert curves["roc"]["fpr"] == [0.0, 0.5, 0.5, 1.0]
    assert curves["roc"]["tpr"] == [0.0, 0.5, 1.0, 1.0]
    assert curves["pr"]["recall"] == [0.0, 0.5, 1.0, 1.0]
    assert curves["pr"]["precision"] == pytest.approx([1.0, 0.5, 2 / 3, 0.5])
    assert np.trapezoid(curves["roc"]["tpr"], curves["roc"]["fpr"]) == 0.625
    assert np.sum(np.diff(curves["pr"]["recall"]) * curves["pr"]["precision"][1:]) == pytest.approx(7 / 12)


def test_curves_keep_all_thresholds_above_previous_display_cap():
    curves = results._compute_roc_pr_curves(np.arange(700.0), np.arange(700) % 2)
    assert len(curves["roc"]["fpr"]) == 701
    assert len(curves["pr"]["recall"]) == 701
    assert curves["roc"]["tpr"][0] == 0 and curves["roc"]["tpr"][-1] == 1
    assert np.all(np.diff(curves["roc"]["fpr"]) >= 0)
    assert np.all(np.diff(curves["pr"]["recall"]) >= 0)


def test_single_class_curves_remain_unavailable():
    curves = results._compute_roc_pr_curves(np.array([0.3, 0.7]), np.array([0, 0]))
    assert curves["roc"] is None and curves["pr"] is None
    assert "Single-class" in curves["unavailable_reason"]


def test_baseline_uncertainty_comes_from_protected_artifact(client):
    response = client.get("/api/results/exp001").json()
    expected = json.loads((settings.casting_root / response["uncertainty_source"]).read_text(encoding="utf-8"))
    assert response["uncertainty"] == expected
    assert response["uncertainty_unavailable_reason"] is None


@pytest.mark.parametrize("artifact", [None, ["invalid object schema"]])
def test_missing_uncertainty_never_replaces_baseline_metrics(client, monkeypatch, artifact):
    original = results.safe_read_json

    def read(root_id, path):
        if path.endswith("/uncertainty.json"):
            return artifact, "Unavailable software fixture" if artifact is None else None
        return original(root_id, path)

    monkeypatch.setattr(results, "safe_read_json", read)
    response = client.get("/api/results/exp001").json()
    assert response["uncertainty"] is None
    assert response["uncertainty_unavailable_reason"]
    expected = json.loads((settings.casting_root / "experiments/001_patchcore_baseline/metrics.json").read_text(encoding="utf-8"))
    assert response["metrics"] == expected
