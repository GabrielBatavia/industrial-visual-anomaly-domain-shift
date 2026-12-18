"""EXP004 Blok 2 (ablation: layer, scoring, coreset K) and Blok 3 (latency/VRAM benchmark).

Usage: python run_exp004_ablation_and_latency.py --block 2|3|all
Resume-safe: completed ablation variants and benchmark configs are skipped.
Writes only under experiments/005_exp004_mitigation_calibration_ablation_2026-12-18_v1/.
"""
from __future__ import annotations

import argparse
import gc
import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import torch
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp004_core import (  # noqa: E402
    BASE_DIR, EVAL_LABEL, EXP_DIR, StageTimer, apply_mitigation, apply_illumination_shift,
    atomic_write_json, fit_variant_bank, get_environment_manifest, load_config,
    load_exp001_m0_model, load_uint8_images, load_variant_checkpoint, make_flex_model,
    now_utc, save_variant_checkpoint, score_tensor, score_test_conditions,
    score_validation, sha256_file, sha256_tensor, to_pil_tensor,
)

RAW_DIR = EXP_DIR / "scores" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)


# ===========================================================================
# Blok 2
# ===========================================================================
def select_mbest(cfg: dict) -> dict:
    sel_path = EXP_DIR / "logs" / "blok1_selection.json"
    if sel_path.exists():
        with open(sel_path, "r", encoding="utf-8") as f:
            return json.load(f)
    candidates = ["M1_global_zscore_align", "M2_fg_masked_align", "M3_clahe_controlled"]
    rows = []
    for vid in candidates:
        z = np.load(RAW_DIR / f"blok1_{vid}.npz", allow_pickle=True)
        scores = z["test_scores"]  # [15,870]
        tau = float(z["tau"])
        cond_ids = [str(c) for c in z["condition_ids"]]
        df_test = pd.read_csv(BASE_DIR / cfg["paths"]["split_test"])
        y = df_test["numeric_label"].to_numpy(dtype=int)
        fprs = []
        for ci in range(len(cond_ids)):
            pred = scores[ci] >= tau
            fprs.append(float(np.mean(pred[y == 0])))
        ref_i = cond_ids.index("reference_1.00")
        from sklearn.metrics import roc_auc_score

        rows.append({
            "variant_id": vid, "mean_fpr_15cond": float(np.mean(fprs)), "max_fpr_15cond": float(np.max(fprs)),
            "ref_auroc": float(roc_auc_score(y, scores[ref_i])), "ref_fpr": fprs[ref_i], "tau": tau,
        })
    rows_sorted = sorted(rows, key=lambda r: (r["mean_fpr_15cond"], r["max_fpr_15cond"], -r["ref_auroc"], candidates.index(r["variant_id"])))
    best = rows_sorted[0]["variant_id"]
    out = {
        "rule": cfg["blok2"]["mbest_selection_rule"], "created_utc": now_utc(), "candidates": rows,
        "selected_mbest": best, "evaluation_label": EVAL_LABEL,
        "note": "Selection uses exposed test outcomes and is exploratory; M1-M3 parameters remain locked as configured.",
    }
    atomic_write_json(sel_path, out)
    return out


def ckpt_rel(path: Path) -> str:
    return str(path.relative_to(BASE_DIR)).replace("\\", "/")


