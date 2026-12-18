"""Verify saved visualization tensors numerically without importing/running a model."""
import ast
import hashlib
import json
from pathlib import Path
import time
import numpy as np
from PIL import Image

LAB = Path(__file__).resolve().parents[1]
RESEARCH = LAB.parent / "casting_product_anomaly_detection"
ROOT = LAB / "runtime/visualizations/explorer"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def bilinear(array, size):
    height, width = array.shape[-2:]
    y = (np.arange(size) + .5) * height / size - .5
    x = (np.arange(size) + .5) * width / size - .5
    y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int)
    wy, wx = y - y0, x - x0
    y1, x1 = np.clip(y0 + 1, 0, height - 1), np.clip(x0 + 1, 0, width - 1)
    y0, x0 = np.clip(y0, 0, height - 1), np.clip(x0, 0, width - 1)
    top = array[..., y0[:, None], x0[None, :]] * (1 - wx)[None, :] + array[..., y0[:, None], x1[None, :]] * wx[None, :]
    bottom = array[..., y1[:, None], x0[None, :]] * (1 - wx)[None, :] + array[..., y1[:, None], x1[None, :]] * wx[None, :]
    return top * (1 - wy)[:, None] + bottom * wy[:, None]


def gaussian_sigma4(array):
    coordinates = np.arange(-16, 17, dtype=np.float64)
    kernel = np.exp(-.5 * coordinates ** 2 / 16)
    kernel /= kernel.sum()
    # scipy.ndimage's default reflect is half-sample symmetric at each edge.
    result = array
    for axis in (0, 1):
        padding = [(0, 0), (0, 0)]
        padding[axis] = (16, 16)
        padded = np.pad(result, padding, mode="symmetric")
        result = np.apply_along_axis(lambda row: np.convolve(row, kernel, mode="valid"), axis, padded).astype(np.float32)
    return result


