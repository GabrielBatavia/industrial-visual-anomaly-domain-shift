"""Versioned, offline Phase 1 analysis. Protected sources are only read."""
import argparse
import ast
import csv
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
from datetime import datetime, timezone

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
LAB = HERE.parents[1]
SOURCE = LAB.parent / "casting_product_anomaly_detection"
ART = HERE / "artifacts"
os.environ.setdefault("MPLCONFIGDIR", str(LAB / "runtime/phase1-matplotlib"))


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False), encoding="utf-8")


def write_csv(path, rows):
    if not rows:
        raise ValueError("No result rows; refusing an empty scientific result file")
    with Path(path).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(key for row in rows for key in row)))
        writer.writeheader()
        writer.writerows(rows)


def metrics(labels, scores, predictions):
    import numpy as np
    from sklearn.metrics import roc_auc_score, average_precision_score
    y, s, p = np.asarray(labels), np.asarray(scores), np.asarray(predictions)
    tn, fp = int(((y == 0) & (p == 0)).sum()), int(((y == 0) & (p == 1)).sum())
    fn, tp = int(((y == 1) & (p == 0)).sum()), int(((y == 1) & (p == 1)).sum())
    precision = tp / (tp + fp) if tp + fp else 0.
    recall = tp / (tp + fn)
    return dict(auroc=float(roc_auc_score(y, s)), average_precision=float(average_precision_score(y, s)), precision=precision, recall=recall, f1=2*precision*recall/(precision+recall) if precision+recall else 0., fpr=fp/(tn+fp), fnr=fn/(tp+fn), balanced_accuracy=(tn/(tn+fp)+recall)/2, tn=tn, fp=fp, fn=fn, tp=tp, n_normal=tn+fp, n_defective=tp+fn)


def transition(label, clean, shifted):
    before, after = clean == label, shifted == label
    if before and after:
        return "stable_correct"
    if not before and not after:
        return "stable_incorrect"
    if not before and after:
        return "corrected_error"
    return "new_false_positive" if label == 0 else "new_false_negative"


def inputs():
    import pandas as pd
    test = pd.read_csv(SOURCE / "data/splits/test.csv")
    pred = pd.read_csv(SOURCE / "experiments/004_illumination_shift_stress_test/per_image_predictions.csv")
    cond = pred[["condition_id", "family", "param"]].drop_duplicates()
    cond = cond.sort_values(["family", "param"])
    conditions = ["reference_1.00"] + [x for x in cond.condition_id if x != "reference_1.00"]
    return test, pred, cond.set_index("condition_id"), conditions


