"""Isolated Step 2 runner: Paired PaDiM-style vs. Simplified PatchCore (d=550) on basis_350 & basis_330."""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
import torch
import yaml

ROOT = Path(r"F:\SkripsiIndo\casting_product_anomaly_detection")
sys.path.insert(0, str(ROOT / "scripts" / "exp006"))

from exp006_core import (  # noqa: E402
    conformal_tau, create_model, extract_for_dataframe, get_condition_spec,
    load_config, load_image_u8, load_splits, minimax_greedy_coreset_with_indices,
    now_utc, preprocess_uint8_batch, release_model, sha256_file,
)
from analyze_exp006_results import (  # noqa: E402
    holm_adjust, mcnemar_exact, np_interval_feasibility, point_metrics,
    roc_auc_single, strict_oracle_fnr_at_fpr,
)

OPT_DIR = ROOT / "experiments" / "optional_padim_comparison_v1"
CFG_PATH = OPT_DIR / "configs" / "config_optional_padim_v1.yaml"
PROTO_PATH = OPT_DIR / "protocol" / "PROTOCOL_OPTIONAL_PADIM_v1.md"
MAN_DIR = OPT_DIR / "manifests"
SCORE_DIR = OPT_DIR / "scores"
TAB_DIR = OPT_DIR / "tables"
CKPT_DIR = OPT_DIR / "checkpoints"
LOG_DIR = OPT_DIR / "logs"

for d in (MAN_DIR, SCORE_DIR, TAB_DIR, CKPT_DIR, LOG_DIR):
    d.mkdir(parents=True, exist_ok=True)


def get_channel_indices(seed: int = 42, source_dim: int = 1536, k: int = 550) -> torch.Tensor:
    g = torch.Generator(device="cpu").manual_seed(int(seed))
    return torch.randperm(int(source_dim), generator=g)[: int(k)].contiguous()


def fit_padim_from_features(
    feats_550: np.ndarray, tile_size: int = 64
) -> Tuple[np.ndarray, np.ndarray, float]:
    """Fit per-location Gaussian in float64, return L_f32 (P, d, d), mu_f32 (P, d), fit_sec."""
    t0 = time.perf_counter()
    N, P, d = feats_550.shape
    L_f32 = np.empty((P, d, d), dtype=np.float32)
    mu_f32 = np.empty((P, d), dtype=np.float32)
    eye = np.eye(d, dtype=np.float64)[None, :, :]
    for p0 in range(0, P, tile_size):
        p1 = min(p0 + tile_size, P)
        X = feats_550[:, p0:p1, :].astype(np.float64)  # (N, tile, d)
        mu = X.mean(axis=0)  # (tile, d)
        Xc = X - mu[None, :, :]
        Xt = np.transpose(Xc, (1, 2, 0))  # (tile, d, N)
        cov = np.matmul(Xt, np.transpose(Xc, (1, 0, 2))) / float(N - 1)
        tr_cov = np.trace(cov, axis1=1, axis2=2)
        lam = np.maximum(1e-6, 0.01 * tr_cov / float(d))
        cov_reg = cov + lam[:, None, None] * eye
        L = np.linalg.cholesky(cov_reg)
        L_f32[p0:p1] = L.astype(np.float32)
        mu_f32[p0:p1] = mu.astype(np.float32)
    return L_f32, mu_f32, time.perf_counter() - t0


