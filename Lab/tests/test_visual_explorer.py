import hashlib
import json
from pathlib import Path
import numpy as np
import pytest
from app.services import visual_evidence as evidence
from app.core.config import settings

IMAGE = "casting_512x512_ok_front_cast_ok_0_5728"
CONDITION = "brightness_0.60"


@pytest.fixture
def generated(client):
    response = client.get("/api/explorer/catalog")
    assert response.status_code == 200
    if not response.json()["available"]:
        pytest.skip("Run the explicitly authorized teaching extraction before artifact-specific checks")
    return response.json()


def test_recorded_configuration_and_numerical_replay(generated):
    assert generated["memory"]["shape"] == [5000, 1536]
    assert generated["memory"]["bytes"] == 5000 * 1536 * 4
    assert generated["memory"]["sha256"] == "aeeb755bbfa1df5c5ef187525588a9a41e85eee836735f35e4430a95c881cc31"
    assert generated["environment"]["frozen_parameters"]
    assert not generated["environment"]["backbone_training"]
    assert len(generated["traces"]) == 14
    for entry in generated["traces"]:
        c = entry["comparison"]
        assert c["within_tolerance"] is not False
        assert c["prediction_matches"] is not False
        assert entry["shapes"]["descriptors"] == [1024, 1536]
        if entry["split"] == "test":
            assert c["absolute_error"] <= 5.1e-7
            assert entry["batch_context"]["distance_chunk_size"] == 2048
        elif entry["split"] == "validation":
            assert c["absolute_error"] <= 5.1e-6
            assert c["recorded_prediction"] is None
            assert entry["batch_context"]["distance_chunk_size"] == 1024


def test_features_are_actual_pair_slices(client, generated):
    d = client.get("/api/explorer/features", params={"image_id": IMAGE, "condition": CONDITION, "layer": "layer3", "channel": 19}).json()
    assert d["shape"] == [1024, 16, 16]
    tile = d["tiles"][0]
    original, shifted = np.asarray(tile["original"]), np.asarray(tile["shifted"])
    assert np.allclose(shifted - original, tile["difference"], atol=2e-6)
    assert tile["shared_scale"] == [min(original.min(), shifted.min()), max(original.max(), shifted.max())]
    assert tile["original_stats"]["dtype"] == "float32"


@pytest.mark.parametrize("index", [0, 31, 513, 1023])
def test_real_descriptor_alignment_pooling_and_neighbors(client, generated, index):
    d = client.get("/api/explorer/patch", params={"image_id": IMAGE, "condition": CONDITION, "index": index, "offset": 512}).json()
    assert d["row"] * 32 + d["column"] == index
    for side in ["original", "shifted"]:
        c = d[side]["construction"]
        assert c["mean_of_nine"] == pytest.approx(c["descriptor_value"], abs=2e-6)
        assert c["interpolation"]["weighted_sum"] == pytest.approx(c["interpolation"]["aligned_value"], abs=2e-6)
        assert sum(s["weight"] for s in c["interpolation"]["samples"]) == pytest.approx(1)
        neighbors = d[side]["neighbors"]
        assert all(0 <= n["index"] < 5000 for n in neighbors)
        assert [n["distance"] for n in neighbors] == sorted(n["distance"] for n in neighbors)
        assert neighbors[0]["distance"] == d[side]["raw_distance"]
        assert neighbors[0]["distance"] == pytest.approx(neighbors[0]["direct_float64_l2_check"], abs=5e-4)


def test_maps_keep_raw_score_and_smoothed_visuals_separate(client, generated):
    d = client.get("/api/explorer/maps", params={"image_id": IMAGE, "condition": CONDITION}).json()
    raw = np.asarray(d["shifted"]["raw"])
    assert raw.shape == (32, 32)
    assert np.asarray(d["shifted"]["upsampled"]).shape == (256, 256)
    assert np.asarray(d["shifted"]["smoothed"]).shape == (256, 256)
    assert raw.max() == d["raw_max"] == d["entry"]["comparison"]["recomputed_score"]
    assert int(raw.argmax()) == d["max_index"]
    assert d["smoothed_max"] != d["raw_max"]


def test_normalization_probe_matches_saved_actual_tensor(client, generated):
    directory, data, _, entry, _, arrays = evidence.trace_pair(IMAGE, CONDITION)
    for x, y in [(0, 0), (128, 128), (255, 255)]:
        d = client.get("/api/explain/transform", params={"image_id": IMAGE, "family": "brightness", "parameter": .6, "pixel_x": x, "pixel_y": y}).json()
        assert np.allclose(d["preprocessing"]["pixel"]["normalized"], arrays["normalized"][:, y, x], atol=1e-6)
        assert d["preprocessing"]["tensor_shape"] == [3, 256, 256]
        assert d["difference_mean_absolute_8bit"] > 0


