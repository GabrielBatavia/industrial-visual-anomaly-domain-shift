"""EXP004 Blok 1: mitigation variants M0-M3, 15 illumination conditions, new banks and tau.

Resume-safe: each completed variant writes scores/raw/blok1_<variant>.npz and is skipped on rerun.
Writes only under experiments/005_exp004_mitigation_calibration_ablation_2026-12-18_v1/.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp004_core import (  # noqa: E402
    BASE_DIR, EVAL_LABEL, EXP_DIR, StageTimer, atomic_write_json, fit_variant_bank,
    get_environment_manifest, load_config, load_exp001_m0_model, load_uint8_images,
    now_utc, save_variant_checkpoint, score_test_conditions, score_validation,
    sha256_file, sha256_tensor,
)

RAW_DIR = EXP_DIR / "scores" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)


def run_variant(vid: str, cfg: dict, device, test_imgs, y_test, val_imgs, timer: StageTimer):
    out_path = RAW_DIR / f"blok1_{vid}.npz"
    if out_path.exists():
        try:
            z = np.load(out_path, allow_pickle=True)
            if "test_scores" in z and z["test_scores"].shape == (15, 870):
                print(f"[skip] {vid} already completed: {out_path}", flush=True)
                return
        except Exception as exc:
            print(f"[warn] existing {out_path} unreadable ({exc}); recomputing", flush=True)

    t0 = time.perf_counter()
    scoring = "1nn_L2"
    layers = ["layer2", "layer3"]
    conds = cfg["conditions"]
    if vid == "M0_baseline_frozen":
        timer.add("bank_load_start", 0.0, variant=vid)
        model = load_exp001_m0_model(device)
        bank_sha = sha256_tensor(model.memory_bank)
        train_time = 0.0
        ckpt_rel = cfg["paths"]["exp001_checkpoint"]
        layers = ["layer2", "layer3"]
    else:
        tb = time.perf_counter()
        model = fit_variant_bank(vid, vid, ("layer2", "layer3"), 5000, cfg, device)
        train_time = time.perf_counter() - tb
        meta = {
            "variant_id": vid, "block": "blok1", "base_mitigation": vid, "layers": ["layer2", "layer3"],
            "scoring": scoring, "b": 1, "K": 5000, "seed": int(cfg["seed"]), "created_utc": now_utc(),
            "train_split_sha256": sha256_file(BASE_DIR / cfg["paths"]["split_train"]),
        }
        ckpt_path, bank_sha = save_variant_checkpoint(model, f"blok1_{vid}.pt", meta)
        ckpt_rel = str(ckpt_path.relative_to(BASE_DIR)).replace("\\", "/")
        timer.add(f"bank_build_{vid}", train_time, bank_sha256=bank_sha)
        print(f"[{vid}] bank built in {train_time:.1f}s sha={bank_sha[:12]}...", flush=True)

    # Validation scores in float64 and tau = p95
    tv = time.perf_counter()
    val_scores, val_diag = score_validation(model, val_imgs, vid, scoring, cfg, device)
    tau = float(np.percentile(val_scores, 95.0))
    timer.add(f"validation_{vid}", time.perf_counter() - tv, tau=tau)
    print(f"[{vid}] val done: tau_p95={tau:.10f} val_mean={val_scores.mean():.5f} fallback={int(val_diag['fallback'].sum())}", flush=True)

    # Test scores over all 15 conditions
    tt = time.perf_counter()
    test_scores, test_diag = score_test_conditions(model, test_imgs, y_test, conds, vid, scoring, tau, cfg, device, log_prefix=vid)
    test_time = time.perf_counter() - tt
    cond_ids = np.array([c["condition_id"] for c in conds])
    arr_scores = np.stack([test_scores[c] for c in cond_ids], axis=0).astype(np.float64)
    arr_low = np.stack([test_diag[c]["post_clip_low"] for c in cond_ids], axis=0).astype(np.float32)
    arr_high = np.stack([test_diag[c]["post_clip_high"] for c in cond_ids], axis=0).astype(np.float32)
    arr_fb = np.stack([test_diag[c]["fallback"] for c in cond_ids], axis=0).astype(bool)
    arr_pz = np.stack([test_diag[c]["pre_frac_zero"] for c in cond_ids], axis=0).astype(np.float32)
    arr_po = np.stack([test_diag[c]["pre_frac_one"] for c in cond_ids], axis=0).astype(np.float32)

    tmp = out_path.with_suffix(".tmp.npz")
    np.savez_compressed(
        tmp, variant_id=np.array(vid), tau=np.array(tau, dtype=np.float64),
        val_scores=val_scores.astype(np.float64), val_post_clip_low=val_diag["post_clip_low"].astype(np.float32),
        val_post_clip_high=val_diag["post_clip_high"].astype(np.float32), val_fallback=val_diag["fallback"].astype(bool),
        condition_ids=cond_ids, test_scores=arr_scores, post_clip_low=arr_low, post_clip_high=arr_high,
        fallback=arr_fb, pre_frac_zero=arr_pz, pre_frac_one=arr_po,
        scoring=np.array(scoring), b=np.array(1), layers=np.array(layers), K=np.array(5000),
        memory_bank_sha256=np.array(bank_sha), checkpoint_path=np.array(ckpt_rel),
    )
    tmp.replace(out_path)

    total = time.perf_counter() - t0
    timer.add(f"variant_{vid}_total", total, train_seconds=round(train_time, 2), test_seconds=round(test_time, 2), tau=tau)
    meta_out = {
        "variant_id": vid, "block": "blok1", "checkpoint_path": ckpt_rel, "memory_bank_sha256": bank_sha,
        "tau_p95_validation_float64": tau, "val_scores_file": str(out_path.relative_to(EXP_DIR)).replace("\\", "/"),
        "train_seconds": round(train_time, 2), "test_seconds": round(test_time, 2), "total_seconds": round(total, 2),
        "created_utc": now_utc(), "evaluation_label": EVAL_LABEL,
    }
    atomic_write_json(EXP_DIR / "logs" / f"blok1_meta_{vid}.json", meta_out)
    del model
    torch.cuda.empty_cache()
    print(f"[{vid}] DONE total={total:.1f}s (bank {train_time:.1f}s, test {test_time:.1f}s)", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", nargs="*", default=None, help="Subset of Blok 1 variant ids (default: all in config order)")
    args = ap.parse_args()

    cfg = load_config()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    timer = StageTimer(stage="blok1")
    t_start = time.perf_counter()
    env = get_environment_manifest()
    env["blok1_run_started_utc"] = now_utc()
    atomic_write_json(EXP_DIR / "manifests" / "environment_manifest.json", env)

    variants = args.variants if args.variants else list(cfg["blok1"]["variants"])
    print(f"EXP004 BLOK 1 start {now_utc()} variants={variants} device={device}", flush=True)

    df_test = pd.read_csv(BASE_DIR / cfg["paths"]["split_test"])
    y_test = df_test["numeric_label"].to_numpy(dtype=int)
    df_val = pd.read_csv(BASE_DIR / cfg["paths"]["split_validation"])
    print(f"Loading {len(df_test)} test images + {len(df_val)} validation images...", flush=True)
    test_imgs = load_uint8_images(df_test)
    val_imgs = load_uint8_images(df_val)

    for vid in variants:
        run_variant(vid, cfg, device, test_imgs, y_test, val_imgs, timer)

    total = time.perf_counter() - t_start
    timer.add("blok1_total", total)
    env = get_environment_manifest()
    env["blok1_run_finished_utc"] = now_utc()
    env["blok1_total_seconds"] = round(total, 2)
    atomic_write_json(EXP_DIR / "manifests" / "environment_manifest.json", env)
    print(f"EXP004 BLOK 1 finished in {total:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