@torch.no_grad()
def score_both_methods_for_df(
    model: Any,
    df: pd.DataFrame,
    family: str,
    param: float,
    ch_idx_gpu: torch.Tensor,
    L_gpu: torch.Tensor,
    mu_gpu: torch.Tensor,
    bank_gpu: torch.Tensor,
    batch_size: int = 16,
    chunk_size: int = 2048,
) -> Tuple[np.ndarray, np.ndarray]:
    """Single-pass extraction per batch, scoring both PaDiM-d550 and PC-d550."""
    model.eval()
    N = len(df)
    scores_padim = np.empty(N, dtype=np.float64)
    scores_pc = np.empty(N, dtype=np.float64)

    for start in range(0, N, batch_size):
        rows = [df.iloc[j] for j in range(start, min(start + batch_size, N))]
        imgs = [load_image_u8(r) for r in rows]
        xb = preprocess_uint8_batch(imgs, family, param, False, None).to(model.device)
        patches, _ = model.extract_patch_features(xb)  # (B, 1024, 1536)
        B, P, _ = patches.shape
        p550 = patches.index_select(dim=2, index=ch_idx_gpu)  # (B, P, 550)

        # 1. PaDiM-d550: diff -> (P, 550, B)
        diff = (p550 - mu_gpu.unsqueeze(0)).permute(1, 2, 0).contiguous()
        sol = torch.linalg.solve_triangular(L_gpu, diff, upper=False)  # (P, 550, B)
        patch_padim = torch.linalg.norm(sol, dim=1).transpose(0, 1)  # (B, P)
        img_padim, _ = torch.max(patch_padim, dim=1)
        scores_padim[start : start + B] = img_padim.detach().cpu().numpy().astype(np.float64)

        # 2. PC-d550: 1-NN L2 to bank_gpu (K, 550)
        flat = p550.reshape(B * P, -1)
        vals = []
        for c0 in range(0, flat.shape[0], chunk_size):
            ch = flat[c0 : c0 + chunk_size]
            dists = torch.cdist(ch, bank_gpu)
            v, _ = torch.min(dists, dim=1)
            vals.append(v)
            del dists
        patch_pc = torch.cat(vals, dim=0).reshape(B, P)
        img_pc, _ = torch.max(patch_pc, dim=1)
        scores_pc[start : start + B] = img_pc.detach().cpu().numpy().astype(np.float64)

        del xb, patches, p550, diff, sol, patch_padim, img_padim, flat, vals, patch_pc, img_pc

    return scores_padim, scores_pc


def cluster_boot_endpoint1(
    s_padim_b060: np.ndarray, s_padim_ref: np.ndarray, tau_padim_ref: float,
    s_pc_b060: np.ndarray, s_pc_ref: np.ndarray, tau_pc_ref: float,
    y: np.ndarray, img_ids: List[str], group_map: Dict[str, str],
    R: int = 2000, seed: int = 42,
) -> Dict[str, Any]:
    """Cluster bootstrap (R=2000, broad graph) for Endpoint 1: DiD FPR(b0.60-ref) & Delta AUROC."""
    uniq = sorted({group_map[str(i)] for i in img_ids})
    g2i = {g: j for j, g in enumerate(uniq)}
    img_c = np.asarray([g2i[group_map[str(i)]] for i in img_ids], dtype=np.int32)
    G = len(uniq)
    rng = np.random.Generator(np.random.PCG64(int(seed)))
    draws = rng.integers(0, G, size=(R, G), dtype=np.int32)

    norm = y == 0
    fp_p_b060 = (s_padim_b060 >= tau_padim_ref).astype(np.float64)
    fp_p_ref = (s_padim_ref >= tau_padim_ref).astype(np.float64)
    fp_c_b060 = (s_pc_b060 >= tau_pc_ref).astype(np.float64)
    fp_c_ref = (s_pc_ref >= tau_pc_ref).astype(np.float64)

    # Cluster sums for normals
    cn_cnt = np.bincount(img_c[norm], minlength=G).astype(np.float64)
    cn_pb = np.bincount(img_c[norm], weights=fp_p_b060[norm], minlength=G)
    cn_pr = np.bincount(img_c[norm], weights=fp_p_ref[norm], minlength=G)
    cn_cb = np.bincount(img_c[norm], weights=fp_c_b060[norm], minlength=G)
    cn_cr = np.bincount(img_c[norm], weights=fp_c_ref[norm], minlength=G)

    mult = np.zeros((R, G), dtype=np.float64)
    for r in range(R):
        mult[r] = np.bincount(draws[r], minlength=G)

    tot_n = np.maximum(mult @ cn_cnt, 1.0)
    dfpr_p = ((mult @ cn_pb) - (mult @ cn_pr)) / tot_n
    dfpr_c = ((mult @ cn_cb) - (mult @ cn_cr)) / tot_n
    did_fpr = dfpr_p - dfpr_c

    # Cluster-weighted AUROC per replicate
    # Pre-group image indices by cluster for fast replicate assembly
    c_members = [np.where(img_c == g)[0] for g in range(G)]
    dauroc_p = np.empty(R, dtype=np.float64)
    dauroc_c = np.empty(R, dtype=np.float64)
    for r in range(R):
        idx_rep = np.concatenate([c_members[g] for g in draws[r]])
        yr = y[idx_rep]
        dauroc_p[r] = roc_auc_single(s_padim_b060[idx_rep], yr) - roc_auc_single(s_padim_ref[idx_rep], yr)
        dauroc_c[r] = roc_auc_single(s_pc_b060[idx_rep], yr) - roc_auc_single(s_pc_ref[idx_rep], yr)

    def ci95(arr: np.ndarray) -> List[float]:
        return [float(np.nanpercentile(arr, 2.5)), float(np.nanpercentile(arr, 97.5))]

    return {
        "dfpr_padim_point": float(np.mean(fp_p_b060[norm]) - np.mean(fp_p_ref[norm])),
        "dfpr_padim_ci95": ci95(dfpr_p),
        "dfpr_pc_point": float(np.mean(fp_c_b060[norm]) - np.mean(fp_c_ref[norm])),
        "dfpr_pc_ci95": ci95(dfpr_c),
        "did_fpr_point": float((np.mean(fp_p_b060[norm]) - np.mean(fp_p_ref[norm])) - (np.mean(fp_c_b060[norm]) - np.mean(fp_c_ref[norm]))),
        "did_fpr_ci95": ci95(did_fpr),
        "dauroc_padim_point": float(roc_auc_single(s_padim_b060, y) - roc_auc_single(s_padim_ref, y)),
        "dauroc_padim_ci95": ci95(dauroc_p),
        "dauroc_pc_point": float(roc_auc_single(s_pc_b060, y) - roc_auc_single(s_pc_ref, y)),
        "dauroc_pc_ci95": ci95(dauroc_c),
        "n_clusters": G,
    }


