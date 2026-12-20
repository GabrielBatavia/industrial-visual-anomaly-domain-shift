"""EXP006 Full Statistical Analysis, Cluster Bootstrap, Holm-Bonferroni, Figures & Manifest.

Covers:
  - Block 1: calibration diagnostics, graph dependence, n_eff, secondary sensitivities
  - Block 2: capacity effective audit, cluster bootstrap (R=2000, seed=42) on A_j & G_j,
             3-state falsification (DIDUKUNG / GUGUR / INKONKLUSIF) + operational gate
  - Block 3: zone permutation & transition summaries + arm contrasts
  - Block 4: B4+AD1 vs AD3 across Scheme A & B (all 5 tau modes, C6 NP feasibility,
             primary Holm-Bonferroni family, S0/S3a/S3b cluster bootstrap, seed variability)
  - Figures (abstract metrics/grids only, strict CC BY-NC-ND 4.0 compliance)
  - Input immutability audit & SHA256_MANIFEST.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp006_core import (  # noqa: E402
    BASE_DIR, EVAL_LABEL, EXP_DIR, StageTimer, atomic_write_json,
    conformal_tau, ensure_dirs, load_bank_checkpoint, load_config, load_splits,
    now_utc, run_immutability_audit, sha256_file,
)

TAB_DIR = EXP_DIR / "tables"
FIG_DIR = EXP_DIR / "figures"
MAN_DIR = EXP_DIR / "manifests"
ANA_DIR = EXP_DIR / "analysis"
SCORE_DIR = EXP_DIR / "scores"

R_BOOT = 2000
SEED = 42
ZONE_NAMES = ["inner", "mid", "outer", "background"]


def load_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Generic statistical helpers
# ---------------------------------------------------------------------------
def roc_auc_single(s: np.ndarray, y: np.ndarray) -> float:
    n1 = int(np.sum(y == 1))
    n0 = int(np.sum(y == 0))
    if n0 == 0 or n1 == 0:
        return float("nan")
    r = stats.rankdata(s, method="average")
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def average_precision_single(s: np.ndarray, y: np.ndarray) -> float:
    order = np.argsort(-s, kind="mergesort")
    y_sorted = y[order]
    s_sorted = s[order]
    n1 = int(np.sum(y == 1))
    if n1 == 0:
        return float("nan")
    tp = np.cumsum(y_sorted == 1)
    fp = np.cumsum(y_sorted == 0)
    distinct = np.r_[s_sorted[1:] != s_sorted[:-1], True]
    prec = tp[distinct] / (tp[distinct] + fp[distinct])
    rec = tp[distinct] / n1
    rec_prev = np.r_[0.0, rec[:-1]]
    return float(np.sum((rec - rec_prev) * prec))


def point_metrics(s: np.ndarray, y: np.ndarray, tau: float) -> Dict[str, float]:
    s = np.asarray(s, dtype=np.float64)
    y = np.asarray(y, dtype=int)
    pred = s >= tau
    pos = y == 0
    neg = y == 1
    tn = int(np.sum(~pred & pos))
    fp = int(np.sum(pred & pos))
    fn = int(np.sum(~pred & neg))
    tp = int(np.sum(pred & neg))
    n_n = tn + fp
    n_d = fn + tp
    sens = tp / n_d if n_d else np.nan
    spec = tn / n_n if n_n else np.nan
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    acc = (tp + tn) / (tp + tn + fp + fn)
    f1 = 2 * prec * sens / (prec + sens) if (prec + sens) else 0.0
    sn = s[pos]
    sd = s[neg]
    return {
        "n_normal": n_n, "n_defective": n_d,
        "tn": tn, "fp": fp, "fn": fn, "tp": tp,
        "fpr": fp / n_n if n_n else np.nan,
        "fnr": fn / n_d if n_d else np.nan,
        "sensitivity_recall": sens, "specificity": spec, "precision": prec,
        "accuracy": acc, "f1": f1, "balanced_accuracy": 0.5 * (sens + spec),
        "auroc": roc_auc_single(s, y), "ap": average_precision_single(s, y),
        "score_normal_mean": float(np.mean(sn)) if pos.any() else np.nan,
        "score_normal_median": float(np.median(sn)) if pos.any() else np.nan,
        "score_defective_mean": float(np.mean(sd)) if neg.any() else np.nan,
        "score_defective_median": float(np.median(sd)) if neg.any() else np.nan,
    }


def strict_oracle_fnr_at_fpr(s: np.ndarray, y: np.ndarray, alpha: float) -> Dict[str, float]:
    """Strict oracle threshold on test normal scores: tau = nextafter(N_(n0-m), +inf)."""
    sn = np.sort(np.asarray(s[y == 0], dtype=np.float64))
    sd = np.asarray(s[y == 1], dtype=np.float64)
    n0 = len(sn)
    m = int(math.floor(alpha * n0 + 1e-12))
    idx = n0 - m - 1
    tau = float(np.nextafter(sn[idx], np.inf)) if idx >= 0 else float("-inf")
    fpr = float(np.mean(s[y == 0] >= tau))
    fnr = float(np.mean(sd < tau))
    ba = 0.5 * ((1.0 - fpr) + (1.0 - fnr))
    return {"tau_oracle": tau, "fpr_actual": fpr, "fnr_oracle": fnr, "ba_oracle": ba}


def mcnemar_exact(pred_cand: np.ndarray, pred_ref: np.ndarray, y: np.ndarray, cls: str) -> Dict[str, Any]:
    if cls == "normal":
        m = y == 0
        a = pred_cand[m]
        b = pred_ref[m]
    else:
        m = y == 1
        a = ~pred_cand[m]
        b = ~pred_ref[m]
    cand_err_ref_ok = int(np.sum(a & ~b))
    cand_ok_ref_err = int(np.sum(~a & b))
    n_disc = cand_err_ref_ok + cand_ok_ref_err
    p = 1.0 if n_disc == 0 else float(stats.binomtest(cand_err_ref_ok, n_disc, 0.5, alternative="two-sided").pvalue)
    return {"b": cand_err_ref_ok, "c": cand_ok_ref_err, "n_disc": n_disc, "p_raw": p}


def wilcoxon_test(a: np.ndarray, b: np.ndarray) -> Tuple[float, float]:
    d = np.asarray(a, dtype=np.float64) - np.asarray(b, dtype=np.float64)
    if np.all(d == 0):
        return 0.0, 1.0
    try:
        res = stats.wilcoxon(d, alternative="two-sided", zero_method="wilcox")
        return float(res.statistic), float(res.pvalue)
    except ValueError:
        return 0.0, 1.0


def holm_adjust(pvals: List[float]) -> List[float]:
    if not pvals:
        return []
    p = np.asarray(pvals, dtype=np.float64)
    m = len(p)
    order = np.argsort(p, kind="mergesort")
    adj = np.empty(m, dtype=np.float64)
    running = 0.0
    for rank, idx in enumerate(order):
        val = (m - rank) * p[idx]
        running = max(running, val)
        adj[idx] = min(1.0, running)
    return adj.tolist()


def make_cluster_boot_weights(image_ids: Sequence[str], group_map: Dict[str, str],
                              mask: Optional[np.ndarray] = None,
                              R: int = R_BOOT, seed: int = SEED) -> Tuple[np.ndarray, np.ndarray, int]:
    """Return (cluster_idx_per_image, cluster_mult_matrix (R, G), G) for selected images."""
    ids = np.asarray(image_ids, dtype=str)
    if mask is not None:
        ids = ids[mask]
    gids = [group_map[str(i)] for i in ids]
    uniq = sorted(set(gids))
    g2i = {g: j for j, g in enumerate(uniq)}
    img_c = np.asarray([g2i[g] for g in gids], dtype=np.int32)
    G = len(uniq)
    rng = np.random.Generator(np.random.PCG64(int(seed)))
    draws = rng.integers(0, G, size=(R, G), dtype=np.int32)
    mult = np.zeros((R, G), dtype=np.float64)
    for r in range(R):
        mult[r] = np.bincount(draws[r], minlength=G)
    return img_c, mult, G


def cluster_boot_mean_by_class(vals: np.ndarray, y: np.ndarray, img_c: np.ndarray,
                               mult: np.ndarray, G: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute cluster-bootstrap (mean_norm, mean_def, mean_norm - mean_def) across R resamples."""
    norm = (y == 0)
    defc = (y == 1)
    c_n_cnt = np.bincount(img_c[norm], minlength=G).astype(np.float64)
    c_d_cnt = np.bincount(img_c[defc], minlength=G).astype(np.float64)
    c_n_sum = np.bincount(img_c[norm], weights=vals[norm], minlength=G).astype(np.float64)
    c_d_sum = np.bincount(img_c[defc], weights=vals[defc], minlength=G).astype(np.float64)
    bn_sum = mult @ c_n_sum
    bn_cnt = mult @ c_n_cnt
    bd_sum = mult @ c_d_sum
    bd_cnt = mult @ c_d_cnt
    mn = np.where(bn_cnt > 0, bn_sum / np.maximum(bn_cnt, 1.0), np.nan)
    md = np.where(bd_cnt > 0, bd_sum / np.maximum(bd_cnt, 1.0), np.nan)
    return mn, md, mn - md