def main():
    started = time.perf_counter()
    pointer = json.loads((ROOT / "current.json").read_text(encoding="utf-8"))
    directory = ROOT / pointer["generation"]
    assert digest(directory / "manifest.json") == pointer["manifest_sha256"]
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    for path, sha in manifest["source_hashes"].items():
        assert digest(RESEARCH / path) == sha, path
    for filename, sha in manifest["files"].items():
        assert digest(directory / filename) == sha, filename
    assert digest(LAB / "scripts/extract_visual_evidence.py") == manifest["extractor_sha256"]
    assert digest(LAB / "runtime/visualizations/torch/hub/checkpoints" / manifest["weights"]["filename"]) == manifest["weights"]["sha256"]
    bank = np.load(directory / "memory.npy", mmap_mode="r", allow_pickle=False)
    assert bank.shape == (5000, 1536) and bank.dtype == np.float32
    assert hashlib.sha256(bank.tobytes()).hexdigest() == manifest["memory"]["sha256"]
    source = RESEARCH / "scripts/run_exp003_illumination_shift.py"
    node = next(n for n in ast.parse(source.read_text(encoding="utf-8")).body if isinstance(n, ast.FunctionDef) and n.name == "apply_illumination_shift")
    scope = {"np": np}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(source), "exec"), scope)
    checks = []
    for entry in manifest["traces"]:
        with np.load(directory / entry["filename"], allow_pickle=False) as data:
            assert all(np.all(np.isfinite(data[k])) for k in data.files)
            assert data["descriptors"].shape == (1024, 1536)
            assert data["raw"].shape == (32, 32)
            assert np.array_equal(data["neighbor_distances"][:, 0], data["raw"].ravel())
            assert np.all(np.diff(data["neighbor_distances"], axis=1) >= 0)
            assert float(data["raw"].max()) == entry["comparison"]["recomputed_score"]
            assert digest(RESEARCH / entry["source_path"]) == entry["source_sha256"]
            with Image.open(RESEARCH / entry["source_path"]) as image:
                rgb = np.asarray(image.convert("RGB"), dtype=np.float32) / 255
            shifted = scope["apply_illumination_shift"](rgb, entry["family"], entry["param"])[0]
            model_rgb = np.asarray(Image.fromarray(np.round(shifted * 255).astype(np.uint8)).resize((256, 256), Image.Resampling.BILINEAR), dtype=np.float32) / 255
            normalized = ((model_rgb - np.asarray([.485, .456, .406], dtype=np.float32)) / np.asarray([.229, .224, .225], dtype=np.float32)).transpose(2, 0, 1)
            normalized_error = float(np.max(np.abs(normalized - data["normalized"])))
            alignment_error = float(np.max(np.abs(bilinear(data["layer3"], 32) - data["aligned_layer3"])))
            concat = np.concatenate([data["layer2"], data["aligned_layer3"]])
            padded = np.pad(concat, ((0, 0), (1, 1), (1, 1)))
            pooled = sum(padded[:, y:y + 32, x:x + 32] for y in range(3) for x in range(3)) / 9
            pooled = pooled.transpose(1, 2, 0).reshape(1024, 1536)
            pooling_error = float(np.max(np.abs(pooled - data["descriptors"])))
            references = bank[data["neighbor_indices"]].astype(np.float64)
            independent_l2 = np.linalg.norm(data["descriptors"][:, None, :].astype(np.float64) - references, axis=2)
            distance_error = float(np.max(np.abs(independent_l2 - data["neighbor_distances"])))
            squared_error = np.abs(independent_l2 ** 2 - data["neighbor_distances"].astype(np.float64) ** 2)
            eps = np.finfo(np.float32).eps
            gamma = 1536 * eps / (1 - 1536 * eps)
            norms = np.sum(data["descriptors"].astype(np.float64) ** 2, axis=1)[:, None] + np.sum(references ** 2, axis=2)
            roundoff_bound = 4 * gamma * norms
            upsample_error = float(np.max(np.abs(bilinear(data["raw"], 256) - data["upsampled"])))
            smoothing_error = float(np.max(np.abs(gaussian_sigma4(data["upsampled"]) - data["smoothed"])))
            assert normalized_error <= 1e-6
            assert alignment_error <= 2e-6
            assert pooling_error <= 2e-6
            assert np.all(squared_error <= roundoff_bound + 1e-8)
            assert upsample_error <= 2e-6
            assert smoothing_error <= 2e-6
            comparison = entry["comparison"]
            assert comparison["prediction_matches"] is not False
            if entry["split"] == "test":
                assert comparison["absolute_error"] <= 5.1e-7
            elif entry["split"] == "validation":
                assert comparison["absolute_error"] <= 5.1e-6
            checks.append({"image_id": entry["image_id"], "condition": entry["condition_id"], "split": entry["split"], "recorded_score": comparison["recorded_score"], "recomputed_score": comparison["recomputed_score"], "recorded_error": comparison["absolute_error"], "prediction_match": comparison["prediction_matches"], "normalized_max_error": normalized_error, "alignment_max_error": alignment_error, "pooling_max_error": pooling_error, "float64_distance_max_error": distance_error, "squared_distance_roundoff_bound_pass": True, "float64_near_zero_note": "Original float32 cdist uses norm/dot subtraction; cancellation can yield a small positive value for identical vectors. Float64 checks do not replace source distances or neighbor selection." if distance_error > 5e-4 else None, "upsampling_max_error": upsample_error, "smoothing_max_error": smoothing_error})
    with np.load(directory / "projection.npz", allow_pickle=False) as projection:
        projected = (bank - projection["mean"]) @ projection["axes"]
        projection_error = float(np.max(np.abs(projected - projection["coordinates"])))
        orthonormal_error = float(np.max(np.abs(projection["axes"].T @ projection["axes"] - np.eye(2))))
        assert projection_error <= 1e-4 and orthonormal_error <= 1e-5
    report = {"generation": manifest["generation"], "category": "derived", "source_hashes_verified": len(manifest["source_hashes"]), "artifact_hashes_verified": len(manifest["files"]), "memory_sha256": manifest["memory"]["sha256"], "checks": checks, "pca_coordinate_max_error": projection_error, "pca_orthonormal_max_error": orthonormal_error, "elapsed_seconds": time.perf_counter() - started, "distance_check_method": "Check squared-distance differences against a conservative float32 dot/norm accumulation envelope: 4·gamma_1536·(||q||²+||m||²), gamma_n=n·eps/(1−n·eps). Report actual L2 differences separately. This is a roundoff sanity check; exact source-conformance is checked by generator equality to the original scoring grid and saved-score/label comparison.", "limitations": ["Float64 arithmetic is an independent numerical check, not replacement scoring or neighbor selection.", "Near-zero float32 distances can suffer cancellation; no claim of exact real-number arithmetic is made.", "These 14 selected teaching traces do not estimate population performance.", "Calibration CSV values have five decimals; test values have six decimals."]}
    output = LAB / "runtime/qa/scientific-explorer/numerical-verification.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
