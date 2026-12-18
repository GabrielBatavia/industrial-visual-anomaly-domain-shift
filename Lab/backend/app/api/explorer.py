"""Evidence-grounded teaching APIs. GET reads artifacts/math; never executes a model."""
import ast
import hashlib
import json
from typing import Literal
import numpy as np
from fastapi import APIRouter, HTTPException, Query
from app.services import visual_evidence as evidence
from app.database.db import db_manager
from app.security.paths import resolve_relative_in_root
from app.artifacts.adapters import safe_read_json

router = APIRouter(prefix="/api/explorer", tags=["pipeline evidence"])
MODEL = "src/models/patchcore.py"
STRESS = "scripts/run_exp003_illumination_shift.py"
SOURCES = {
    "model": (MODEL, "extract_patch_features", "model.layers; model.input_resolution"),
    "backbone": (MODEL, "__init__", "model.backbone; model.weights; model.layers"),
    "memory": (MODEL, "_minimax_greedy_coreset", "model.coreset_target_capacity; model.dimension_reduction"),
    "fit": (MODEL, "fit_memory_bank", "dataset.train_normal_count"),
    "score": (MODEL, "predict", "image score = max raw patch distance"),
    "preprocess": ("src/dataset/dataset.py", "__init__", "Resize(256,256); ImageNet mean/std"),
    "transform": (STRESS, "apply_illumination_shift", "families.brightness/gamma/contrast"),
    "stress_score": (STRESS, "score_batch_fast", "batch_size=32; cdist chunk_size=2048"),
    "maps": (STRESS, "smoothed_map_from_grid", "bilinear; align_corners=False; Gaussian sigma=4"),
    "calibration": ("scripts/run_baseline_experiment.py", "run_experiment", "protocol.threshold_policy; np.percentile(val_scores,95.0)"),
    "association": ("scripts/run_exp002_photometric_bias.py", "bootstrap_corr_ci", "EXP002 Pearson/Spearman bootstrap intervals; observational associations"),
    "statistics": (STRESS, "exact_mcnemar_p", "Paired discordant predictions; exact two-sided binomial test"),
    "review": ("independent_review/reports/THESIS_READINESS_ASSESSMENT_ID.md", None, "Independent saved review; human acceptance remains separate"),
}


@router.get("/catalog")
def catalog():
    loaded = evidence.manifest()
    if not loaded:
        return {"available": False, "traces": [], "reason": "No separately generated intermediates. Source images and saved scores remain available. The web server never starts a model."}
    _, data = loaded
    return {"available": True, **{k: v for k, v in data.items() if k != "files"}}


@router.get("/source/{key}")
def source_excerpt(key: str):
    if key not in SOURCES:
        raise HTTPException(404, "Unknown implementation reference")
    path, function, config_key = SOURCES[key]
    location = resolve_relative_in_root("casting_active", path)
    source = location.read_text(encoding="utf-8")
    if function is None:
        return {"path": path, "function": "Saved independent review document", "config_key": config_key, "start_line": 1, "end_line": min(100, len(source.splitlines())), "language": "markdown", "code": "\n".join(source.splitlines()[:100]), "sha256": hashlib.sha256(location.read_bytes()).hexdigest(), "category": "recorded"}
    tree = ast.parse(source)
    node = next((n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == function), None)
    if not node:
        raise HTTPException(409, "Referenced implementation function no longer exists")
    start, end = node.lineno, node.end_lineno
    if key == "calibration":
        assignment = next(n for n in ast.walk(node) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "tau_95" for t in n.targets))
        start, end = max(node.lineno, assignment.lineno - 8), min(node.end_lineno, assignment.end_lineno + 16)
    return {"path": path, "function": function, "config_key": config_key, "start_line": start, "end_line": end, "language": "python", "code": "\n".join(source.splitlines()[start - 1:end]), "sha256": hashlib.sha256(location.read_bytes()).hexdigest(), "category": "recorded"}