def weighted_quantile(values: np.ndarray, weights: np.ndarray, q: float) -> float:
    """Weighted empirical quantile (type-4 / cumulative weight step)."""
    v = np.asarray(values, dtype=np.float64)
    w = np.asarray(weights, dtype=np.float64)
    order = np.argsort(v, kind="mergesort")
    vs = v[order]
    ws = w[order]
    cw = np.cumsum(ws) / np.sum(ws)
    idx = int(np.searchsorted(cw, q, side="left"))
    idx = min(max(idx, 0), len(vs) - 1)
    return float(vs[idx])


def neff_formula(weights: np.ndarray, group_ids: Sequence[str], rho: float) -> float:
    w = np.asarray(weights, dtype=np.float64)
    s_w = float(np.sum(w))
    s_w2 = float(np.sum(w ** 2))
    df_tmp = pd.DataFrame({"g": list(group_ids), "w": w})
    g_sum2 = float(np.sum(df_tmp.groupby("g")["w"].sum().to_numpy() ** 2))
    denom = (1.0 - rho) * s_w2 + rho * g_sum2
    return float((s_w ** 2) / denom) if denom > 0 else float("nan")


# ---------------------------------------------------------------------------
# Block 1: Calibration graph dependence & secondary sensitivities
# ---------------------------------------------------------------------------
def analyze_block1(cfg: Dict[str, Any], split_manifest: Dict[str, Any], gm: pd.DataFrame) -> None:
    npz_path = SCORE_DIR / "val_shifted_scores_float64.npz"
    z = np.load(npz_path, allow_pickle=False)
    cal_df = pd.read_csv(TAB_DIR / "exp006_calibration_taus.csv")
    val_ids = [str(x) for x in z["val_calib_holdout_image_ids_60"]]
    assert val_ids == split_manifest["scheme_B"]["val_calib_holdout_image_ids"]

    tr, va, te = load_splits(cfg)
    adapt20_s42_ids = set(split_manifest["scheme_A"]["subsets"]["seed_42"]["20"]["image_ids"])
    adapt20_val_ids = set(split_manifest["scheme_B"]["subsets"]["20"]["image_ids"])
    test_norm_ids = set(te[te["numeric_label"] == 0]["image_id"].astype(str))
    test_def_ids = set(te[te["numeric_label"] == 1]["image_id"].astype(str))
    train_ids = set(tr["image_id"].astype(str))

    dep_rows: List[Dict[str, Any]] = []
    ginfo: Dict[str, Dict[str, Any]] = {}
    for gname in ("strong", "broad"):
        sub = gm[gm["graph"] == gname]
        id2g = dict(zip(sub["image_id"].astype(str), sub["group_id"].astype(str)))
        cal_g = [id2g[i] for i in val_ids]
        uniq_g = len(set(cal_g))
        g_sizes = pd.Series(cal_g).value_counts().to_dict()
        inv_w = np.asarray([1.0 / g_sizes[g] for g in cal_g], dtype=np.float64)
        unif_w = np.ones(len(val_ids), dtype=np.float64)

        tr_g = {id2g[i] for i in train_ids if i in id2g}
        ad20_s42_g = {id2g[i] for i in adapt20_s42_ids if i in id2g}
        vp_g = {id2g[i] for i in adapt20_val_ids if i in id2g}
        tn_g = {id2g[i] for i in test_norm_ids if i in id2g}
        td_g = {id2g[i] for i in test_def_ids if i in id2g}

        n_link_train = sum(1 for g in cal_g if g in tr_g)
        n_link_vp = sum(1 for g in cal_g if g in vp_g)
        n_link_tn = sum(1 for g in cal_g if g in tn_g)
        n_link_td = sum(1 for g in cal_g if g in td_g)
        n_overlap_ad20 = len(set(cal_g) & ad20_s42_g)

        # Deterministic 1-per-group representative by SHA-256 of image_id
        best_rep: Dict[str, Tuple[str, int]] = {}
        for idx, iid in enumerate(val_ids):
            g = cal_g[idx]
            h = hashlib.sha256(iid.encode("utf-8")).hexdigest()
            if g not in best_rep or h < best_rep[g][0]:
                best_rep[g] = (h, idx)
        dedup_idx = sorted(v[1] for v in best_rep.values())
        disc_train_idx = [idx for idx, g in enumerate(cal_g) if g not in tr_g]

        ginfo[gname] = {
            "cal_g": cal_g, "inv_w": inv_w, "dedup_idx": dedup_idx,
            "disc_train_idx": disc_train_idx, "uniq_g": uniq_g,
        }
        for rho in (0.1, 0.3, 0.5):
            dep_rows.append({
                "graph": gname, "n_calib": len(val_ids), "n_unique_groups": uniq_g,
                "linked_to_train": n_link_train, "linked_to_val_adapt_pool": n_link_vp,
                "linked_to_test_normal": n_link_tn, "linked_to_test_defective": n_link_td,
                "overlap_groups_with_train_adapt_20_s42": n_overlap_ad20,
                "n_train_disconnected_calib": len(disc_train_idx),
                "rho": rho,
                "n_eff_uniform": neff_formula(unif_w, cal_g, rho),
                "n_eff_inv_group": neff_formula(inv_w, cal_g, rho),
            })

    pd.DataFrame(dep_rows).to_csv(TAB_DIR / "exp006_calibration_graph_dependence.csv", index=False, float_format="%.6g")

    # Secondary threshold sensitivity rows for every bank in exp006_calibration_taus.csv
    diag_rows: List[Dict[str, Any]] = []
    for _, r in cal_df.iterrows():
        bid = str(r["bank_id"])
        pcond = str(r["condition_id"])
        arr = np.asarray(z[f"val_shift_scores__{bid}__{pcond}"], dtype=np.float64)
        tau_disc5, k_disc5, n_disc, _ = conformal_tau(arr[ginfo["broad"]["disc_train_idx"]], 0.05)
        tau_ded_b5, k_ded_b5, _, _ = conformal_tau(arr[ginfo["broad"]["dedup_idx"]], 0.05)
        tau_ded_b10, _, _, _ = conformal_tau(arr[ginfo["broad"]["dedup_idx"]], 0.10)
        tau_ded_s5, _, _, _ = conformal_tau(arr[ginfo["strong"]["dedup_idx"]], 0.05)
        tau_iw_b95 = weighted_quantile(arr, ginfo["broad"]["inv_w"], 0.95)
        tau_iw_b90 = weighted_quantile(arr, ginfo["broad"]["inv_w"], 0.90)
        tau_iw_s95 = weighted_quantile(arr, ginfo["strong"]["inv_w"], 0.95)
        diag_rows.append({
            "bank_id": bid, "kind": r["kind"], "scheme": r["scheme"], "condition_id": pcond,
            "tau_primary_conf_p5": float(r["tau_conf_p5"]),
            "tau_primary_conf_p10": float(r["tau_conf_p10"]),
            "sec_linear_p95": float(r["quantile_linear_p95"]),
            "sec_linear_p90": float(r["quantile_linear_p90"]),
            "sec_inv_weighted_broad_p95": tau_iw_b95,
            "sec_inv_weighted_broad_p90": tau_iw_b90,
            "sec_inv_weighted_strong_p95": tau_iw_s95,
            "sec_dedup_broad_n49_conf_p5": tau_ded_b5,
            "sec_dedup_broad_n49_conf_p10": tau_ded_b10,
            "sec_dedup_strong_n59_conf_p5": tau_ded_s5,
            "sec_broad_train_disconnected_n": n_disc,
            "sec_broad_train_disconnected_conf_p5": tau_disc5,
            "note_secondary_only": "SECONDARY_DO_NOT_SELECT_MODEL",
            "evaluation_label": EVAL_LABEL,
        })
    pd.DataFrame(diag_rows).to_csv(TAB_DIR / "exp006_calibration_diagnostics.csv", index=False, float_format="%.10g")
    print(f"[block1] graph_dep={len(dep_rows)} diag={len(diag_rows)}", flush=True)


