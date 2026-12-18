"""EXP004 analysis: assemble scores, compute tables, bootstrap CIs, paired tests,
tau and repeated-capture sensitivity, figures (PNG 300 DPI + SVG), and manifests.

Usage:
  python analyze_exp004_results.py [--only-manifest]

Reads only EXP004 raw outputs (scores/raw, tables/exp004_blok3_latency_vram_benchmark.csv,
logs, checkpoints) and read-only inputs (splits, EXP001/EXP003 references, group membership).
Writes only under experiments/005_exp004_mitigation_calibration_ablation_2026-12-18_v1/.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from itertools import combinations
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp004_core import (  # noqa: E402
    BASE_DIR, EVAL_LABEL, EXP_DIR, load_config, now_utc, sha256_file,
)

# raw dir
RAW_DIR = EXP_DIR / "scores" / "raw"
TAB_DIR = EXP_DIR / "tables"
FIG_DIR = EXP_DIR / "figures"
MAN_DIR = EXP_DIR / "manifests"
SCORE_DIR = EXP_DIR / "scores"
for _d in (TAB_DIR, FIG_DIR, MAN_DIR, SCORE_DIR):
    _d.mkdir(parents=True, exist_ok=True)

R_BOOT = 2000
SEED = 42
LABEL_SHORT = "Diagnostik-Eksploratori (sebelumnya terekspos)"

# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------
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
    auc = roc_auc_single(s, y)
    ap = average_precision_single(s, y)
    return {
        "n_normal": n_n, "n_defective": n_d,
        "tn": tn, "fp": fp, "fn": fn, "tp": tp,
        "fpr": fp / n_n if n_n else np.nan, "fnr": fn / n_d if n_d else np.nan,
        "sensitivity_recall": sens, "specificity": spec, "precision": prec,
        "accuracy": acc, "f1": f1, "balanced_accuracy": 0.5 * (sens + spec),
        "auroc": auc, "ap": ap,
        "score_normal_mean": float(np.mean(s[pos])) if pos.any() else np.nan,
        "score_normal_median": float(np.median(s[pos])) if pos.any() else np.nan,
        "score_defective_mean": float(np.mean(s[neg])) if neg.any() else np.nan,
        "score_defective_median": float(np.median(s[neg])) if neg.any() else np.nan,
    }


def roc_auc_single(s: np.ndarray, y: np.ndarray) -> float:
    n1 = int(np.sum(y == 1))
    n0 = int(np.sum(y == 0))
    if n0 == 0 or n1 == 0:
        return float("nan")
    r = stats.rankdata(s, method="average")
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def average_precision_single(s: np.ndarray, y: np.ndarray) -> float:
    # matches sklearn.average_precision_score (step-wise precision-recall)
    order = np.argsort(-s, kind="mergesort")
    y_sorted = y[order]
    s_sorted = s[order]
    n1 = int(np.sum(y == 1))
    if n1 == 0:
        return float("nan")
    tp = np.cumsum(y_sorted == 1)
    fp = np.cumsum(y_sorted == 0)
    # only at distinct threshold values (last index of each tie group)
    distinct = np.r_[s_sorted[1:] != s_sorted[:-1], True]
    prec = tp[distinct] / (tp[distinct] + fp[distinct])
    rec = tp[distinct] / n1
    rec_prev = np.r_[0.0, rec[:-1]]
    return float(np.sum((rec - rec_prev) * prec))


def make_boot_indices(y: np.ndarray, rng: np.random.Generator, R: int = R_BOOT) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    idx_n = np.where(y == 0)[0]
    idx_d = np.where(y == 1)[0]
    bn = rng.integers(0, len(idx_n), size=(R, len(idx_n)))
    bd = rng.integers(0, len(idx_d), size=(R, len(idx_d)))
    return idx_n, idx_d, bn, bd


def roc_auc_rows(scores: np.ndarray, n_pos: int) -> np.ndarray:
    """Vectorized AUC with average ranks for ties. scores [R, n], first n_pos are positives."""
    R, n = scores.shape
    n_neg = n - n_pos
    order = np.argsort(scores, axis=1, kind="mergesort")
    ss = np.take_along_axis(scores, order, axis=1)
    pos = np.arange(n, dtype=np.float64)[None, :]
    new_group = np.ones((R, n), dtype=bool)
    new_group[:, 1:] = ss[:, 1:] != ss[:, :-1]
    start = np.maximum.accumulate(np.where(new_group, pos, 0.0), axis=1)
    last_in_group = np.ones((R, n), dtype=bool)
    last_in_group[:, :-1] = ss[:, :-1] != ss[:, 1:]
    end = np.minimum.accumulate(np.where(last_in_group, pos, float(n - 1))[:, ::-1], axis=1)[:, ::-1]
    avg_sorted = (start + end) / 2.0 + 1.0
    ranks = np.empty_like(avg_sorted)
    np.put_along_axis(ranks, order, avg_sorted, axis=1)
    rank_pos_sum = ranks[:, :n_pos].sum(axis=1)
    return (rank_pos_sum - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


def boot_metrics(s: np.ndarray, y: np.ndarray, tau: float, idx_n: np.ndarray, idx_d: np.ndarray,
                 bn: np.ndarray, bd: np.ndarray) -> Dict[str, np.ndarray]:
    """Return bootstrap arrays for a score vector (normal blocks first)."""
    sn = s[idx_n]
    sd = s[idx_d]
    pn = sn[bn] >= tau  # [R, n_n]
    pd = sd[bd] >= tau  # [R, n_d]
    fpr = pn.mean(axis=1)
    tn_c = (~pn).sum(axis=1).astype(np.float64)
    fp_c = pn.sum(axis=1).astype(np.float64)
    tp_c = pd.sum(axis=1).astype(np.float64)
    fn_c = (~pd).sum(axis=1).astype(np.float64)
    recall = tp_c / (tp_c + fn_c)
    spec = tn_c / (tn_c + fp_c)
    fnr = 1.0 - recall
    prec = np.divide(tp_c, tp_c + fp_c, out=np.zeros_like(tp_c), where=(tp_c + fp_c) > 0)
    acc = (tp_c + tn_c) / (tp_c + tn_c + fp_c + fn_c)
    f1 = np.divide(2 * prec * recall, prec + recall, out=np.zeros_like(prec), where=(prec + recall) > 0)
    comb = np.concatenate([sd[bd], sn[bn]], axis=1)  # positives (defective) first
    auroc = roc_auc_rows(comb, n_pos=len(idx_d))
    ba = 0.5 * (recall + spec)
    return {"fpr": fpr, "fnr": fnr, "auroc": auroc, "balanced_accuracy": ba, "recall": recall,
            "specificity": spec, "precision": prec, "accuracy": acc, "f1": f1}


def ci_str(b: np.ndarray) -> Tuple[float, float]:
    lo, hi = np.percentile(b, [2.5, 97.5])
    return float(lo), float(hi)


# ---------------------------------------------------------------------------
# Raw loading
# ---------------------------------------------------------------------------
def load_raw_variants() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for p in sorted(RAW_DIR.glob("blok*.npz")):
        z = np.load(p, allow_pickle=True)
        vid = str(z["variant_id"])
        d = {k: z[k] for k in z.files}
        d["_block"] = "blok1" if p.name.startswith("blok1_") else "blok2"
        d["_file"] = p.name
        out[vid] = d
    return out


def sf(x: Any) -> Any:
    """Convert numpy 0-d/1-d arrays and numpy scalars to plain Python."""
    if isinstance(x, np.ndarray):
        if x.ndim == 0:
            return sf(x.item())
        return [sf(v) for v in x.tolist()]
    if isinstance(x, (np.str_, str)):
        return str(x)
    if isinstance(x, (np.floating, float)):
        return float(x)
    if isinstance(x, (np.integer, int)):
        return int(x)
    if isinstance(x, (np.bool_, bool)):
        return bool(x)
    if isinstance(x, list):
        return [sf(v) for v in x]
    return x


RAW_EXCLUDE = {
    "test_scores", "condition_ids", "val_scores", "val_post_clip_low", "val_post_clip_high", "val_fallback",
    "post_clip_low", "post_clip_high", "fallback", "pre_frac_zero", "pre_frac_one", "_block", "_file",
}


def clean_meta(z: Dict[str, Any]) -> Dict[str, Any]:
    return {k: sf(v) for k, v in z.items() if k not in RAW_EXCLUDE}


# ---------------------------------------------------------------------------
# Assemble score files
# ---------------------------------------------------------------------------
def assemble_scores(raw: Dict[str, Dict[str, Any]], cfg: dict) -> None:
    df_val = pd.read_csv(BASE_DIR / cfg["paths"]["split_validation"])
    df_test = pd.read_csv(BASE_DIR / cfg["paths"]["split_test"])
    val_zip = {
        "created_utc": np.array(now_utc()),
        "evaluation_label": np.array(EVAL_LABEL),
        "validation_image_ids": df_val["image_id"].to_numpy().astype(str),
        "note": np.array("EXP004 recomputed validation normal scores (80) in float64; does NOT restore lost EXP001 logs."),
        "variant_ids": np.array(sorted(raw.keys())),
    }
    rows = []
    for vid, z in raw.items():
        meta = clean_meta(z)
        val_zip[f"val_scores__{vid}"] = np.asarray(z["val_scores"], dtype=np.float64)
        val_zip[f"tau_p95__{vid}"] = np.array(float(z["tau"]), dtype=np.float64)
        test_zip_key = f"test_scores__{vid}"
        cond_ids = [str(c) for c in z["condition_ids"]]
        test_zip_key_cond = f"condition_ids__{vid}"
        val_zip[test_zip_key] = np.asarray(z["test_scores"], dtype=np.float64)
        val_zip[test_zip_key_cond] = np.array(cond_ids)
        val_zip[f"meta__{vid}"] = np.array(json.dumps(meta, sort_keys=True))
        for ci, cid in enumerate(cond_ids):
            sc = np.asarray(z["test_scores"][ci], dtype=np.float64)
            for i in range(len(df_test)):
                rows.append((vid, z["_block"], meta.get("base_mitigation_effective", meta.get("base_mitigation", vid)),
                             "|".join(sf(x) for x in np.atleast_1d(z["layers"])) if "layers" in z else meta.get("layers", "layer2|layer3"),
                             sf(z["scoring"]), int(z["K"]), float(z["tau"]), cid, str(df_test.iloc[i]["image_id"]),
                             int(df_test.iloc[i]["numeric_label"]), float(sc[i]), int(sc[i] >= float(z["tau"]))))
    np.savez_compressed(SCORE_DIR / "val_scores_float64.npz", **val_zip)
    # separate test score npz (float64)
    test_zip = {"created_utc": np.array(now_utc()), "evaluation_label": np.array(EVAL_LABEL),
                "test_image_ids": df_test["image_id"].to_numpy().astype(str),
                "y_true": df_test["numeric_label"].to_numpy(dtype=int)}
    for vid, z in raw.items():
        test_zip[f"condition_ids__{vid}"] = np.array([str(c) for c in z["condition_ids"]])
        test_zip[f"test_scores__{vid}"] = np.asarray(z["test_scores"], dtype=np.float64)
        test_zip[f"tau__{vid}"] = np.array(float(z["tau"]), dtype=np.float64)
    np.savez_compressed(SCORE_DIR / "exp004_test_scores.npz", **test_zip)
    df = pd.DataFrame(rows, columns=["variant_id", "block", "base_mitigation_effective", "layers", "scoring", "K", "tau",
                                     "condition_id", "image_id", "y_true", "anomaly_score", "predicted_label"])
    df["evaluation_label"] = EVAL_LABEL
    df.to_csv(SCORE_DIR / "exp004_test_scores.csv", index=False, float_format="%.10f")
    print(f"[assemble] variants={len(raw)} test rows={len(df)}", flush=True)


# ---------------------------------------------------------------------------
# Holm / paired tests
# ---------------------------------------------------------------------------
def holm_adjust(pvals: List[float]) -> List[float]:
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


def wilcoxon_test(a: np.ndarray, b: np.ndarray) -> Tuple[float, float]:
    d = np.asarray(a, dtype=np.float64) - np.asarray(b, dtype=np.float64)
    if np.all(d == 0):
        return 0.0, 1.0
    try:
        res = stats.wilcoxon(d, alternative="two-sided", zero_method="wilcox")
        return float(res.statistic), float(res.pvalue)
    except ValueError:
        return 0.0, 1.0


def mcnemar_exact(pred_cand: np.ndarray, pred_ref: np.ndarray, y: np.ndarray, cls: str) -> Dict[str, Any]:
    """class normal: positive = predicted anomalous (FP); class defective: positive = predicted normal (FN/miss)."""
    if cls == "normal":
        m = y == 0
        a = pred_cand[m]  # True = predicted anomalous (error)
        b = pred_ref[m]
    else:
        m = y == 1
        a = ~pred_cand[m]  # True = predicted normal (miss/error)
        b = ~pred_ref[m]
    cand_error_ref_ok = int(np.sum(a & ~b))
    cand_ok_ref_error = int(np.sum(~a & b))
    n_disc = cand_error_ref_ok + cand_ok_ref_error
    if n_disc == 0:
        p = 1.0
    else:
        p = float(stats.binomtest(cand_error_ref_ok, n_disc, 0.5, alternative="two-sided").pvalue)
    return {"b_cand_error_ref_ok": cand_error_ref_ok, "c_cand_ok_ref_error": cand_ok_ref_error, "n_discordant": n_disc, "p_raw": p}


def build_paired_rows(contrasts: List[Dict[str, Any]], y: np.ndarray, family_name: str,
                      tau_of: Dict[str, float], pred_of: Dict[Tuple[str, str], np.ndarray],
                      score_of: Dict[Tuple[str, str], np.ndarray]) -> List[Dict[str, Any]]:
    """contrasts: list of dicts {contrast_id, candidate_variant, candidate_condition, reference_variant, reference_condition}."""
    rows: List[Dict[str, Any]] = []
    for c in contrasts:
        sc_a = score_of[(c["candidate_variant"], c["candidate_condition"])]
        sc_b = score_of[(c["reference_variant"], c["reference_condition"])]
        pr_a = pred_of[(c["candidate_variant"], c["candidate_condition"])]
        pr_b = pred_of[(c["reference_variant"], c["reference_condition"])]
        # Wilcoxon per class. b/c here are counts of pairs with candidate score > reference / < reference;
        # effect = mean paired score difference; statistic = Wilcoxon signed-rank W.
        for cls in ("normal", "defective"):
            m = y == 0 if cls == "normal" else y == 1
            sa, sb = sc_a[m], sc_b[m]
            diff = sa - sb
            stat, p = wilcoxon_test(sa, sb)
            b_cnt = int(np.sum(diff > 0))
            c_cnt = int(np.sum(diff < 0))
            rows.append({
                "contrast_family": family_name, "contrast_id": c["contrast_id"],
                "candidate_variant": c["candidate_variant"], "candidate_condition": c["candidate_condition"],
                "reference_variant": c["reference_variant"], "reference_condition": c["reference_condition"],
                "test": "wilcoxon_signed_rank_2sided", "class": cls, "n_pairs": int(m.sum()),
                "statistic": stat, "statistic_name": "wilcoxon_W",
                "discordant_b": b_cnt, "discordant_c": c_cnt, "n_discordant": b_cnt + c_cnt,
                "effect_cand_minus_ref": float(np.mean(diff)),
                "effect_definition": "mean(score_candidate - score_reference); b/c = #pairs candidate score > / < reference",
                "p_raw": p,
                "direction": "candidate_higher" if np.mean(diff) > 0 else ("candidate_lower" if np.mean(diff) < 0 else "equal"),
            })
        # McNemar per class on error indicators. b = candidate error & reference correct; c = candidate correct & reference error;
        # statistic = b (exact two-sided binomial on b out of b+c); effect = error_rate(candidate) - error_rate(reference).
        for cls in ("normal", "defective"):
            r = mcnemar_exact(pr_a, pr_b, y, cls)
            if cls == "normal":
                m = y == 0
                err_a = pr_a[m].astype(np.float64)
                err_b = pr_b[m].astype(np.float64)
            else:
                m = y == 1
                err_a = (~pr_a[m]).astype(np.float64)
                err_b = (~pr_b[m]).astype(np.float64)
            rows.append({
                "contrast_family": family_name, "contrast_id": c["contrast_id"],
                "candidate_variant": c["candidate_variant"], "candidate_condition": c["candidate_condition"],
                "reference_variant": c["reference_variant"], "reference_condition": c["reference_condition"],
                "test": "mcnemar_exact_2sided", "class": cls, "n_pairs": int(m.sum()),
                "statistic": float(r["b_cand_error_ref_ok"]), "statistic_name": "mcnemar_b_discordant_candidate_error_ref_correct",
                "discordant_b": r["b_cand_error_ref_ok"], "discordant_c": r["c_cand_ok_ref_error"],
                "n_discordant": r["n_discordant"],
                "effect_cand_minus_ref": float(np.mean(err_a) - np.mean(err_b)),
                "effect_definition": "error_rate(candidate) - error_rate(reference) (normal: predicted anomalous; defective: predicted normal)",
                "p_raw": r["p_raw"],
                "direction": ("more_errors" if r["b_cand_error_ref_ok"] > r["c_cand_ok_ref_error"] else
                              ("fewer_errors" if r["b_cand_error_ref_ok"] < r["c_cand_ok_ref_error"] else "equal")),
            })
    # Holm within family x test x class
    if not rows:
        return []
    df = pd.DataFrame(rows)
    df["p_holm"] = np.nan
    for (txc), grp in df.groupby(["contrast_family", "test", "class"], sort=False):
        df.loc[grp.index, "p_holm"] = holm_adjust(grp["p_raw"].tolist())
    df["n_hypotheses_family"] = df.groupby(["contrast_family", "test", "class"])["p_raw"].transform("count").astype(int)
    df["significant_holm_0.05"] = df["p_holm"] < 0.05
    df["evaluation_label"] = EVAL_LABEL
    return df.to_dict("records")


# ---------------------------------------------------------------------------
# Main analysis
# ---------------------------------------------------------------------------
def main(only_manifest: bool = False) -> int:
    t_all = time.perf_counter()
    cfg = load_config()
    df_test = pd.read_csv(BASE_DIR / cfg["paths"]["split_test"])
    y = df_test["numeric_label"].to_numpy(dtype=int)
    idx_n = np.where(y == 0)[0]
    idx_d = np.where(y == 1)[0]
    n_n, n_d = len(idx_n), len(idx_d)
    rng = np.random.default_rng(SEED)
    bn = rng.integers(0, n_n, size=(R_BOOT, n_n))
    bd = rng.integers(0, n_d, size=(R_BOOT, n_d))
    cond_all = [c["condition_id"] for c in cfg["conditions"]]
    blok2_conds = list(cfg["blok2"]["conditions"])
    eval_label = cfg["evaluation_label"]

    if not only_manifest:
        raw = load_raw_variants()
        print(f"[load] raw variants: {list(raw.keys())}", flush=True)
        assemble_scores(raw, cfg)

        # ---------------- Precompute scores/preds/boot ----------------
        score_of: Dict[Tuple[str, str], np.ndarray] = {}
        pred_of: Dict[Tuple[str, str], np.ndarray] = {}
        tau_of: Dict[str, float] = {}
        boot_of: Dict[Tuple[str, str], Dict[str, np.ndarray]] = {}
        pm_of: Dict[Tuple[str, str], Dict[str, float]] = {}
        meta_of: Dict[str, Dict[str, Any]] = {}
        for vid, z in raw.items():
            tau = float(z["tau"])
            tau_of[vid] = tau
            meta_of[vid] = clean_meta(z)
            meta_of[vid]["_block"] = z["_block"]
            for ci, cid in enumerate([str(c) for c in z["condition_ids"]]):
                s = np.asarray(z["test_scores"][ci], dtype=np.float64)
                score_of[(vid, cid)] = s
                pred_of[(vid, cid)] = s >= tau
                pm_of[(vid, cid)] = point_metrics(s, y, tau)
                boot_of[(vid, cid)] = boot_metrics(s, y, tau, idx_n, idx_d, bn, bd)
        print(f"[boot] precomputed {len(boot_of)} variant-condition bootstrap sets in {time.perf_counter()-t_all:.1f}s", flush=True)

        # ---------------- Blok 1 summary ----------------
        variants1 = list(cfg["blok1"]["variants"])
        rows = []
        for vid in variants1:
            for cid in cond_all:
                pm = pm_of[(vid, cid)]
                bm = boot_of[(vid, cid)]
                row = {"block": "blok1", "variant_id": vid, "condition_id": cid,
                       "family": next(c["family"] for c in cfg["conditions"] if c["condition_id"] == cid),
                       "param": next(float(c["param"]) for c in cfg["conditions"] if c["condition_id"] == cid),
                       "tau": tau_of[vid], "scoring": meta_of[vid].get("scoring", "1nn_L2"),
                       "layers": "layer2|layer3", "K": int(meta_of[vid].get("K", 5000))}
                row.update(pm)
                for k in ("fpr", "fnr", "auroc", "balanced_accuracy"):
                    lo, hi = ci_str(bm[k])
                    row[f"{k}_ci95_low"], row[f"{k}_ci95_high"] = lo, hi
                # deltas vs own reference
                if vid != "M0_baseline_frozen":
                    ref_bm = boot_of[(vid, "reference_1.00")]
                    ref_pm = pm_of[(vid, "reference_1.00")]
                else:
                    ref_bm = bm
                    ref_pm = pm
                for k in ("fpr", "fnr", "auroc", "balanced_accuracy"):
                    d = bm[k] - ref_bm[k]
                    lo, hi = ci_str(d)
                    row[f"delta_{k}_vs_own_ref"] = pm[k] - ref_pm[k]
                    row[f"delta_{k}_vs_own_ref_ci95_low"], row[f"delta_{k}_vs_own_ref_ci95_high"] = lo, hi
                # deltas vs M0 same condition
                m0_bm = boot_of[("M0_baseline_frozen", cid)]
                m0_pm = pm_of[("M0_baseline_frozen", cid)]
                for k in ("fpr", "fnr", "auroc", "balanced_accuracy"):
                    d = bm[k] - m0_bm[k]
                    lo, hi = ci_str(d)
                    row[f"delta_{k}_vs_M0_same_condition"] = pm[k] - m0_pm[k]
                    row[f"delta_{k}_vs_M0_same_condition_ci95_low"], row[f"delta_{k}_vs_M0_same_condition_ci95_high"] = lo, hi
                row["evaluation_label"] = eval_label
                rows.append(row)
        b1 = pd.DataFrame(rows)
        b1.to_csv(TAB_DIR / "exp004_blok1_mitigation_summary.csv", index=False, float_format="%.10g")

        # Blok 1 paired tests
        contrasts: List[Dict[str, Any]] = []
        for vid in ("M1_global_zscore_align", "M2_fg_masked_align", "M3_clahe_controlled"):
            for cid in cond_all:
                if cid == "reference_1.00":
                    continue
                contrasts.append({"contrast_id": f"{vid}__{cid}__vs__{vid}__reference_1.00",
                                  "candidate_variant": vid, "candidate_condition": cid,
                                  "reference_variant": vid, "reference_condition": "reference_1.00"})
        test_rows = build_paired_rows(contrasts, y, "shift_vs_own_ref", tau_of, pred_of, score_of)
        contrasts = []
        for vid in ("M1_global_zscore_align", "M2_fg_masked_align", "M3_clahe_controlled"):
            for cid in cond_all:
                contrasts.append({"contrast_id": f"{vid}__{cid}__vs__M0_baseline_frozen__{cid}",
                                  "candidate_variant": vid, "candidate_condition": cid,
                                  "reference_variant": "M0_baseline_frozen", "reference_condition": cid})
        test_rows += build_paired_rows(contrasts, y, "vs_M0_same_condition", tau_of, pred_of, score_of)
        t1 = pd.DataFrame(test_rows)
        t1.to_csv(TAB_DIR / "exp004_blok1_paired_tests_holm.csv", index=False, float_format="%.10g")
        print(f"[blok1] summary rows={len(b1)} test rows={len(t1)}", flush=True)

        # ---------------- Quality stats ----------------
        qrows = []
        for vid, z in raw.items():
            cids = [str(c) for c in z["condition_ids"]]
            for ci, cid in enumerate(cids):
                qrows.append({
                    "block": z["_block"], "variant_id": vid, "scope": "test", "condition_id": cid,
                    "mean_post_clip_low_frac": float(np.mean(z["post_clip_low"][ci])),
                    "mean_post_clip_high_frac": float(np.mean(z["post_clip_high"][ci])),
                    "mean_pre_frac_zero": float(np.mean(z["pre_frac_zero"][ci])) if "pre_frac_zero" in z else np.nan,
                    "mean_pre_frac_one": float(np.mean(z["pre_frac_one"][ci])) if "pre_frac_one" in z else np.nan,
                    "n_fallback_guard": int(np.sum(z["fallback"][ci])), "frac_fallback_guard": float(np.mean(z["fallback"][ci])),
                    "n_images": int(len(z["post_clip_low"][ci])),
                    "evaluation_label": eval_label,
                })
            qrows.append({
                "block": z["_block"], "variant_id": vid, "scope": "validation", "condition_id": "validation_unshifted",
                "mean_post_clip_low_frac": float(np.mean(z["val_post_clip_low"])),
                "mean_post_clip_high_frac": float(np.mean(z["val_post_clip_high"])),
                "mean_pre_frac_zero": np.nan, "mean_pre_frac_one": np.nan,
                "n_fallback_guard": int(np.sum(z["val_fallback"])), "frac_fallback_guard": float(np.mean(z["val_fallback"])),
                "n_images": int(len(z["val_scores"])), "evaluation_label": eval_label,
            })
        pd.DataFrame(qrows).to_csv(TAB_DIR / "exp004_quality_stats.csv", index=False, float_format="%.10g")

        # ---------------- Tau calibration sensitivity ----------------
        trows = []
        val_rng = np.random.default_rng(SEED)
        val_ids_idx = val_rng.integers(0, 80, size=(R_BOOT, 80))
        for vid in variants1:
            z = raw[vid]
            vs = np.asarray(z["val_scores"], dtype=np.float64)
            assert vs.shape == (80,)
            tau_boot_all = {q: np.percentile(vs[val_ids_idx], q, axis=1) for q in (90.0, 95.0, 97.5, 99.0)}
            for cid in cond_all:
                s = score_of[(vid, cid)]
                sn = s[idx_n]
                for qname, q in (("p90", 90.0), ("p95", 95.0), ("p97.5", 97.5), ("p99", 99.0)):
                    tau = float(np.percentile(vs, q))
                    pm = point_metrics(s, y, tau)
                    tb = tau_boot_all[q]
                    fpr_b = (sn[None, :] >= tb[:, None]).mean(axis=1)
                    lo_t, hi_t = ci_str(tb)
                    lo_f, hi_f = ci_str(fpr_b)
                    trows.append({
                        "variant_id": vid, "condition_id": cid, "tau_policy": qname, "tau_value": tau,
                        "tau_val_boot_ci95_low": lo_t, "tau_val_boot_ci95_high": hi_t,
                        "fpr": pm["fpr"], "fpr_ci95_low_at_val_boot_tau": lo_f, "fpr_ci95_high_at_val_boot_tau": hi_f,
                        "fpr_mean_at_val_boot_tau": float(fpr_b.mean()),
                        "fnr": pm["fnr"], "balanced_accuracy": pm["balanced_accuracy"], "auroc": pm["auroc"],
                        "accuracy": pm["accuracy"], "precision": pm["precision"], "recall": pm["sensitivity_recall"],
                        "specificity": pm["specificity"], "f1": pm["f1"], "tn": pm["tn"], "fp": pm["fp"], "fn": pm["fn"], "tp": pm["tp"],
                        "val_boot_resamples": R_BOOT, "val_boot_seed": SEED,
                        "note": "auroc independent of tau; fpr CI from 2000 validation-normal bootstrap taus applied to test normals",
                        "evaluation_label": eval_label,
                    })
        pd.DataFrame(trows).to_csv(TAB_DIR / "exp004_tau_calibration_sensitivity.csv", index=False, float_format="%.10g")
        print(f"[tau] rows={len(trows)}", flush=True)

        # ---------------- Repeated-capture sensitivity ----------------
        gm = pd.read_csv(cfg["paths"]["repeated_capture_group_membership"])
        test_ids = set(df_test["image_id"].astype(str))
        g_test = gm[gm["split"] == "test"]
        excl_strong = set(g_test[(g_test["graph"] == "strong") & (g_test["train_connected"] == True)]["image_id"].astype(str))  # noqa: E712
        excl_broad = set(g_test[(g_test["graph"] == "broad") & (g_test["train_connected"] == True)]["image_id"].astype(str))  # noqa: E712
        excl_strong &= test_ids
        excl_broad &= test_ids
        imgs = df_test["image_id"].astype(str).to_numpy()
        scen = {
            "S0_full": np.ones(len(imgs), dtype=bool),
            "S3a_strong_exclusion_image": ~np.isin(imgs, list(excl_strong)),
            "S3b_broad_exclusion_image": ~np.isin(imgs, list(excl_broad)),
        }
        srows = []
        for sname, mask in scen.items():
            ys = y[mask]
            idx_sn = np.where(ys == 0)[0]
            idx_sd = np.where(ys == 1)[0]
            rng_s = np.random.default_rng(SEED)
            bn_s = rng_s.integers(0, len(idx_sn), size=(R_BOOT, len(idx_sn)))
            bd_s = rng_s.integers(0, len(idx_sd), size=(R_BOOT, len(idx_sd)))
            for vid in variants1:
                for cid in cond_all:
                    ss = score_of[(vid, cid)][mask]
                    tau = tau_of[vid]
                    pm = point_metrics(ss, ys, tau)
                    bm = boot_metrics(ss, ys, tau, idx_sn, idx_sd, bn_s, bd_s)
                    row = {"scenario": sname, "excluded_from_test": int((~mask).sum()), "n_normal": pm["n_normal"], "n_defective": pm["n_defective"],
                           "variant_id": vid, "condition_id": cid, "tau": tau}
                    row.update(pm)
                    for k in ("fpr", "fnr", "auroc", "balanced_accuracy"):
                        lo, hi = ci_str(bm[k])
                        row[f"{k}_ci95_low"], row[f"{k}_ci95_high"] = lo, hi
                    row["evaluation_label"] = eval_label
                    srows.append(row)
        pd.DataFrame(srows).to_csv(TAB_DIR / "exp004_repeated_capture_sensitivity.csv", index=False, float_format="%.10g")
        print(f"[repeated] rows={len(srows)} | excl strong={len(excl_strong)} broad={len(excl_broad)}", flush=True)

        # ---------------- Blok 2 ablation ----------------
        sel_path = EXP_DIR / "logs" / "blok1_selection.json"
        if not sel_path.exists():
            raise SystemExit("blok1_selection.json missing: run Blok 2 first")
        sel = json.loads(sel_path.read_text(encoding="utf-8"))
        mbest = sel["selected_mbest"]
        specs: List[Dict[str, Any]] = []
        for key, base_def in (("variants_new_banks_under_M0", "M0_baseline_frozen"), ("scoring_only_under_M0", "M0_baseline_frozen"),
                              ("variants_new_banks_under_Mbest", "Mbest"), ("scoring_only_under_Mbest", "Mbest")):
            for s in cfg["blok2"][key]:
                eff = base_def if base_def == "M0_baseline_frozen" else mbest
                specs.append({**s, "base_effective": eff, "kind": "scoring_only" if "scoring_only" in key else "new_bank"})
        arows = []
        acontrasts: List[Dict[str, Any]] = []
        # baseline rows M0 and Mbest on 9 conditions from Blok1
        for vid in ("M0_baseline_frozen", mbest):
            for cid in blok2_conds:
                pm = pm_of[(vid, cid)]
                bm = boot_of[(vid, cid)]
                row = {"role": "baseline", "variant_id": vid, "base_configured": "M0_baseline_frozen" if vid.startswith("M0") else "Mbest",
                       "base_mitigation_effective": vid, "layers": "layer2|layer3", "feature_dim": 1536, "scoring": "1nn_L2", "b": 1, "K": 5000,
                       "kind": "reference_baseline", "condition_id": cid, "tau": tau_of[vid]}
                row.update(pm)
                for k in ("fpr", "fnr", "auroc", "balanced_accuracy"):
                    lo, hi = ci_str(bm[k])
                    row[f"{k}_ci95_low"], row[f"{k}_ci95_high"] = lo, hi
                for k in ("fpr", "fnr", "auroc", "balanced_accuracy"):
                    row[f"delta_{k}_vs_own_baseline"] = 0.0
                    row[f"delta_{k}_vs_own_baseline_ci95_low"] = 0.0
                    row[f"delta_{k}_vs_own_baseline_ci95_high"] = 0.0
                m0_bm = boot_of[("M0_baseline_frozen", cid)]
                m0_pm = pm_of[("M0_baseline_frozen", cid)]
                for k in ("fpr", "fnr", "auroc", "balanced_accuracy"):
                    d = bm[k] - m0_bm[k]
                    lo, hi = ci_str(d)
                    row[f"delta_{k}_vs_M0_same_condition"] = pm[k] - m0_pm[k]
                    row[f"delta_{k}_vs_M0_same_condition_ci95_low"] = lo
                    row[f"delta_{k}_vs_M0_same_condition_ci95_high"] = hi
                row["evaluation_label"] = eval_label
                arows.append(row)
        for spec in specs:
            vid = spec["variant_id"]
            if vid not in raw:
                print(f"[blok2][partial] missing raw for {vid}; skipped", flush=True)
                continue
            z = raw[vid]
            for cid in blok2_conds:
                pm = pm_of[(vid, cid)]
                bm = boot_of[(vid, cid)]
                base_vid = spec["base_effective"]
                base_bm = boot_of[(base_vid, cid)]
                base_pm = pm_of[(base_vid, cid)]
                row = {"role": "ablation", "variant_id": vid, "base_configured": spec["base"], "base_mitigation_effective": base_vid,
                       "layers": "|".join(str(x) for x in np.atleast_1d(z["layers"])), "feature_dim": int(z["feature_dim"]),
                       "scoring": sf(z["scoring"]), "b": int(z["b"]), "K": int(z["K"]), "kind": spec["kind"], "condition_id": cid,
                       "tau": tau_of[vid]}
                row.update(pm)
                for k in ("fpr", "fnr", "auroc", "balanced_accuracy"):
                    lo, hi = ci_str(bm[k])
                    row[f"{k}_ci95_low"], row[f"{k}_ci95_high"] = lo, hi
                    d = bm[k] - base_bm[k]
                    lo, hi = ci_str(d)
                    row[f"delta_{k}_vs_own_baseline"] = pm[k] - base_pm[k]
                    row[f"delta_{k}_vs_own_baseline_ci95_low"] = lo
                    row[f"delta_{k}_vs_own_baseline_ci95_high"] = hi
                # delta vs M0 same condition
                m0_bm = boot_of[("M0_baseline_frozen", cid)]
                m0_pm = pm_of[("M0_baseline_frozen", cid)]
                for k in ("fpr", "fnr", "auroc", "balanced_accuracy"):
                    d = bm[k] - m0_bm[k]
                    lo, hi = ci_str(d)
                    row[f"delta_{k}_vs_M0_same_condition"] = pm[k] - m0_pm[k]
                    row[f"delta_{k}_vs_M0_same_condition_ci95_low"] = lo
                    row[f"delta_{k}_vs_M0_same_condition_ci95_high"] = hi
                row["evaluation_label"] = eval_label
                arows.append(row)
                acontrasts.append({"contrast_id": f"{vid}__{cid}__vs__{base_vid}__{cid}",
                                   "candidate_variant": vid, "candidate_condition": cid,
                                   "reference_variant": base_vid, "reference_condition": cid})
        ab2 = pd.DataFrame(arows)
        ab2.to_csv(TAB_DIR / "exp004_blok2_ablation_summary.csv", index=False, float_format="%.10g")
        abl_rows = build_paired_rows(acontrasts, y, "ablation_vs_own_baseline", tau_of, pred_of, score_of)
        if abl_rows:
            at2 = pd.DataFrame(abl_rows)
            at2.to_csv(TAB_DIR / "exp004_blok2_ablation_deltas_holm.csv", index=False, float_format="%.10g")
        else:
            print("[blok2][partial] no ablation contrasts yet; holm table skipped", flush=True)
        print(f"[blok2] summary rows={len(ab2)} tests={len(abl_rows)}", flush=True)

        # ---------------- Compact per-condition aggregates for figures ----------------
        agg = {}
        for tag, df in (("blok1", b1), ("blok2", ab2)):
            for vid, g in df.groupby("variant_id", sort=False):
                agg[vid] = {
                    "block": tag, "role": str(g["role"].iloc[0]) if "role" in g.columns else "mitigation",
                    "mean_fpr": float(g["fpr"].mean()), "max_fpr": float(g["fpr"].max()),
                    "mean_fnr": float(g["fnr"].mean()), "max_fnr": float(g["fnr"].max()),
                    "mean_auroc": float(g["auroc"].mean()), "min_auroc": float(g["auroc"].min()),
                    "mean_ba": float(g["balanced_accuracy"].mean()),
                    "fpr_reference": float(g.loc[g["condition_id"] == "reference_1.00", "fpr"].iloc[0]) if (g["condition_id"] == "reference_1.00").any() else None,
                    "auroc_reference": float(g.loc[g["condition_id"] == "reference_1.00", "auroc"].iloc[0]) if (g["condition_id"] == "reference_1.00").any() else None,
                }
        (EXP_DIR / "analysis").mkdir(exist_ok=True)
        (EXP_DIR / "analysis" / "aggregate_by_variant.json").write_text(json.dumps({"mbest": mbest, "aggregates": agg, "generated_utc": now_utc()}, indent=2), encoding="utf-8")

        # ---------------- Figures ----------------
        make_figures(raw, cfg, b1, ab2, mbest)
        print(f"[figures] done", flush=True)

    # ---------------- Manifest + immutability audit ----------------
    rc = build_manifest(cfg)
    print(f"[analysis] total {time.perf_counter()-t_all:.1f}s", flush=True)
    return rc


def make_figures(raw: Dict[str, Dict[str, Any]], cfg: dict, b1: pd.DataFrame, ab2: pd.DataFrame, mbest: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9, "legend.fontsize": 8,
                         "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.grid": True, "grid.alpha": 0.3,
                         "figure.dpi": 100, "savefig.dpi": 300})
    conds = [c["condition_id"] for c in cfg["conditions"]]
    short = [c.replace("brightness_", "b").replace("gamma_", "g").replace("contrast_", "c").replace("reference_1.00", "ref") for c in conds]
    colors = {"M0_baseline_frozen": "#444444", "M1_global_zscore_align": "#1f77b4", "M2_fg_masked_align": "#2ca02c", "M3_clahe_controlled": "#d62728"}
    labels = {"M0_baseline_frozen": "M0 baseline beku (EXP001)", "M1_global_zscore_align": "M1 global z-score align",
              "M2_fg_masked_align": "M2 foreground-masked align", "M3_clahe_controlled": "M3 CLAHE terkontrol"}
    markers = {"M0_baseline_frozen": "o", "M1_global_zscore_align": "s", "M2_fg_masked_align": "^", "M3_clahe_controlled": "D"}
    variants1 = list(cfg["blok1"]["variants"])

    # Fig 1: FPR and AUROC across 15 conditions
    fig, axes = plt.subplots(2, 1, figsize=(11.5, 7.2), sharex=True)
    x = np.arange(len(conds))
    for vid in variants1:
        g = b1[b1["variant_id"] == vid].set_index("condition_id").loc[conds]
        axes[0].plot(x, g["fpr"] * 100, marker=markers[vid], color=colors[vid], label=labels[vid], linewidth=1.6, markersize=5)
        axes[0].fill_between(x, g["fpr_ci95_low"] * 100, g["fpr_ci95_high"] * 100, color=colors[vid], alpha=0.12, linewidth=0)
        axes[1].plot(x, g["auroc"], marker=markers[vid], color=colors[vid], label=labels[vid], linewidth=1.6, markersize=5)
        axes[1].fill_between(x, g["auroc_ci95_low"], g["auroc_ci95_high"], color=colors[vid], alpha=0.12, linewidth=0)
    axes[0].set_ylabel("FPR pada kelas normal (%)")
    axes[1].set_ylabel("AUROC")
    axes[0].set_title("Blok 1 - FPR (atas) dan AUROC (bawah) lintas 15 kondisi iluminasi\nEvaluasi Diagnostik-Eksploratori pada Previously Exposed Test Set (CI 95% bootstrap 2.000, pita)")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(short)
    axes[1].set_xlabel("Kondisi iluminasi digital (identik EXP003)")
    axes[0].legend(loc="upper center", ncol=4, framealpha=0.9, fontsize=7.5)
    axes[0].set_ylim(0, 122)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(FIG_DIR / f"fig1_blok1_fpr_auroc_15conditions.{ext}", bbox_inches="tight")
    plt.close(fig)

    # Fig 2: Blok 2 ablation trade-off
    abl = ab2[ab2["role"] == "ablation"].copy()
    base = ab2[ab2["role"] == "baseline"].copy()
    summary = []
    for vid, g in abl.groupby("variant_id", sort=False):
        r0 = g.iloc[0]
        summary.append({"variant_id": vid, "label": f"{vid.split('_',1)[1]} [{vid.split('_',1)[0]}]",
                        "base": "M0" if r0["base_mitigation_effective"] == "M0_baseline_frozen" else "Mbest",
                        "mean_fpr": g["fpr"].mean(), "max_fpr": g["fpr"].max(), "mean_auroc": g["auroc"].mean(),
                        "min_auroc": g["auroc"].min(), "mean_ba": g["balanced_accuracy"].mean(),
                        "fpr_ref": float(g.loc[g["condition_id"] == "reference_1.00", "fpr"].iloc[0]),
                        "auroc_ref": float(g.loc[g["condition_id"] == "reference_1.00", "auroc"].iloc[0])})
    for vid, g in base.groupby("variant_id", sort=False):
        summary.append({"variant_id": vid, "label": f"BASELINE {vid.split('_')[0]} [{'M0' if vid.startswith('M0') else 'Mbest'}]",
                        "base": "M0" if vid.startswith("M0") else "Mbest",
                        "mean_fpr": g["fpr"].mean(), "max_fpr": g["fpr"].max(), "mean_auroc": g["auroc"].mean(),
                        "min_auroc": g["auroc"].min(), "mean_ba": g["balanced_accuracy"].mean(),
                        "fpr_ref": float(g.loc[g["condition_id"] == "reference_1.00", "fpr"].iloc[0]),
                        "auroc_ref": float(g.loc[g["condition_id"] == "reference_1.00", "auroc"].iloc[0])})
    dfs = pd.DataFrame(summary)
    dfs.to_csv(TAB_DIR / "exp004_blok2_aggregate_by_variant.csv", index=False, float_format="%.10g")
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.6), gridspec_kw={"width_ratios": [1.05, 1.25]})
    ax = axes[0]
    for _, r in dfs.iterrows():
        col = "#1f77b4" if r["base"] == "M0" else "#d62728"
        mk = "o" if r["variant_id"].startswith("M0") or r["variant_id"].startswith("B") or r["variant_id"].startswith("A") else "s"
        filled = r["variant_id"] in ("M0_baseline_frozen", mbest)
        ax.scatter(r["mean_fpr"] * 100, r["mean_auroc"], s=95 if filled else 60, facecolor=col if filled else "white",
                   edgecolor=col, marker="o" if r["base"] == "M0" else "^", linewidths=1.5, zorder=3)
        ax.annotate(r["variant_id"].replace("_M0_", "_").replace("_Mbest_", "_"), (r["mean_fpr"] * 100, r["mean_auroc"]),
                    textcoords="offset points", xytext=(5, 4), fontsize=7)
    ax.set_xlabel("Rata-rata FPR lintas 9 kondisi (%)")
    ax.set_ylabel("Rata-rata AUROC lintas 9 kondisi")
    ax.set_title("Blok 2 - Trade-off FPR vs AUROC\n(biru = basis M0, merah = basis Mbest; isi = baseline)")
    ax = axes[1]
    dfs_s = dfs.sort_values("mean_fpr")
    ypos = np.arange(len(dfs_s))
    ax.barh(ypos, dfs_s["mean_fpr"] * 100, color=["#1f77b4" if b == "M0" else "#d62728" for b in dfs_s["base"]], alpha=0.85)
    ax.set_yticks(ypos)
    ax.set_yticklabels(dfs_s["variant_id"], fontsize=7)
    ax.set_xlabel("Rata-rata FPR lintas 9 kondisi (%)")
    ax.set_title("Blok 2 - Rata-rata FPR per varian ablation\n(9 kondisi representatif terkunci)")
    ax.invert_yaxis()
    fig.suptitle("Blok 2 Ablation PatchCore - Evaluasi Diagnostik-Eksploratori pada Previously Exposed Test Set", fontsize=10)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(FIG_DIR / f"fig2_blok2_ablation_tradeoff.{ext}", bbox_inches="tight")
    plt.close(fig)

    # Fig 3: Blok 3 latency & VRAM
    b3_path = TAB_DIR / "exp004_blok3_latency_vram_benchmark.csv"
    if b3_path.exists():
        b3 = pd.read_csv(b3_path)
        ok = b3[b3["status"] == "ok"] if "status" in b3.columns else b3
        if len(ok) == 0:
            return
        fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.2))
        mits = list(cfg["blok3"]["mitigations"])
        mcols = dict(zip(mits, ["#444444", "#1f77b4", "#2ca02c", "#d62728"]))
        mlab = {"M0_baseline_frozen": "M0", "M1_global_zscore_align": "M1 global", "M2_fg_masked_align": "M2 fg-mask", "M3_clahe_controlled": "M3 CLAHE"}
        # (a) sequential K=5000
        ax = axes[0, 0]
        for mit in mits:
            g = ok[(ok["mitigation_variant"] == mit) & (ok["K"] == 5000) & (ok["mode"] == "sequential_batch1")].sort_values("N_roi")
            if len(g):
                ax.plot(g["N_roi"], g["total_median_ms"], marker="o", color=mcols[mit], label=mlab[mit])
                ax.fill_between(g["N_roi"], g["total_median_ms"] - g["total_std_ms"], g["total_median_ms"] + g["total_std_ms"], color=mcols[mit], alpha=0.12, linewidth=0)
        ax.set_title("(a) Latensi total sequential batch=1 x N, K=5000")
        ax.set_xlabel("N citra/RoI (batch=1 dipanggil N kali)")
        ax.set_ylabel("Latensi total median (ms)")
        ax.set_xticks(sorted(ok["N_roi"].unique()))
        ax.legend()
        # (b) batched K=5000
        ax = axes[0, 1]
        for mit in mits:
            g = ok[(ok["mitigation_variant"] == mit) & (ok["K"] == 5000) & (ok["mode"] == "batched")].sort_values("N_roi")
            if len(g):
                ax.plot(g["N_roi"], g["total_median_ms"], marker="o", color=mcols[mit], label=mlab[mit])
                ax.fill_between(g["N_roi"], g["total_median_ms"] - g["total_std_ms"], g["total_median_ms"] + g["total_std_ms"], color=mcols[mit], alpha=0.12, linewidth=0)
        ax.set_title("(b) Latensi total batched batch=N, K=5000")
        ax.set_xlabel("N citra/RoI (satu panggilan batch=N)")
        ax.set_ylabel("Latensi total median (ms)")
        ax.set_xticks(sorted(ok["N_roi"].unique()))
        ax.legend()
        # (c) latency breakdown M0 batched by K at N=10
        ax = axes[1, 0]
        g = ok[(ok["mitigation_variant"] == "M0_baseline_frozen") & (ok["mode"] == "batched") & (ok["N_roi"] == 10)].sort_values("K")
        if len(g):
            xx = np.arange(len(g))
            w = 0.26
            ax.bar(xx - w, g["preprocess_median_ms"] + g["h2d_median_ms"], width=w, label="preprocess + H2D", color="#9467bd")
            ax.bar(xx, g["backbone_median_ms"], width=w, label="backbone (GPU)", color="#1f77b4")
            ax.bar(xx + w, g["cdist_median_ms"], width=w, label="cdist 1-NN L2 (GPU)", color="#ff7f0e")
            ax.set_xticks(xx)
            ax.set_xticklabels([f"K={int(k)}" for k in g["K"]])
            ax.set_ylabel("Median (ms), batched N=10")
            ax.set_title("(c) Dekomposisi latensi M0, batched N=10 per K")
            ax.legend()
        # (d) throughput vs N (M0..M3, K=5000, sequential solid/batched dashed)
        ax = axes[1, 1]
        for mit in mits:
            gs = ok[(ok["mitigation_variant"] == mit) & (ok["K"] == 5000) & (ok["mode"] == "sequential_batch1")].sort_values("N_roi")
            gb = ok[(ok["mitigation_variant"] == mit) & (ok["K"] == 5000) & (ok["mode"] == "batched")].sort_values("N_roi")
            if len(gs):
                ax.plot(gs["N_roi"], gs["throughput_roi_per_s_median"], marker="o", color=mcols[mit], linestyle="-", label=f"{mlab[mit]} seq")
            if len(gb):
                ax.plot(gb["N_roi"], gb["throughput_roi_per_s_median"], marker="s", color=mcols[mit], linestyle="--", label=f"{mlab[mit]} batch")
        ax.set_title("(d) Throughput RoI/s vs N (K=5000)")
        ax.set_xlabel("N citra/RoI")
        ax.set_ylabel("RoI/detik (median)")
        ax.set_xticks(sorted(ok["N_roi"].unique()))
        ax.legend(ncol=2, fontsize=6.5)
        fig.suptitle("Blok 3 - Benchmark komputasi tahap-2 (PatchCore RoI) terisolasi; BUKAN akurasi deteksi multi-objek YOLO\nRTX 3050 6GB Laptop, 20 warmup + 50 iterasi terukur, torch.cuda.synchronize()", fontsize=10)
        fig.tight_layout()
        for ext in ("png", "svg"):
            fig.savefig(FIG_DIR / f"fig3_blok3_latency_vram_profile.{ext}", bbox_inches="tight")
        plt.close(fig)

        # Fig 3b: VRAM profile
        fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8))
        ax = axes[0]
        for K in sorted(ok["K"].unique()):
            g = ok[(ok["mitigation_variant"] == "M0_baseline_frozen") & (ok["K"] == K) & (ok["mode"] == "batched")].sort_values("N_roi")
            if len(g):
                ax.plot(g["N_roi"], g["peak_vram_allocated_mib"], marker="o", label=f"peak allocated K={K}")
                ax.plot(g["N_roi"], g["peak_vram_reserved_mib"], marker="x", linestyle="--", label=f"peak reserved K={K}")
        ax.axhline(4096, color="red", linestyle=":", label="ambang aman 4096 MiB")
        ax.set_xlabel("N citra/RoI (mode batched, M0)")
        ax.set_ylabel("VRAM puncak (MiB)")
        ax.set_title("(a) Profil VRAM puncak vs N dan K")
        ax.set_xticks(sorted(ok["N_roi"].unique()))
        ax.legend(fontsize=7)
        ax = axes[1]
        pk = ok.groupby("mitigation_variant")["peak_vram_reserved_mib"].max().reindex(mits)
        pk_a = ok.groupby("mitigation_variant")["peak_vram_allocated_mib"].max().reindex(mits)
        xx = np.arange(len(mits))
        ax.bar(xx - 0.18, pk_a.values, width=0.36, label="max peak allocated", color="#1f77b4")
        ax.bar(xx + 0.18, pk.values, width=0.36, label="max peak reserved", color="#ff7f0e")
        ax.axhline(4096, color="red", linestyle=":", label="ambang aman 4096 MiB")
        ax.set_xticks(xx)
        ax.set_xticklabels([mlab[m] for m in mits])
        ax.set_ylabel("VRAM puncak (MiB)")
        ax.set_title("(b) VRAM puncak maksimum per mitigasi (semua K, N, mode)")
        ax.legend(fontsize=7)
        fig.suptitle("Blok 3 - Profil VRAM benchmark PatchCore RoI terisolasi (RTX 3050 6GB Laptop)", fontsize=10)
        fig.tight_layout()
        for ext in ("png", "svg"):
            fig.savefig(FIG_DIR / f"fig3b_blok3_vram_profile.{ext}", bbox_inches="tight")
        plt.close(fig)

    # Fig 4: tau sensitivity FPR (M0-M3) at p90/p95/p97.5/p99 per condition (heatmap-like lines)
    tau_path = TAB_DIR / "exp004_tau_calibration_sensitivity.csv"
    if tau_path.exists():
        ts = pd.read_csv(tau_path)
        fig, axes = plt.subplots(1, 4, figsize=(16, 4.3), sharey=True)
        for ax, vid in zip(axes, variants1):
            g = ts[ts["variant_id"] == vid]
            for pol, ls, col in (("p90", ":", "#ff7f0e"), ("p95", "-", "#1f77b4"), ("p97.5", "--", "#2ca02c"), ("p99", "-.", "#d62728")):
                gg = g[g["tau_policy"] == pol].set_index("condition_id").loc[conds]
                ax.plot(np.arange(len(conds)), gg["fpr"] * 100, linestyle=ls, color=col, label=pol, linewidth=1.3)
                if pol == "p95":
                    ax.fill_between(np.arange(len(conds)), gg["fpr_ci95_low_at_val_boot_tau"] * 100, gg["fpr_ci95_high_at_val_boot_tau"] * 100, color=col, alpha=0.12, linewidth=0)
            ax.set_title(vid.split("_", 1)[0] + " - " + vid.split("_", 1)[1].replace("_", " "))
            ax.set_xticks(np.arange(len(conds)))
            ax.set_xticklabels(short, rotation=90, fontsize=7)
            ax.set_ylim(bottom=0)
            ax.legend(fontsize=7)
        axes[0].set_ylabel("FPR kelas normal (%)")
        fig.suptitle("Sensitivitas kalibrasi tau (p90/p95/p97.5/p99 skor validasi) - Evaluasi Diagnostik-Eksploratori pada Previously Exposed Test Set", fontsize=10)
        fig.tight_layout()
        for ext in ("png", "svg"):
            fig.savefig(FIG_DIR / f"fig4_tau_calibration_sensitivity.{ext}", bbox_inches="tight")
        plt.close(fig)

    # Fig 5: repeated capture sensitivity
    rep_path = TAB_DIR / "exp004_repeated_capture_sensitivity.csv"
    if rep_path.exists():
        rp = pd.read_csv(rep_path)
        # average FPR and AUROC over 15 conditions per scenario x variant
        agg = rp.groupby(["scenario", "variant_id"], sort=False).agg(mean_fpr=("fpr", "mean"), mean_auroc=("auroc", "mean")).reset_index()
        scen_order = ["S0_full", "S3a_strong_exclusion_image", "S3b_broad_exclusion_image"]
        fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
        xx = np.arange(len(scen_order))
        w = 0.19
        for j, vid in enumerate(variants1):
            g = agg[agg["variant_id"] == vid].set_index("scenario").loc[scen_order]
            axes[0].bar(xx + (j - 1.5) * w, g["mean_fpr"] * 100, width=w, color=colors[vid], label=labels[vid])
            axes[1].bar(xx + (j - 1.5) * w, g["mean_auroc"], width=w, color=colors[vid], label=labels[vid])
        axes[0].set_xticks(xx); axes[0].set_xticklabels(["S0 full\n(89N/781D)", "S3a strong excl.\n(74N/781D)", "S3b broad excl.\n(25N/746D)"], fontsize=8)
        axes[0].set_ylabel("Rata-rata FPR lintas 15 kondisi (%)")
        axes[0].set_title("Sensitivitas repeated capture - rata-rata FPR")
        axes[1].set_xticks(xx); axes[1].set_xticklabels(["S0 full", "S3a strong excl.", "S3b broad excl."], fontsize=8)
        axes[1].set_ylabel("Rata-rata AUROC lintas 15 kondisi")
        axes[1].set_title("Sensitivitas repeated capture - rata-rata AUROC")
        axes[1].set_ylim(min(0.95, float(agg["mean_auroc"].min()) - 0.002), 1.0)
        axes[0].legend(fontsize=7)
        fig.suptitle("Sensitivitas repeated capture (grup train-connected dikecualikan dari test) - Diagnostik-Eksploratori", fontsize=10)
        fig.tight_layout()
        for ext in ("png", "svg"):
            fig.savefig(FIG_DIR / f"fig5_repeated_capture_sensitivity.{ext}", bbox_inches="tight")
        plt.close(fig)


def build_manifest(cfg: dict) -> int:
    before = json.loads((MAN_DIR / "INPUT_HASHES_BEFORE.json").read_text(encoding="utf-8"))
    root = Path(r"F:\SkripsiIndo")
    changed = []
    missing = []
    for rel, h in before["sha256"].items():
        p = root / rel
        if not p.exists():
            missing.append(rel)
            continue
        if sha256_file(p) != h:
            changed.append(rel)
    git = subprocess.run(["git", "status", "--porcelain"], cwd=str(root), capture_output=True, text=True)
    after_lines = git.stdout.splitlines()
    before_lines = before.get("git_status_porcelain", [])
    added = [l for l in after_lines if l not in before_lines]
    removed = [l for l in before_lines if l not in after_lines]
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(root), capture_output=True, text=True).stdout.strip()
    # protected-path allowed additions: only our scripts/exp004 and output directory
    def allowed(line: str) -> bool:
        s = line[3:].strip().strip('"').replace("\\", "/")
        return ("casting_product_anomaly_detection/scripts/exp004" in s) or ("casting_product_anomaly_detection/experiments/005_exp004_mitigation_calibration_ablation_2026-12-18_v1" in s)
    disallowed_added = [l for l in added if not allowed(l)]
    audit = {
        "audit_utc": now_utc(), "n_input_files_hashed_before": len(before["sha256"]),
        "n_changed_after": len(changed), "changed_files": changed, "missing_files": missing,
        "exp001_checkpoint_unchanged": "casting_product_anomaly_detection\\experiments\\001_patchcore_baseline\\checkpoints\\patchcore_model.pt" not in changed and "casting_product_anomaly_detection\\experiments\\001_patchcore_baseline\\checkpoints\\patchcore_model.pt" not in missing,
        "splits_unchanged": all(("data\\splits\\" + f) not in [c.replace("/", "\\") for c in changed + missing] for f in ("train.csv", "validation.csv", "test.csv")),
        "git_head_before": before.get("git_head"), "git_head_after": head, "git_head_unchanged": head == before.get("git_head"),
        "git_status_new_lines": added, "git_status_removed_lines": removed,
        "git_status_new_lines_outside_exp004": disallowed_added,
        "status": "PASS" if (len(changed) == 0 and len(missing) == 0 and len(disallowed_added) == 0 and head == before.get("git_head")) else "FAIL",
    }
    (MAN_DIR / "INPUT_IMMUTABILITY_AUDIT.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")

    # smoke status
    smoke = {}
    sp = EXP_DIR / "logs" / "smoke_test_exp004.json"
    if sp.exists():
        s = json.loads(sp.read_text(encoding="utf-8"))
        smoke = {"status": s.get("status"), "checks": s.get("checks")}

    # required artifacts
    required = [
        "protocol/EXP004_PROTOCOL_v1.md", "configs/config_exp004.yaml", "manifests/environment_manifest.json",
        "logs/smoke_test_exp004.json", "scores/val_scores_float64.npz", "scores/exp004_test_scores.csv",
        "scores/exp004_test_scores.npz",
        "tables/exp004_blok1_mitigation_summary.csv", "tables/exp004_blok1_paired_tests_holm.csv",
        "tables/exp004_tau_calibration_sensitivity.csv", "tables/exp004_repeated_capture_sensitivity.csv",
        "tables/exp004_blok2_ablation_summary.csv", "tables/exp004_blok3_latency_vram_benchmark.csv",
        "figures/fig1_blok1_fpr_auroc_15conditions.png", "figures/fig1_blok1_fpr_auroc_15conditions.svg",
        "figures/fig2_blok2_ablation_tradeoff.png", "figures/fig2_blok2_ablation_tradeoff.svg",
        "figures/fig3_blok3_latency_vram_profile.png", "figures/fig3_blok3_latency_vram_profile.svg",
        "EXP004_REPORT_ID.md",
    ]
    req_status = {}
    for r in required:
        p = EXP_DIR / r
        req_status[r] = {"exists": p.exists() and p.stat().st_size > 0, "bytes": p.stat().st_size if p.exists() else 0}
    # NaN/Inf audit of main tables
    main_tables = [
        "tables/exp004_blok1_mitigation_summary.csv", "tables/exp004_blok1_paired_tests_holm.csv",
        "tables/exp004_tau_calibration_sensitivity.csv", "tables/exp004_repeated_capture_sensitivity.csv",
        "tables/exp004_blok2_ablation_summary.csv", "tables/exp004_blok3_latency_vram_benchmark.csv",
    ]
    nan_audit = {}
    for t in main_tables:
        p = EXP_DIR / t
        if not p.exists():
            nan_audit[t] = {"exists": False}
            continue
        df = pd.read_csv(p)
        num = df.select_dtypes(include=[np.number])
        bad = {c: int((~np.isfinite(num[c].to_numpy(dtype=float))).sum()) for c in num.columns}
        bad = {k: v for k, v in bad.items() if v > 0}
        nan_audit[t] = {"exists": True, "rows": int(len(df)), "columns": int(len(df.columns)),
                        "nonfinite_by_column": bad, "ok": len(bad) == 0 and len(df) > 0}
    ck = sorted(p.name for p in (EXP_DIR / "checkpoints").glob("*.pt"))
    abl_raw = sorted(p.name for p in (EXP_DIR / "scores" / "raw").glob("blok2_*.npz"))
    blok1_raw = sorted(p.name for p in (EXP_DIR / "scores" / "raw").glob("blok1_*.npz"))
    files = {}
    for p in sorted(EXP_DIR.rglob("*")):
        if not p.is_file():
            continue
        rel = str(p.relative_to(EXP_DIR)).replace("\\", "/")
        if rel == "manifests/SHA256_MANIFEST.json" or rel.endswith(".tmp"):
            continue
        files[rel] = {"sha256": sha256_file(p), "bytes": p.stat().st_size}
    manifest = {
        "experiment_id": cfg["experiment_id"], "generated_utc": now_utc(),
        "evaluation_label": cfg["evaluation_label"],
        "n_files": len(files), "total_bytes": int(sum(v["bytes"] for v in files.values())),
        "files": files,
        "required_artifacts_status": req_status,
        "all_required_present": bool(all(v["exists"] for v in req_status.values())),
        "blok1_raw_files": blok1_raw,
        "ablation_raw_files": abl_raw,
        "ablation_variants_found": len(abl_raw),
        "ablation_variants_expected": 10,
        "all_ablation_variants_present": len(abl_raw) == 10 and len(blok1_raw) == 4,
        "main_tables_finite_audit": nan_audit,
        "all_main_tables_finite": bool(all(v.get("ok", False) for v in nan_audit.values())),
        "checkpoints": ck,
        "smoke_test": smoke,
        "input_immutability_audit": audit,
    }
    (MAN_DIR / "SHA256_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"[manifest] files={len(files)} required_all={manifest['all_required_present']} finite_all={manifest['all_main_tables_finite']} immutability={audit['status']}", flush=True)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only-manifest", action="store_true")
    args = ap.parse_args()
    raise SystemExit(main(only_manifest=args.only_manifest))