@router.get("/calibration")
def calibration(percentile: float = Query(95, ge=0, le=100, allow_inf_nan=False)):
    with db_manager.read() as conn:
        rows = [dict(r) for r in conn.execute("SELECT * FROM exp001_validation_scores ORDER BY anomaly_score,image_id")]
    if not rows:
        raise HTTPException(409, "Saved validation scores unavailable")
    prov, error = safe_read_json("casting_active", "experiments/004_illumination_shift_stress_test/checkpoint_provenance.json")
    if not prov:
        raise HTTPException(409, error or "Exact saved threshold provenance unavailable")
    values = np.asarray([r["anomaly_score"] for r in rows], dtype=np.float64)
    exact = float(prov["frozen_threshold_tau"])
    threshold = float(np.quantile(values, percentile / 100, method="linear"))
    h = (len(values) - 1) * percentile / 100
    lower, upper = int(np.floor(h)), int(np.ceil(h))
    return {"rows": rows, "count": len(rows), "official_threshold": exact, "official_above_or_equal": int(np.sum(values >= exact)), "official_false_positive_fraction": float(np.mean(values >= exact)), "percentile": percentile, "sandbox_threshold": threshold, "sandbox_above_or_equal": int(np.sum(values >= threshold)), "quantile": {"method": "linear", "zero_based_rank": h, "lower_index": lower, "upper_index": upper, "lower_score": float(values[lower]), "upper_score": float(values[upper]), "weight": h - lower}, "rounded_csv_p95": float(np.quantile(values, .95, method="linear")), "source": "experiments/001_patchcore_baseline/validation_scores.csv", "threshold_source": "experiments/004_illumination_shift_stress_test/checkpoint_provenance.json", "category": "derived", "limitation": "The CSV scores are rounded. Alternative quantiles are a nonpersistent mathematical sandbox, not official settings or recalibration. The exact frozen threshold comes from saved provenance; it is not replaced by the CSV approximation."}


@router.get("/features")
def features(image_id: str, condition: str, layer: Literal["layer2", "layer3", "aligned_layer3", "normalized"] = "layer2", channel: int = Query(0, ge=0, le=1535), count: int = Query(1, ge=1, le=6)):
    if layer == "normalized" and count != 1:
        raise HTTPException(422, "Inspect one full-resolution normalized channel at a time")
    _, data, original, shifted, o, s = evidence.trace_pair(image_id, condition)
    if channel >= s[layer].shape[0]:
        raise HTTPException(422, "Channel exceeds actual layer shape")
    channels = range(channel, min(channel + count, s[layer].shape[0]))
    tiles = []
    for c in channels:
        before, after = o[layer][c], s[layer][c]
        tiles.append({"channel": c, "original": before.tolist(), "shifted": after.tolist(), "difference": (after - before).tolist(), "original_stats": evidence.stats(before), "shifted_stats": evidence.stats(after), "shared_scale": [float(min(before.min(), after.min())), float(max(before.max(), after.max()))]})
    return {"category": "recomputed", "layer": layer, "shape": list(s[layer].shape), "original_entry": original, "entry": shifted, "tiles": tiles, "generation": data["generation"], "limitation": "Frozen-model activations; no claim that a channel encodes a named defect. Shared scales compare the same channel across conditions; color is a value encoding, not RGB."}


@router.get("/patch")
def patch(image_id: str, condition: str, index: int = Query(0, ge=0, le=1023), offset: int = Query(0, ge=0, le=1535), length: int = Query(32, ge=1, le=128)):
    directory, data, original, shifted, o, s = evidence.trace_pair(image_id, condition)
    bank = np.load(evidence.artifact_path(directory, data, "memory.npy"), mmap_mode="r", allow_pickle=False)
    projection_path = evidence.artifact_path(directory, data, "projection.npz")
    projection = evidence.load_npz(str(projection_path), projection_path.stat().st_mtime_ns)
    end = min(offset + length, s["descriptors"].shape[1])
    row, column = divmod(index, 32)
    def side(arrays):
        vector = arrays["descriptors"][index]
        neighbors = []
        for neighbor, distance in zip(arrays["neighbor_indices"][index], arrays["neighbor_distances"][index]):
            reference = bank[int(neighbor)]
            neighbors.append({"index": int(neighbor), "distance": float(distance), "direct_float64_l2_check": float(np.linalg.norm(vector.astype(np.float64) - reference.astype(np.float64))), "vector_slice": reference[offset:end].tolist(), "projection": projection["coordinates"][neighbor].tolist()})
        concatenated = np.concatenate([arrays["layer2"], arrays["aligned_layer3"]], axis=0)
        # AvgPool2d includes padding zeros in its fixed nine-cell divisor.
        padded = np.pad(concatenated, ((0, 0), (1, 1), (1, 1)))
        neighborhood = padded[offset, row:row + 3, column:column + 3]
        interpolation = None
        if offset >= 512:
            y, x = (row + .5) / 2 - .5, (column + .5) / 2 - .5
            y0, x0 = int(np.floor(y)), int(np.floor(x))
            samples = [{"row": int(np.clip(i, 0, 15)), "column": int(np.clip(j, 0, 15)), "weight": float(w), "value": float(arrays["layer3"][offset - 512, np.clip(i, 0, 15), np.clip(j, 0, 15)])} for i, j, w in [(y0, x0, (1 - y + y0) * (1 - x + x0)), (y0, x0 + 1, (1 - y + y0) * (x - x0)), (y0 + 1, x0, (y - y0) * (1 - x + x0)), (y0 + 1, x0 + 1, (y - y0) * (x - x0))]]
            interpolation = {"input_coordinate": [y, x], "samples": samples, "weighted_sum": sum(v["value"] * v["weight"] for v in samples), "aligned_value": float(arrays["aligned_layer3"][offset - 512, row, column])}
        return {"vector_slice": vector[offset:end].tolist(), "vector_stats": evidence.stats(vector), "neighbors": neighbors, "raw_distance": float(arrays["raw"][row, column]), "projection": ((vector - projection["mean"]) @ projection["axes"]).tolist(), "construction": {"channel": offset, "layer": "layer2" if offset < 512 else "aligned_layer3", "layer_channel": offset if offset < 512 else offset - 512, "neighborhood": neighborhood.tolist(), "mean_of_nine": float(neighborhood.mean()), "descriptor_value": float(vector[offset]), "padding": "Zero padding; count_include_pad=True; edge locations still divide by nine", "interpolation": interpolation}}
    return {"category": "recomputed", "index": index, "row": row, "column": column, "dimensions": list(range(offset, end)), "original": side(o), "shifted": side(s), "entry": shifted, "generation": data["generation"], "limitation": data["memory"]["source_image_provenance"]}