# ---------------------------------------------------------------------------
# Block 2: Effective capacity audit + Cluster Bootstrap + Holm + Falsification
# ---------------------------------------------------------------------------
def audit_effective_capacity(cap_manifest: Dict[str, Any]) -> pd.DataFrame:
    bases: Dict[str, np.ndarray] = {}
    for k in cap_manifest["base_banks"]:
        b, _, _ = load_bank_checkpoint(k)
        bases[k] = b.numpy()
    rows: List[Dict[str, Any]] = []
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    base_gpu: Dict[str, torch.Tensor] = {k: torch.from_numpy(v).to(device) for k, v in bases.items()}
    for s in cap_manifest["arms"]:
        bid = s["bank_id"]
        b_id = s["base_bank_id"]
        bank, ck, _ = load_bank_checkpoint(bid)
        K_base = int(ck["meta"]["K_base"])
        K_add = int(ck["meta"]["K_add"])
        add = bank[K_base:].numpy()
        base = bases[b_id]
        # Exact unique rows via float32 byte view
        add_view = np.ascontiguousarray(add).view(np.dtype((np.void, add.shape[1] * add.dtype.itemsize)))
        base_view = np.ascontiguousarray(base).view(np.dtype((np.void, base.shape[1] * base.dtype.itemsize)))
        n_unique_add = int(np.unique(add_view).shape[0])
        n_exact_dup_base = int(np.isin(add_view.ravel(), base_view.ravel()).sum())
        add_t = torch.from_numpy(add).to(device)
        dmat = torch.cdist(add_t, base_gpu[b_id])
        dmin = torch.min(dmat, dim=1).values.detach().cpu().numpy()
        del add_t, dmat
        rows.append({
            "bank_id": bid, "base_bank_id": b_id, "scheme": s["scheme"],
            "arch": s["arch"], "target_condition": s["target_condition"], "arm": s["arm"],
            "K_base": K_base, "K_add": K_add, "K_total": int(bank.shape[0]),
            "n_unique_add_exact": n_unique_add,
            "n_exact_dup_vs_base": n_exact_dup_base,
            "n_near_dup_l2_lt_1e-4": int(np.sum(dmin < 1e-4)),
            "n_near_dup_l2_lt_1e-2": int(np.sum(dmin < 1e-2)),
            "min_l2_add_to_base": float(np.min(dmin)),
            "median_l2_add_to_base": float(np.median(dmin)),
            "mean_l2_add_to_base": float(np.mean(dmin)),
        })
    del base_gpu
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    df = pd.DataFrame(rows)
    df.to_csv(TAB_DIR / "exp006_capacity_effective_audit.csv", index=False, float_format="%.8g")
    return df