def prepare():
    import numpy as np
    import pandas as pd
    ART.mkdir(exist_ok=True)
    if (ART / "input_manifest.json").exists():
        raise RuntimeError("Prepared inputs already exist; use a new version rather than overwrite")
    test, pred, cond, conditions = inputs()
    manifest = pd.read_csv(SOURCE / "data/manifests/dataset_manifest.csv")
    primary = manifest[manifest.dataset_collection == "casting_512x512"]
    splits = {s: pd.read_csv(SOURCE / f"data/splits/{s}.csv") for s in ("train", "validation", "test")}
    ids = {s: set(frame.image_id) for s, frame in splits.items()}
    assert len(primary) == 1300 and [len(splits[s]) for s in splits] == [350, 80, 870]
    assert not any(ids[a] & ids[b] for a, b in [("train", "validation"), ("train", "test"), ("validation", "test")])
    assert set.union(*ids.values()) == set(primary.image_id)
    assert all((splits[s].numeric_label == 0).all() for s in ("train", "validation"))
    assert not primary.sha256.duplicated().any() and not primary.decoded_pixel_hash.duplicated().any()
    for row in primary.to_dict("records"):
        assert digest(SOURCE / row["relative_path"]) == row["sha256"], row["image_id"]
    assert len(pred) == 13050 and len(conditions) == 15
    assert not pred.duplicated(["condition_id", "image_id"]).any()
    for condition in conditions:
        group = pred[pred.condition_id == condition].set_index("image_id").loc[test.image_id]
        assert list(group.numeric_label) == list(test.numeric_label)
        assert np.isfinite(group[["original_score", "shifted_score", "fixed_threshold"]]).all().all()
        assert np.array_equal((group.shifted_score >= group.fixed_threshold).astype(int), group.shifted_pred)
    original = pd.read_csv(SOURCE / "experiments/001_patchcore_baseline/predictions.csv").set_index("image_id").loc[test.image_id]
    reference = pred[pred.condition_id == "reference_1.00"].set_index("image_id").loc[test.image_id]
    assert np.array_equal(original.predicted_label, reference.shifted_pred)
    assert np.max(np.abs(original.anomaly_score.values-reference.shifted_score.values)) <= .0000051
    results = []
    for condition in conditions:
        group = pred[pred.condition_id == condition].set_index("image_id").loc[test.image_id]
        results.append(dict(condition_id=condition, **cond.loc[condition].to_dict(), **metrics(group.numeric_label, group.shifted_score, group.shifted_pred), threshold=2.3677060484886168, provenance="recomputed_from_saved_6dp_scores_and_recorded_labels"))
    write_csv(HERE / "DOMAIN_SHIFT_RESULTS.csv", results)
    baseline = dict(condition_id="EXP001_saved_5dp", **metrics(original.numeric_label, original.anomaly_score, original.predicted_label), threshold=2.3677060484886168, provenance="recomputed_from_saved_5dp_scores_and_recorded_labels")
    write_csv(HERE / "BASELINE_RESULTS.csv", [baseline, results[0]])
    pred.to_csv(ART / "SAVED_PER_IMAGE_SCORES.csv", index=False, float_format="%.9g")
    near = pd.read_csv(SOURCE / "outputs/audit002/near_duplicate_review.csv")
    sources = [SOURCE / x for x in ["src/models/patchcore.py", "src/dataset/dataset.py", "scripts/run_baseline_experiment.py", "scripts/run_exp003_illumination_shift.py", "experiments/001_patchcore_baseline/config.yaml", "experiments/001_patchcore_baseline/checkpoints/patchcore_model.pt", "experiments/001_patchcore_baseline/predictions.csv", "experiments/001_patchcore_baseline/validation_scores.csv", "experiments/001_patchcore_baseline/metrics.json", "experiments/004_illumination_shift_stress_test/config.yaml", "experiments/004_illumination_shift_stress_test/checkpoint_provenance.json", "experiments/004_illumination_shift_stress_test/per_image_predictions.csv", "data/manifests/dataset_manifest.csv", "data/splits/train.csv", "data/splits/validation.csv", "data/splits/test.csv", "independent_review/tables/candidate_graph_membership.csv", "independent_review/tables/FINDINGS_REGISTER.csv"]]
    hashes = {str(p.relative_to(SOURCE)).replace("\\", "/"): digest(p) for p in sources}
    write_json(ART / "input_manifest.json", dict(created_utc=datetime.now(timezone.utc).isoformat(), protocol_sha256=digest(HERE / "EXPERIMENT_PROTOCOL.yaml"), sources=hashes, image_hashes_checked=1300, dataset= dict(primary=1300, train=350, validation=80, test=870, test_normal=89, test_defective=781, exact_duplicate_files=0, exact_duplicate_pixels=0, near_candidate_pairs=len(near)), conditions=conditions, authorization="User requested Phase 1 frozen-model feature drift; no mitigation or training"))
    matrix = []
    for condition in conditions:
        r = cond.loc[condition]
        formula = {"reference": "I", "brightness": "clip(a*I,0,1)", "gamma": "I**g", "contrast": "clip(mu+b*(I-mu),0,1)"}[r.family]
        matrix.append(dict(condition_id=condition, family=r.family, parameter=r.param, formula=formula, direction="reference" if r.family == "reference" else ("brightens" if (r.family == "gamma" and r.param < 1) or (r.family == "brightness" and r.param > 1) else "darkens" if r.family in ["gamma", "brightness"] else "increases_contrast" if r.param > 1 else "reduces_contrast"), sample_count=870, model="EXP001 frozen", threshold=2.3677060484886168, score_evidence="existing_reverified", feature_evidence="planned_not_yet_measured", status="exploratory_historical_grid"))
    write_csv(HERE / "EXPERIMENT_MATRIX.csv", matrix)
    print(json.dumps({"stage": "prepare", "images_verified": 1300, "conditions": 15, "baseline": baseline}), flush=True)


def check_inputs():
    data = json.loads((ART / "input_manifest.json").read_text())
    assert data["protocol_sha256"] == digest(HERE / "EXPERIMENT_PROTOCOL.yaml")
    for path, expected in data["sources"].items():
        assert digest(SOURCE / path) == expected, path
    return data


