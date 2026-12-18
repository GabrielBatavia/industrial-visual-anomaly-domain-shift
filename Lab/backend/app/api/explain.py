"""Read-only teaching views: deterministic pixels and derived saved-score counts."""
import base64
import hashlib
import io
import numpy as np
from PIL import Image
from fastapi import APIRouter, HTTPException, Query
from typing import Literal
from app.api.inspector import _apply_deterministic_transform
from app.database.db import db_manager
from app.security.paths import resolve_relative_in_root

router = APIRouter(prefix="/api/explain", tags=["scientific explainability"])


def preview_uri(array):
    image = Image.fromarray(array).resize((256, 256), Image.Resampling.BILINEAR)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def raw_transform(array, family, parameter, mean):
    if family == "brightness":
        return array * parameter
    if family == "gamma":
        return np.power(np.clip(array, 0, 1), parameter)
    return mean + parameter * (array - mean)


@router.get("/transform")
def transform(image_id: str, family: Literal["brightness", "gamma", "contrast"] = "brightness", parameter: float = Query(0.6, ge=0.2, le=2.0, allow_inf_nan=False), pixel_x: int = Query(128, ge=0, le=255), pixel_y: int = Query(128, ge=0, le=255)):
    with db_manager.read() as conn:
        conn.execute("BEGIN")
        row = conn.execute("SELECT relative_path,sha256,split FROM dataset_images WHERE image_id=?", (image_id,)).fetchone()
        matched = conn.execute("SELECT condition_id FROM exp003_conditions WHERE (family=? AND ABS(param-?)<1e-8) OR (is_reference=1 AND ABS(?-1)<1e-8) ORDER BY is_reference DESC LIMIT 1", (family, parameter, parameter)).fetchone()
    if not row:
        raise HTTPException(404, "Registered image not found")
    source = resolve_relative_in_root("casting_active", row["relative_path"])
    try:
        raw_bytes = source.read_bytes()
    except FileNotFoundError:
        raise HTTPException(404, "Registered source image is unavailable")
    except PermissionError:
        raise HTTPException(403, "Registered source image is not readable")
    digest = hashlib.sha256(raw_bytes).hexdigest()
    if digest != row["sha256"]:
        raise HTTPException(409, "Source image no longer matches its imported hash; preview withheld")
    with Image.open(io.BytesIO(raw_bytes)) as image:
        original = np.asarray(image.convert("RGB"), dtype=np.uint8)
    normalized = original.astype(np.float32) / 255.0
    mean = float(np.mean(normalized))
    raw = raw_transform(normalized, family, parameter, mean)
    shifted = _apply_deterministic_transform(original, family, parameter)
    def statistics(array):
        intensity = array.mean(axis=2)
        return {"mean": float(intensity.mean()), "std": float(intensity.std()), "histogram": np.histogram(intensity, bins=np.arange(257))[0].tolist()}
    inputs = np.linspace(0, 1, 256, dtype=np.float32)
    outputs = np.clip(raw_transform(inputs, family, parameter, mean), 0, 1)
    model_rgb = np.asarray(Image.fromarray(shifted).resize((256, 256), Image.Resampling.BILINEAR), dtype=np.uint8)
    unit = model_rgb.astype(np.float32) / 255
    channel_mean = np.asarray([.485, .456, .406], dtype=np.float32)
    channel_std = np.asarray([.229, .224, .225], dtype=np.float32)
    normalized = (unit - channel_mean) / channel_std
    difference = np.abs(shifted.astype(np.int16) - original.astype(np.int16)).astype(np.uint8)
    return {
        "evidence_type": "reconstructed", "image_id": image_id, "split": row["split"], "source_path": row["relative_path"], "source_sha256": digest,
        "family": family, "parameter": parameter, "matching_saved_condition": matched["condition_id"] if matched else None,
        "original_preview": preview_uri(original), "transformed_preview": preview_uri(shifted), "source_shape": list(original.shape),
        "original": statistics(original), "transformed": statistics(shifted), "contrast_center_01": mean,
        "clipped_low_fraction": float(np.mean(raw < 0)), "clipped_high_fraction": float(np.mean(raw > 1)),
        "quantized_zero_fraction": float(np.mean(shifted == 0)), "quantized_255_fraction": float(np.mean(shifted == 255)),
        "mapping": {"input": inputs.tolist(), "output": outputs.tolist()},
        "difference_preview": preview_uri(difference), "difference_mean_absolute_8bit": float(difference.mean()),
        "preprocessing": {"category": "derived", "sequence": ["Decode JPEG", "Convert RGB", "Full-resolution photometric transform", "Clip/round uint8", "PIL Bilinear resize to 256×256", "ToTensor: CHW float32 / 255", "ImageNet channel normalization"], "source_shape": list(original.shape), "rgb_shape": list(model_rgb.shape), "tensor_shape": [3, 256, 256], "dtype": "float32", "uint8_range": [int(model_rgb.min()), int(model_rgb.max())], "unit_range": [float(unit.min()), float(unit.max())], "normalized_range": [float(normalized.min()), float(normalized.max())], "mean": channel_mean.tolist(), "std": channel_std.tolist(), "pixel": {"x": pixel_x, "y": pixel_y, "rgb": model_rgb[pixel_y, pixel_x].tolist(), "unit": unit[pixel_y, pixel_x].tolist(), "normalized": normalized[pixel_y, pixel_x].tolist()}, "source": "src/dataset/dataset.py", "limitation": "RGB previews are before tensor normalization. The reported normalized numbers are channel values, not RGB colors. Original 512×512 images are square; this path resizes directly without a center crop or aspect-ratio ablation."},
        "provenance": "Deterministic float32 transform → clip [0,1] → round uint8 → PIL Bilinear 256×256 preview. Histograms/statistics use the full-resolution quantized image before resize. No features, anomaly scores or model predictions are computed.",
    }