def analyze_block2(cfg: Dict[str, Any], gm: pd.DataFrame) -> pd.DataFrame:
    cap_dir = SCORE_DIR / "capacity"
    cap_man = load_json(MAN_DIR / "CAPACITY_CONTROL_MANIFEST.json")
    lock = load_json(MAN_DIR / "LOCKED_MARGINS_EXP006.json")
    audit_effective_capacity(cap_man)

    sub_b = gm[(gm["graph"] == "broad") & (gm["split"] == "test")]
    broad_map = dict(zip(sub_b["image_id"].astype(str), sub_b["group_id"].astype(str)))

    # Group arms by (scheme, arch, target_condition)
    groups: Dict[Tuple[str, str, str], Dict[str, str]] = {}
    for s in cap_man["arms"]:
        groups.setdefault((s["scheme"], s["arch"], s["target_condition"]), {})[s["arm"]] = s["bank_id"]

    # Build shared cluster bootstrap indices for full test (all 870 images)
    first_bid = cap_man["arms"][0]["bank_id"]
    z0 = np.load(cap_dir / f"{first_bid}.npz", allow_pickle=False)
    test_ids = [str(x) for x in z0["image_ids"]]
    y_test = z0["y_true"].astype(int)
    img_c, mult, G = make_cluster_boot_weights(test_ids, broad_map, R=R_BOOT, seed=SEED)

    rows: List[Dict[str, Any]] = []
    for (scheme, arch, target_cond), arm_map in sorted(groups.items()):
        zt = np.load(cap_dir / f"{arm_map['target']}.npz", allow_pickle=False)
        assert [str(x) for x in zt["image_ids"]] == test_ids
        tau_t5, _, _, _ = conformal_tau(zt["val_scores"], 0.05)
        pred_t = zt["test_scores"] >= tau_t5
        fnr_t = float(np.mean(~pred_t[y_test == 1]))
        fpr_t = float(np.mean(pred_t[y_test == 0]))
        delta_A = float(lock["scheme_A_330"][arch]["delta_A"] if scheme == "A" else lock["scheme_B_350"][arch]["delta_A"])
        delta_G = delta_A
        eps = float(lock["epsilon_fnr"])

        for j in ("clean", "opposite", "cross_clip"):
            if j not in arm_map:
                continue
            zj = np.load(cap_dir / f"{arm_map[j]}.npz", allow_pickle=False)
            tau_j5, _, _, _ = conformal_tau(zj["val_scores"], 0.05)
            pred_j = zj["test_scores"] >= tau_j5
            fnr_j = float(np.mean(~pred_j[y_test == 1]))
            fpr_j = float(np.mean(pred_j[y_test == 0]))

            D = zt["R"].astype(np.float64) - zj["R"].astype(np.float64)
            D_p0 = zt["Rold"].astype(np.float64) - zj["Rold"].astype(np.float64)
            A_est = float(np.mean(D[y_test == 0]))
            D_def_est = float(np.mean(D[y_test == 1]))
            G_est = float(A_est - D_def_est)

            A_b, Ddef_b, G_b = cluster_boot_mean_by_class(D, y_test, img_c, mult, G)
            Ap0_b, _, Gp0_b = cluster_boot_mean_by_class(D_p0, y_test, img_c, mult, G)
            A_lcb = float(np.percentile(A_b, 5.0))
            A_ucb = float(np.percentile(A_b, 95.0))
            A_ci_lo, A_ci_hi = float(np.percentile(A_b, 2.5)), float(np.percentile(A_b, 97.5))
            G_lcb = float(np.percentile(G_b, 5.0))
            G_ucb = float(np.percentile(G_b, 95.0))
            G_ci_lo, G_ci_hi = float(np.percentile(G_b, 2.5)), float(np.percentile(G_b, 97.5))

            # One-sided bootstrap p-value against margin delta_A / delta_G
            p_A_raw = float((1 + np.sum(A_b <= delta_A)) / (R_BOOT + 1))
            p_G_raw = float((1 + np.sum(G_b <= delta_G)) / (R_BOOT + 1))

            # FNR diff cluster bootstrap: (FNR_target - FNR_j)
            fn_ind_t = (~pred_t).astype(np.float64)
            fn_ind_j = (~pred_j).astype(np.float64)
            _, fnr_b_diff, _ = cluster_boot_mean_by_class(fn_ind_t - fn_ind_j, y_test, img_c, mult, G)
            fnr_diff = fnr_t - fnr_j
            fnr_diff_lcb = float(np.percentile(fnr_b_diff, 5.0))
            fnr_diff_ucb = float(np.percentile(fnr_b_diff, 95.0))

            mcn_fpr = mcnemar_exact(pred_t, pred_j, y_test, "normal")
            mcn_fnr = mcnemar_exact(pred_t, pred_j, y_test, "defective")

            is_primary_comp = j in ("clean", "opposite")
            rows.append({
                "scheme": scheme, "arch": arch, "target_condition": target_cond,
                "comparator_arm": j, "is_primary_comparator": is_primary_comp,
                "target_bank_id": arm_map["target"], "comparator_bank_id": arm_map[j],
                "n_broad_clusters": G, "R_boot": R_BOOT,
                "delta_A_locked": delta_A, "delta_G_locked": delta_G, "epsilon_fnr": eps,
                "A_j": A_est, "A_j_lcb95": A_lcb, "A_j_ucb95": A_ucb,
                "A_j_ci95_low": A_ci_lo, "A_j_ci95_high": A_ci_hi, "p_A_raw_gt_delta": p_A_raw,
                "D_def_mean": D_def_est,
                "G_j": G_est, "G_j_lcb95": G_lcb, "G_j_ucb95": G_ucb,
                "G_j_ci95_low": G_ci_lo, "G_j_ci95_high": G_ci_hi, "p_G_raw_gt_delta": p_G_raw,
                "A_j_p0": float(np.mean(D_p0[y_test == 0])), "A_j_p0_lcb95": float(np.percentile(Ap0_b, 5.0)),
                "G_j_p0": float(np.mean(D_p0[y_test == 0]) - np.mean(D_p0[y_test == 1])),
                "G_j_p0_lcb95": float(np.percentile(Gp0_b, 5.0)),
                "mean_R_target_norm": float(np.mean(zt["R"][y_test == 0])),
                "mean_R_comp_norm": float(np.mean(zj["R"][y_test == 0])),
                "mean_R_target_def": float(np.mean(zt["R"][y_test == 1])),
                "mean_R_comp_def": float(np.mean(zj["R"][y_test == 1])),
                "mean_Rold_target_norm": float(np.mean(zt["Rold"][y_test == 0])),
                "mean_Rnew_target_norm": float(np.mean(zt["Rnew"][y_test == 0])),
                "mean_cross_a_target_norm": float(np.mean((zt["da_pa"] - zt["da_p0"])[y_test == 0])),
                "mean_cross_0_target_norm": float(np.mean((zt["d0_p0"] - zt["d0_pa"])[y_test == 0])),
                "tau_target_conf_p5": tau_t5, "tau_comp_conf_p5": tau_j5,
                "FPR_target_conf_p5": fpr_t, "FPR_comp_conf_p5": fpr_j,
                "FNR_target_conf_p5": fnr_t, "FNR_comp_conf_p5": fnr_j,
                "FNR_diff_target_minus_comp": fnr_diff,
                "FNR_diff_lcb95": fnr_diff_lcb, "FNR_diff_ucb95": fnr_diff_ucb,
                "op_gate_fpr_le_5pct": bool(fpr_t <= 0.05 and fpr_j <= 0.05),
                "op_gate_fnr_diff_lt_eps": bool(fnr_diff_ucb < eps),
                "mcnemar_fpr_b": mcn_fpr["b"], "mcnemar_fpr_c": mcn_fpr["c"], "mcnemar_fpr_p_raw": mcn_fpr["p_raw"],
                "mcnemar_fnr_b": mcn_fnr["b"], "mcnemar_fnr_c": mcn_fnr["c"], "mcnemar_fnr_p_raw": mcn_fnr["p_raw"],
                "note_m1_opposite_algebraic": bool(arch in ("M1", "B4") and j == "opposite" and target_cond != "brightness_0.60"),
                "evaluation_label": EVAL_LABEL,
            })

    df = pd.DataFrame(rows)
    # Holm-Bonferroni per (scheme, arch) over primary comparators (clean, opposite) x 5 targets x 2 endpoints (A_j, G_j)
    df["p_A_holm"] = np.nan
    df["p_G_holm"] = np.nan
    df["p_joint_AG_holm"] = np.nan
    for scheme in ("A", "B"):
        for arch in ("M0", "M1", "B4"):
            m = (df["scheme"] == scheme) & (df["arch"] == arch) & (df["is_primary_comparator"])
            idxs = df.index[m].tolist()
            if not idxs:
                continue
            df.loc[idxs, "p_A_holm"] = holm_adjust(df.loc[idxs, "p_A_raw_gt_delta"].tolist())
            df.loc[idxs, "p_G_holm"] = holm_adjust(df.loc[idxs, "p_G_raw_gt_delta"].tolist())
            both_p = df.loc[idxs, "p_A_raw_gt_delta"].tolist() + df.loc[idxs, "p_G_raw_gt_delta"].tolist()
            both_adj = holm_adjust(both_p)
            half = len(idxs)
            df.loc[idxs, "p_joint_AG_holm"] = [max(both_adj[k], both_adj[k + half]) for k in range(half)]

    # Pair-level status per (scheme, arch, target_condition) across BOTH clean & opposite
    pair_status: Dict[Tuple[str, str, str], str] = {}
    for (scheme, arch, tc), grp in df[df["is_primary_comparator"]].groupby(["scheme", "arch", "target_condition"]):
        c_row = grp[grp["comparator_arm"] == "clean"]
        o_row = grp[grp["comparator_arm"] == "opposite"]
        if len(c_row) != 1 or len(o_row) != 1:
            pair_status[(scheme, arch, tc)] = "INKONKLUSIF"
            continue
        cr, orow = c_row.iloc[0], o_row.iloc[0]
        didukung = (
            (cr["A_j_lcb95"] > cr["delta_A_locked"]) and (cr["G_j_lcb95"] > cr["delta_G_locked"])
            and (orow["A_j_lcb95"] > orow["delta_A_locked"]) and (orow["G_j_lcb95"] > orow["delta_G_locked"])
            and (cr["p_joint_AG_holm"] < 0.05) and (orow["p_joint_AG_holm"] < 0.05)
        )
        gugur = (
            (cr["A_j_ucb95"] < cr["delta_A_locked"]) or (cr["G_j_ucb95"] < cr["delta_G_locked"])
            or (orow["A_j_ucb95"] < orow["delta_A_locked"]) or (orow["G_j_ucb95"] < orow["delta_G_locked"])
            or (cr["FNR_diff_lcb95"] > cr["epsilon_fnr"]) or (orow["FNR_diff_lcb95"] > orow["epsilon_fnr"])
        )
        if didukung:
            pair_status[(scheme, arch, tc)] = "DIDUKUNG"
        elif gugur:
            pair_status[(scheme, arch, tc)] = "GUGUR"
        else:
            pair_status[(scheme, arch, tc)] = "INKONKLUSIF"

    df["falsification_status"] = [
        pair_status.get((r["scheme"], r["arch"], r["target_condition"]), "SEKUNDER")
        for _, r in df.iterrows()
    ]
    df["operational_gate_pass"] = df["op_gate_fpr_le_5pct"] & df["op_gate_fnr_diff_lt_eps"]
    df.to_csv(TAB_DIR / "exp006_capacity_falsification.csv", index=False, float_format="%.10g")
    print(f"[block2] falsification rows={len(df)} DIDUKUNG={(df[df['comparator_arm']=='clean']['falsification_status']=='DIDUKUNG').sum()}/30", flush=True)
    return df


# ---------------------------------------------------------------------------
# Block 3: Zone permutation & arm contrasts
# ---------------------------------------------------------------------------
def analyze_block3() -> pd.DataFrame:
    zperm_path = TAB_DIR / "exp006_zone_permutation.csv"
    if not zperm_path.exists():
        print("[block3] exp006_zone_permutation.csv not present yet; skipping", flush=True)
        return pd.DataFrame()
    zp = pd.read_csv(zperm_path)
    # Compare capacity arms: T_target - T_clean / T_opposite / T_cross_clip using saved E_obs if available
    arms = zp[zp["suite"] == "capacity_arms_schemeA"].copy()
    null_dir = SCORE_DIR / "zone_permutation_nulls"
    crows: List[Dict[str, Any]] = []
    for (arch, cond), grp in arms.groupby(["arch", "condition_id"]):
        t_row = grp[grp["arm"] == "target"]
        if len(t_row) != 1:
            continue
        tr = t_row.iloc[0]
        for _, cr in grp[grp["arm"] != "target"].iterrows():
            crows.append({
                "scheme": "A", "arch": arch, "condition_id": cond,
                "target_bank_id": tr["bank_id"], "comparator_arm": cr["arm"],
                "comparator_bank_id": cr["bank_id"],
                "T_obs_target": float(tr["T_obs"]), "p_MC_target": float(tr["p_MC"]),
                "T_obs_comparator": float(cr["T_obs"]), "p_MC_comparator": float(cr["p_MC"]),
                "T_diff_target_minus_comp": float(tr["T_obs"] - cr["T_obs"]),
                "mean_E_norm_target": float(tr["mean_E_norm"]),
                "mean_E_norm_comp": float(cr["mean_E_norm"]),
                "mean_E_def_target": float(tr["mean_E_def"]),
                "mean_E_def_comp": float(cr["mean_E_def"]),
                "evaluation_label": EVAL_LABEL,
            })
    cdf = pd.DataFrame(crows)
    cdf.to_csv(TAB_DIR / "exp006_zone_arm_contrasts.csv", index=False, float_format="%.10g")
    print(f"[block3] zone_perm={len(zp)} arm_contrasts={len(cdf)}", flush=True)
    return zp