def cluster_boot_endpoint2(
    s_padim_b140: np.ndarray, s_padim_ref: np.ndarray,
    s_pc_b140: np.ndarray, s_pc_ref: np.ndarray,
    y: np.ndarray, img_ids: List[str], group_map: Dict[str, str],
    R: int = 2000, seed: int = 42,
) -> Dict[str, Any]:
    """Cluster bootstrap (R=2000, broad graph) for Endpoint 2: ROC_diag_oracle_fpr5 FNR at b1.40."""
    uniq = sorted({group_map[str(i)] for i in img_ids})
    g2i = {g: j for j, g in enumerate(uniq)}
    img_c = np.asarray([g2i[group_map[str(i)]] for i in img_ids], dtype=np.int32)
    G = len(uniq)
    rng = np.random.Generator(np.random.PCG64(int(seed)))
    draws = rng.integers(0, G, size=(R, G), dtype=np.int32)
    c_members = [np.where(img_c == g)[0] for g in range(G)]

    fnr_p_b140 = np.empty(R, dtype=np.float64)
    fnr_c_b140 = np.empty(R, dtype=np.float64)
    diff_fnr_b140 = np.empty(R, dtype=np.float64)
    dfnr_p_b140_ref = np.empty(R, dtype=np.float64)
    dfnr_c_b140_ref = np.empty(R, dtype=np.float64)

    for r in range(R):
        idx_rep = np.concatenate([c_members[g] for g in draws[r]])
        yr = y[idx_rep]
        rp_b = strict_oracle_fnr_at_fpr(s_padim_b140[idx_rep], yr, 0.05)["fnr_oracle"]
        rc_b = strict_oracle_fnr_at_fpr(s_pc_b140[idx_rep], yr, 0.05)["fnr_oracle"]
        rp_r = strict_oracle_fnr_at_fpr(s_padim_ref[idx_rep], yr, 0.05)["fnr_oracle"]
        rc_r = strict_oracle_fnr_at_fpr(s_pc_ref[idx_rep], yr, 0.05)["fnr_oracle"]
        fnr_p_b140[r] = rp_b
        fnr_c_b140[r] = rc_b
        diff_fnr_b140[r] = rp_b - rc_b
        dfnr_p_b140_ref[r] = rp_b - rp_r
        dfnr_c_b140_ref[r] = rc_b - rc_r

    pt_p_b = strict_oracle_fnr_at_fpr(s_padim_b140, y, 0.05)
    pt_c_b = strict_oracle_fnr_at_fpr(s_pc_b140, y, 0.05)
    pt_p_r = strict_oracle_fnr_at_fpr(s_padim_ref, y, 0.05)
    pt_c_r = strict_oracle_fnr_at_fpr(s_pc_ref, y, 0.05)

    def ci95(arr: np.ndarray) -> List[float]:
        return [float(np.nanpercentile(arr, 2.5)), float(np.nanpercentile(arr, 97.5))]

    return {
        "padim_b140_fnr_oracle_fpr5": pt_p_b["fnr_oracle"],
        "padim_b140_fpr_actual": pt_p_b["fpr_actual"],
        "padim_b140_fnr_ci95": ci95(fnr_p_b140),
        "pc_b140_fnr_oracle_fpr5": pt_c_b["fnr_oracle"],
        "pc_b140_fpr_actual": pt_c_b["fpr_actual"],
        "pc_b140_fnr_ci95": ci95(fnr_c_b140),
        "diff_padim_minus_pc_b140_fnr": pt_p_b["fnr_oracle"] - pt_c_b["fnr_oracle"],
        "diff_padim_minus_pc_b140_ci95": ci95(diff_fnr_b140),
        "padim_dfnr_b140_minus_ref": pt_p_b["fnr_oracle"] - pt_p_r["fnr_oracle"],
        "padim_dfnr_ci95": ci95(dfnr_p_b140_ref),
        "pc_dfnr_b140_minus_ref": pt_c_b["fnr_oracle"] - pt_c_r["fnr_oracle"],
        "pc_dfnr_ci95": ci95(dfnr_c_b140_ref),
    }


