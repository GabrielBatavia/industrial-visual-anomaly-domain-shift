"""Prerequisite & compatibility check (train/val only, zero test scoring) for OPTIONAL_PADIM_COMPARISON_v1."""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(r"F:\SkripsiIndo\casting_product_anomaly_detection")
sys.path.insert(0, str(ROOT / "scripts" / "exp006"))

from exp006_core import (  # noqa: E402
    conformal_tau, create_model, extract_for_dataframe, load_config,
    load_splits, release_model, sha256_file,
)
from analyze_exp006_results import (  # noqa: E402
    roc_auc_single, strict_oracle_fnr_at_fpr,
)

OPT_DIR = ROOT / "experiments" / "optional_padim_comparison_v1"
MAN_DIR = OPT_DIR / "manifests"
MAN_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    cfg = load_config()
    exp006_dir = ROOT / "experiments" / "007_exp006_mechanistic_b4_v1"
    split_manifest = json.loads((exp006_dir / "manifests" / "EXP006_SPLIT_MANIFEST.json").read_text(encoding="utf-8"))

    tr, va, te = load_splits(cfg)
    assert len(tr) == 350, f"Expected 350 train, got {len(tr)}"
    assert len(va) == 80, f"Expected 80 val, got {len(va)}"
    assert len(te) == 870, f"Expected 870 test, got {len(te)}"
    assert int((te["numeric_label"] == 0).sum()) == 89
    assert int((te["numeric_label"] == 1).sum()) == 781

    ids_330 = split_manifest["scheme_A"]["base_image_ids"]
    ids_val60 = split_manifest["scheme_B"]["val_calib_holdout_image_ids"]
    assert len(ids_330) == 330
    assert len(ids_val60) == 60
    assert len(set(ids_330) & set(ids_val60)) == 0
    assert len(set(ids_330) & set(te["image_id"].astype(str))) == 0
    assert len(set(ids_val60) & set(te["image_id"].astype(str))) == 0

    # 1. Verify ROC_diag compatibility against EXP006 saved scores (val/test M0_B_ref_1.00 or AD3)
    # Use val_shifted_scores_float64.npz conformal_tau check first (no test needed, or check exp006_b4_ad1_summary.csv)
    val_npz = np.load(exp006_dir / "scores" / "val_shifted_scores_float64.npz", allow_pickle=False)
    s_m0_val = np.asarray(val_npz["val_shift_scores__M0_330__reference_1.00"], dtype=np.float64)
    tau5, k5, n5, q5 = conformal_tau(s_m0_val, 0.05)
    assert k5 == 58 and n5 == 60
    assert abs(tau5 - float(val_npz["tau_conf_p5__M0_330__reference_1.00"])) < 1e-12
    # Synthetic ROC_diag tie & exactness check
    y_syn = np.array([0] * 89 + [1] * 781)
    s_syn = np.linspace(0.0, 1.0, 870, dtype=np.float64)
    s_syn[84:89] = s_syn[84]  # ties at boundary
    rd = strict_oracle_fnr_at_fpr(s_syn, y_syn, 0.05)
    assert rd["fpr_actual"] <= 0.05 + 1e-12

    # 2. Verify channel selection determinism (seed=42, d=550 from 1536)
    g1 = torch.Generator(device="cpu").manual_seed(42)
    idx1 = torch.randperm(1536, generator=g1)[:550]
    g2 = torch.Generator(device="cpu").manual_seed(42)
    idx2 = torch.randperm(1536, generator=g2)[:550]
    assert torch.equal(idx1, idx2)
    assert len(set(idx1.tolist())) == 550

    # 3. Train/Val QC: nondeterminism, Cholesky float64 vs float32 solve, VRAM & throughput
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    assert device.type == "cuda", "CUDA required"
    torch.cuda.reset_peak_memory_stats(device)
    model = create_model(("layer2", "layer3"), device=device)

    df_val60 = va[va["image_id"].astype(str).isin(ids_val60)].set_index("image_id").loc[ids_val60].reset_index()
    df_val8 = df_val60.iloc[:8].copy()

    t0 = time.perf_counter()
    f_a = extract_for_dataframe(model, df_val8, "reference", 1.0, False, None, batch_size=8)
    t_extract_8 = time.perf_counter() - t0
    f_b = extract_for_dataframe(model, df_val8, "reference", 1.0, False, None, batch_size=8)
    max_nondet = float(torch.max(torch.abs(f_a - f_b)).item())
    assert torch.all(torch.isfinite(f_a))

    # Extract 330 train_base_330 for Cholesky & float32 vs float64 QC
    df_330 = tr[tr["image_id"].astype(str).isin(ids_330)].set_index("image_id").loc[ids_330].reset_index()
    t1 = time.perf_counter()
    f_tr = extract_for_dataframe(model, df_330, "reference", 1.0, False, None, batch_size=16)
    t_extract_330 = time.perf_counter() - t1
    # Reshape to (330, 1024, 550)
    f_tr_550 = f_tr[:, idx1].reshape(330, 1024, 550).numpy()
    del f_tr

    # Fit PaDiM per tile of 64 locations in float64, store L in float32 & float64 for first tile QC
    P, d = 1024, 550
    L_f32 = np.empty((P, d, d), dtype=np.float32)
    mu_f32 = np.empty((P, d), dtype=np.float32)
    chol_failures = 0
    t_fit0 = time.perf_counter()
    L_tile0_f64 = None
    mu_tile0_f64 = None
    for p0 in range(0, P, 64):
        p1 = min(p0 + 64, P)
        X = f_tr_550[:, p0:p1, :].astype(np.float64)  # (N, tile, d)
        mu = X.mean(axis=0)  # (tile, d)
        Xc = X - mu[None, :, :]
        # (tile, d, N) @ (tile, N, d) -> (tile, d, d)
        Xt = np.transpose(Xc, (1, 2, 0))
        cov = np.matmul(Xt, np.transpose(Xc, (1, 0, 2))) / float(330 - 1)
        tr_cov = np.trace(cov, axis1=1, axis2=2)
        lam = np.maximum(1e-6, 0.01 * tr_cov / float(d))
        eye = np.eye(d, dtype=np.float64)[None, :, :]
        cov_reg = cov + lam[:, None, None] * eye
        try:
            L = np.linalg.cholesky(cov_reg)
        except np.linalg.LinAlgError:
            chol_failures += 1
            raise
        if p0 == 0:
            L_tile0_f64 = L.copy()
            mu_tile0_f64 = mu.copy()
        L_f32[p0:p1] = L.astype(np.float32)
        mu_f32[p0:p1] = mu.astype(np.float32)
    t_fit = time.perf_counter() - t_fit0

    # Compare float32 vs float64 solve on tile 0 (64 locations) for 8 val images
    f_val8_550 = f_a[:, idx1].reshape(8, 1024, 550)[:, :64, :].numpy()
    diff64 = (f_val8_550.astype(np.float64) - mu_tile0_f64[None, :, :]).transpose(1, 2, 0)  # (64, d, 8)
    sol64 = np.linalg.solve(L_tile0_f64, diff64)  # (64, d, 8)
    s64 = np.linalg.norm(sol64, axis=1)  # (64, 8)

    diff32 = (f_val8_550.astype(np.float32) - mu_f32[:64][None, :, :]).transpose(1, 2, 0)
    sol32 = np.linalg.solve(L_f32[:64], diff32)
    s32 = np.linalg.norm(sol32, axis=1)

    max_abs_solve_err = float(np.max(np.abs(s64 - s32.astype(np.float64))))
    max_rel_solve_err = float(np.max(np.abs(s64 - s32.astype(np.float64)) / np.maximum(s64, 1e-12)))

    peak_alloc_mib = float(torch.cuda.max_memory_allocated(device) / (1024 ** 2))
    peak_res_mib = float(torch.cuda.max_memory_reserved(device) / (1024 ** 2))
    release_model(model)

    qc = {
        "split_counts": {"train": len(tr), "val": len(va), "test": len(te), "base_330": len(df_330), "val_60": len(df_val60)},
        "leakage_zero": True,
        "roc_diag_compat_ok": True,
        "channel_seed_42_deterministic": True,
        "n_channels": 550,
        "nondeterminism_max_abs_val8": max_nondet,
        "cholesky_failures": chol_failures,
        "solve_f32_vs_f64_max_abs_err": max_abs_solve_err,
        "solve_f32_vs_f64_max_rel_err": max_rel_solve_err,
        "timing_sec": {"extract_val8": t_extract_8, "extract_train330": t_extract_330, "fit_padim_330": t_fit},
        "vram_mib": {"peak_allocated": peak_alloc_mib, "peak_reserved": peak_res_mib, "gate_4096_pass": peak_res_mib < 4096.0},
    }
    (MAN_DIR / "QC_PREREQ_REPORT.json").write_text(json.dumps(qc, indent=2), encoding="utf-8")
    print(json.dumps(qc, indent=2))


if __name__ == "__main__":
    main()