# ---------------------------------------------------------------------------
# Block 4: B4+AD1 vs AD3 across 5 tau modes, C6 NP feasibility, Holm, S3a/S3b
# ---------------------------------------------------------------------------
def np_interval_feasibility(scores_mat: np.ndarray, conds: List[str], y: np.ndarray,
                            alpha: float, beta: float, subset_conds: List[str]) -> Dict[str, Any]:
    n0 = int(np.sum(y == 0))
    n1 = int(np.sum(y == 1))
    m = int(math.floor(alpha * n0 + 1e-12))
    r = int(math.floor(beta * n1 + 1e-12))
    Ls: Dict[str, float] = {}
    Us: Dict[str, float] = {}
    for c in subset_conds:
        j = conds.index(c)
        s = scores_mat[j].astype(np.float64)
        sn = np.sort(s[y == 0])
        sd = np.sort(s[y == 1])
        Ls[c] = float(sn[n0 - m - 1]) if m < n0 else float("-inf")
        Us[c] = float(sd[r]) if r < n1 else float("inf")
    cL = max(subset_conds, key=lambda c: Ls[c])
    cU = min(subset_conds, key=lambda c: Us[c])
    max_L = Ls[cL]
    min_U = Us[cU]
    tau_min = float(np.nextafter(np.float64(max_L), np.float64(np.inf)))
    feasible = bool(tau_min <= min_U)
    gap = float(max_L - min_U)
    worst_fpr, worst_fnr = 0.0, 0.0
    if feasible:
        for c in subset_conds:
            s = scores_mat[conds.index(c)]
            worst_fpr = max(worst_fpr, float(np.mean(s[y == 0] >= tau_min)))
            worst_fnr = max(worst_fnr, float(np.mean(s[y == 1] < tau_min)))
    return {
        "alpha": alpha, "beta": beta, "max_L": max_L, "min_U": min_U,
        "gap_g": gap, "feasible": feasible, "tau_min": tau_min if feasible else float("nan"),
        "binding_L_condition": cL, "binding_U_condition": cU,
        "worst_fpr_at_tau_min": worst_fpr if feasible else float("nan"),
        "worst_fnr_at_tau_min": worst_fnr if feasible else float("nan"),
    }


