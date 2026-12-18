"""EXP005 Blok A: Limited-Normal-Sample Memory Bank Adaptation & Dual Evaluation.

Builds adapted banks (AD1_append_coreset, AD2_fixed_budget_K5000, AD1 Scheme B,
and AD3_M1_plus_append when within scope gate), calibrates T2 tau_recal on clean
validation sets, and evaluates every bank on BOTH its target condition AND
reference_1.00 (plus cross-shift spillover diagnostics).

Resume-safe: completed banks and raw score NPZs are skipped on rerun.
Writes only under experiments/006_exp005_memory_bank_adaptation_v1/.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp005_core import (  # noqa: E402
    BASE_DIR, EVAL_LABEL, EXP_DIR, StageTimer, atomic_write_json,
    build_adapted_bank, create_frozen_backbone_model, ensure_dirs,
    get_condition_spec, get_environment_manifest, load_adapted_checkpoint,
    load_base_bank_cpu, load_config, load_uint8_images, now_utc,
    release_model, save_adapted_checkpoint, score_images_multi_bank,
    sha256_tensor,
)

RAW_DIR = EXP_DIR / "scores" / "raw"


def generate_bank_specs(cfg: Dict[str, Any], scope_decision: str) -> List[Dict[str, Any]]:
    specs: List[Dict[str, Any]] = []
    targets = [c["condition_id"] for c in cfg["conditions"]["targets"]]
    n_values = [int(n) for n in cfg["adaptation"]["n_values"]]
    seeds_a = [int(s) for s in cfg["adaptation"]["scheme_A"]["seeds"]]

    # 1. AD1_append_coreset - Scheme A
    for cond in targets:
        for n in n_values:
            use_seeds = seeds_a if (scope_decision == "full_all_r3_and_ad3" or n == 10) else [42]
            for seed in use_seeds:
                bid = f"AD1_A_{cond}_n{n}_s{seed}"
                specs.append({
                    "bank_id": bid,
                    "scheme": "Scheme_A_train_subset",
                    "strategy": "AD1_append_coreset",
                    "base_kind": "M0",
                    "use_m1": False,
                    "target_condition": cond,
                    "n": n,
                    "seed": seed,
                    "eval_conditions": [cond, "reference_1.00"],
                })

    # 2. AD2_fixed_budget_K5000 - Scheme A (seed=42)
    for cond in targets:
        for n in n_values:
            bid = f"AD2_A_{cond}_n{n}_s42"
            specs.append({
                "bank_id": bid,
                "scheme": "Scheme_A_train_subset",
                "strategy": "AD2_fixed_budget_K5000",
                "base_kind": "M0",
                "use_m1": False,
                "target_condition": cond,
                "n": n,
                "seed": 42,
                "eval_conditions": [cond, "reference_1.00"],
            })

    # 3. AD1_append_coreset - Scheme B (disjoint val pool, seed=42)
    for cond in targets:
        for n in n_values:
            bid = f"AD1_B_{cond}_n{n}_s42"
            specs.append({
                "bank_id": bid,
                "scheme": "Scheme_B_val_disjoint",
                "strategy": "AD1_append_coreset",
                "base_kind": "M0",
                "use_m1": False,
                "target_condition": cond,
                "n": n,
                "seed": 42,
                "eval_conditions": [cond, "reference_1.00"],
            })

    # 4. AD3_M1_plus_append - Scheme A (P1, saturation conditions, seed=42)
    if scope_decision == "full_all_r3_and_ad3":
        for cond in cfg["conditions"]["ad3_saturation_targets"]:
            for n in n_values:
                bid = f"AD3_A_{cond}_n{n}_s42"
                specs.append({
                    "bank_id": bid,
                    "scheme": "Scheme_A_train_subset",
                    "strategy": "AD3_M1_plus_append",
                    "base_kind": "M1",
                    "use_m1": True,
                    "target_condition": cond,
                    "n": n,
                    "seed": 42,
                    "eval_conditions": [cond, "reference_1.00"],
                })

    # Attach cross-shift spillover evals
    spec_map = {s["bank_id"]: s for s in specs}
    for sp in cfg["adaptation"]["cross_shift_spillover"]:
        bid = f"AD1_A_{sp['adapt_condition']}_n{int(sp['n'])}_s{int(sp['seed'])}"
        if bid in spec_map and sp["eval_condition"] not in spec_map[bid]["eval_conditions"]:
            spec_map[bid]["eval_conditions"].append(sp["eval_condition"])

    return specs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force-rerun", action="store_true")
    ap.add_argument("--pass-range", type=str, default="", help="Optional 1-based inclusive pass range, e.g. 1-5")
    args = ap.parse_args()

    pass_start, pass_end = 1, 10**9
    if args.pass_range:
        parts = args.pass_range.split("-")
        if len(parts) != 2:
            raise SystemExit(f"Invalid --pass-range: {args.pass_range}")
        pass_start, pass_end = int(parts[0]), int(parts[1])

    ensure_dirs()
    cfg = load_config()
    smoke_path = EXP_DIR / "logs" / "smoke_test_exp005.json"
    if not smoke_path.exists():
        raise SystemExit("smoke_test_exp005.json missing: run smoke_test_exp005.py first")
    smoke = json.loads(smoke_path.read_text(encoding="utf-8"))
    if smoke.get("status") != "PASSED":
        raise SystemExit(f"Smoke test status is {smoke.get('status')}; aborting Blok A")
    scope_decision = smoke["details"]["timing_and_scope_gate"]["scope_decision"]

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    timer = StageTimer(stage="blokA_adaptation")
    t_all = time.perf_counter()

    env = get_environment_manifest(cfg)
    env["blokA_started_utc"] = now_utc()
    env["scope_decision"] = scope_decision
    atomic_write_json(EXP_DIR / "manifests" / "environment_manifest.json", env)

    subsets_manifest = json.loads((EXP_DIR / "manifests" / "ADAPTATION_SUBSETS_MANIFEST.json").read_text(encoding="utf-8"))
    df_train = pd.read_csv(BASE_DIR / cfg["paths"]["split_train"])
    df_val = pd.read_csv(BASE_DIR / cfg["paths"]["split_validation"])
    df_test = pd.read_csv(BASE_DIR / cfg["paths"]["split_test"])
    y_test = df_test["numeric_label"].to_numpy(dtype=int)

    print(f"EXP005 Blok A start {now_utc()} | scope={scope_decision}", flush=True)
    train_imgs = load_uint8_images(df_train)
    val_imgs = load_uint8_images(df_val)
    test_imgs = load_uint8_images(df_test)

    val_holdout_idx = subsets_manifest["scheme_B_val_disjoint"]["val_calib_holdout_indices"]
    val_holdout_imgs = [val_imgs[i] for i in val_holdout_idx]

    m0_bank_cpu, _, _ = load_base_bank_cpu("M0", cfg)
    m1_bank_cpu, _, _ = load_base_bank_cpu("M1", cfg)

    specs = generate_bank_specs(cfg, scope_decision)
    print(f"Total adapted banks scheduled: {len(specs)}", flush=True)

    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    model = create_frozen_backbone_model(device)

    # ------------------------------------------------------------------
    # Phase A1: Build / load all adapted banks
    # ------------------------------------------------------------------
    banks_loaded: Dict[str, Dict[str, Any]] = {}
    catalog_rows: List[Dict[str, Any]] = []
    t_build_all = time.perf_counter()

    for idx_s, spec in enumerate(specs, start=1):
        bid = spec["bank_id"]
        ckpt_file = f"{bid}.pt"
        ckpt_path = EXP_DIR / "checkpoints" / ckpt_file
        meta_path = EXP_DIR / "logs" / f"bank_meta_{bid}.json"

        if not args.force_rerun and ckpt_path.exists() and meta_path.exists():
            bank_cpu, is_new_mask, meta = load_adapted_checkpoint(ckpt_file)
            assert sha256_tensor(bank_cpu) == meta["bank_sha256"]
            if "ckpt_size_mib" not in meta:
                disk_meta = json.loads(meta_path.read_text(encoding="utf-8"))
                meta["ckpt_size_mib"] = float(disk_meta.get("ckpt_size_mib", round(ckpt_path.stat().st_size / (1024**2), 4)))
            banks_loaded[bid] = {"bank_cpu": bank_cpu, "is_new_mask": is_new_mask, "meta": meta}
            catalog_rows.append(meta)
            continue

        if spec["scheme"] == "Scheme_A_train_subset":
            sub_info = subsets_manifest["scheme_A_train_subset"][f"seed_{spec['seed']}"][str(spec["n"])]
            img_indices = sub_info["train_indices"]
            adapt_imgs = [train_imgs[i] for i in img_indices]
        else:
            sub_info = subsets_manifest["scheme_B_val_disjoint"]["val_adapt_subsets"][str(spec["n"])]
            img_indices = sub_info["val_indices"]
            adapt_imgs = [val_imgs[i] for i in img_indices]

        fam, par = get_condition_spec(cfg, spec["target_condition"])
        base_bank = m0_bank_cpu if spec["base_kind"] == "M0" else m1_bank_cpu

        built = build_adapted_bank(model, base_bank, adapt_imgs, fam, par, spec["strategy"], cfg)
        meta = {
            "bank_id": bid,
            "scheme": spec["scheme"],
            "strategy": spec["strategy"],
            "base_kind": spec["base_kind"],
            "use_m1": spec["use_m1"],
            "target_condition": spec["target_condition"],
            "n": spec["n"],
            "seed": spec["seed"],
            "eval_conditions": spec["eval_conditions"],
            "adapt_image_ids": sub_info["image_ids"],
            "n_in_test_strong_group": sub_info["n_in_test_strong_group"],
            "n_in_test_broad_group": sub_info["n_in_test_broad_group"],
            "k_base": built["k_base"],
            "k_add": built["k_add"],
            "k_total": built["k_total"],
            "n_base_retained": built["n_base_retained"],
            "n_new_retained": built["n_new_retained"],
            "adapt_seconds": built["adapt_seconds"],
            "bank_sha256": built["bank_sha256"],
            "new_anchors_sha256": built["new_anchors_sha256"],
            "checkpoint_file": f"checkpoints/{ckpt_file}",
            "created_utc": now_utc(),
        }
        _, _, size_mib = save_adapted_checkpoint(built["adapted_bank_cpu"], built["is_new_mask"], ckpt_file, meta)
        meta["ckpt_size_mib"] = size_mib
        atomic_write_json(meta_path, meta)
        banks_loaded[bid] = {
            "bank_cpu": built["adapted_bank_cpu"],
            "is_new_mask": built["is_new_mask"],
            "meta": meta,
        }
        catalog_rows.append(meta)
        print(
            f"[bank {idx_s:02d}/{len(specs)}] {bid} | K={built['k_total']} "
            f"(base_ret={built['n_base_retained']}, new_ret={built['n_new_retained']}) "
            f"| {built['adapt_seconds']:.2f}s | {size_mib:.2f} MiB",
            flush=True,
        )

    timer.add("phase_A1_bank_builds", time.perf_counter() - t_build_all, n_banks=len(specs))
    atomic_write_json(EXP_DIR / "logs" / "adaptation_banks_catalog.json", catalog_rows)

    # ------------------------------------------------------------------
    # Phase A2: Validation scoring (clean validation images for T2_tau_recal)
    # ------------------------------------------------------------------
    t_val_all = time.perf_counter()
    bs_val = int(cfg["environment"]["batch_size_validation"])
    val_npz_path = EXP_DIR / "scores" / "val_scores_float64.npz"
    ref_m0_path = RAW_DIR / "REF_M0_baseline_frozen.npz"
    ref_m1_path = RAW_DIR / "REF_M1_global_zscore_align.npz"
    expected_val_keys = ["REF_M0", "REF_M0_holdout60", "REF_M1"] + [s["bank_id"] for s in specs]

    val_scores_by_bank: Dict[str, np.ndarray] = {}
    tau_recal_map: Dict[str, float] = {}
    val_reused = False
    if not args.force_rerun and val_npz_path.exists() and ref_m0_path.exists() and ref_m1_path.exists():
        vz = np.load(val_npz_path, allow_pickle=True)
        if all(f"val_scores__{k}" in vz.files and f"tau_p95__{k}" in vz.files for k in expected_val_keys):
            for k in expected_val_keys:
                val_scores_by_bank[k] = np.asarray(vz[f"val_scores__{k}"], dtype=np.float64)
                tau_recal_map[k] = float(vz[f"tau_p95__{k}"])
            val_reused = True
            print(f"[Phase A2] reused cached val_scores_float64.npz ({len(val_scores_by_bank)} banks)", flush=True)

    if not val_reused:
        # Scheme A without M1 (80 val images)
        entries_val_a_nom1 = [{"key": "REF_M0", "bank_cpu": m0_bank_cpu}] + [
            {"key": s["bank_id"], "bank_cpu": banks_loaded[s["bank_id"]]["bank_cpu"]}
            for s in specs if (s["scheme"] == "Scheme_A_train_subset" and not s["use_m1"])
        ]
        res_val_a_nom1 = score_images_multi_bank(model, val_imgs, "reference", 1.0, False, entries_val_a_nom1, cfg, batch_size=bs_val)
        for k, d in res_val_a_nom1.items():
            val_scores_by_bank[k] = d["scores"]

        # Scheme B without M1 (60 val_calib_holdout images)
        entries_val_b_nom1 = [{"key": "REF_M0_holdout60", "bank_cpu": m0_bank_cpu}] + [
            {"key": s["bank_id"], "bank_cpu": banks_loaded[s["bank_id"]]["bank_cpu"]}
            for s in specs if (s["scheme"] == "Scheme_B_val_disjoint" and not s["use_m1"])
        ]
        res_val_b_nom1 = score_images_multi_bank(model, val_holdout_imgs, "reference", 1.0, False, entries_val_b_nom1, cfg, batch_size=bs_val)
        for k, d in res_val_b_nom1.items():
            val_scores_by_bank[k] = d["scores"]

        # Scheme A with M1 (AD3, 80 val images with M1 alignment)
        entries_val_a_m1 = [{"key": "REF_M1", "bank_cpu": m1_bank_cpu}] + [
            {"key": s["bank_id"], "bank_cpu": banks_loaded[s["bank_id"]]["bank_cpu"]}
            for s in specs if s["use_m1"]
        ]
        res_val_a_m1 = score_images_multi_bank(model, val_imgs, "reference", 1.0, True, entries_val_a_m1, cfg, batch_size=bs_val)
        for k, d in res_val_a_m1.items():
            val_scores_by_bank[k] = d["scores"]

        timer.add("phase_A2_validation_scoring", time.perf_counter() - t_val_all, n_banks=len(val_scores_by_bank))
        print(f"[Phase A2] validation scored for {len(val_scores_by_bank)} banks in {time.perf_counter() - t_val_all:.1f}s", flush=True)

        # Save val_scores_float64.npz
        val_zip = {
            "created_utc": np.array(now_utc()),
            "evaluation_label": np.array(EVAL_LABEL),
            "validation_image_ids_80": df_val["image_id"].to_numpy().astype(str),
            "val_calib_holdout_image_ids_60": np.array(subsets_manifest["scheme_B_val_disjoint"]["val_calib_holdout_image_ids"]),
        }
        for k, arr in val_scores_by_bank.items():
            val_zip[f"val_scores__{k}"] = arr.astype(np.float64)
            t_rec = float(np.percentile(arr, 95.0, method="linear"))
            val_zip[f"tau_p95__{k}"] = np.array(t_rec, dtype=np.float64)
            tau_recal_map[k] = t_rec
        np.savez_compressed(val_npz_path, **val_zip)

        # Save reference baseline raw NPZs from EXP004 (verified subset of 6 conditions)
        all_6_conds = [cfg["conditions"]["control"]["condition_id"]] + [c["condition_id"] for c in cfg["conditions"]["targets"]]
        for ref_id, raw_key in (("M0_baseline_frozen", "exp004_m0_raw"), ("M1_global_zscore_align", "exp004_m1_raw")):
            z4 = np.load(BASE_DIR / cfg["paths"][raw_key], allow_pickle=True)
            e4_conds = [str(c) for c in z4["condition_ids"]]
            sel_idx = [e4_conds.index(c) for c in all_6_conds]
            val_key = "REF_M0" if ref_id.startswith("M0") else "REF_M1"
            np.savez_compressed(
                RAW_DIR / f"REF_{ref_id}.npz",
                variant_id=np.array(ref_id),
                role=np.array("reference_baseline"),
                condition_ids=np.array(all_6_conds),
                test_scores=np.asarray(z4["test_scores"][sel_idx], dtype=np.float64),
                val_scores=val_scores_by_bank[val_key].astype(np.float64),
                tau=np.array(float(z4["tau"]), dtype=np.float64),
                memory_bank_sha256=z4["memory_bank_sha256"],
            )

    # ------------------------------------------------------------------
    # Phase A3: Test evaluation grouped by (use_m1, eval_condition)
    # ------------------------------------------------------------------
    t_test_all = time.perf_counter()
    bs_inf = int(cfg["environment"]["batch_size_inference"])

    # Determine which banks still need raw NPZ
    pending_specs: List[Dict[str, Any]] = []
    for spec in specs:
        bid = spec["bank_id"]
        out_p = RAW_DIR / f"{bid}.npz"
        if not args.force_rerun and out_p.exists():
            try:
                z = np.load(out_p, allow_pickle=True)
                if list(z["condition_ids"].astype(str)) == list(spec["eval_conditions"]) and z["test_scores"].shape == (len(spec["eval_conditions"]), 870):
                    continue
            except Exception:
                pass
        pending_specs.append(spec)

    print(f"[Phase A3] pending banks to evaluate on test.csv: {len(pending_specs)}/{len(specs)}", flush=True)

    # Group evaluations by (use_m1, eval_condition)
    eval_tasks: Dict[Tuple[bool, str], List[str]] = defaultdict(list)
    for spec in pending_specs:
        for ec in spec["eval_conditions"]:
            eval_tasks[(bool(spec["use_m1"]), ec)].append(spec["bank_id"])

    # Store per-(bank_id, eval_condition) results with incremental per-pass caching
    cache_dir = EXP_DIR / "logs" / "_blokA_pass_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    bank_eval_results: Dict[str, Dict[str, Dict[str, np.ndarray]]] = defaultdict(dict)

    for pass_i, ((use_m1, eval_cond), bank_ids) in enumerate(sorted(eval_tasks.items(), key=lambda kv: (kv[0][0], kv[0][1])), start=1):
        cache_path = cache_dir / f"m1_{int(use_m1)}_{eval_cond}.npz"
        loaded_cache = False
        if not args.force_rerun and cache_path.exists():
            try:
                cz = np.load(cache_path, allow_pickle=False)
                if all(
                    f"scores__{bid}" in cz.files
                    and f"max_hit__{bid}" in cz.files
                    and f"mean_hit__{bid}" in cz.files
                    for bid in bank_ids
                ):
                    for bid in bank_ids:
                        bank_eval_results[bid][eval_cond] = {
                            "scores": np.asarray(cz[f"scores__{bid}"], dtype=np.float64),
                            "max_patch_hit_new": np.asarray(cz[f"max_hit__{bid}"], dtype=bool),
                            "mean_patch_hit_new": np.asarray(cz[f"mean_hit__{bid}"], dtype=np.float32),
                        }
                    loaded_cache = True
                    print(f"[Phase A3 pass {pass_i:02d}/{len(eval_tasks)}] reused cache use_m1={use_m1} eval={eval_cond:16s} banks={len(bank_ids):2d}", flush=True)
            except Exception:
                loaded_cache = False
        if loaded_cache:
            continue
        if pass_i < pass_start or pass_i > pass_end:
            continue

        t_pass = time.perf_counter()
        fam, par = get_condition_spec(cfg, eval_cond)
        entries = [
            {
                "key": bid,
                "bank_cpu": banks_loaded[bid]["bank_cpu"],
                "is_new_mask": banks_loaded[bid]["is_new_mask"],
            }
            for bid in bank_ids
        ]
        res = score_images_multi_bank(model, test_imgs, fam, par, use_m1, entries, cfg, batch_size=bs_inf)
        cache_payload: Dict[str, np.ndarray] = {}
        for bid, d in res.items():
            bank_eval_results[bid][eval_cond] = d
            cache_payload[f"scores__{bid}"] = d["scores"].astype(np.float64)
            cache_payload[f"max_hit__{bid}"] = d["max_patch_hit_new"].astype(bool)
            cache_payload[f"mean_hit__{bid}"] = d["mean_patch_hit_new"].astype(np.float32)
        tmp_cache = cache_path.with_suffix(".tmp.npz")
        np.savez_compressed(tmp_cache, **cache_payload)
        tmp_cache.replace(cache_path)

        dt_pass = time.perf_counter() - t_pass
        timer.add(f"test_pass_m1_{int(use_m1)}_{eval_cond}", dt_pass, n_banks=len(bank_ids))
        print(f"[Phase A3 pass {pass_i:02d}/{len(eval_tasks)}] use_m1={use_m1} eval={eval_cond:16s} banks={len(bank_ids):2d} ({dt_pass:.1f}s)", flush=True)

    # Write per-bank raw NPZs for all pending specs that now have complete conditions
    n_written = 0
    n_incomplete = 0
    for spec in pending_specs:
        bid = spec["bank_id"]
        conds = spec["eval_conditions"]
        if any(c not in bank_eval_results[bid] for c in conds):
            n_incomplete += 1
            continue
        meta = banks_loaded[bid]["meta"]
        tau_frozen = float(cfg["thresholds"]["tau_frozen_M0"] if spec["base_kind"] == "M0" else cfg["thresholds"]["tau_frozen_M1"])
        tau_recal = float(tau_recal_map[bid])

        scores_arr = np.stack([bank_eval_results[bid][c]["scores"] for c in conds], axis=0).astype(np.float64)
        max_hit_arr = np.stack([bank_eval_results[bid][c]["max_patch_hit_new"] for c in conds], axis=0).astype(bool)
        mean_hit_arr = np.stack([bank_eval_results[bid][c]["mean_patch_hit_new"] for c in conds], axis=0).astype(np.float32)

        out_p = RAW_DIR / f"{bid}.npz"
        tmp = out_p.with_suffix(".tmp.npz")
        np.savez_compressed(
            tmp,
            bank_id=np.array(bid),
            scheme=np.array(spec["scheme"]),
            strategy=np.array(spec["strategy"]),
            base_kind=np.array(spec["base_kind"]),
            use_m1=np.array(bool(spec["use_m1"])),
            target_condition=np.array(spec["target_condition"]),
            n=np.array(int(spec["n"])),
            seed=np.array(int(spec["seed"])),
            k_base=np.array(int(meta["k_base"])),
            k_add=np.array(int(meta["k_add"])),
            k_total=np.array(int(meta["k_total"])),
            n_base_retained=np.array(int(meta["n_base_retained"])),
            n_new_retained=np.array(int(meta["n_new_retained"])),
            adapt_seconds=np.array(float(meta["adapt_seconds"])),
            ckpt_size_mib=np.array(float(meta.get("ckpt_size_mib", (EXP_DIR / "checkpoints" / f"{bid}.pt").stat().st_size / (1024**2)))),
            bank_sha256=np.array(meta["bank_sha256"]),
            tau_frozen=np.array(tau_frozen, dtype=np.float64),
            tau_recal=np.array(tau_recal, dtype=np.float64),
            val_scores=val_scores_by_bank[bid].astype(np.float64),
            condition_ids=np.array(conds),
            test_scores=scores_arr,
            max_patch_hit_new=max_hit_arr,
            mean_patch_hit_new=mean_hit_arr,
        )
        tmp.replace(out_p)
        n_written += 1

    torch.cuda.synchronize()
    peak_alloc = torch.cuda.max_memory_allocated() / 1024**2
    peak_reserved = torch.cuda.max_memory_reserved() / 1024**2
    release_model(model)
    del model
    release_model(None)

    total_s = time.perf_counter() - t_all
    if n_incomplete == 0:
        shutil.rmtree(cache_dir, ignore_errors=True)
        timer.add("phase_A3_test_scoring_and_save", time.perf_counter() - t_test_all)
        timer.add("blokA_total", total_s, peak_vram_allocated_mib=round(peak_alloc, 1), peak_vram_reserved_mib=round(peak_reserved, 1))
        env = get_environment_manifest(cfg)
        env["blokA_finished_utc"] = now_utc()
        env["blokA_total_seconds"] = round(total_s, 2)
        env["blokA_peak_vram_allocated_mib"] = round(peak_alloc, 1)
        env["blokA_peak_vram_reserved_mib"] = round(peak_reserved, 1)
        atomic_write_json(EXP_DIR / "manifests" / "environment_manifest.json", env)
        print(f"EXP005 Blok A finished in {total_s:.1f}s | written={n_written} | peak VRAM {peak_alloc:.1f}/{peak_reserved:.1f} MiB", flush=True)
    else:
        print(f"EXP005 Blok A partial batch done in {total_s:.1f}s | incomplete_banks={n_incomplete} | peak VRAM {peak_alloc:.1f}/{peak_reserved:.1f} MiB", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
