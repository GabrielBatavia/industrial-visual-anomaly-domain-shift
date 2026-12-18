"""EXP005 Blok B: Isolated Stage-2 PatchCore RoI Latency & VRAM Benchmark.

Measures N in {1, 10} (sequential_batch1 vs batched) across K in {5000, 5512, 6024, 7048}
(M0 baseline + AD1 + AD2 + optional AD3) on the exact 10 fixed test images from EXP004.
Uses explicit forward-hook cleanup (h.remove()) + gc.collect() + torch.cuda.ipc_collect()
between configurations to avoid reference-cycle VRAM drift.

Writes only under experiments/006_exp005_memory_bank_adaptation_v1/.
"""
from __future__ import annotations

import argparse
import gc
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd
import torch
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp005_core import (  # noqa: E402
    BASE_DIR, EXP_DIR, StageTimer, atomic_write_json,
    create_frozen_backbone_model, ensure_dirs, get_environment_manifest,
    load_adapted_checkpoint, load_base_bank_cpu, load_config, now_utc,
    preprocess_uint8_batch, release_model, sha256_tensor,
)


def _one_iteration(
    model,
    imgs_u8: List[np.ndarray],
    n: int,
    use_m1: bool,
    cfg: Dict[str, Any],
    device: torch.device,
    mode: str,
    chunk: int,
    ev_b0,
    ev_b1,
    ev_c0,
    ev_c1,
) -> Dict[str, float]:
    preprocess_ms = 0.0
    h2d_ms = 0.0
    backbone_ms = 0.0
    cdist_ms = 0.0
    t_total0 = time.perf_counter()

    def run_batch(idxs: List[int]) -> None:
        nonlocal preprocess_ms, h2d_ms, backbone_ms, cdist_ms
        tp0 = time.perf_counter()
        batch_imgs = [imgs_u8[j] for j in idxs]
        xb_cpu = preprocess_uint8_batch(batch_imgs, "reference", 1.0, use_m1, cfg)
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
            patches, _ = model.extract_patch_features(xb)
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
        raise ValueError(f"Unknown mode: {mode}")

    total_ms = (time.perf_counter() - t_total0) * 1000.0
    return {
        "total_ms": total_ms,
        "preprocess_ms": preprocess_ms,
        "h2d_ms": h2d_ms,
        "backbone_ms": backbone_ms,
        "cdist_ms": cdist_ms,
        "other_ms": max(0.0, total_ms - preprocess_ms - h2d_ms - backbone_ms - cdist_ms),
    }