def analyze_block4(cfg: Dict[str, Any], gm: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    b4_dir = SCORE_DIR / "b4_ad1"
    if not b4_dir.exists() or not list(b4_dir.glob("*.npz")):
        print("[block4] scores/b4_ad1 not present yet; skipping", flush=True)
        return pd.DataFrame(), pd.DataFrame()
    val_npz = np.load(SCORE_DIR / "val_shifted_scores_float64.npz", allow_pickle=False)
    C6 = list(cfg["conditions"]["C6"])
    C4 = list(cfg["conditions"]["C4"])

    # Load base NPZs and adapted NPZs
    bases: Dict[Tuple[str, str], Dict[str, Any]] = {}
    adapted: Dict[str, Dict[str, Any]] = {}
    for p in sorted(b4_dir.glob("*.npz")):
        z = np.load(p, allow_pickle=False)
        d = {k: z[k] for k in z.files}
        if p.name.startswith("BASE_"):
            bases[(str(z["scheme"]), str(z["arch"]))] = d
        else:
            adapted[str(z["bank_id"])] = d

    any_b = next(iter(bases.values()))
    test_ids = np.asarray(any_b["test_image_ids"], dtype=str)
    y_test = any_b["y_test"].astype(int)

    # T1_tau_frozen per (scheme, base_arch): p95_linear on val60 reference_1.00
    t1_frozen: Dict[Tuple[str, str], float] = {}
    base_scores_lookup: Dict[Tuple[str, str, str], np.ndarray] = {}
    for (scheme, arch), bd in bases.items():
        cids = [str(c) for c in bd["condition_ids"]]
        ref_val = bd["val_scores"][cids.index("reference_1.00")].astype(np.float64)
        t1_frozen[(scheme, arch)] = float(np.percentile(ref_val, 95.0, method="linear"))
        for ci, c in enumerate(cids):
            base_scores_lookup[(scheme, arch, c)] = bd["test_scores"][ci].astype(np.float64)

    summary_rows: List[Dict[str, Any]] = []
    np_rows: List[Dict[str, Any]] = []
    joint_rows: List[Dict[str, Any]] = []

    # Base bank rows across C6
    for (scheme, arch), bd in sorted(bases.items()):
        bid = str(bd["bank_id"])
        cids = [str(c) for c in bd["condition_ids"]]
        tau_j5 = float(val_npz[f"tau_conf_joint_p5__{bid}"])
        tau_j10 = float(val_npz[f"tau_conf_joint_p10__{bid}"])
        tau_f = t1_frozen[(scheme, arch)]
        for ci, cid in enumerate(cids):
            sc = bd["test_scores"][ci].astype(np.float64)
            tau_c5 = float(val_npz[f"tau_conf_p5__{bid}__{cid}"])
            tau_c10 = float(val_npz[f"tau_conf_p10__{bid}__{cid}"])
            roc5 = strict_oracle_fnr_at_fpr(sc, y_test, 0.05)
            roc10 = strict_oracle_fnr_at_fpr(sc, y_test, 0.10)
            for tmode, tau_v in (
                ("T_conf_target_p5", tau_c5),
                ("T_conf_target_p10", tau_c10),
                ("T_conf_joint_C6_p5", tau_j5),
                ("T_conf_joint_C6_p10", tau_j10),
                ("T1_tau_frozen", tau_f),
            ):
                pm = point_metrics(sc, y_test, tau_v)
                summary_rows.append({
                    "bank_id": bid, "role": "base", "scheme": scheme, "arch": arch,
                    "target_condition": "all", "n": 0, "seed": 0, "primary": True,
                    "eval_condition": cid, "eval_role": "baseline",
                    "tau_mode": tmode, "tau_value": tau_v, **pm,
                    "roc_diag_fnr_at_fpr5": roc5["fnr_oracle"], "roc_diag_fpr_at_fpr5": roc5["fpr_actual"],
                    "roc_diag_fnr_at_fpr10": roc10["fnr_oracle"], "roc_diag_fpr_at_fpr10": roc10["fpr_actual"],
                    "flag_over_permissive_fnr": bool(pm["fnr"] > 0.05),
                    "evaluation_label": EVAL_LABEL,
                })
        # NP feasibility C6 & C4
        for fam_name, subset in (("C6", C6), ("C4", C4)):
            for alpha in (0.05, 0.10):
                for beta in (0.02, 0.05):
                    np_rows.append({
                        "bank_id": bid, "role": "base", "scheme": scheme, "arch": arch,
                        "target_condition": "all", "condition_family": fam_name,
                        **np_interval_feasibility(bd["test_scores"], cids, y_test, alpha, beta, subset),
                        "evaluation_label": EVAL_LABEL,
                    })

    # Adapted bank rows (80 banks)
    for bid, ad in sorted(adapted.items()):
        scheme = str(ad["scheme"])
        arch = str(ad["arch"])
        base_arch = "B4" if arch == "B4_AD1" else "M1"
        tcond = str(ad["target_condition"])
        n_val = int(ad["n"])
        seed = int(ad["seed"])
        primary = bool(ad["primary"])
        cids = [str(c) for c in ad["condition_ids"]]
        tau_f = t1_frozen[(scheme, base_arch)]
        ref_val = ad["val_scores"][cids.index("reference_1.00")].astype(np.float64)
        tau_r = float(np.percentile(ref_val, 95.0, method="linear"))
        tau_r_conf5, _, _, _ = conformal_tau(ref_val, 0.05)

        for ci, cid in enumerate(cids):
            sc = ad["test_scores"][ci].astype(np.float64)
            erole = "target" if cid == tcond else ("reference" if cid == "reference_1.00" else "c6_other")
            tau_c5 = float(val_npz[f"tau_conf_p5__{bid}__{cid}"])
            tau_c10 = float(val_npz[f"tau_conf_p10__{bid}__{cid}"])
            roc5 = strict_oracle_fnr_at_fpr(sc, y_test, 0.05)
            roc10 = strict_oracle_fnr_at_fpr(sc, y_test, 0.10)
            modes = [
                ("T_conf_target_p5", tau_c5),
                ("T_conf_target_p10", tau_c10),
                ("T1_tau_frozen", tau_f),
                ("T2_tau_recal", tau_r),
                ("T2_tau_recal_conf_p5", tau_r_conf5),
            ]
            if f"tau_conf_joint_p5__{bid}" in val_npz.files:
                modes.append(("T_conf_joint_C6_p5", float(val_npz[f"tau_conf_joint_p5__{bid}"])))
                modes.append(("T_conf_joint_C6_p10", float(val_npz[f"tau_conf_joint_p10__{bid}"])))
                modes.append(("T_conf_joint_C4_p5", float(val_npz[f"tau_conf_joint_C4_p5__{bid}"])))
            for tmode, tau_v in modes:
                pm = point_metrics(sc, y_test, tau_v)
                summary_rows.append({
                    "bank_id": bid, "role": "adapted", "scheme": scheme, "arch": arch,
                    "target_condition": tcond, "n": n_val, "seed": seed, "primary": primary,
                    "eval_condition": cid, "eval_role": erole,
                    "tau_mode": tmode, "tau_value": tau_v, **pm,
                    "roc_diag_fnr_at_fpr5": roc5["fnr_oracle"], "roc_diag_fpr_at_fpr5": roc5["fpr_actual"],
                    "roc_diag_fnr_at_fpr10": roc10["fnr_oracle"], "roc_diag_fpr_at_fpr10": roc10["fpr_actual"],
                    "flag_over_permissive_fnr": bool(pm["fnr"] > 0.05),
                    "evaluation_label": EVAL_LABEL,
                })
        # ROC_diag dedicated summary row on target & reference for explicit separation
        for ci, cid in enumerate(cids):
            sc = ad["test_scores"][ci].astype(np.float64)
            erole = "target" if cid == tcond else ("reference" if cid == "reference_1.00" else "c6_other")
            roc5 = strict_oracle_fnr_at_fpr(sc, y_test, 0.05)
            roc10 = strict_oracle_fnr_at_fpr(sc, y_test, 0.10)
            pm5 = point_metrics(sc, y_test, roc5["tau_oracle"])
            summary_rows.append({
                "bank_id": bid, "role": "adapted", "scheme": scheme, "arch": arch,
                "target_condition": tcond, "n": n_val, "seed": seed, "primary": primary,
                "eval_condition": cid, "eval_role": erole,
                "tau_mode": "ROC_diag_oracle_fpr5", "tau_value": roc5["tau_oracle"], **pm5,
                "roc_diag_fnr_at_fpr5": roc5["fnr_oracle"], "roc_diag_fpr_at_fpr5": roc5["fpr_actual"],
                "roc_diag_fnr_at_fpr10": roc10["fnr_oracle"], "roc_diag_fpr_at_fpr10": roc10["fpr_actual"],
                "flag_over_permissive_fnr": bool(pm5["fnr"] > 0.05),
                "evaluation_label": EVAL_LABEL,
            })

        if set(C6).issubset(set(cids)):
            for fam_name, subset in (("C6", C6), ("C4", C4)):
                for alpha in (0.05, 0.10):
                    for beta in (0.02, 0.05):
                        np_rows.append({
                            "bank_id": bid, "role": "adapted", "scheme": scheme, "arch": arch,
                            "target_condition": tcond, "condition_family": fam_name,
                            **np_interval_feasibility(ad["test_scores"], cids, y_test, alpha, beta, subset),
                            "evaluation_label": EVAL_LABEL,
                        })

    df_sum = pd.DataFrame(summary_rows)
    df_sum.to_csv(TAB_DIR / "exp006_b4_ad1_summary.csv", index=False, float_format="%.10g")
    df_np = pd.DataFrame(np_rows)
    df_np.to_csv(TAB_DIR / "exp006_b4_ad1_np_c6_feasibility.csv", index=False, float_format="%.10g")

    # Joint C6 summary table (worst-case FPR/FNR per bank under T_conf_joint_C6_p5 & p10)
    j_sub = df_sum[df_sum["tau_mode"].isin(["T_conf_joint_C6_p5", "T_conf_joint_C6_p10", "T_conf_joint_C4_p5"])]
    for (bid, tmode), grp in j_sub.groupby(["bank_id", "tau_mode"]):
        worst_fpr_row = grp.loc[grp["fpr"].idxmax()]
        worst_fnr_row = grp.loc[grp["fnr"].idxmax()]
        joint_rows.append({
            "bank_id": bid, "scheme": grp["scheme"].iloc[0], "arch": grp["arch"].iloc[0],
            "target_condition": grp["target_condition"].iloc[0], "tau_mode": tmode,
            "tau_value": float(grp["tau_value"].iloc[0]),
            "n_conditions": len(grp),
            "worst_fpr": float(worst_fpr_row["fpr"]),
            "worst_fpr_condition": str(worst_fpr_row["eval_condition"]),
            "worst_fnr": float(worst_fnr_row["fnr"]),
            "worst_fnr_condition": str(worst_fnr_row["eval_condition"]),
            "mean_fpr": float(grp["fpr"].mean()), "mean_fnr": float(grp["fnr"].mean()),
            "joint_operational_pass_fpr5_fnr5": bool(worst_fpr_row["fpr"] <= 0.05 and worst_fnr_row["fnr"] <= 0.05),
            "evaluation_label": EVAL_LABEL,
        })
    pd.DataFrame(joint_rows).to_csv(TAB_DIR / "exp006_b4_ad1_joint_c6_summary.csv", index=False, float_format="%.10g")

    # Primary Holm-Bonferroni contrasts: n=20, seed=42, T_conf_target_p5 (alpha=0.05), separate per scheme
    targets = [c["condition_id"] for c in cfg["conditions"]["targets"]]
    holm_rows: List[Dict[str, Any]] = []
    for scheme in ("B", "A"):
        for c in targets:
            ctag = c.replace(".", "p")
            b4_bid = f"B4_AD1_{scheme}_{ctag}_n20_s42"
            ad3_bid = f"AD3_{scheme}_{ctag}_n20_s42"
            b4_ad = adapted[b4_bid]
            ad3_ad = adapted[ad3_bid]
            sc_b4_ad = b4_ad["test_scores"][[str(x) for x in b4_ad["condition_ids"]].index(c)].astype(np.float64)
            sc_ad3 = ad3_ad["test_scores"][[str(x) for x in ad3_ad["condition_ids"]].index(c)].astype(np.float64)
            sc_b4_base = base_scores_lookup[(scheme, "B4", c)]
            sc_m1_base = base_scores_lookup[(scheme, "M1", c)]

            tau_b4_ad = float(val_npz[f"tau_conf_p5__{b4_bid}__{c}"])
            tau_ad3 = float(val_npz[f"tau_conf_p5__{ad3_bid}__{c}"])
            b4_base_id = f"B4_{'330' if scheme=='A' else '350'}"
            m1_base_id = f"M1_{'330' if scheme=='A' else '350'}"
            tau_b4_base = float(val_npz[f"tau_conf_p5__{b4_base_id}__{c}"])
            tau_m1_base = float(val_npz[f"tau_conf_p5__{m1_base_id}__{c}"])

            pairs = [
                ("B4_AD1_vs_AD3", b4_bid, sc_b4_ad, tau_b4_ad, ad3_bid, sc_ad3, tau_ad3),
                ("B4_AD1_vs_B4_base", b4_bid, sc_b4_ad, tau_b4_ad, b4_base_id, sc_b4_base, tau_b4_base),
                ("AD3_vs_M1_base", ad3_bid, sc_ad3, tau_ad3, m1_base_id, sc_m1_base, tau_m1_base),
            ]
            for cname, cid_a, sa, ta, cid_b, sb, tb in pairs:
                pa = sa >= ta
                pb = sb >= tb
                pm_a = point_metrics(sa, y_test, ta)
                pm_b = point_metrics(sb, y_test, tb)
                for cls in ("normal", "defective"):
                    mcn = mcnemar_exact(pa, pb, y_test, cls)
                    m_cls = (y_test == 0) if cls == "normal" else (y_test == 1)
                    _, p_wil = wilcoxon_test(sa[m_cls], sb[m_cls])
                    holm_rows.append({
                        "scheme": scheme, "contrast_family": cname,
                        "target_condition": c, "candidate_id": cid_a, "reference_id": cid_b,
                        "tau_mode": "T_conf_target_p5", "class": cls,
                        "cand_rate": pm_a["fpr"] if cls == "normal" else pm_a["fnr"],
                        "ref_rate": pm_b["fpr"] if cls == "normal" else pm_b["fnr"],
                        "diff_cand_minus_ref": (pm_a["fpr"] - pm_b["fpr"]) if cls == "normal" else (pm_a["fnr"] - pm_b["fnr"]),
                        "cand_ba": pm_a["balanced_accuracy"], "ref_ba": pm_b["balanced_accuracy"],
                        "cand_auroc": pm_a["auroc"], "ref_auroc": pm_b["auroc"],
                        "mcnemar_b": mcn["b"], "mcnemar_c": mcn["c"], "mcnemar_n_disc": mcn["n_disc"],
                        "p_mcnemar_raw": mcn["p_raw"], "p_wilcoxon_raw": p_wil,
                        "evaluation_label": EVAL_LABEL,
                    })

    df_holm = pd.DataFrame(holm_rows)
    df_holm["p_mcnemar_holm_scheme"] = np.nan
    df_holm["p_mcnemar_holm_pair_family"] = np.nan
    for scheme in ("B", "A"):
        for cls in ("normal", "defective"):
            m = (df_holm["scheme"] == scheme) & (df_holm["class"] == cls)
            idxs = df_holm.index[m].tolist()
            df_holm.loc[idxs, "p_mcnemar_holm_scheme"] = holm_adjust(df_holm.loc[idxs, "p_mcnemar_raw"].tolist())
            for cf in ("B4_AD1_vs_AD3", "B4_AD1_vs_B4_base", "AD3_vs_M1_base"):
                m2 = m & (df_holm["contrast_family"] == cf)
                i2 = df_holm.index[m2].tolist()
                df_holm.loc[i2, "p_mcnemar_holm_pair_family"] = holm_adjust(df_holm.loc[i2, "p_mcnemar_raw"].tolist())
    df_holm.to_csv(TAB_DIR / "exp006_b4_ad1_holm_primary.csv", index=False, float_format="%.10g")

    # Repeated capture cluster bootstrap (S0_full, S3a_strong_excl, S3b_broad_excl) on n=20, s42
    g_test = gm[gm["split"] == "test"]
    test_id_set = set(test_ids.tolist())
    excl_strong = set(g_test[(g_test["graph"] == "strong") & (g_test["train_connected"] == True)]["image_id"].astype(str)) & test_id_set  # noqa: E712
    excl_broad = set(g_test[(g_test["graph"] == "broad") & (g_test["train_connected"] == True)]["image_id"].astype(str)) & test_id_set  # noqa: E712
    broad_map = dict(zip(g_test[g_test["graph"] == "broad"]["image_id"].astype(str), g_test[g_test["graph"] == "broad"]["group_id"].astype(str)))
    scen_masks = {
        "S0_full": np.ones(len(test_ids), dtype=bool),
        "S3a_strong_exclusion_image": ~np.isin(test_ids, list(excl_strong)),
        "S3b_broad_exclusion_image": ~np.isin(test_ids, list(excl_broad)),
    }
    rc_rows: List[Dict[str, Any]] = []
    for sname, mask in scen_masks.items():
        ys = y_test[mask]
        img_c, mult, G_scen = make_cluster_boot_weights(test_ids, broad_map, mask=mask, R=R_BOOT, seed=SEED)
        # Primary n=20 s42 adapted banks + base banks at T_conf_target_p5
        for bid, ad in sorted(adapted.items()):
            if not bool(ad["primary"]):
                continue
            tcond = str(ad["target_condition"])
            cids = [str(c) for c in ad["condition_ids"]]
            for cid in (tcond, "reference_1.00"):
                if cid not in cids:
                    continue
                sc = ad["test_scores"][cids.index(cid)][mask].astype(np.float64)
                tau = float(val_npz[f"tau_conf_p5__{bid}__{cid}"])
                pm = point_metrics(sc, ys, tau)
                pred = (sc >= tau).astype(np.float64)
                fpr_b, _, _ = cluster_boot_mean_by_class(pred, ys, img_c, mult, G_scen)
                _, fnr_b, _ = cluster_boot_mean_by_class(1.0 - pred, ys, img_c, mult, G_scen)
                ba_b = 0.5 * ((1.0 - fpr_b) + (1.0 - fnr_b))
                rc_rows.append({
                    "scenario": sname, "excluded_from_test": int((~mask).sum()), "n_broad_clusters": G_scen,
                    "bank_id": bid, "scheme": str(ad["scheme"]), "arch": str(ad["arch"]),
                    "target_condition": tcond, "eval_condition": cid,
                    "tau_mode": "T_conf_target_p5", "tau_value": tau, **pm,
                    "fpr_ci95_low": float(np.percentile(fpr_b, 2.5)), "fpr_ci95_high": float(np.percentile(fpr_b, 97.5)),
                    "fnr_ci95_low": float(np.percentile(fnr_b, 2.5)), "fnr_ci95_high": float(np.percentile(fnr_b, 97.5)),
                    "ba_ci95_low": float(np.percentile(ba_b, 2.5)), "ba_ci95_high": float(np.percentile(ba_b, 97.5)),
                    "indicative_only": bool(sname == "S3b_broad_exclusion_image"),
                    "evaluation_label": EVAL_LABEL,
                })
    pd.DataFrame(rc_rows).to_csv(TAB_DIR / "exp006_b4_ad1_repeated_capture.csv", index=False, float_format="%.10g")

    # Subset seed variability (Scheme A n=20 across seeds 42, 100, 2026)
    seed_sub = df_sum[(df_sum["role"] == "adapted") & (df_sum["scheme"] == "A") & (df_sum["n"] == 20)
                      & (df_sum["tau_mode"].isin(["T_conf_target_p5", "T2_tau_recal"]))]
    srows: List[Dict[str, Any]] = []
    for (arch, tc, ec, erole, tmode), grp in seed_sub.groupby(["arch", "target_condition", "eval_condition", "eval_role", "tau_mode"]):
        if len(grp) < 2:
            continue
        srows.append({
            "scheme": "A", "arch": arch, "target_condition": tc, "eval_condition": ec,
            "eval_role": erole, "tau_mode": tmode, "n_seeds": len(grp),
            "fpr_mean": float(grp["fpr"].mean()), "fpr_sd": float(grp["fpr"].std(ddof=1)),
            "fnr_mean": float(grp["fnr"].mean()), "fnr_sd": float(grp["fnr"].std(ddof=1)),
            "ba_mean": float(grp["balanced_accuracy"].mean()), "ba_sd": float(grp["balanced_accuracy"].std(ddof=1)),
            "auroc_mean": float(grp["auroc"].mean()), "auroc_sd": float(grp["auroc"].std(ddof=1)),
            "evaluation_label": EVAL_LABEL,
        })
    pd.DataFrame(srows).to_csv(TAB_DIR / "exp006_b4_ad1_seed_variability.csv", index=False, float_format="%.10g")
    print(f"[block4] summary={len(df_sum)} holm={len(df_holm)} np_c6={len(df_np)} rc={len(rc_rows)}", flush=True)
    return df_sum, df_holm


# ---------------------------------------------------------------------------
# Figures (Abstract metrics/grids ONLY - CC BY-NC-ND 4.0 compliant)
# ---------------------------------------------------------------------------
def make_figures(df_cap: pd.DataFrame, df_zone: pd.DataFrame, df_b4: pd.DataFrame,
                 df_np: pd.DataFrame) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.25})

    # Fig 1: Block 2 capacity decomposition A_j & G_j vs locked deltas
    if not df_cap.empty:
        fig, axes = plt.subplots(2, 3, figsize=(13.5, 7.5), sharey=True)
        conds = ["brightness_0.60", "brightness_1.10", "brightness_1.25", "brightness_1.40", "contrast_1.30"]
        short = ["b0.60", "b1.10", "b1.25", "b1.40", "c1.30"]
        x = np.arange(len(conds))
        for r_i, scheme in enumerate(("A", "B")):
            for c_i, arch in enumerate(("M0", "M1", "B4")):
                ax = axes[r_i, c_i]
                sub = df_cap[(df_cap["scheme"] == scheme) & (df_cap["arch"] == arch)]
                if sub.empty:
                    continue
                delta = float(sub["delta_A_locked"].iloc[0])
                ax.axhline(delta, color="black", linestyle="--", linewidth=1.1, label=f"locked delta={delta:.4f}")
                ax.axhline(0.0, color="gray", linewidth=0.7)
                for off, arm, col, mk in ((-0.2, "clean", "#1f77b4", "o"), (0.0, "opposite", "#ff7f0e", "s"), (0.2, "cross_clip", "#2ca02c", "^")):
                    s_arm = sub[sub["comparator_arm"] == arm].set_index("target_condition")
                    if s_arm.empty:
                        continue
                    ys = [float(s_arm.loc[c, "G_j"]) if c in s_arm.index else np.nan for c in conds]
                    ax.plot(x + off, ys, marker=mk, linestyle="-", color=col, label=f"G_{arm}")
                ax.set_xticks(x)
                ax.set_xticklabels(short)
                ax.set_title(f"Scheme {scheme} | {arch}")
                if c_i == 0:
                    ax.set_ylabel("Selectivity G_j = A_j - D_def")
                if r_i == 0 and c_i == 2:
                    ax.legend(fontsize=7, loc="best")
        fig.suptitle("EXP006 Block 2: Capacity-Matched Selectivity G_j (K=7048) vs Locked Margin", fontsize=11)
        fig.tight_layout(rect=[0, 0, 1, 0.95])
        fig.savefig(FIG_DIR / "fig1_block2_capacity_decomposition.png", dpi=180)
        fig.savefig(FIG_DIR / "fig1_block2_capacity_decomposition.svg")
        plt.close(fig)

    # Fig 2: Block 3 zone permutation T_obs vs q95 & transition summary
    if not df_zone.empty:
        main_z = df_zone[df_zone["suite"] == "main_adapt_schemeA"]
        if not main_z.empty:
            fig, ax = plt.subplots(figsize=(10.5, 4.5))
            labels = [f"{r['arch']}@{r['condition_id'].replace('brightness_','b').replace('contrast_','c').replace('reference_1.00','ref')}"
                      for _, r in main_z.iterrows()]
            xs = np.arange(len(main_z))
            ax.bar(xs - 0.18, main_z["T_obs"], width=0.35, color="#1f77b4", label="T_obs")
            if "T_perm_q95" in main_z.columns:
                ax.bar(xs + 0.18, main_z["T_perm_q95"], width=0.35, color="#d62728", alpha=0.7, label="Null 95th pct")
            ax.axhline(0.0, color="black", linewidth=0.8)
            ax.set_xticks(xs)
            ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=7)
            ax.set_ylabel("T = mean(E_def) - mean(E_norm)")
            ax.set_title("EXP006 Block 3: Same-Zone Intervention T_obs vs Fixed-Vector Permutation Null (B=1000)")
            ax.legend()
            fig.tight_layout()
            fig.savefig(FIG_DIR / "fig2_block3_zone_permutation.png", dpi=180)
            fig.savefig(FIG_DIR / "fig2_block3_zone_permutation.svg")
            plt.close(fig)

    # Fig 3: Block 4 B4+AD1 vs AD3 primary n=20 s42 (T_conf_target_p5 & ROC_diag)
    if not df_b4.empty:
        sub = df_b4[(df_b4["role"] == "adapted") & (df_b4["primary"] == True)
                    & (df_b4["eval_role"] == "target") & (df_b4["tau_mode"] == "T_conf_target_p5")]
        if not sub.empty:
            conds = ["brightness_0.60", "brightness_1.10", "brightness_1.25", "brightness_1.40", "contrast_1.30"]
            short = ["b0.60", "b1.10", "b1.25", "b1.40", "c1.30"]
            x = np.arange(len(conds))
            fig, axes = plt.subplots(2, 2, figsize=(11.5, 7.0), sharex=True)
            for c_i, scheme in enumerate(("B", "A")):
                ss = sub[sub["scheme"] == scheme]
                for arch, col, mk in (("B4_AD1", "#2ca02c", "o"), ("AD3", "#1f77b4", "s")):
                    sa = ss[ss["arch"] == arch].set_index("target_condition")
                    fprs = [100.0 * float(sa.loc[c, "fpr"]) if c in sa.index else np.nan for c in conds]
                    fnrs = [100.0 * float(sa.loc[c, "fnr"]) if c in sa.index else np.nan for c in conds]
                    axes[0, c_i].plot(x, fprs, marker=mk, color=col, label=arch)
                    axes[1, c_i].plot(x, fnrs, marker=mk, color=col, label=arch)
                axes[0, c_i].axhline(5.0, color="red", linestyle="--", linewidth=0.9)
                axes[1, c_i].axhline(5.0, color="red", linestyle="--", linewidth=0.9)
                axes[0, c_i].set_title(f"Scheme {scheme} | FPR (%) @ T_conf_target_p5")
                axes[1, c_i].set_title(f"Scheme {scheme} | FNR (%) @ T_conf_target_p5")
                axes[1, c_i].set_xticks(x)
                axes[1, c_i].set_xticklabels(short)
                axes[0, c_i].legend(fontsize=8)
            fig.suptitle("EXP006 Block 4: B4+AD1 vs AD3 (n=20, s42) Non-Oracle Conformal Performance", fontsize=11)
            fig.tight_layout(rect=[0, 0, 1, 0.95])
            fig.savefig(FIG_DIR / "fig3_block4_b4_ad1_vs_ad3.png", dpi=180)
            fig.savefig(FIG_DIR / "fig3_block4_b4_ad1_vs_ad3.svg")
            plt.close(fig)

    # Fig 4: C6 NP infeasibility gap g for Scheme B primary banks (alpha=5%, beta=5%)
    if not df_np.empty:
        sub_np = df_np[(df_np["condition_family"] == "C6") & (df_np["alpha"] == 0.05) & (df_np["beta"] == 0.05) & (df_np["scheme"] == "B")]
        if not sub_np.empty:
            fig, ax = plt.subplots(figsize=(10.0, 4.3))
            xs = np.arange(len(sub_np))
            cols = ["#2ca02c" if f else "#d62728" for f in sub_np["feasible"]]
            ax.bar(xs, sub_np["gap_g"], color=cols)
            ax.axhline(0.0, color="black", linewidth=0.9)
            ax.set_xticks(xs)
            ax.set_xticklabels(sub_np["bank_id"], rotation=45, ha="right", fontsize=7)
            ax.set_ylabel("Infeasibility gap g = max L - min U (<0 feasible)")
            ax.set_title("EXP006 C6 Neyman-Pearson Single-Threshold Feasibility (alpha=5%, beta=5%, Scheme B)")
            fig.tight_layout()
            fig.savefig(FIG_DIR / "fig4_c6_np_infeasibility_gap.png", dpi=180)
            fig.savefig(FIG_DIR / "fig4_c6_np_infeasibility_gap.svg")
            plt.close(fig)