def test_calibration_sandbox_preserves_official_threshold(client):
    original = client.get("/api/explorer/calibration").json()
    extreme = client.get("/api/explorer/calibration?percentile=100").json()
    reset = client.get("/api/explorer/calibration").json()
    assert original == reset
    assert len(original["rows"]) == original["count"] == 80
    assert original["official_above_or_equal"] == 4
    assert original["official_false_positive_fraction"] == .05
    assert original["official_threshold"] == extreme["official_threshold"]
    assert extreme["sandbox_threshold"] == max(r["anomaly_score"] for r in original["rows"])
    q = original["quantile"]
    assert original["sandbox_threshold"] == pytest.approx(q["lower_score"] + (q["upper_score"] - q["lower_score"]) * q["weight"])
    assert original["official_threshold"] != original["rounded_csv_p95"]


def test_memory_matrix_is_saved_values_and_projection_is_separate(client, generated):
    d = client.get("/api/explorer/memory?row=123&column=511").json()
    assert d["value"] == d["row_slice"][0]
    assert len(d["projection"]["points"]) == 5000
    assert len(d["row_slice"]) == 32
    assert "Unavailable" in d["memory"]["source_image_provenance"]
    assert d["projection"]["category"] == "derived"


def test_unavailable_is_not_fabricated_and_history_remains_readable(client, generated):
    response = client.get("/api/explorer/features", params={"image_id": IMAGE, "condition": "gamma_1.15"})
    assert response.status_code == 404
    assert "No inference" in response.json()["detail"]
    d = client.get(f"/api/inspector/images/{IMAGE}?condition_id=gamma_1.15").json()
    assert d["condition_prediction"] is not None


def test_trace_with_changed_source_image_is_withheld(client, generated, monkeypatch, tmp_path):
    entry = next(t for t in generated["traces"] if t["image_id"] == IMAGE)
    fixture = tmp_path / "changed-source.bin"
    fixture.write_bytes(b"Software fixture only; no protected image was modified")
    resolve = evidence.resolve_relative_in_root
    monkeypatch.setattr(evidence, "resolve_relative_in_root", lambda root, path: fixture if path == entry["source_path"] else resolve(root, path))
    response = client.get("/api/explorer/features", params={"image_id": IMAGE, "condition": CONDITION})
    assert response.status_code == 409
    assert "withheld" in response.json()["detail"]


@pytest.mark.parametrize("path", ["/features?image_id=x&condition=y&channel=9999", "/features?image_id=x&condition=y&layer=normalized&count=2", "/patch?image_id=x&condition=y&index=-1", "/memory?row=5000", "/calibration?percentile=nan", "/calibration?percentile=101"])
def test_bounds_before_unbounded_work(client, path):
    assert client.get("/api/explorer" + path).status_code == 422


def test_source_registry_and_no_web_execution_endpoint(client):
    for key in ["model", "backbone", "memory", "calibration", "transform", "association", "statistics", "review"]:
        d = client.get("/api/explorer/source/" + key)
        assert d.status_code == 200
        assert d.json()["code"] and len(d.json()["sha256"]) == 64
    assert "np.percentile" in client.get("/api/explorer/source/calibration").json()["code"]
    assert client.get("/api/explorer/source/arbitrary").status_code == 404
    assert client.post("/api/explorer/catalog", json={}).status_code == 405


def test_missing_generation_and_traversal_are_explicit(client, monkeypatch, tmp_path):
    monkeypatch.setattr(evidence, "store_root", lambda: tmp_path)
    assert client.get("/api/explorer/catalog").json()["available"] is False
    (tmp_path / "current.json").write_text(json.dumps({"generation": "../../outside", "manifest_sha256": "0" * 64}), encoding="utf-8")
    assert client.get("/api/explorer/catalog").status_code == 409


def test_tampered_tensor_is_withheld_before_loading(client, monkeypatch, tmp_path):
    # This tiny array is a software-only corruption fixture, never research evidence.
    generation = "20000101T000000000000Z"
    target = tmp_path / generation
    target.mkdir()
    tensor = target / "memory.npy"
    np.save(tensor, np.ones((2, 3), dtype=np.float32), allow_pickle=False)
    manifest = {"generation": generation, "source_hashes": {}, "files": {"memory.npy": hashlib.sha256(tensor.read_bytes()).hexdigest()}}
    path = target / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    (tmp_path / "current.json").write_text(json.dumps({"generation": generation, "manifest_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}), encoding="utf-8")
    tensor.write_bytes(tensor.read_bytes() + b"corrupt")
    monkeypatch.setattr(evidence, "store_root", lambda: tmp_path)
    assert client.get("/api/explorer/memory").status_code == 409