def run_ablation_variant(spec: dict, kind: str, cfg: dict, device, test_imgs, y_test, val_imgs, mbest: str, timer: StageTimer):
    vid = spec["variant_id"]
    out_path = RAW_DIR / f"blok2_{vid}.npz"
    blok_conds = cfg["blok2"]["conditions"]
    if out_path.exists():
        try:
            z = np.load(out_path, allow_pickle=True)
            if z["test_scores"].shape == (len(blok_conds), 870):
                print(f"[skip] ablation {vid} already completed", flush=True)
                return
        except Exception:
            pass
    t0 = time.perf_counter()
    conds = [c for c in cfg["conditions"] if c["condition_id"] in blok_conds]
    layers = tuple(spec["layers"])
    scoring = spec["scoring"]
    K = int(spec["K"])
    base_cfg = spec["base"]
    effective_base = "M0_baseline_frozen" if base_cfg == "M0_baseline_frozen" else mbest
    layers_key = "layer2" if layers == ("layer2",) else "layer3" if layers == ("layer3",) else "layer2+layer3"

    if kind == "new_bank":
        tb = time.perf_counter()
        model = fit_variant_bank(vid, effective_base, layers, K, cfg, device)
        train_time = time.perf_counter() - tb
        meta = {
            "variant_id": vid, "block": "blok2", "base_mitigation": effective_base, "layers": list(layers),
            "layer_ablation_key": layers_key, "feature_dim": int(model.feature_dim), "scoring": scoring,
            "b": 9 if scoring == "b9_density_reweight" else 1, "K": K, "seed": int(cfg["seed"]),
            "created_utc": now_utc(), "train_split_sha256": sha256_file(BASE_DIR / cfg["paths"]["split_train"]),
        }
        ckpt_path, bank_sha = save_variant_checkpoint(model, f"blok2_{vid}.pt", meta)
        timer.add(f"bank_build_{vid}", train_time, bank_sha256=bank_sha)
        print(f"[{vid}] bank built in {train_time:.1f}s dim={model.feature_dim} K={K} base={effective_base}", flush=True)
    else:  # scoring_only: reuse baseline bank
        if effective_base == "M0_baseline_frozen":
            model = load_exp001_m0_model(device)
            ckpt_path = BASE_DIR / cfg["paths"]["exp001_checkpoint"]
        else:
            model, _ = load_variant_checkpoint(f"blok1_{effective_base}.pt", device)
            ckpt_path = EXP_DIR / "checkpoints" / f"blok1_{effective_base}.pt"
        bank_sha = sha256_tensor(model.memory_bank)
        train_time = 0.0
        print(f"[{vid}] scoring-only reuse bank of {effective_base} sha={bank_sha[:12]}...", flush=True)

    tv = time.perf_counter()
    val_scores, val_diag = score_validation(model, val_imgs, effective_base, scoring, cfg, device)
    tau = float(np.percentile(val_scores, 95.0))
    timer.add(f"validation_{vid}", time.perf_counter() - tv, tau=tau)
    print(f"[{vid}] val done: tau_p95={tau:.10f} fallback={int(val_diag['fallback'].sum())}", flush=True)

    tt = time.perf_counter()
    test_scores, test_diag = score_test_conditions(model, test_imgs, y_test, conds, effective_base, scoring, tau, cfg, device, log_prefix=vid)
    test_time = time.perf_counter() - tt
    cond_ids = np.array([c["condition_id"] for c in conds])
    tmp = out_path.with_suffix(".tmp.npz")
    np.savez_compressed(
        tmp, variant_id=np.array(vid), base_configured=np.array(base_cfg), base_mitigation_effective=np.array(effective_base),
        layers=np.array(layers), feature_dim=np.array(int(model.feature_dim)), scoring=np.array(scoring),
        b=np.array(9 if scoring == "b9_density_reweight" else 1), K=np.array(K), tau=np.array(tau, dtype=np.float64),
        val_scores=val_scores.astype(np.float64), val_post_clip_low=val_diag["post_clip_low"].astype(np.float32),
        val_post_clip_high=val_diag["post_clip_high"].astype(np.float32), val_fallback=val_diag["fallback"].astype(bool),
        condition_ids=cond_ids,
        test_scores=np.stack([test_scores[c] for c in cond_ids], axis=0).astype(np.float64),
        post_clip_low=np.stack([test_diag[c]["post_clip_low"] for c in cond_ids], axis=0).astype(np.float32),
        post_clip_high=np.stack([test_diag[c]["post_clip_high"] for c in cond_ids], axis=0).astype(np.float32),
        fallback=np.stack([test_diag[c]["fallback"] for c in cond_ids], axis=0).astype(bool),
        memory_bank_sha256=np.array(bank_sha), checkpoint_path=np.array(ckpt_rel(ckpt_path)),
    )
    tmp.replace(out_path)
    total = time.perf_counter() - t0
    timer.add(f"variant_{vid}_total", total, train_seconds=round(train_time, 2), test_seconds=round(test_time, 2), tau=tau)
    atomic_write_json(EXP_DIR / "logs" / f"blok2_meta_{vid}.json", {
        "variant_id": vid, "block": "blok2", "kind": kind, "base_configured": base_cfg,
        "base_mitigation_effective": effective_base, "layers": list(layers), "feature_dim": int(model.feature_dim),
        "scoring": scoring, "K": K, "tau_p95_validation_float64": tau, "memory_bank_sha256": bank_sha,
        "checkpoint_path": ckpt_rel(ckpt_path), "train_seconds": round(train_time, 2),
        "test_seconds": round(test_time, 2), "total_seconds": round(total, 2), "created_utc": now_utc(),
        "evaluation_label": EVAL_LABEL,
    })
    print(f"[{vid}] DONE total={total:.1f}s (train {train_time:.1f}s, test {test_time:.1f}s)", flush=True)
    del model
    torch.cuda.empty_cache()