# ---------------------------------------------------------------------------
# SHA-256 manifest + immutability audit
# ---------------------------------------------------------------------------
def build_sha256_manifest() -> int:
    audit = run_immutability_audit()
    entries: List[Dict[str, Any]] = []
    total_bytes = 0
    for p in sorted(EXP_DIR.rglob("*")):
        if not p.is_file():
            continue
        rel = str(p.relative_to(EXP_DIR)).replace("\\", "/")
        if rel == "manifests/SHA256_MANIFEST.json":
            continue
        sz = p.stat().st_size
        total_bytes += sz
        entries.append({
            "relative_path": rel,
            "bytes": sz,
            "sha256": sha256_file(p),
        })
    man = {
        "created_utc": now_utc(),
        "experiment_id": "EXP006_MECHANISTIC_CALIBRATION_B4_ADAPTATION_v1",
        "evaluation_label": EVAL_LABEL,
        "immutability_status": audit["status"],
        "n_files": len(entries),
        "total_bytes": total_bytes,
        "files": entries,
    }
    atomic_write_json(MAN_DIR / "SHA256_MANIFEST.json", man)
    print(f"[manifest] files={len(entries)} bytes={total_bytes} immutability={audit['status']}", flush=True)
    return 0 if audit["status"] == "PASS" else 2


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only-manifest", action="store_true")
    args = ap.parse_args()
    ensure_dirs()
    cfg = load_config()
    if args.only_manifest:
        return build_sha256_manifest()

    t0 = time.perf_counter()
    timer = StageTimer(stage="analysis_and_manifest")
    split_manifest = load_json(MAN_DIR / "EXP006_SPLIT_MANIFEST.json")
    gm = pd.read_csv(cfg["paths"]["repeated_capture_group_membership"])

    analyze_block1(cfg, split_manifest, gm)
    df_cap = analyze_block2(cfg, gm)
    df_zone = analyze_block3()
    df_b4, _ = analyze_block4(cfg, gm)
    df_np = pd.read_csv(TAB_DIR / "exp006_b4_ad1_np_c6_feasibility.csv") if (TAB_DIR / "exp006_b4_ad1_np_c6_feasibility.csv").exists() else pd.DataFrame()
    make_figures(df_cap, df_zone, df_b4, df_np)

    # Compact summary highlights JSON
    highlights = {
        "created_utc": now_utc(),
        "evaluation_label": EVAL_LABEL,
        "block2_n_pairs": int(len(df_cap[df_cap["comparator_arm"] == "clean"])) if not df_cap.empty else 0,
        "block2_status_counts": df_cap[df_cap["comparator_arm"] == "clean"]["falsification_status"].value_counts().to_dict() if not df_cap.empty else {},
        "block3_n_rows": int(len(df_zone)),
        "block4_n_summary_rows": int(len(df_b4)),
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    atomic_write_json(ANA_DIR / "summary_highlights.json", highlights)
    timer.add("analysis_total", time.perf_counter() - t0)
    rc = build_sha256_manifest()
    print(f"EXP006 Analysis DONE in {time.perf_counter()-t0:.1f}s rc={rc}", flush=True)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
