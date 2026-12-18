"""Explicit, bounded visualization extraction; never imported by the web server.

Run with the existing research Python and -B. All outputs/caches stay in Lab.
The December 2026 explorer request authorizes this frozen-model extraction only.
"""
import argparse
import ast
import csv
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sqlite3
import sys
import time

sys.dont_write_bytecode = True
LAB = Path(__file__).resolve().parents[1]
RESEARCH = LAB.parent / "casting_product_anomaly_detection"
STORE = LAB / "runtime/visualizations/explorer"


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def pure_definitions(path, names, namespace):
    # Importing the experiment module would execute its protected-directory mkdirs.
    tree = ast.parse(path.read_text(encoding="utf-8"))
    nodes = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names]
    if {n.name for n in nodes} != set(names):
        raise RuntimeError("Original implementation definitions are missing")
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), namespace)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=["teaching"])
    parser.add_argument("--images", nargs="+")
    parser.add_argument("--conditions", nargs="+", default=["reference_1.00", "brightness_0.60", "gamma_0.70", "contrast_1.30"])
    parser.add_argument("--device", choices=["cpu", "cuda"], default="cuda")
    parser.add_argument("--batch-context", choices=["single", "recorded"], default="recorded")
    args = parser.parse_args()
    if not args.profile and not args.images:
        parser.error("Choose --profile teaching or explicit --images; no implicit extraction")
    import numpy as np
    import torch
    import torchvision
    from torchvision import transforms
    from torch.utils.data import Dataset
    import torch.nn.functional as F
    from scipy.ndimage import gaussian_filter
    import pandas as pd
    import cv2
    from PIL import Image
    import yaml

    torch.set_num_threads(4)
    if args.device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("Requested CUDA device unavailable; select --device cpu explicitly")
    config_path = RESEARCH / "experiments/001_patchcore_baseline/config.yaml"
    checkpoint_path = RESEARCH / "experiments/001_patchcore_baseline/checkpoints/patchcore_model.pt"
    stress_path = RESEARCH / "scripts/run_exp003_illumination_shift.py"
    model_path = RESEARCH / "src/models/patchcore.py"
    recorded_provenance = json.loads((RESEARCH / "experiments/004_illumination_shift_stress_test/checkpoint_provenance.json").read_text(encoding="utf-8"))
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    if digest(checkpoint_path) != recorded_provenance["checkpoint_sha256"]:
        raise RuntimeError("Checkpoint differs from recorded EXP003 provenance")
    saved = read_csv(RESEARCH / "experiments/004_illumination_shift_stress_test/per_image_predictions.csv")
    condition_meta = {r["condition_id"]: {"family": r["family"], "param": float(r["param"])} for r in saved}
    if len(args.conditions) > 15 or any(c not in condition_meta for c in args.conditions):
        raise RuntimeError("Only the 15 recorded conditions are supported")
    condition_ids = list(dict.fromkeys(["reference_1.00", *args.conditions]))
    conn = sqlite3.connect(f"file:{LAB / 'workspace/database/lab.db'}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    all_images = [dict(r) for r in conn.execute("SELECT * FROM dataset_images ORDER BY image_id")]
    conn.close()
    by_id = {r["image_id"]: r for r in all_images}
    if args.profile:
        chosen = [by_id["casting_512x512_ok_front_cast_ok_0_5728"]]
        for split, outcome in [("train", None), ("validation", None), ("test", "TP"), ("test", "FN")]:
            match = next((r for r in all_images if r["split"] == split and (outcome is None or r["exp001_outcome"] == outcome)), None)
            if match:
                chosen.append(match)
        ids = list(dict.fromkeys(r["image_id"] for r in chosen))
    else:
        ids = list(dict.fromkeys(args.images))
    if len(ids) > 12 or any(i not in by_id for i in ids):
        raise RuntimeError("Select at most 12 registered primary images")
    generation = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = STORE / generation
    output.mkdir(parents=True, exist_ok=False)
    cache = LAB / "runtime/visualizations/torch/hub/checkpoints"
    cache.mkdir(parents=True, exist_ok=True)
    weights_name = Path(torchvision.models.Wide_ResNet50_2_Weights.IMAGENET1K_V1.url).name
    weights_source = Path.home() / ".cache/torch/hub/checkpoints" / weights_name
    if not weights_source.is_file():
        raise RuntimeError("Original pretrained weights cache is missing; downloads are disabled")
    weights_hash = digest(weights_source)
    if not weights_hash.startswith(weights_name.split("-")[-1].split(".")[0]):
        raise RuntimeError("Cached pretrained weights fail their published hash prefix")
    weights_copy = cache / weights_name
    if not weights_copy.exists() or digest(weights_copy) != weights_hash:
        shutil.copy2(weights_source, weights_copy)
    torch.hub.set_dir(str(cache.parent))
    def no_download(*a, **kw):
        raise RuntimeError("Network downloads are disabled in the visualization extractor")
    torch.hub.download_url_to_file = no_download
    spec = importlib.util.spec_from_file_location("lab_original_patchcore", model_path)
    original_model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original_model)
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
    bank = checkpoint["memory_bank"].contiguous()
    if tuple(bank.shape) != (config["model"]["coreset_target_capacity"], checkpoint["feature_dim"]):
        raise RuntimeError("Memory shape disagrees with saved configuration")
    bank_hash = hashlib.sha256(bank.numpy().tobytes()).hexdigest()
    if bank_hash != recorded_provenance["memory_bank_sha256_verified"]:
        raise RuntimeError("Memory bytes disagree with independent saved provenance")
    model = original_model.PatchCore(backbone_name=checkpoint["backbone_name"], layers=checkpoint["layers"], input_size=checkpoint["input_size"], device=torch.device(args.device))
    # Same checkpoint fields as load_checkpoint, using the restricted tensor loader.
    for key in ("backbone_name", "layers", "input_size", "coreset_ratio", "random_seed", "feature_dim", "patch_spatial_shape"):
        setattr(model, key, checkpoint[key])
    model.memory_bank = bank.to(model.device)
    model.eval()
    if model.training or any(p.requires_grad for p in model.backbone.parameters()):
        raise RuntimeError("Backbone must remain frozen and in evaluation mode")
    namespace = dict(np=np, torch=torch, F=F, gaussian_filter=gaussian_filter, Image=Image, transforms=transforms, Dataset=Dataset, pd=pd, cv2=cv2, PatchCore=original_model.PatchCore)
    pure_definitions(stress_path, ["apply_illumination_shift", "ssim_cv2_01", "ShiftedTestDataset", "score_batch_fast", "smoothed_map_from_grid"], namespace)
    np.save(output / "memory.npy", bank.numpy(), allow_pickle=False)
    torch.manual_seed(42)
    mean = bank.mean(0)
    _, _, axes = torch.pca_lowrank(bank, q=6, center=True, niter=5)
    axes = axes[:, :2]
    coordinates = (bank - mean) @ axes
    total_variance = ((bank - mean) ** 2).sum().item()
    explained = (coordinates ** 2).sum(0).numpy() / total_variance
    np.savez_compressed(output / "projection.npz", axes=axes.numpy(), mean=mean.numpy(), coordinates=coordinates.numpy(), explained_variance_ratio=explained)
    sources = [model_path, stress_path, RESEARCH / "src/dataset/dataset.py", RESEARCH / "scripts/run_baseline_experiment.py", config_path, checkpoint_path, RESEARCH / "data/splits/split_config.json", RESEARCH / "data/splits/split_verification.json", RESEARCH / "experiments/004_illumination_shift_stress_test/checkpoint_provenance.json", *[RESEARCH / f"data/splits/{split}.csv" for split in ("train", "validation", "test")]]
    provenance = {
        "category": "recomputed", "generation": generation, "created_utc": datetime.now(timezone.utc).isoformat(),
        "extractor_sha256": digest(Path(__file__)),
        "procedure": "Original PatchCore.extract_patch_features and AST-isolated EXP003 ShiftedTestDataset/score_batch_fast/smoothed_map_from_grid; restricted checkpoint loading; original full-dimensional torch.cdist top-k. No fit, optimization or research-output writes.",
        "source_hashes": {str(p.relative_to(RESEARCH)).replace('\\', '/'): digest(p) for p in sources},
        "weights": {"identifier": "Wide_ResNet50_2_Weights.IMAGENET1K_V1", "filename": weights_name, "sha256": weights_hash},
        "checkpoint": str(checkpoint_path.relative_to(RESEARCH)).replace('\\', '/'), "checkpoint_sha256": digest(checkpoint_path),
        "memory": {"shape": list(bank.shape), "dtype": str(bank.numpy().dtype), "bytes": bank.numpy().nbytes, "sha256": bank_hash, "source_image_provenance": "Unavailable: original checkpoint did not persist coreset indices or descriptor-to-image/spatial identities."},
        "projection": {"method": "Randomized PCA, rank search 6, two displayed components, 5 iterations, seed 42", "explained_variance_ratio": explained.tolist(), "category": "derived", "limitation": "Descriptive projection only; nearest neighbors and distances use original 1536-dimensional descriptors."},
        "environment": {"python": sys.version, "torch": torch.__version__, "torchvision": torchvision.__version__, "numpy": np.__version__, "device": str(model.device), "device_name": torch.cuda.get_device_name(0) if args.device == "cuda" else "CPU", "backbone_training": model.backbone.training, "frozen_parameters": all(not p.requires_grad for p in model.backbone.parameters())},
        "config": config, "frozen_threshold": recorded_provenance["frozen_threshold_tau"], "heatmap_scale": [recorded_provenance["frozen_heatmap_vmin"], recorded_provenance["frozen_heatmap_vmax"]],
        "selection": "Bounded teaching profile, not representative performance estimation" if args.profile else "User-selected bounded visualization samples", "traces": [],
        "batch_context": args.batch_context,
    }
    saved_lookup = {(r["image_id"], r["condition_id"]): r for r in saved}
    validation = {r["image_id"]: r for r in read_csv(RESEARCH / "experiments/001_patchcore_baseline/validation_scores.csv")}
    capture = {}
    extract = model.extract_patch_features
    def capture_features(x):
        result = extract(x)
        capture.update(descriptors=result[0].detach(), layer2=model.features["layer2"].detach(), layer3=model.features["layer3"].detach())
        return result
    model.extract_patch_features = capture_features
    orders = {split: read_csv(RESEARCH / f"data/splits/{split}.csv") for split in ("train", "validation", "test")}
    for image_id in ids:
        image = by_id[image_id]
        source = (RESEARCH / image["relative_path"]).resolve()
        if not source.is_relative_to(RESEARCH.resolve()) or digest(source) != image["sha256"]:
            raise RuntimeError("Source image identity changed")
        with Image.open(source) as im:
            rgb = np.asarray(im.convert("RGB"), dtype=np.uint8)
        for condition_id in condition_ids if image["split"] == "test" else ["reference_1.00"]:
            started = time.perf_counter()
            condition = condition_meta[condition_id]
            batch_rows = [image]
            if args.batch_context == "recorded":
                order = orders[image["split"]]
                batch_size = 32 if image["split"] == "test" else 16
                position = next(i for i, row in enumerate(order) if row["image_id"] == image_id)
                batch_rows = order[(position // batch_size) * batch_size:(position // batch_size + 1) * batch_size]
            sample_index = next(i for i, row in enumerate(batch_rows) if row["image_id"] == image_id)
            originals = []
            for row in batch_rows:
                path = RESEARCH / row["relative_path"]
                if digest(path) != row["sha256"]:
                    raise RuntimeError("Batch-context source identity changed")
                with Image.open(path) as im:
                    originals.append(np.asarray(im.convert("RGB"), dtype=np.uint8).astype(np.float32) / 255)
            ds = namespace["ShiftedTestDataset"](originals, pd.DataFrame(batch_rows), condition["family"], condition["param"])
            x = torch.stack([ds[i]["image"] for i in range(len(batch_rows))])
            with torch.inference_mode():
                if image["split"] == "test":
                    image_scores, raw = namespace["score_batch_fast"](model, x)
                else:
                    image_scores, _ = model.predict(x)
                    image_scores, raw = image_scores.cpu().numpy(), None
                aligned = F.interpolate(capture["layer3"], size=capture["layer2"].shape[-2:], mode="bilinear", align_corners=False)
                concatenated = torch.cat([capture["layer2"], aligned], dim=1)
                reconstructed = model.patch_pool(concatenated).permute(0, 2, 3, 1).reshape(len(batch_rows), -1, 1536)
                if not torch.equal(reconstructed, capture["descriptors"]):
                    raise RuntimeError("Descriptor reconstruction disagrees with original extract_patch_features")
                chunk_images = 2 if image["split"] == "test" else 1
                block = (sample_index // chunk_images) * chunk_images
                flattened = capture["descriptors"].reshape(-1, 1536)
                chunk = flattened[block * 1024:(block + chunk_images) * 1024]
                distances = torch.cdist(chunk, model.memory_bank)[(sample_index - block) * 1024:(sample_index - block + 1) * 1024]
                nearest_distances, nearest_indices = torch.topk(distances, k=5, dim=1, largest=False, sorted=True)
                nearest = nearest_distances[:, 0].reshape(32, 32).cpu().numpy()
                if (raw is not None and not np.array_equal(nearest, raw[sample_index])) or float(nearest.max()) != float(image_scores[sample_index]):
                    raise RuntimeError("Stored nearest distances disagree with original scoring function")
                upsampled = F.interpolate(torch.from_numpy(nearest).unsqueeze(0).unsqueeze(0), size=(256, 256), mode="bilinear", align_corners=False).squeeze().numpy()
            score = float(image_scores[sample_index])
            recorded = saved_lookup.get((image_id, condition_id))
            recorded_score = float(recorded["shifted_score"]) if recorded else float(validation[image_id]["anomaly_score"]) if image_id in validation else None
            recorded_prediction = int(recorded["shifted_pred"]) if recorded else None
            recomputed_prediction = int(score >= provenance["frozen_threshold"])
            comparison = {"recorded_score": recorded_score, "recomputed_score": score, "absolute_error": abs(score - recorded_score) if recorded_score is not None else None, "tolerance": 0.000001 if recorded else 0.000006, "recorded_prediction": recorded_prediction, "recomputed_prediction": recomputed_prediction if image["split"] == "test" else None}
            comparison["within_tolerance"] = comparison["absolute_error"] <= comparison["tolerance"] if recorded_score is not None else None
            comparison["prediction_matches"] = recomputed_prediction == recorded_prediction if recorded_prediction is not None else None
            filename = f"{image_id}__{condition_id}.npz"
            np.savez_compressed(output / filename, normalized=x[sample_index].numpy(), layer2=capture["layer2"][sample_index].cpu().numpy(), layer3=capture["layer3"][sample_index].cpu().numpy(), aligned_layer3=aligned[sample_index].cpu().numpy(), descriptors=capture["descriptors"][sample_index].cpu().numpy(), neighbor_indices=nearest_indices.cpu().numpy(), neighbor_distances=nearest_distances.cpu().numpy(), raw=nearest, upsampled=upsampled, smoothed=namespace["smoothed_map_from_grid"](nearest))
            entry = {"image_id": image_id, "filename": filename, "condition_id": condition_id, **condition, "split": image["split"], "ground_truth": image["ground_truth_class"], "source_path": image["relative_path"], "source_sha256": image["sha256"], "source_dimensions": list(rgb.shape), "artifact_sha256": digest(output / filename), "comparison": comparison, "shapes": {"normalized": list(x[0].shape), "layer2": list(capture["layer2"].shape[1:]), "layer3": list(capture["layer3"].shape[1:]), "aligned_layer3": list(aligned.shape[1:]), "descriptors": list(capture["descriptors"].shape[1:]), "raw": list(nearest.shape)}, "elapsed_seconds": time.perf_counter() - started}
            entry["batch_context"] = {"size": len(batch_rows), "sample_index": sample_index, "image_ids": [r["image_id"] for r in batch_rows], "distance_chunk_size": chunk_images * 1024, "reason": "Recorded EXP003 test batch 32/cdist chunk 2048; EXP001 train/validation batch 16/predict chunk 1024. Eval-mode samples are mathematically independent, but floating-point kernels can depend on batch shape."}
            provenance["traces"].append(entry)
            print(json.dumps({"image": image_id, "condition": condition_id, **comparison}), flush=True)
    provenance["files"] = {p.name: digest(p) for p in output.iterdir() if p.is_file()}
    index = output / "manifest.json"
    index.write_text(json.dumps(provenance, indent=2, allow_nan=False), encoding="utf-8")
    pointer = STORE / "current.json"
    temporary = STORE / "current.tmp"
    temporary.write_text(json.dumps({"generation": generation, "manifest_sha256": digest(index)}), encoding="utf-8")
    temporary.replace(pointer)
    print(json.dumps({"generation": generation, "traces": len(provenance["traces"]), "output": str(output), "all_comparisons_pass": all(t["comparison"]["within_tolerance"] is not False and t["comparison"]["prediction_matches"] is not False for t in provenance["traces"])}), flush=True)


if __name__ == "__main__":
    main()