def extract():
    import numpy as np
    import pandas as pd
    import torch
    import torch.nn.functional as F
    import torchvision
    from torchvision import transforms
    from torch.utils.data import Dataset
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    import cv2
    import time
    check_inputs()
    assert torch.cuda.is_available()
    torch.set_num_threads(4)
    torch.manual_seed(42)
    np.random.seed(42)
    test, saved, cond, conditions = inputs()
    tau = 2.3677060484886168
    checkpoint = torch.load(SOURCE / "experiments/001_patchcore_baseline/checkpoints/patchcore_model.pt", map_location="cpu", weights_only=True)
    bank = checkpoint["memory_bank"].contiguous()
    assert hashlib.sha256(bank.numpy().tobytes()).hexdigest() == "aeeb755bbfa1df5c5ef187525588a9a41e85eee836735f35e4430a95c881cc31"
    cache = LAB / "runtime/visualizations/torch/hub"
    weights = cache / "checkpoints/wide_resnet50_2-95faca4d.pth"
    assert digest(weights) == "95faca4d11227dddf8633dbb5ff6c8a9003c1aa5b8945c73834b8007b10950b8"
    torch.hub.set_dir(str(cache))
    def blocked(*args, **kwargs):
        raise RuntimeError("Downloads disabled")
    torch.hub.download_url_to_file = blocked
    spec = importlib.util.spec_from_file_location("phase1_original_model", SOURCE / "src/models/patchcore.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    model = module.PatchCore(device=torch.device("cuda"))
    model.memory_bank = bank.cuda()
    model.eval()
    assert not model.backbone.training and all(not p.requires_grad for p in model.parameters())
    namespace = dict(np=np, torch=torch, F=F, Image=Image, transforms=transforms, Dataset=Dataset, pd=pd, cv2=cv2, PatchCore=module.PatchCore, gaussian_filter=gaussian_filter)
    names = {"apply_illumination_shift", "ssim_cv2_01", "ShiftedTestDataset", "score_batch_fast", "smoothed_map_from_grid"}
    path = SOURCE / "scripts/run_exp003_illumination_shift.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    nodes = [n for n in tree.body if isinstance(n, (ast.ClassDef, ast.FunctionDef)) and n.name in names]
    assert {n.name for n in nodes} == names
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), namespace)
    pointer = json.loads((LAB / "runtime/visualizations/explorer/current.json").read_text())
    generation = LAB / "runtime/visualizations/explorer" / pointer["generation"]
    assert digest(generation / "manifest.json") == pointer["manifest_sha256"]
    old = json.loads((generation / "manifest.json").read_text())
    assert digest(generation / "projection.npz") == old["files"]["projection.npz"]
    assert old["memory"]["sha256"] == hashlib.sha256(bank.numpy().tobytes()).hexdigest()
    projection = np.load(generation / "projection.npz", allow_pickle=False)
    axes, center = torch.from_numpy(projection["axes"]).cuda(), torch.from_numpy(projection["mean"]).cuda()
    if not (ART / "projection.npz").exists():
        import shutil
        shutil.copyfile(generation / "projection.npz", ART / "projection.npz")
    shards = ART / "batches"
    shards.mkdir(exist_ok=True)
    capture = {}
    original_extract = model.extract_patch_features
    def capture_features(x):
        value = original_extract(x)
        capture.update(descriptors=value[0], layer2=model.features["layer2"], layer3=model.features["layer3"])
        return value
    model.extract_patch_features = capture_features
    def drift(a, b):
        a, b = a.reshape(len(a), -1, a.shape[-1]), b.reshape(len(b), -1, b.shape[-1])
        lengths = torch.linalg.vector_norm(b-a, dim=-1)
        an, bn = torch.linalg.vector_norm(a, dim=-1), torch.linalg.vector_norm(b, dim=-1)
        valid = (an > 0) & (bn > 0)
        cosine = 1 - ((a*b).sum(-1)/(an*bn).clamp_min(1e-30)).clamp(-1, 1)
        mean_cos = (cosine*valid).sum(1)/valid.sum(1).clamp_min(1)
        return lengths.mean(1), torch.quantile(lengths, .95, dim=1), mean_cos, torch.sqrt(((b-a)**2).sum((1,2))/((a*a).sum((1,2))).clamp_min(1e-30)), (~valid).sum(1)
    started = time.perf_counter()
    for start in range(0, len(test), 32):
        index = start // 32
        outfile = shards / f"batch_{index:03d}.npz"
        tablefile = shards / f"batch_{index:03d}.csv"
        if outfile.exists() and tablefile.exists():
            print(json.dumps({"resume_verified_later": index}), flush=True)
            continue
        batch = test.iloc[start:start+32]
        originals = []
        for r in batch.to_dict("records"):
            assert digest(SOURCE / r["relative_path"]) == r["sha256"]
            with Image.open(SOURCE / r["relative_path"]) as im:
                originals.append(np.asarray(im.convert("RGB"), dtype=np.uint8).astype(np.float32)/255)
        raw_all, pooled_all, records = [], [], []
        base = None
        for ci, condition in enumerate(conditions):
            r = cond.loc[condition]
            ds = namespace["ShiftedTestDataset"](originals, batch.reset_index(drop=True), r.family, float(r.param))
            x = torch.stack([ds[i]["image"] for i in range(len(batch))])
            with torch.inference_mode():
                scores, raw = namespace["score_batch_fast"](model, x)
                current = {key: value.detach() for key, value in capture.items()}
                if base is None:
                    base, raw_base = current, raw.copy()
                displacement = drift(base["descriptors"], current["descriptors"])
                layers = {}
                for layer in ["layer2", "layer3"]:
                    a, b = base[layer].flatten(2).transpose(1,2), current[layer].flatten(2).transpose(1,2)
                    layers[layer] = drift(a, b)
                pooled = current["descriptors"].mean(1)
                coords = ((pooled-center) @ axes).cpu().numpy()
                pooled_all.append(pooled.cpu().numpy())
                raw_all.append(raw)
                values = [v.cpu().numpy() for v in displacement]
                layer_values = {key: [v.cpu().numpy() for v in val] for key, val in layers.items()}
            lookup = saved[saved.condition_id == condition].set_index("image_id")
            for j, image in enumerate(batch.to_dict("records")):
                row = lookup.loc[image["image_id"]]
                record = dict(image_id=image["image_id"], condition_id=condition, numeric_label=int(image["numeric_label"]), ground_truth=image["ground_truth_class"], saved_clean_score=float(row.original_score), saved_shifted_score=float(row.shifted_score), saved_clean_prediction=int(row.original_pred), saved_shifted_prediction=int(row.shifted_pred), recomputed_score=float(scores[j]), score_error=abs(float(scores[j])-float(row.shifted_score)), prediction_matches=int(scores[j] >= tau) == int(row.shifted_pred), patch_l2_mean=float(values[0][j]), patch_l2_p95=float(values[1][j]), patch_cosine_mean=float(values[2][j]), relative_frobenius=float(values[3][j]), undefined_cosine_patches=int(values[4][j]), nn_signed_change_mean=float((raw[j]-raw_base[j]).mean()), nn_abs_change_mean=float(np.abs(raw[j]-raw_base[j]).mean()), pca1=float(coords[j,0]), pca2=float(coords[j,1]))
                for layer, v in layer_values.items():
                    record.update({f"{layer}_l2_mean":float(v[0][j]), f"{layer}_cosine_mean":float(v[2][j]), f"{layer}_relative_frobenius":float(v[3][j])})
                records.append(record)
        np.savez_compressed(outfile, image_ids=batch.image_id.to_numpy(dtype=str), conditions=np.asarray(conditions), raw_distances=np.stack(raw_all), pooled_descriptors=np.stack(pooled_all))
        write_csv(tablefile, records)
        write_json(outfile.with_suffix(".receipt.json"), dict(npz_sha256=digest(outfile), csv_sha256=digest(tablefile), protocol_sha256=digest(HERE / "EXPERIMENT_PROTOCOL.yaml"), input_manifest_sha256=digest(ART / "input_manifest.json"), extractor_sha256=digest(Path(__file__))))
        print(json.dumps({"batch":index+1,"total_batches":28,"images_done":min(start+32,len(test)),"image_conditions_done":min(start+32,len(test))*15,"elapsed_seconds":round(time.perf_counter()-started,1),"max_score_error":max(r["score_error"] for r in records),"prediction_mismatches":sum(not r["prediction_matches"] for r in records)}), flush=True)
        if any(r["score_error"] > 0.000001 or not r["prediction_matches"] for r in records):
            raise RuntimeError("Source reproduction gate failed; attempted batch retained, validated publication withheld")
    write_json(ART / "extraction_environment.json", dict(python=sys.version, torch=torch.__version__, torchvision=torchvision.__version__, numpy=np.__version__, pandas=pd.__version__, cuda=torch.version.cuda, device=torch.cuda.get_device_name(0), frozen_parameters=True, eval_mode=True, weights_sha256=digest(weights), pca_generation=pointer, pca_explained_variance_ratio=projection["explained_variance_ratio"].tolist(), batch_size=32, cdist_chunk=2048, seed=42, started_basis="normal training memory bank only"))
    check_inputs()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["prepare", "extract"])
    args = parser.parse_args()
    {"prepare": prepare, "extract": extract}[args.stage]()