@router.get("/maps")
def maps(image_id: str, condition: str, grid_only: bool = False):
    category = "recomputed"
    try:
        _, data, original, shifted, o, s = evidence.trace_pair(image_id, condition)
    except HTTPException as exc:
        if exc.status_code != 404:
            raise
        with db_manager.read() as conn:
            row = conn.execute("SELECT * FROM raw_anomaly_map_refs WHERE image_id=? AND condition_id=?", (image_id, condition)).fetchone()
            prediction = conn.execute("SELECT * FROM exp003_per_image_predictions WHERE image_id=? AND condition_id=?", (image_id, condition)).fetchone()
        if not row:
            raise HTTPException(404, "No precomputed raw anomaly map or generated distance trace is available for this image/condition. No model was run.")
        path = resolve_relative_in_root("casting_active", row["npz_relative_path"])
        arrays = evidence.load_npz(str(path), path.stat().st_mtime_ns)
        o = {"raw": arrays["raw_patch_orig"], "smoothed": arrays["smoothed_orig"], "upsampled": None}
        s = {"raw": arrays["raw_patch_shifted"], "smoothed": arrays["smoothed_shifted"], "upsampled": None}
        category = "recorded"
        shifted = {"condition_id": condition, "source_path": row["npz_relative_path"], "comparison": {"recorded_score": prediction["shifted_score"] if prediction else None, "recomputed_score": None}}
        original = {"condition_id": "reference_1.00"}
        data = {"generation": "historical-exp003", "heatmap_scale": [1.17, 3.79], "frozen_threshold": prediction["fixed_threshold"] if prediction else None}
    raw = s["raw"].ravel()
    keys = ("raw",) if grid_only else ("raw", "upsampled", "smoothed")
    return {"category": category, "entry": shifted, "original_entry": original, "generation": data["generation"], "scale": data["heatmap_scale"], "threshold": data["frozen_threshold"], "original": {k: o[k].tolist() if o[k] is not None else None for k in keys}, "shifted": {k: s[k].tolist() if s[k] is not None else None for k in keys}, "max_index": int(np.argmax(raw)), "raw_max": float(raw.max()), "smoothed_max": float(s["smoothed"].max()), "top_indices": np.argsort(-raw, kind="stable")[:10].tolist(), "limitation": "Feature-distance responses, not pixel probabilities or validated segmentation. Smoothed maxima are not image scores; grid-to-pixel positions are approximate receptive-field locations."}


@router.get("/memory")
def memory(row: int = Query(0, ge=0, le=4999), column: int = Query(0, ge=0, le=1535)):
    loaded = evidence.manifest()
    if not loaded:
        raise HTTPException(404, "Memory visualization unavailable")
    directory, data = loaded
    bank = np.load(evidence.artifact_path(directory, data, "memory.npy"), mmap_mode="r", allow_pickle=False)
    if row >= len(bank) or column >= bank.shape[1]:
        raise HTTPException(422, "Memory coordinate exceeds artifact shape")
    path = evidence.artifact_path(directory, data, "projection.npz")
    projection = evidence.load_npz(str(path), path.stat().st_mtime_ns)
    return {"category": "recorded", "memory": data["memory"], "row": row, "column": column, "value": float(bank[row, column]), "dimensions": list(range(column, min(column + 32, bank.shape[1]))), "row_slice": bank[row, column:column + 32].tolist(), "matrix": bank[max(0, row - 3):min(row + 4, len(bank)), column:column + 16].tolist(), "matrix_start_row": max(0, row - 3), "row_stats": evidence.stats(bank[row]), "projection": {**data["projection"], "points": projection["coordinates"].tolist()}, "generation": data["generation"]}