def load_benchmark_bank(spec: Dict[str, Any], cfg: Dict[str, Any]):
    cid = spec["config_id"]
    if cid == "M0_K5000":
        bank_cpu, bank_sha, ckpt_path = load_base_bank_cpu("M0", cfg)
        rel = str(ckpt_path.relative_to(BASE_DIR)).replace("\\", "/")
        return bank_cpu, bank_sha, rel, False
    strat = spec["strategy"]
    cond = spec["adapt_condition"]
    n = int(spec["n"])
    if strat == "AD1_append_coreset":
        fname = f"AD1_A_{cond}_n{n}_s42.pt"
        use_m1 = False
    elif strat == "AD2_fixed_budget_K5000":
        fname = f"AD2_A_{cond}_n{n}_s42.pt"
        use_m1 = False
    elif strat == "AD3_M1_plus_append":
        fname = f"AD3_A_{cond}_n{n}_s42.pt"
        use_m1 = True
    else:
        raise ValueError(strat)
    ckpt_p = EXP_DIR / "checkpoints" / fname
    if not ckpt_p.exists():
        return None
    bank_cpu, _, meta = load_adapted_checkpoint(fname)
    bank_sha = sha256_tensor(bank_cpu)
    assert bank_sha == meta["bank_sha256"]
    rel = str(ckpt_p.relative_to(BASE_DIR)).replace("\\", "/")
    return bank_cpu, bank_sha, rel, use_m1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force-rerun", action="store_true")
    args = ap.parse_args()

    ensure_dirs()
    cfg = load_config()
    if not torch.cuda.is_available():
        raise SystemExit("CUDA required for Blok B benchmark")
    device = torch.device("cuda")
    timer = StageTimer(stage="blokB_latency")
    t_start = time.perf_counter()

    env = get_environment_manifest(cfg)
    env["blokB_started_utc"] = now_utc()
    atomic_write_json(EXP_DIR / "manifests" / "environment_manifest.json", env)

    # Exact same 10 fixed RoI images as EXP004 Blok 3 (default_rng(42))
    df_test = pd.read_csv(BASE_DIR / cfg["paths"]["split_test"])
    y = df_test["numeric_label"].to_numpy(dtype=int)
    rng = np.random.default_rng(42)
    chosen = rng.choice(np.where(y == 0)[0], size=5, replace=False).tolist() + rng.choice(np.where(y == 1)[0], size=5, replace=False).tolist()
    roi_ids = df_test.iloc[chosen]["image_id"].tolist()

    e4_roi = json.loads((BASE_DIR / cfg["paths"]["exp004_roi_images_json"]).read_text(encoding="utf-8"))
    assert roi_ids == e4_roi["image_ids"], "RoI image IDs mismatch EXP004 Blok 3!"

    roi_imgs: List[np.ndarray] = []
    for i in chosen:
        with Image.open(BASE_DIR / df_test.iloc[i]["relative_path"]) as im:
            roi_imgs.append(np.asarray(im.convert("RGB"), dtype=np.uint8))

    atomic_write_json(EXP_DIR / "logs" / "blokB_roi_images.json", {
        "seed": 42,
        "selection": "Identical 5 normal + 5 defective test images from EXP004 Blok 3 (default_rng(42))",
        "matches_exp004_exact": True,
        "image_ids": roi_ids,
        "labels": [int(y[i]) for i in chosen],
        "created_utc": now_utc(),
    })

    bcfg = cfg["blokB_benchmark"]
    warm = int(bcfg["warmup_iterations"])
    iters = int(bcfg["measured_iterations"])
    chunk = int(bcfg["cdist_chunk_size"])
    Ns = [int(n) for n in bcfg["N_values"]]
    modes = list(bcfg["modes"])
    label = bcfg["label"]

    summary_path = EXP_DIR / "tables" / "exp005_latency_vram_benchmark.csv"
    raw_path = EXP_DIR / "tables" / "exp005_latency_raw_iterations.csv"
    if args.force_rerun:
        existing = pd.DataFrame()
        raw_existing = pd.DataFrame()
    else:
        existing = pd.read_csv(summary_path) if summary_path.exists() else pd.DataFrame()
        raw_existing = pd.read_csv(raw_path) if raw_path.exists() else pd.DataFrame()

    done_keys = set()
    if len(existing):
        for _, r in existing.iterrows():
            done_keys.add((str(r["config_id"]), int(r["N_roi"]), str(r["mode"])))

    ev_b0, ev_b1, ev_c0, ev_c1 = [torch.cuda.Event(enable_timing=True) for _ in range(4)]
    gpu_name = torch.cuda.get_device_name(0)

    for spec in bcfg["configs"]:
        cid = spec["config_id"]
        loaded = load_benchmark_bank(spec, cfg)
        if loaded is None:
            print(f"[skip] {cid} checkpoint not found (likely skipped by scope gate)", flush=True)
            continue
        bank_cpu, bank_sha, ckpt_rel, use_m1 = loaded
        K = int(bank_cpu.shape[0])

        # Clean model creation per config to verify zero VRAM drift
        release_model(None)
        model = create_frozen_backbone_model(device)
        model.memory_bank = bank_cpu.to(device)
        model.eval()

        for mode in modes:
            for n in Ns:
                key = (cid, n, mode)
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
                    for _ in range(warm):
                        _one_iteration(model, roi_imgs, n, use_m1, cfg, device, mode, chunk, ev_b0, ev_b1, ev_c0, ev_c1)
                    for it in range(iters):
                        m = _one_iteration(model, roi_imgs, n, use_m1, cfg, device, mode, chunk, ev_b0, ev_b1, ev_c0, ev_c1)
                        m["iteration"] = it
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
                    def stats(col: str):
                        a = dfr[col].to_numpy(dtype=float)
                        return float(np.median(a)), float(np.mean(a)), float(np.std(a, ddof=1)), float(np.percentile(a, 95))
                    tot = stats("total_ms")
                    pre = stats("preprocess_ms")
                    h2d = stats("h2d_ms")
                    bb = stats("backbone_ms")
                    cd = stats("cdist_ms")
                    oth = stats("other_ms")
                    summary = {
                        "config_id": cid,
                        "strategy": spec["strategy"],
                        "mitigation": spec["mitigation"],
                        "K": K,
                        "N_roi": n,
                        "mode": mode,
                        "architecture": "layer2+layer3",
                        "scoring": "1nn_L2",
                        "status": status,
                        "warmup_iterations": warm,
                        "measured_iterations": len(rows),
                        "total_median_ms": tot[0], "total_mean_ms": tot[1], "total_std_ms": tot[2], "total_p95_ms": tot[3],
                        "preprocess_median_ms": pre[0], "preprocess_mean_ms": pre[1], "preprocess_std_ms": pre[2], "preprocess_p95_ms": pre[3],
                        "h2d_median_ms": h2d[0], "h2d_p95_ms": h2d[3],
                        "backbone_median_ms": bb[0], "backbone_mean_ms": bb[1], "backbone_std_ms": bb[2], "backbone_p95_ms": bb[3],
                        "cdist_median_ms": cd[0], "cdist_mean_ms": cd[1], "cdist_std_ms": cd[2], "cdist_p95_ms": cd[3],
                        "other_median_ms": oth[0], "other_p95_ms": oth[3],
                        "per_roi_total_median_ms": tot[0] / n,
                        "throughput_roi_per_s_median": 1000.0 * n / tot[0],
                        "peak_vram_allocated_mib": peak_alloc,
                        "peak_vram_reserved_mib": peak_reserved,
                        "baseline_vram_allocated_mib": base_alloc,
                        "checkpoint_path": ckpt_rel,
                        "memory_bank_sha256": bank_sha,
                        "gpu_name": gpu_name,
                        "torch_version": torch.__version__,
                        "wall_seconds": round(wall, 2),
                        "measured_utc": now_utc(),
                        "evaluation_label": label,
                    }
                    for it_row in rows:
                        it_row.update({"config_id": cid, "strategy": spec["strategy"], "mitigation": spec["mitigation"], "K": K, "N_roi": n, "mode": mode, "status": status})
                    existing = pd.concat([existing, pd.DataFrame([summary])], ignore_index=True) if len(existing) else pd.DataFrame([summary])
                    existing.to_csv(summary_path, index=False)
                    raw_existing = pd.concat([raw_existing, pd.DataFrame(rows)], ignore_index=True) if len(raw_existing) else pd.DataFrame(rows)
                    raw_existing.to_csv(raw_path, index=False)
                    done_keys.add(key)
                    print(
                        f"[BlokB] {cid:16s} K={K} N={n:2d} {mode:17s} | "
                        f"p50={tot[0]:.2f}ms p95={tot[3]:.2f}ms cdist={cd[0]:.2f}ms "
                        f"base={base_alloc:.1f}MiB peak={peak_alloc:.1f}/{peak_reserved:.1f}MiB",
                        flush=True,
                    )

        release_model(model)
        del model
        release_model(None)

    total_s = time.perf_counter() - t_start
    timer.add("blokB_total", total_s)
    env = get_environment_manifest(cfg)
    env["blokB_finished_utc"] = now_utc()
    env["blokB_total_seconds"] = round(total_s, 2)
    atomic_write_json(EXP_DIR / "manifests" / "environment_manifest.json", env)
    print(f"EXP005 Blok B finished in {total_s:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
