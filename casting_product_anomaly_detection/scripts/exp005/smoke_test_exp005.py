"""EXP005 smoke test: anti-leakage, subset determinism, M0/M1 reproduction,
AD1/AD2 quick adaptation, hook-cleanup VRAM stability, and time/scope gate.

Run BEFORE Blok A/B. Writes manifests/INPUT_HASHES_BEFORE.json,
manifests/environment_manifest.json, manifests/ADAPTATION_SUBSETS_MANIFEST.json,
and logs/smoke_test_exp005.json.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp005_core import (  # noqa: E402
    BASE_DIR, CONFIG_PATH, EVAL_LABEL, EXP_DIR, PROTOCOL_PATH, StageTimer,
    atomic_write_json, build_adaptation_subsets_manifest, build_adapted_bank,
    build_input_hashes_before, create_frozen_backbone_model, ensure_dirs,
    get_condition_spec, get_environment_manifest, load_base_bank_cpu,
    load_config, load_uint8_images, minimax_greedy_coreset_with_indices,
    now_utc, release_model, score_images_multi_bank, sha256_file,
    sha256_tensor,
)

SMOKE_PATH = EXP_DIR / "logs" / "smoke_test_exp005.json"


def main() -> int:
    ensure_dirs()
    torch.manual_seed(42)
    np.random.seed(42)
    cfg = load_config()
    timer = StageTimer(stage="smoke_test")
    t_all = time.perf_counter()

    # 0. Lock pre-execution manifests BEFORE touching test.csv
    input_before = build_input_hashes_before()
    env = get_environment_manifest(cfg)
    atomic_write_json(EXP_DIR / "manifests" / "environment_manifest.json", env)
    subsets_manifest = build_adaptation_subsets_manifest(cfg)

    checks = {}
    details = {
        "input_hashes_n_files": input_before["n_files"],
        "config_sha256": sha256_file(CONFIG_PATH),
        "protocol_sha256": sha256_file(PROTOCOL_PATH),
    }

    checks["cuda_available"] = bool(torch.cuda.is_available())
    if not torch.cuda.is_available():
        raise SystemExit("CUDA is required for EXP005 smoke test")
    device = torch.device("cuda")
    details["gpu_name"] = torch.cuda.get_device_name(0)

    # 1. Hard anti-leakage & nested subset checks
    lk = subsets_manifest["leakage_checks"]
    details["leakage_checks"] = lk
    checks["anti_leakage_zero_overlap"] = bool(
        lk["adapt_vs_test_image_id_overlap"] == 0
        and lk["adapt_vs_test_sha256_overlap"] == 0
        and lk["adapt_vs_test_decoded_pixel_hash_overlap"] == 0
        and lk["schemeB_adapt_vs_calib_image_id_overlap"] == 0
        and lk["schemeB_adapt_vs_calib_sha256_overlap"] == 0
        and lk["schemeB_adapt_vs_calib_decoded_pixel_hash_overlap"] == 0
    )
    checks["nested_subsets_and_schemeB_counts"] = bool(
        lk["nested_subsets_verified"] and lk["schemeB_counts_ok"]
    )

    # Load splits
    df_train = pd.read_csv(BASE_DIR / cfg["paths"]["split_train"])
    df_val = pd.read_csv(BASE_DIR / cfg["paths"]["split_validation"])
    df_test = pd.read_csv(BASE_DIR / cfg["paths"]["split_test"])
    y_test = df_test["numeric_label"].to_numpy(dtype=int)
    checks["split_counts_ok"] = bool(
        len(df_train) == 350 and len(df_val) == 80 and len(df_test) == 870
        and int((y_test == 0).sum()) == 89 and int((y_test == 1).sum()) == 781
    )

    # 2. Hook cleanup / VRAM reference-cycle stability check
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    # Warm up CUDA context once so context/cuDNN workspace allocation is separate from model cycle
    _warm = torch.zeros(1, device=device)
    del _warm
    torch.cuda.empty_cache()
    base_vram_before = torch.cuda.memory_allocated() / 1024**2
    cycle_vram = []
    for _ in range(3):
        m_tmp = create_frozen_backbone_model(device)
        p_tmp, _ = m_tmp.extract_patch_features(torch.randn(1, 3, 256, 256, device=device))
        del p_tmp
        release_model(m_tmp)
        del m_tmp
        release_model(None)
        cycle_vram.append(round(torch.cuda.memory_allocated() / 1024**2, 3))
    vram_drift = max(cycle_vram) - min(cycle_vram)
    details["vram_cycle_after_release_mib"] = cycle_vram
    details["vram_base_before_mib"] = round(base_vram_before, 3)
    details["vram_cycle_drift_mib"] = round(vram_drift, 3)
    checks["vram_hook_cleanup_no_leak"] = bool(vram_drift <= 1.0 and abs(cycle_vram[-1] - cycle_vram[0]) <= 1.0)

    # 3. Load M0 & M1 banks read-only and verify hashes + tau
    m0_bank_cpu, m0_bank_sha, _ = load_base_bank_cpu("M0", cfg)
    m1_bank_cpu, m1_bank_sha, _ = load_base_bank_cpu("M1", cfg)
    checks["m0_bank_sha_matches_exp001"] = bool(m0_bank_sha == cfg["paths"]["exp001_bank_sha256"])
    checks["m1_bank_sha_matches_exp004"] = bool(m1_bank_sha == cfg["paths"]["exp004_m1_bank_sha256"])
    details["m0_bank_sha256"] = m0_bank_sha
    details["m1_bank_sha256"] = m1_bank_sha

    val_imgs = load_uint8_images(df_val)
    test_imgs = load_uint8_images(df_test)

    torch.cuda.reset_peak_memory_stats()
    model = create_frozen_backbone_model(device)

    # Score validation with M0 and check tau diff == 0.0
    t0 = time.perf_counter()
    val_res_m0 = score_images_multi_bank(
        model, val_imgs, "reference", 1.0, False,
        [{"key": "M0", "bank_cpu": m0_bank_cpu}], cfg,
        batch_size=int(cfg["environment"]["batch_size_validation"]),
    )
    t_val_80 = time.perf_counter() - t0
    val_scores_m0 = val_res_m0["M0"]["scores"]
    tau_m0_recomp = float(np.percentile(val_scores_m0, 95.0, method="linear"))
    tau_m0_frozen = float(cfg["thresholds"]["tau_frozen_M0"])
    tau_m0_diff = abs(tau_m0_recomp - tau_m0_frozen)
    details["m0_tau_recomputed"] = tau_m0_recomp
    details["m0_tau_frozen"] = tau_m0_frozen
    details["m0_tau_abs_diff"] = tau_m0_diff
    checks["m0_tau_matches_exact"] = bool(tau_m0_diff == 0.0)

    # Check M1 tau from EXP004 raw npz
    z_m1 = np.load(BASE_DIR / cfg["paths"]["exp004_m1_raw"], allow_pickle=True)
    tau_m1_exp004 = float(z_m1["tau"])
    tau_m1_frozen = float(cfg["thresholds"]["tau_frozen_M1"])
    details["m1_tau_exp004"] = tau_m1_exp004
    details["m1_tau_frozen"] = tau_m1_frozen
    checks["m1_tau_matches_exact"] = bool(abs(tau_m1_exp004 - tau_m1_frozen) <= 1e-12)

    # Score test reference_1.00 with M0 and compare against EXP003 & EXP004
    t0 = time.perf_counter()
    test_res_m0 = score_images_multi_bank(
        model, test_imgs, "reference", 1.0, False,
        [{"key": "M0", "bank_cpu": m0_bank_cpu}], cfg,
        batch_size=int(cfg["environment"]["batch_size_inference"]),
    )
    t_test_ref = time.perf_counter() - t0
    ref_scores_m0 = test_res_m0["M0"]["scores"]

    z_m0_e4 = np.load(BASE_DIR / cfg["paths"]["exp004_m0_raw"], allow_pickle=True)
    e4_cids = [str(c) for c in z_m0_e4["condition_ids"]]
    e4_ref_scores = np.asarray(z_m0_e4["test_scores"][e4_cids.index("reference_1.00")], dtype=np.float64)
    diff_vs_e4 = float(np.max(np.abs(ref_scores_m0 - e4_ref_scores)))
    flips_vs_e4 = int(np.sum((ref_scores_m0 >= tau_m0_frozen) != (e4_ref_scores >= tau_m0_frozen)))

    df_e3 = pd.read_csv(BASE_DIR / "experiments/004_illumination_shift_stress_test/per_image_predictions.csv")
    e3_ref = df_e3[df_e3["condition_id"] == "reference_1.00"].set_index("image_id").loc[df_test["image_id"]]
    e3_scores = e3_ref["shifted_score"].to_numpy(dtype=np.float64)
    e3_pred = e3_ref["shifted_pred"].to_numpy(dtype=int)
    diff_vs_e3 = float(np.max(np.abs(ref_scores_m0 - e3_scores)))
    flips_vs_e3 = int(np.sum((ref_scores_m0 >= tau_m0_frozen).astype(int) != e3_pred))

    details["m0_ref_max_abs_diff_vs_exp004"] = diff_vs_e4
    details["m0_ref_flips_vs_exp004"] = flips_vs_e4
    details["m0_ref_max_abs_diff_vs_exp003"] = diff_vs_e3
    details["m0_ref_flips_vs_exp003"] = flips_vs_e3
    checks["m0_reproduces_exp003_and_exp004"] = bool(
        flips_vs_e3 == 0 and flips_vs_e4 == 0 and diff_vs_e3 <= 1e-4 and diff_vs_e4 <= 1e-4
    )

    # 4. Coreset bitwise determinism & PatchCore._minimax_greedy_coreset equivalence + quick AD1/AD2 test
    s5_indices = subsets_manifest["scheme_A_train_subset"]["seed_42"]["5"]["train_indices"]
    adapt_imgs_5 = load_uint8_images(df_train.iloc[s5_indices])
    fam_b060, par_b060 = get_condition_spec(cfg, "brightness_0.60")

    # Verify minimax_greedy_coreset_with_indices matches PatchCore._minimax_greedy_coreset bitwise
    torch.manual_seed(0)
    dummy_feats = torch.randn(2048, 1536)
    c_patchcore = model._minimax_greedy_coreset(dummy_feats, 200).detach().cpu()
    c_ours, _ = minimax_greedy_coreset_with_indices(dummy_feats, 200, 128, 42, device)
    coreset_equiv_diff = float((c_patchcore - c_ours).abs().max().item())
    details["coreset_vs_patchcore_max_abs_diff"] = coreset_equiv_diff
    checks["coreset_matches_patchcore_bitwise"] = bool(coreset_equiv_diff == 0.0)

    # AD1 n=5 brightness_0.60 twice for bitwise determinism
    ad1_a = build_adapted_bank(model, m0_bank_cpu, adapt_imgs_5, fam_b060, par_b060, "AD1_append_coreset", cfg)
    ad1_b = build_adapted_bank(model, m0_bank_cpu, adapt_imgs_5, fam_b060, par_b060, "AD1_append_coreset", cfg)
    checks["ad1_determinism_bitwise"] = bool(ad1_a["bank_sha256"] == ad1_b["bank_sha256"] and ad1_a["k_total"] == 5512)

    # AD2 n=5 brightness_0.60 twice for bitwise determinism
    ad2_a = build_adapted_bank(model, m0_bank_cpu, adapt_imgs_5, fam_b060, par_b060, "AD2_fixed_budget_K5000", cfg)
    ad2_b = build_adapted_bank(model, m0_bank_cpu, adapt_imgs_5, fam_b060, par_b060, "AD2_fixed_budget_K5000", cfg)
    checks["ad2_determinism_bitwise"] = bool(ad2_a["bank_sha256"] == ad2_b["bank_sha256"] and ad2_a["k_total"] == 5000)

    # Measure multi-bank test inference time on brightness_0.60 (AD1 + AD2) to benchmark extraction vs cdist
    t0 = time.perf_counter()
    res_1bank = score_images_multi_bank(
        model, test_imgs, fam_b060, par_b060, False,
        [{"key": "AD1", "bank_cpu": ad1_a["adapted_bank_cpu"], "is_new_mask": ad1_a["is_new_mask"]}],
        cfg, batch_size=int(cfg["environment"]["batch_size_inference"]),
    )
    t_1bank = time.perf_counter() - t0

    t0 = time.perf_counter()
    res_2bank = score_images_multi_bank(
        model, test_imgs, fam_b060, par_b060, False,
        [
            {"key": "AD1", "bank_cpu": ad1_a["adapted_bank_cpu"], "is_new_mask": ad1_a["is_new_mask"]},
            {"key": "AD2", "bank_cpu": ad2_a["adapted_bank_cpu"], "is_new_mask": ad2_a["is_new_mask"]},
        ],
        cfg, batch_size=int(cfg["environment"]["batch_size_inference"]),
    )
    t_2bank = time.perf_counter() - t0
    multi_vs_single_diff = float(np.max(np.abs(res_1bank["AD1"]["scores"] - res_2bank["AD1"]["scores"])))
    checks["multi_bank_matches_single_bank"] = bool(multi_vs_single_diff == 0.0)

    torch.cuda.synchronize()
    peak_alloc = torch.cuda.max_memory_allocated() / 1024**2
    peak_reserved = torch.cuda.max_memory_reserved() / 1024**2
    release_model(model)
    del model
    release_model(None)
    after_release_alloc = torch.cuda.memory_allocated() / 1024**2

    checks["vram_peak_below_4096_mib"] = bool(peak_reserved < float(cfg["environment"]["vram_limit_mib"]))
    details["vram_peak_allocated_mib"] = round(peak_alloc, 1)
    details["vram_peak_reserved_mib"] = round(peak_reserved, 1)
    details["vram_after_final_release_mib"] = round(after_release_alloc, 2)
    details["quick_ad1_n5_b060"] = {
        "k_total": ad1_a["k_total"], "adapt_seconds": ad1_a["adapt_seconds"],
        "bank_sha256": ad1_a["bank_sha256"],
        "max_patch_hit_new_normal": float(np.mean(res_1bank["AD1"]["max_patch_hit_new"][y_test == 0])),
        "max_patch_hit_new_defective": float(np.mean(res_1bank["AD1"]["max_patch_hit_new"][y_test == 1])),
    }
    details["quick_ad2_n5_b060"] = {
        "k_total": ad2_a["k_total"], "adapt_seconds": ad2_a["adapt_seconds"],
        "n_base_retained": ad2_a["n_base_retained"], "n_new_retained": ad2_a["n_new_retained"],
        "bank_sha256": ad2_a["bank_sha256"],
    }

    # 5. Time estimate & Scope Gate decision
    t_cdist_est = max(2.0, t_2bank - t_1bank)
    t_extract_est = max(10.0, t_1bank - t_cdist_est)
    # Full scope:
    # - 84 bank builds (avg ~3.5s) -> ~5 min
    # - 10 extraction passes (6 M0 conditions + 4 M1 conditions) * t_extract_est
    # - 170 test evaluations (90 AD1_A + 30 AD2_A + 30 AD1_B + 18 AD3 + 2 spillover) * t_cdist_est
    # - 84 validation passes (80 or 60 imgs) * t_val_80
    # - Blok B (~420s) + Blok C (~180s)
    est_bank_builds_s = 84 * max(2.5, ad2_a["adapt_seconds"])
    est_extract_s = 10 * t_extract_est
    est_cdist_s = 170 * t_cdist_est
    est_val_s = 84 * (t_val_80 * 0.5)  # shared val extraction per pipeline (2 passes) + 84 cdist
    est_blokB_s = 420.0
    est_blokC_s = 180.0
    est_total_s = est_bank_builds_s + est_extract_s + est_cdist_s + est_val_s + est_blokB_s + est_blokC_s
    est_hours = est_total_s / 3600.0
    scope_gate_limit = float(cfg["adaptation"]["scope_gate"]["max_estimated_hours"])
    scope_decision = "full_all_r3_and_ad3" if est_hours <= scope_gate_limit else "reduced_r3_n10_only"

    details["timing_and_scope_gate"] = {
        "seconds_val_80_m0": round(t_val_80, 2),
        "seconds_test_ref_m0": round(t_test_ref, 2),
        "seconds_test_1bank_b060": round(t_1bank, 2),
        "seconds_test_2bank_b060": round(t_2bank, 2),
        "multi_vs_single_max_abs_diff": multi_vs_single_diff,
        "est_extract_870_s": round(t_extract_est, 2),
        "est_cdist_870_s": round(t_cdist_est, 2),
        "est_total_seconds": round(est_total_s, 1),
        "est_total_hours": round(est_hours, 3),
        "scope_gate_limit_hours": scope_gate_limit,
        "scope_decision": scope_decision,
    }

    checks["all_passed"] = bool(all(bool(v) for v in checks.values()))
    out = {
        "test": "smoke_test_exp005",
        "created_utc": now_utc(),
        "evaluation_label": EVAL_LABEL,
        "status": "PASSED" if checks["all_passed"] else "FAILED",
        "checks": checks,
        "details": details,
        "total_seconds": round(time.perf_counter() - t_all, 2),
    }
    atomic_write_json(SMOKE_PATH, out)
    timer.add("smoke_test_total", time.perf_counter() - t_all, status=out["status"], scope_decision=scope_decision)
    print(json.dumps({"status": out["status"], "checks": checks, "est_hours": round(est_hours, 3), "scope_decision": scope_decision, "total_seconds": out["total_seconds"]}, indent=2), flush=True)
    return 0 if out["status"] == "PASSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
