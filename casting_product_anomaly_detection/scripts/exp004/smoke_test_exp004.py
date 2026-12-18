"""EXP004 smoke test: M0 equivalence, coreset determinism, VRAM safety, time estimate.

Run BEFORE the full blocks. Read-only with respect to historical artifacts;
writes only logs/smoke_test_exp004.json and manifests/environment_manifest.json.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp004_core import (  # noqa: E402
    BASE_DIR, CONFIG_PATH, EVAL_LABEL, EXP_DIR, FlexPatchCore, StageTimer,
    TrainMitigatedDataset, apply_mitigation, fit_variant_bank, get_environment_manifest,
    load_config, load_exp001_m0_model, load_uint8_images, make_flex_model, now_utc,
    score_validation, sha256_file, sha256_tensor, to_pil_tensor,
)

SMOKE_PATH = EXP_DIR / "logs" / "smoke_test_exp004.json"


def main() -> int:
    torch.manual_seed(42)
    np.random.seed(42)
    cfg = load_config()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    timer = StageTimer(stage="smoke_test")
    t_all = time.perf_counter()
    checks = {}
    details = {}

    env = get_environment_manifest()
    (EXP_DIR / "manifests" / "environment_manifest.json").write_text(json.dumps(env, indent=2), encoding="utf-8")
    checks["cuda_available"] = bool(torch.cuda.is_available())
    if not torch.cuda.is_available():
        raise SystemExit("CUDA is required for EXP004 smoke test, but torch.cuda.is_available() is False")

    # Reference hashes of inputs
    ckpt_path = BASE_DIR / cfg["paths"]["exp001_checkpoint"]
    details["exp001_checkpoint_sha256"] = sha256_file(ckpt_path)
    details["config_sha256"] = sha256_file(CONFIG_PATH)
    details["gpu_name"] = torch.cuda.get_device_name(0)

    # Load data
    df_val = pd.read_csv(BASE_DIR / cfg["paths"]["split_validation"])
    df_test = pd.read_csv(BASE_DIR / cfg["paths"]["split_test"])
    val_imgs = load_uint8_images(df_val)
    y_test = df_test["numeric_label"].to_numpy(dtype=int)
    test_imgs = load_uint8_images(df_test)
    checks["n_val"] = len(val_imgs) == 80
    checks["n_test"] = len(test_imgs) == 870 and int((y_test == 0).sum()) == 89 and int((y_test == 1).sum()) == 781

    # ---------------- M0 load & equivalence ----------------
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    model_m0 = load_exp001_m0_model(device)
    bank_sha_m0 = sha256_tensor(model_m0.memory_bank)
    repro_b = json.loads((BASE_DIR / "experiments/002_baseline_reproduction/reproduction_b/reproB_summary.json").read_text())
    expected_bank_sha = repro_b["provenance_verification_on_reload"]["memory_bank_sha256"]
    checks["m0_memory_bank_sha256_matches_exp001"] = bool(bank_sha_m0 == expected_bank_sha)
    details["m0_memory_bank_sha256"] = bank_sha_m0
    details["m0_expected_bank_sha256"] = expected_bank_sha
    details["m0_bank_shape"] = list(model_m0.memory_bank.shape)
    details["vram_after_m0_load_mib"] = round(torch.cuda.memory_allocated() / 1024**2, 1)

    # FlexPatchCore concat must equal PatchCore.extract_patch_features exactly
    flex = make_flex_model(layers=("layer2", "layer3"), K=5000, device=device)
    flex.memory_bank = model_m0.memory_bank
    torch.manual_seed(0)
    xb = torch.randn(2, 3, 256, 256, device=device)
    with torch.no_grad():
        p_orig, shape_orig = model_m0.extract_patch_features(xb)
        p_flex, shape_flex = flex.extract_patch_features(xb)
    diff_concat = float((p_orig - p_flex).abs().max().item())
    details["flex_vs_patchcore_concat_max_abs_diff"] = diff_concat
    checks["flex_concat_matches_patchcore"] = bool(diff_concat == 0.0 and tuple(shape_orig) == tuple(shape_flex) == (32, 32))
    del flex, xb, p_orig, p_flex
    torch.cuda.empty_cache()

    # Validation scores and tau
    t0 = time.perf_counter()
    val_scores_m0, _ = score_validation(model_m0, val_imgs, "M0_baseline_frozen", "1nn_L2", cfg, device)
    t_val = time.perf_counter() - t0
    tau_m0 = float(np.percentile(val_scores_m0, 95.0))
    tau_frozen = float(json.loads((BASE_DIR / "outputs/audit002/heatmap_scale_config.json").read_text())["tau_validation_95th"])
    details["m0_val_scores_dtype"] = str(val_scores_m0.dtype)
    details["m0_tau_recomputed"] = tau_m0
    details["tau_frozen_reference"] = tau_frozen
    details["m0_tau_abs_diff"] = abs(tau_m0 - tau_frozen)
    checks["m0_tau_matches_frozen_within_1e-6"] = bool(abs(tau_m0 - tau_frozen) <= 1e-6)
    checks["val_scores_float64"] = bool(val_scores_m0.dtype == np.float64 and np.all(np.isfinite(val_scores_m0)))

    df_val_ref = pd.read_csv(BASE_DIR / "experiments/001_patchcore_baseline/validation_scores.csv")
    ref_val_map = dict(zip(df_val_ref["image_id"], df_val_ref["anomaly_score"].astype(float)))
    val_ref = np.array([ref_val_map[i] for i in df_val["image_id"]], dtype=float)
    val_max_diff = float(np.max(np.abs(np.round(val_scores_m0, 5) - val_ref)))
    details["m0_val_max_abs_diff_vs_exp001_rounded5"] = val_max_diff
    checks["m0_val_matches_exp001_csv"] = bool(val_max_diff <= 1e-5)

    # Reference test condition (original 870 test images)
    t0 = time.perf_counter()
    ref_cond = [c for c in cfg["conditions"] if c["condition_id"] == "reference_1.00"]
    from exp004_core import score_test_conditions

    ref_scores_map, _ = score_test_conditions(model_m0, test_imgs, y_test, ref_cond, "M0_baseline_frozen", "1nn_L2", tau_m0, cfg, device, log_prefix="smoke-M0")
    ref_scores = ref_scores_map["reference_1.00"]
    t_ref = time.perf_counter() - t0
    torch.cuda.synchronize()
    peak_alloc = torch.cuda.max_memory_allocated() / 1024**2
    peak_reserved = torch.cuda.max_memory_reserved() / 1024**2
    details["vram_peak_allocated_mib_smoke"] = round(peak_alloc, 1)
    details["vram_peak_reserved_mib_smoke"] = round(peak_reserved, 1)
    checks["vram_peak_reserved_below_4096_mib"] = bool(peak_reserved < 4096.0)
    details["seconds_val_80"] = round(t_val, 2)
    details["seconds_reference_870"] = round(t_ref, 2)

    # Compare with EXP003 reference_1.00 saved per-image predictions
    df_e3 = pd.read_csv(BASE_DIR / cfg["paths"]["exp003_per_image_predictions"])
    e3_ref = df_e3[df_e3["condition_id"] == "reference_1.00"].set_index("image_id").loc[df_test["image_id"]]
    e3_scores = e3_ref["shifted_score"].to_numpy(dtype=float)
    e3_pred = e3_ref["shifted_pred"].to_numpy(dtype=int)
    our_pred = (ref_scores >= tau_frozen).astype(int)  # frozen tau as in EXP003
    flips = int(np.sum(our_pred != e3_pred))
    max_diff_e3 = float(np.max(np.abs(ref_scores - e3_scores)))
    details["m0_reference_max_abs_diff_vs_exp003_rounded6"] = max_diff_e3
    details["m0_reference_flips_vs_exp003"] = flips
    checks["m0_reproduces_exp003_reference_no_flips"] = bool(flips == 0)
    checks["m0_reproduces_exp003_reference_max_diff_le_1e-4"] = bool(max_diff_e3 <= 1e-4)

    # Compare with EXP001 predictions.csv test scores
    df_e1 = pd.read_csv(BASE_DIR / "experiments/001_patchcore_baseline/predictions.csv").set_index("image_id").loc[df_test["image_id"]]
    e1_scores = df_e1["anomaly_score"].to_numpy(dtype=float)
    our_pred_e1 = (ref_scores >= 2.36771).astype(int)
    flips_e1 = int(np.sum(our_pred_e1 != df_e1["predicted_label"].to_numpy(dtype=int)))
    details["m0_reference_max_abs_diff_vs_exp001_predictions"] = float(np.max(np.abs(np.round(ref_scores, 5) - e1_scores)))
    details["m0_reference_flips_vs_exp001_predictions"] = flips_e1
    checks["m0_reproduces_exp001_predictions_no_flips"] = bool(flips_e1 == 0)

    # ---------------- Coreset determinism (seed=42) ----------------
    df_train = pd.read_csv(BASE_DIR / cfg["paths"]["split_train"])
    subset = df_train.iloc[:24].reset_index(drop=True)
    ds_det = TrainMitigatedDataset(subset, "M1_global_zscore_align", cfg)
    loader_det = DataLoader(ds_det, batch_size=16, shuffle=False, num_workers=0)
    hashes = []
    for rep in range(2):
        torch.cuda.empty_cache()
        m = FlexPatchCore(layers=("layer2", "layer3"), target_capacity=300, dimension_reduction=128, random_seed=42, device=device)
        m.fit_memory_bank(loader_det)
        hashes.append(sha256_tensor(m.memory_bank))
        del m
    details["coreset_determinism_subset"] = "24 train images, K=300, M1, seed=42, two independent fits"
    details["coreset_hashes"] = hashes
    checks["coreset_determinism_seed42_bitwise"] = bool(hashes[0] == hashes[1])
    torch.cuda.empty_cache()

    # ---------------- Time estimates ----------------
    per_cond = t_ref
    est_15 = per_cond * 15.0
    est_bank_from_reproB = float(repro_b.get("fit_duration_sec", 33.05))
    details["estimate"] = {
        "seconds_per_condition_m0": round(per_cond, 2),
        "estimated_seconds_15_conditions_one_variant": round(est_15, 1),
        "threshold_full15_seconds_per_variant": int(cfg["blok2"]["conditions_full_if_est_seconds_le"]),
        "blok2_decision_from_smoke": "full_15" if est_15 <= float(cfg["blok2"]["conditions_full_if_est_seconds_le"]) else "nine_conditions_locked",
        "blok2_conditions_in_config": len(cfg["blok2"]["conditions"]),
        "reference_bank_fit_seconds_exp001_reproB": est_bank_from_reproB,
        "rough_total_estimate_minutes": round((4 * 15 * per_cond + 8 * 9 * per_cond + 12 * est_bank_from_reproB + 20 * 60) / 60.0, 1),
        "rough_total_estimate_note": "Smoke-based rough estimate: 4 variants x 15 conditions (Blok1) + 8 new-bank ablation variants x 9 conditions (Blok2) + 12 bank builds + ~20 min Blok3; excludes analysis.",
    }
    checks["blok2_decision_matches_config"] = bool(details["estimate"]["blok2_decision_from_smoke"] == "nine_conditions_locked" and len(cfg["blok2"]["conditions"]) == 9)

    checks["all_passed"] = bool(all(bool(v) for k, v in checks.items() if k.startswith(("m0_", "flex_", "val_", "vram_", "coreset_", "blok2_", "cuda_", "n_"))))
    result = {
        "test": "smoke_test_exp004",
        "created_utc": now_utc(),
        "evaluation_label": EVAL_LABEL,
        "status": "PASSED" if checks["all_passed"] else "FAILED",
        "checks": checks,
        "details": details,
        "total_seconds": round(time.perf_counter() - t_all, 2),
    }
    SMOKE_PATH.write_text(json.dumps(result, indent=2), encoding="utf-8")
    timer.add("smoke_test_total", time.perf_counter() - t_all, status=result["status"])
    print(json.dumps({"status": result["status"], "checks": checks, "seconds": result["total_seconds"]}, indent=2), flush=True)
    return 0 if result["status"] == "PASSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