def run_block2(cfg: dict, device, timer: StageTimer):
    print(f"EXP004 BLOK 2 start {now_utc()}", flush=True)
    t_start = time.perf_counter()
    sel = select_mbest(cfg)
    mbest = sel["selected_mbest"]
    print(f"[Mbest] selected={mbest} | " + " | ".join(f"{r['variant_id']}: meanFPR={r['mean_fpr_15cond']*100:.2f}% maxFPR={r['max_fpr_15cond']*100:.2f}% refAUROC={r['ref_auroc']:.5f}" for r in sel["candidates"]), flush=True)

    df_test = pd.read_csv(BASE_DIR / cfg["paths"]["split_test"])
    y_test = df_test["numeric_label"].to_numpy(dtype=int)
    df_val = pd.read_csv(BASE_DIR / cfg["paths"]["split_validation"])
    test_imgs = load_uint8_images(df_test)
    val_imgs = load_uint8_images(df_val)

    specs: List[Tuple[str, dict]] = []
    for s in cfg["blok2"]["variants_new_banks_under_M0"]:
        specs.append(("new_bank", s))
    for s in cfg["blok2"]["scoring_only_under_M0"]:
        specs.append(("scoring_only", s))
    for s in cfg["blok2"]["variants_new_banks_under_Mbest"]:
        specs.append(("new_bank", s))
    for s in cfg["blok2"]["scoring_only_under_Mbest"]:
        specs.append(("scoring_only", s))

    for kind, spec in specs:
        run_ablation_variant(spec, kind, cfg, device, test_imgs, y_test, val_imgs, mbest, timer)

    total = time.perf_counter() - t_start
    timer.add("blok2_total", total)
    print(f"EXP004 BLOK 2 finished in {total:.1f}s", flush=True)


# ===========================================================================
# Blok 3
# ===========================================================================
def resolve_or_build_bank(mitigation: str, K: int, cfg: dict, device, mbest: str, timer: StageTimer):
    """Return (model, ckpt_path, bank_sha, build_seconds). Reuses Blok1/Blok2 checkpoints where possible."""
    # M0
    if mitigation == "M0_baseline_frozen":
        if K == 5000:
            model = load_exp001_m0_model(device)
            return model, BASE_DIR / cfg["paths"]["exp001_checkpoint"], sha256_tensor(model.memory_bank), 0.0
        path = EXP_DIR / "checkpoints" / f"blok2_A{'3' if K == 1000 else '4'}_M0_layer23_K{K}.pt"
    else:
        if K == 5000:
            path = EXP_DIR / "checkpoints" / f"blok1_{mitigation}.pt"
        elif mitigation == mbest:
            path = EXP_DIR / "checkpoints" / f"blok2_B{'5' if K == 1000 else '6'}_Mbest_layer23_K{K}.pt"
        else:
            path = EXP_DIR / "checkpoints" / f"latency_{mitigation}_K{K}.pt"
    if path.exists():
        model, meta = load_variant_checkpoint(path.name, device)
        return model, path, sha256_tensor(model.memory_bank), 0.0
    tb = time.perf_counter()
    model = fit_variant_bank(f"latency_{mitigation}_K{K}", mitigation, ("layer2", "layer3"), K, cfg, device)
    dt = time.perf_counter() - tb
    meta = {
        "variant_id": f"latency_{mitigation}_K{K}", "block": "blok3_latency_bank", "base_mitigation": mitigation,
        "layers": ["layer2", "layer3"], "scoring": "1nn_L2", "b": 1, "K": K, "seed": int(cfg["seed"]),
        "created_utc": now_utc(), "note": "Auxiliary bank built only for Blok 3 latency benchmark (not for accuracy claims).",
    }
    path, bank_sha = save_variant_checkpoint(model, path.name, meta)
    timer.add(f"latency_bank_build_{mitigation}_K{K}", dt, bank_sha256=bank_sha)
    print(f"[latency bank] built {path.name} in {dt:.1f}s", flush=True)
    return model, path, bank_sha, dt