def main() -> None:
    t_total0 = time.perf_counter()
    exp_cfg = load_config()
    opt_cfg = yaml.safe_load(CFG_PATH.read_text(encoding="utf-8"))
    exp006_dir = ROOT / "experiments" / "007_exp006_mechanistic_b4_v1"
    split_manifest = json.loads((exp006_dir / "manifests" / "EXP006_SPLIT_MANIFEST.json").read_text(encoding="utf-8"))

    # Lock config & protocol before test scoring
    ch_idx = get_channel_indices(seed=42, source_dim=1536, k=550)
    locked_info = {
        "locked_utc": now_utc(),
        "locked_before_test_scoring": True,
        "protocol_sha256": sha256_file(PROTO_PATH),
        "config_sha256": sha256_file(CFG_PATH),
        "channel_indices_550": ch_idx.tolist(),
    }
    (MAN_DIR / "LOCKED_CONFIG_OPTIONAL_PADIM_v1.json").write_text(json.dumps(locked_info, indent=2), encoding="utf-8")

    tr, va, te = load_splits(exp_cfg)
    ids_330 = split_manifest["scheme_A"]["base_image_ids"]
    ids_val60 = split_manifest["scheme_B"]["val_calib_holdout_image_ids"]
    df_350 = tr.reset_index(drop=True)
    df_330 = tr[tr["image_id"].astype(str).isin(ids_330)].set_index("image_id").loc[ids_330].reset_index()
    df_val60 = va[va["image_id"].astype(str).isin(ids_val60)].set_index("image_id").loc[ids_val60].reset_index()
    df_test = te.reset_index(drop=True)
    y_test = df_test["numeric_label"].to_numpy(dtype=int)
    test_ids = df_test["image_id"].astype(str).tolist()

    gm_df = pd.read_csv(exp_cfg["paths"]["repeated_capture_group_membership"])
    gm_broad = gm_df[gm_df["graph"] == "broad"]
    group_map = dict(zip(gm_broad["image_id"].astype(str), gm_broad["group_id"].astype(str)))

    C6 = list(opt_cfg["preprocessing"]["conditions_C6"])
    C4 = list(opt_cfg["preprocessing"]["conditions_C4"])

    device = torch.device("cuda")
    torch.cuda.reset_peak_memory_stats(device)
    model = create_model(("layer2", "layer3"), device=device)
    ch_idx_gpu = ch_idx.to(device)

    all_summary_rows: List[Dict[str, Any]] = []
    all_np_rows: List[Dict[str, Any]] = []
    all_joint_rows: List[Dict[str, Any]] = []
    endpoint_results: Dict[str, Any] = {}
    resource_log: Dict[str, Any] = {}
    score_archive: Dict[str, Any] = {
        "condition_ids_C6": np.asarray(C6, dtype="U32"),
        "val_ids_60": np.asarray(ids_val60, dtype="U64"),
        "test_ids_870": np.asarray(test_ids, dtype="U64"),
        "y_test": y_test,
    }

    for basis_name, df_train in [("basis_350", df_350), ("basis_330", df_330)]:
        t_b0 = time.perf_counter()
        print(f"[{basis_name}] Extracting train features (n={len(df_train)})...", flush=True)
        t_ex0 = time.perf_counter()
        f_tr_1536 = extract_for_dataframe(model, df_train, "reference", 1.0, False, None, batch_size=16)
        t_extract_tr = time.perf_counter() - t_ex0
        f_tr_550_flat = f_tr_1536[:, ch_idx].contiguous()  # (N*1024, 550) float32
        del f_tr_1536

        # Fit PaDiM-d550
        f_tr_550_grid = f_tr_550_flat.reshape(len(df_train), 1024, 550).numpy()
        L_f32, mu_f32, t_fit_padim = fit_padim_from_features(f_tr_550_grid, tile_size=64)
        del f_tr_550_grid

        # Fit PC-d550 coreset (K=5000, JL=128, seed=42)
        t_pc0 = time.perf_counter()
        bank_pc, sel_idx = minimax_greedy_coreset_with_indices(
            f_tr_550_flat, n_samples=5000, dimension_reduction=128, random_seed=42, device=device
        )
        t_fit_pc = time.perf_counter() - t_pc0
        del f_tr_550_flat

        padim_bytes = L_f32.nbytes + mu_f32.nbytes
        pc_bytes = bank_pc.numel() * bank_pc.element_size()

        # Move models to GPU for C6 scoring
        L_gpu = torch.from_numpy(L_f32).to(device)
        mu_gpu = torch.from_numpy(mu_f32).to(device)
        bank_gpu = bank_pc.to(device)
        del L_f32, mu_f32

        val_mat = {m: np.empty((len(C6), len(df_val60)), dtype=np.float64) for m in ("padim_d550", "pc_d550")}
        test_mat = {m: np.empty((len(C6), len(df_test)), dtype=np.float64) for m in ("padim_d550", "pc_d550")}

        t_eval0 = time.perf_counter()
        for ci, cid in enumerate(C6):
            fam, par = get_condition_spec(exp_cfg, cid)
            vp, vc = score_both_methods_for_df(model, df_val60, fam, par, ch_idx_gpu, L_gpu, mu_gpu, bank_gpu)
            tp, tc = score_both_methods_for_df(model, df_test, fam, par, ch_idx_gpu, L_gpu, mu_gpu, bank_gpu)
            val_mat["padim_d550"][ci] = vp
            val_mat["pc_d550"][ci] = vc
            test_mat["padim_d550"][ci] = tp
            test_mat["pc_d550"][ci] = tc
            print(f"  [{basis_name}] {cid}: PaDiM AUROC={roc_auc_single(tp, y_test):.4f} | PC AUROC={roc_auc_single(tc, y_test):.4f}", flush=True)
        t_eval_c6 = time.perf_counter() - t_eval0

        del L_gpu, mu_gpu, bank_gpu
        torch.cuda.empty_cache()

        for mname in ("padim_d550", "pc_d550"):
            score_archive[f"val__{basis_name}__{mname}"] = val_mat[mname]
            score_archive[f"test__{basis_name}__{mname}"] = test_mat[mname]

            # Calibration thresholds
            ref_idx = C6.index("reference_1.00")
            tau_ref_p5, _, _, _ = conformal_tau(val_mat[mname][ref_idx], 0.05)
            tau_ref_p10, _, _, _ = conformal_tau(val_mat[mname][ref_idx], 0.10)
            M6 = np.max(val_mat[mname], axis=0).astype(np.float64)
            tau_j6_p5, _, _, _ = conformal_tau(M6, 0.05)
            tau_j6_p10, _, _, _ = conformal_tau(M6, 0.10)

            for ci, cid in enumerate(C6):
                s_val = val_mat[mname][ci]
                s_tst = test_mat[mname][ci]
                tau_t_p5, _, _, _ = conformal_tau(s_val, 0.05)
                tau_t_p10, _, _, _ = conformal_tau(s_val, 0.10)
                roc5 = strict_oracle_fnr_at_fpr(s_tst, y_test, 0.05)
                roc10 = strict_oracle_fnr_at_fpr(s_tst, y_test, 0.10)

                modes = [
                    ("T_conf_target_p5", tau_t_p5),
                    ("T_conf_target_p10", tau_t_p10),
                    ("T_conf_ref_frozen_p5", tau_ref_p5),
                    ("T_conf_ref_frozen_p10", tau_ref_p10),
                    ("T_conf_joint_C6_p5", tau_j6_p5),
                    ("T_conf_joint_C6_p10", tau_j6_p10),
                    ("ROC_diag_oracle_fpr5", roc5["tau_oracle"]),
                    ("ROC_diag_oracle_fpr10", roc10["tau_oracle"]),
                ]
                for tmode, tval in modes:
                    pm = point_metrics(s_tst, y_test, tval)
                    all_summary_rows.append({
                        "basis": basis_name, "method": mname, "condition_id": cid,
                        "tau_mode": tmode, "tau_value": tval, **pm,
                        "roc_diag_fnr_at_fpr5": roc5["fnr_oracle"],
                        "roc_diag_fpr_at_fpr5": roc5["fpr_actual"],
                        "roc_diag_fnr_at_fpr10": roc10["fnr_oracle"],
                        "roc_diag_fpr_at_fpr10": roc10["fpr_actual"],
                    })

            # NP feasibility on C6 and C4
            for fam_name, subset in (("C6", C6), ("C4", C4)):
                for alpha in (0.05, 0.10):
                    for beta in (0.02, 0.05):
                        np_res = np_interval_feasibility(test_mat[mname], C6, y_test, alpha, beta, subset)
                        all_np_rows.append({"basis": basis_name, "method": mname, "family": fam_name, **np_res})

            # Joint C6 summary (worst-case FPR/FNR)
            for tmode in ("T_conf_joint_C6_p5", "T_conf_joint_C6_p10"):
                sub = [r for r in all_summary_rows if r["basis"] == basis_name and r["method"] == mname and r["tau_mode"] == tmode]
                wfpr = max(sub, key=lambda r: r["fpr"])
                wfnr = max(sub, key=lambda r: r["fnr"])
                all_joint_rows.append({
                    "basis": basis_name, "method": mname, "tau_mode": tmode,
                    "tau_value": wfpr["tau_value"],
                    "worst_fpr": wfpr["fpr"], "worst_fpr_cond": wfpr["condition_id"],
                    "worst_fnr": wfnr["fnr"], "worst_fnr_cond": wfnr["condition_id"],
                    "pass_5pct_both": bool(wfpr["fpr"] <= 0.05 and wfnr["fnr"] <= 0.05),
                })

        # Primary endpoints (Cluster bootstrap R=2000, seed=42)
        i_ref = C6.index("reference_1.00")
        i_b060 = C6.index("brightness_0.60")
        i_b140 = C6.index("brightness_1.40")
        tau_p_ref5, _, _, _ = conformal_tau(val_mat["padim_d550"][i_ref], 0.05)
        tau_c_ref5, _, _, _ = conformal_tau(val_mat["pc_d550"][i_ref], 0.05)

        ep1 = cluster_boot_endpoint1(
            test_mat["padim_d550"][i_b060], test_mat["padim_d550"][i_ref], tau_p_ref5,
            test_mat["pc_d550"][i_b060], test_mat["pc_d550"][i_ref], tau_c_ref5,
            y_test, test_ids, group_map, R=2000, seed=42,
        )
        ep2 = cluster_boot_endpoint2(
            test_mat["padim_d550"][i_b140], test_mat["padim_d550"][i_ref],
            test_mat["pc_d550"][i_b140], test_mat["pc_d550"][i_ref],
            y_test, test_ids, group_map, R=2000, seed=42,
        )
        # McNemar exact diagnostic at b0.60 (T_conf_ref_frozen_p5) and b1.40 (T_conf_target_p5)
        tau_p_b140_5, _, _, _ = conformal_tau(val_mat["padim_d550"][i_b140], 0.05)
        tau_c_b140_5, _, _, _ = conformal_tau(val_mat["pc_d550"][i_b140], 0.05)
        mc_b060_fpr = mcnemar_exact(test_mat["padim_d550"][i_b060] >= tau_p_ref5, test_mat["pc_d550"][i_b060] >= tau_c_ref5, y_test, "normal")
        mc_b140_fnr_t = mcnemar_exact(test_mat["padim_d550"][i_b140] >= tau_p_b140_5, test_mat["pc_d550"][i_b140] >= tau_c_b140_5, y_test, "defective")

        endpoint_results[basis_name] = {
            "endpoint1_b060": ep1,
            "endpoint2_b140": ep2,
            "mcnemar_diag_b060_fpr_ref_frozen_p5": mc_b060_fpr,
            "mcnemar_diag_b140_fnr_target_p5": mc_b140_fnr_t,
        }

        resource_log[basis_name] = {
            "padim_size_mib": padim_bytes / (1024 ** 2),
            "pc_size_mib": pc_bytes / (1024 ** 2),
            "extract_train_sec": t_extract_tr,
            "fit_padim_sec": t_fit_padim,
            "fit_pc_sec": t_fit_pc,
            "eval_c6_sec": t_eval_c6,
            "total_basis_sec": time.perf_counter() - t_b0,
        }

    peak_alloc = float(torch.cuda.max_memory_allocated(device) / (1024 ** 2))
    peak_res = float(torch.cuda.max_memory_reserved(device) / (1024 ** 2))
    release_model(model)

    resource_log["vram_mib"] = {
        "peak_allocated": peak_alloc,
        "peak_reserved": peak_res,
        "gate_4096_pass": peak_res < 4096.0,
    }
    resource_log["total_wall_clock_sec"] = time.perf_counter() - t_total0

    np.savez(SCORE_DIR / "optional_padim_scores_float64.npz", **score_archive)
    pd.DataFrame(all_summary_rows).to_csv(TAB_DIR / "optional_padim_summary.csv", index=False, float_format="%.10g")
    pd.DataFrame(all_np_rows).to_csv(TAB_DIR / "optional_padim_np_feasibility.csv", index=False, float_format="%.10g")
    pd.DataFrame(all_joint_rows).to_csv(TAB_DIR / "optional_padim_joint_c6_summary.csv", index=False, float_format="%.10g")
    (MAN_DIR / "ENDPOINT_AND_RESOURCE_RESULTS.json").write_text(
        json.dumps({"endpoints": endpoint_results, "resources": resource_log}, indent=2), encoding="utf-8"
    )
    print(f"DONE in {resource_log['total_wall_clock_sec']:.1f}s | Peak VRAM reserved: {peak_res:.1f} MiB", flush=True)


if __name__ == "__main__":
    main()