def decision_metrics(rows, shifted):
    counts = {"tn": 0, "fp": 0, "fn": 0, "tp": 0}
    for row in rows:
        label, prediction = row["label"], row["shifted_prediction" if shifted else "original_prediction"]
        counts[("tp" if prediction else "fn") if label else ("fp" if prediction else "tn")] += 1
    tn, fp, fn, tp = (counts[k] for k in ("tn", "fp", "fn", "tp"))
    normal, defective = tn + fp, fn + tp
    return {**counts, "normal_count": normal, "defective_count": defective, "fpr": fp / normal if normal else None, "fnr": fn / defective if defective else None, "balanced_accuracy": (tn / normal + tp / defective) / 2 if normal and defective else None}


@router.get("/conditions/{condition_id}")
def interpretation(condition_id: str, threshold: float | None = Query(None, ge=0, le=1000000, allow_inf_nan=False)):
    with db_manager.read() as conn:
        conn.execute("BEGIN")
        condition = conn.execute("SELECT * FROM exp003_conditions WHERE condition_id=?", (condition_id,)).fetchone()
        baseline = conn.execute("SELECT auroc FROM exp003_conditions WHERE is_reference=1").fetchone()
        predictions = conn.execute("SELECT image_id,numeric_label,original_score,shifted_score,original_pred,shifted_pred,fixed_threshold FROM exp003_per_image_predictions WHERE condition_id=? ORDER BY image_id", (condition_id,)).fetchall()
        vulnerable = conn.execute("""SELECT p.image_id,SUM(p.shifted_pred) AS rejected_conditions,COUNT(*) AS condition_count,
            SUM(CASE WHEN c.is_reference=0 AND (c.tn>0 OR c.fn>0) THEN p.shifted_pred ELSE 0 END) AS rejected_noncollapse,
            SUM(CASE WHEN c.is_reference=0 AND (c.tn>0 OR c.fn>0) THEN 1 ELSE 0 END) AS noncollapse_condition_count
            FROM exp003_per_image_predictions p JOIN exp003_conditions c ON c.condition_id=p.condition_id
            WHERE p.numeric_label=0 GROUP BY p.image_id ORDER BY rejected_noncollapse DESC,p.image_id""").fetchall()
    if not condition:
        raise HTTPException(404, "Saved condition not found")
    if not predictions or len({r["fixed_threshold"] for r in predictions}) != 1:
        raise HTTPException(409, "Saved predictions/threshold are incomplete or inconsistent")
    frozen_threshold = predictions[0]["fixed_threshold"]
    current_threshold = threshold if threshold is not None else frozen_threshold
    rows = [{"image_id": r["image_id"], "label": r["numeric_label"], "original_score": r["original_score"], "shifted_score": r["shifted_score"], "original_prediction": int(r["original_score"] >= threshold) if threshold is not None else r["original_pred"], "shifted_prediction": int(r["shifted_score"] >= threshold) if threshold is not None else r["shifted_pred"]} for r in predictions]
    for r in rows:
        r["original_outcome"] = ("TP" if r["original_prediction"] else "FN") if r["label"] else ("FP" if r["original_prediction"] else "TN")
        r["shifted_outcome"] = ("TP" if r["shifted_prediction"] else "FN") if r["label"] else ("FP" if r["shifted_prediction"] else "TN")
    return {
        "evidence_type": "actual_saved_evidence" if threshold is None else "exploratory_rethresholding",
        "condition": dict(condition), "recorded_threshold": frozen_threshold, "selected_threshold": current_threshold,
        "ranking": {"reference_auroc": baseline["auroc"], "condition_auroc": condition["auroc"], "source": "condition_metrics.csv (recorded source precision); independent of selected decision threshold"},
        "original": decision_metrics(rows, False), "shifted": decision_metrics(rows, True), "predictions": rows,
        "vulnerable_normals": [dict(r) for r in vulnerable],
        "decision_basis": "Original recorded labels from per_image_predictions.csv" if threshold is None else "Exploratory labels recomputed from six-decimal saved scores; not a new calibration or experiment. Both original and shifted scores use the selected threshold.",
        "source_path": "experiments/004_illumination_shift_stress_test/per_image_predictions.csv",
    }