def _one_iteration(model, imgs_u8: List[np.ndarray], n: int, mitigation: str, cfg: dict, device, mode: str,
                   chunk: int, ev_b0, ev_b1, ev_c0, ev_c1) -> Dict[str, float]:
    """Run N images either sequentially (batch 1 x N) or batched (batch N). Returns ms breakdown for the iteration."""
    preprocess_ms = 0.0
    h2d_ms = 0.0
    backbone_ms = 0.0
    cdist_ms = 0.0
    t_total0 = time.perf_counter()

    def run_batch(idxs: List[int]):
        nonlocal preprocess_ms, h2d_ms, backbone_ms, cdist_ms
        tp0 = time.perf_counter()
        tensors = []
        for j in idxs:
            x = imgs_u8[j].astype(np.float32) / 255.0
            y, _ = apply_mitigation(x, mitigation, cfg)
            tensors.append(to_pil_tensor(y))
        xb_cpu = torch.stack(tensors, dim=0)
        tp1 = time.perf_counter()
        preprocess_ms += (tp1 - tp0) * 1000.0
        torch.cuda.synchronize()
        th0 = time.perf_counter()
        xb = xb_cpu.to(device, non_blocking=False)
        torch.cuda.synchronize()
        th1 = time.perf_counter()
        h2d_ms += (th1 - th0) * 1000.0
        with torch.no_grad():
            ev_b0.record()
            patches, (Hg, Wg) = model.extract_patch_features(xb)
            ev_b1.record()
            ev_c0.record()
            B, P, C = patches.shape
            flat = patches.reshape(B * P, C)
            mins = []
            for i in range(0, flat.shape[0], chunk):
                dists = torch.cdist(flat[i : i + chunk], model.memory_bank)
                vals, _ = torch.min(dists, dim=1)
                mins.append(vals)
            patch_scores = torch.cat(mins, dim=0).reshape(B, P)
            _ = torch.max(patch_scores, dim=1).values
            ev_c1.record()
            torch.cuda.synchronize()
            backbone_ms += float(ev_b0.elapsed_time(ev_b1))
            cdist_ms += float(ev_c0.elapsed_time(ev_c1))

    if mode == "sequential_batch1":
        for j in range(n):
            run_batch([j])
    elif mode == "batched":
        run_batch(list(range(n)))
    else:
        raise ValueError(mode)
    total_ms = (time.perf_counter() - t_total0) * 1000.0
    return {
        "total_ms": total_ms, "preprocess_ms": preprocess_ms, "h2d_ms": h2d_ms,
        "backbone_ms": backbone_ms, "cdist_ms": cdist_ms,
        "other_ms": max(0.0, total_ms - preprocess_ms - h2d_ms - backbone_ms - cdist_ms),
    }


def run_block3(cfg: dict, device, timer: StageTimer):
    print(f"EXP004 BLOK 3 start {now_utc()}", flush=True)
    t_start = time.perf_counter()
    sel = select_mbest(cfg)
    mbest = sel["selected_mbest"]
    b3 = cfg["blok3"]
    chunk = int(b3["cdist_chunk_size"])
    warm = int(b3["warmup_iterations"])
    iters = int(b3["measured_iterations"])
    Ns = [int(n) for n in b3["N_values"]]
    modes = list(b3["modes"])
    Ks = [int(k) for k in b3["coreset_K"]]
    mits = list(b3["mitigations"])

    df_test = pd.read_csv(BASE_DIR / cfg["paths"]["split_test"])
    y = df_test["numeric_label"].to_numpy(dtype=int)
    rng = np.random.default_rng(int(cfg["seed"]))
    n_idx = np.where(y == 0)[0]
    d_idx = np.where(y == 1)[0]
    chosen = rng.choice(n_idx, size=5, replace=False).tolist() + rng.choice(d_idx, size=5, replace=False).tolist()
    roi_ids = df_test.iloc[chosen]["image_id"].tolist()
    roi_imgs: List[np.ndarray] = []
    for i in chosen:
        with Image.open(BASE_DIR / df_test.iloc[i]["relative_path"]) as im:
            roi_imgs.append(np.asarray(im.convert("RGB"), dtype=np.uint8))
    atomic_write_json(EXP_DIR / "logs" / "blok3_roi_images.json", {
        "seed": int(cfg["seed"]), "selection": "5 random normal + 5 random defective test images (numpy default_rng(42)), order fixed",
        "image_ids": roi_ids, "labels": [int(y[i]) for i in chosen], "created_utc": now_utc(),
    })

    summary_path = EXP_DIR / "tables" / "exp004_blok3_latency_vram_benchmark.csv"
    raw_path = EXP_DIR / "tables" / "exp004_blok3_latency_raw_iterations.csv"
    existing = pd.read_csv(summary_path) if summary_path.exists() else pd.DataFrame()
    raw_existing = pd.read_csv(raw_path) if raw_path.exists() else pd.DataFrame()
    done_keys = set()
    if len(existing):
        for _, r in existing.iterrows():
            done_keys.add((str(r["mitigation_variant"]), int(r["K"]), int(r["N_roi"]), str(r["mode"])))

    ev_b0, ev_b1, ev_c0, ev_c1 = [torch.cuda.Event(enable_timing=True) for _ in range(4)]
    gpu_name = torch.cuda.get_device_name(0)
    for mitigation in mits:
        for K in Ks:
            # load/build only once per config across N and modes
            model, ckpt_path, bank_sha, build_s = resolve_or_build_bank(mitigation, K, cfg, device, mbest, timer)
            model.eval()
            for mode in modes:
                for n in Ns:
                    key = (mitigation, K, n, mode)
                    if key in done_keys:
                        continue
                    gc.collect()
                    torch.cuda.empty_cache()
                    torch.cuda.reset_peak_memory_stats()
                    base_alloc = torch.cuda.memory_allocated() / 1024**2
                    status = "ok"
                    rows = []
                    tp = time.perf_counter()
                    try:
                        # warmup
                        for _ in range(warm):
                            _one_iteration(model, roi_imgs, n, mitigation, cfg, device, mode, chunk, ev_b0, ev_b1, ev_c0, ev_c1)
                        # measured
                        for it in range(iters):
                            m = _one_iteration(model, roi_imgs, n, mitigation, cfg, device, mode, chunk, ev_b0, ev_b1, ev_c0, ev_c1)
                            m.update({"iteration": it})
                            rows.append(m)
                        torch.cuda.synchronize()
                    except RuntimeError as exc:
                        if "out of memory" in str(exc).lower():
                            status = "OOM"
                            torch.cuda.empty_cache()
                            rows = []
                        else:
                            raise
                    wall = time.perf_counter() - tp
                    peak_alloc = torch.cuda.max_memory_allocated() / 1024**2
                    peak_reserved = torch.cuda.max_memory_reserved() / 1024**2
                    if rows:
                        dfr = pd.DataFrame(rows)
                        def stats(col):
                            a = dfr[col].to_numpy(dtype=float)
                            return float(np.median(a)), float(np.mean(a)), float(np.std(a, ddof=1)), float(np.percentile(a, 95))
                        tot = stats("total_ms"); pre = stats("preprocess_ms"); h2d = stats("h2d_ms"); bb = stats("backbone_ms"); cd = stats("cdist_ms"); oth = stats("other_ms")
                        summary = {
                            "mitigation_variant": mitigation, "K": K, "N_roi": n, "mode": mode,
                            "architecture": "layer2+layer3", "scoring": "1nn_L2", "status": status,
                            "warmup_iterations": warm, "measured_iterations": len(rows),
                            "total_median_ms": tot[0], "total_mean_ms": tot[1], "total_std_ms": tot[2], "total_p95_ms": tot[3],
                            "preprocess_median_ms": pre[0], "preprocess_mean_ms": pre[1], "preprocess_std_ms": pre[2], "preprocess_p95_ms": pre[3],
                            "h2d_median_ms": h2d[0], "h2d_p95_ms": h2d[3],
                            "backbone_median_ms": bb[0], "backbone_mean_ms": bb[1], "backbone_std_ms": bb[2], "backbone_p95_ms": bb[3],
                            "cdist_median_ms": cd[0], "cdist_mean_ms": cd[1], "cdist_std_ms": cd[2], "cdist_p95_ms": cd[3],
                            "other_median_ms": oth[0], "other_p95_ms": oth[3],
                            "per_roi_total_median_ms": tot[0] / n, "throughput_roi_per_s_median": 1000.0 * n / tot[0],
                            "peak_vram_allocated_mib": peak_alloc, "peak_vram_reserved_mib": peak_reserved,
                            "baseline_vram_allocated_mib": base_alloc, "bank_build_seconds_if_built": round(build_s, 2),
                            "checkpoint_path": ckpt_rel(ckpt_path), "memory_bank_sha256": bank_sha,
                            "gpu_name": gpu_name, "torch_version": torch.__version__,
                            "wall_seconds": round(wall, 2), "measured_utc": now_utc(),
                            "evaluation_label": b3["label"],
                        }
                        for it_row in rows:
                            it_row.update({"mitigation_variant": mitigation, "K": K, "N_roi": n, "mode": mode, "status": status})
                        df_new = pd.DataFrame([summary])
                        existing = pd.concat([existing, df_new], ignore_index=True) if len(existing) else df_new
                        existing.to_csv(summary_path, index=False)
                        raw_new = pd.DataFrame(rows)
                        raw_existing = pd.concat([raw_existing, raw_new], ignore_index=True) if len(raw_existing) else raw_new
                        raw_existing.to_csv(raw_path, index=False)
                        done_keys.add(key)
                        print(f"[Blok3] {mitigation} K={K} N={n} {mode}: total p50={tot[0]:.1f}ms p95={tot[3]:.1f}ms backbone={bb[0]:.1f} cdist={cd[0]:.1f} peak_alloc={peak_alloc:.0f}MiB ({wall:.1f}s)", flush=True)
                    else:
                        summary = {
                            "mitigation_variant": mitigation, "K": K, "N_roi": n, "mode": mode,
                            "architecture": "layer2+layer3", "scoring": "1nn_L2", "status": status,
                            "warmup_iterations": warm, "measured_iterations": 0,
                            "peak_vram_allocated_mib": peak_alloc, "peak_vram_reserved_mib": peak_reserved,
                            "baseline_vram_allocated_mib": base_alloc, "checkpoint_path": ckpt_rel(ckpt_path),
                            "memory_bank_sha256": bank_sha, "gpu_name": gpu_name, "torch_version": torch.__version__,
                            "wall_seconds": round(wall, 2), "measured_utc": now_utc(), "evaluation_label": b3["label"],
                        }
                        df_new = pd.DataFrame([summary])
                        existing = pd.concat([existing, df_new], ignore_index=True) if len(existing) else df_new
                        existing.to_csv(summary_path, index=False)
                        done_keys.add(key)
                        print(f"[Blok3] {mitigation} K={K} N={n} {mode}: {status} peak_alloc={peak_alloc:.0f}MiB", flush=True)
            del model
            gc.collect()
            torch.cuda.empty_cache()
            torch.cuda.ipc_collect()
    total = time.perf_counter() - t_start
    timer.add("blok3_total", total)
    # finalize column order (union) in case OOM rows lack latency columns
    if summary_path.exists():
        df = pd.read_csv(summary_path)
        df.to_csv(summary_path, index=False)
    print(f"EXP004 BLOK 3 finished in {total:.1f}s", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--block", choices=["2", "3", "all"], default="all")
    args = ap.parse_args()
    cfg = load_config()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    timer = StageTimer(stage=f"blok{args.block}")
    env = get_environment_manifest()
    env[f"blok{args.block}_run_started_utc"] = now_utc()
    atomic_write_json(EXP_DIR / "manifests" / "environment_manifest.json", env)
    if args.block in ("2", "all"):
        run_block2(cfg, device, timer)
    if args.block in ("3", "all"):
        run_block3(cfg, device, timer)
    env = get_environment_manifest()
    env[f"blok{args.block}_run_finished_utc"] = now_utc()
    atomic_write_json(EXP_DIR / "manifests" / "environment_manifest.json", env)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
