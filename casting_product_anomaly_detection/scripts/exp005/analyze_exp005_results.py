"""EXP005 Blok C: Statistical analysis, bootstrap CIs, McNemar/Wilcoxon + Holm,
anchor-hit diagnostics, tau/repeated-capture/seed sensitivity, figures (PNG+SVG),
input immutability audit, and SHA-256 manifest.

Usage:
  python analyze_exp005_results.py [--only-manifest]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp005_core import (  # noqa: E402
    BASE_DIR, EVAL_LABEL, EXP_DIR, ensure_dirs, load_config, now_utc,
    run_immutability_audit, sha256_file,
)

RAW_DIR = EXP_DIR / "scores" / "raw"
TAB_DIR = EXP_DIR / "tables"
FIG_DIR = EXP_DIR / "figures"
MAN_DIR = EXP_DIR / "manifests"
SCORE_DIR = EXP_DIR / "scores"

R_BOOT = 2000
SEED = 42


# ---------------------------------------------------------------------------
# Fast exact metrics + paired stratified bootstrap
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
    sn_med = float(np.median(sn)) if pos.any() else np.nan
    sd_med = float(np.median(sd)) if neg.any() else np.nan
    sn_iqr = float(np.percentile(sn, 75) - np.percentile(sn, 25)) if pos.any() else np.nan
    sd_iqr = float(np.percentile(sd, 75) - np.percentile(sd, 25)) if neg.any() else np.nan
    return {
        "n_normal": n_n, "n_defective": n_d,
        "tn": tn, "fp": fp, "fn": fn, "tp": tp,
        "fpr": fp / n_n if n_n else np.nan,
        "fnr": fn / n_d if n_d else np.nan,
        "sensitivity_recall": sens, "specificity": spec, "precision": prec,
        "accuracy": acc, "f1": f1, "balanced_accuracy": 0.5 * (sens + spec),
        "auroc": roc_auc_single(s, y), "ap": average_precision_single(s, y),
        "score_normal_mean": float(np.mean(sn)) if pos.any() else np.nan,
        "score_normal_median": sn_med, "score_normal_iqr": sn_iqr,
        "score_defective_mean": float(np.mean(sd)) if neg.any() else np.nan,
        "score_defective_median": sd_med, "score_defective_iqr": sd_iqr,
        "separation_margin": sd_med - sn_med,
    }


def roc_auc_rows(scores: np.ndarray, n_pos: int) -> np.ndarray:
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


def boot_auroc_only(s: np.ndarray, idx_n: np.ndarray, idx_d: np.ndarray, bn: np.ndarray, bd: np.ndarray) -> np.ndarray:
    comb = np.concatenate([s[idx_d][bd], s[idx_n][bn]], axis=1)
    return roc_auc_rows(comb, n_pos=len(idx_d))


def boot_threshold_metrics(
    s: np.ndarray, tau: float, idx_n: np.ndarray, idx_d: np.ndarray,
    bn: np.ndarray, bd: np.ndarray, auroc_boot: np.ndarray,
) -> Dict[str, np.ndarray]:
    pn = s[idx_n][bn] >= tau
    pd_arr = s[idx_d][bd] >= tau
    fpr = pn.mean(axis=1)
    fnr = (~pd_arr).mean(axis=1)
    spec = 1.0 - fpr
    recall = 1.0 - fnr
    ba = 0.5 * (recall + spec)
    return {"fpr": fpr, "fnr": fnr, "auroc": auroc_boot, "balanced_accuracy": ba}


def ci95(arr: np.ndarray) -> Tuple[float, float]:
    lo, hi = np.percentile(arr, [2.5, 97.5])
    return float(lo), float(hi)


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


# ---------------------------------------------------------------------------
# Load raw NPZs
# ---------------------------------------------------------------------------
def load_all_raw() -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    refs: Dict[str, Dict[str, Any]] = {}
    adapted: Dict[str, Dict[str, Any]] = {}
    for p in sorted(RAW_DIR.glob("*.npz")):
        z = np.load(p, allow_pickle=True)
        d = {k: z[k] for k in z.files}
        if p.name.startswith("REF_"):
            vid = str(z["variant_id"])
            refs[vid] = d
        else:
            bid = str(z["bank_id"])
            adapted[bid] = d
    return refs, adapted


def build_paired_rows(contrasts: List[Dict[str, Any]], y: np.ndarray) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    # Deduplicate Wilcoxon by (contrast_family, eval_role, candidate_id, candidate_cond, reference_id, reference_cond)
    seen_wilcox = set()
    for c in contrasts:
        sc_a = c["cand_scores"]
        sc_b = c["ref_scores"]
        pr_a = c["cand_pred"]
        pr_b = c["ref_pred"]
        wkey = (c["contrast_family"], c["eval_role"], c["candidate_id"], c["candidate_condition"], c["reference_id"], c["reference_condition"])
        if wkey not in seen_wilcox:
            seen_wilcox.add(wkey)
            for cls in ("normal", "defective"):
                m = y == 0 if cls == "normal" else y == 1
                sa, sb = sc_a[m], sc_b[m]
                diff = sa - sb
                stat, p = wilcoxon_test(sa, sb)
                b_cnt = int(np.sum(diff > 0))
                ccnt = int(np.sum(diff < 0))
                rows.append({
                    "contrast_family": c["contrast_family"],
                    "eval_role": c["eval_role"],
                    "tau_mode": "score_only",
                    "contrast_id": c["contrast_id"],
                    "candidate_id": c["candidate_id"],
                    "candidate_condition": c["candidate_condition"],
                    "reference_id": c["reference_id"],
                    "reference_condition": c["reference_condition"],
                    "test": "wilcoxon_signed_rank_2sided",
                    "class": cls,
                    "n_pairs": int(m.sum()),
                    "statistic": stat,
                    "discordant_b": b_cnt,
                    "discordant_c": ccnt,
                    "n_discordant": b_cnt + ccnt,
                    "effect_cand_minus_ref": float(np.mean(diff)),
                    "p_raw": p,
                    "direction": "candidate_higher" if np.mean(diff) > 0 else ("candidate_lower" if np.mean(diff) < 0 else "equal"),
                })

        for cls in ("normal", "defective"):
            r = mcnemar_exact(pr_a, pr_b, y, cls)
            m = y == 0 if cls == "normal" else y == 1
            err_a = pr_a[m].astype(np.float64) if cls == "normal" else (~pr_a[m]).astype(np.float64)
            err_b = pr_b[m].astype(np.float64) if cls == "normal" else (~pr_b[m]).astype(np.float64)
            rows.append({
                "contrast_family": c["contrast_family"],
                "eval_role": c["eval_role"],
                "tau_mode": c["tau_mode"],
                "contrast_id": c["contrast_id"],
                "candidate_id": c["candidate_id"],
                "candidate_condition": c["candidate_condition"],
                "reference_id": c["reference_id"],
                "reference_condition": c["reference_condition"],
                "test": "mcnemar_exact_2sided",
                "class": cls,
                "n_pairs": int(m.sum()),
                "statistic": float(r["b"]),
                "discordant_b": r["b"],
                "discordant_c": r["c"],
                "n_discordant": r["n_disc"],
                "effect_cand_minus_ref": float(np.mean(err_a) - np.mean(err_b)),
                "p_raw": r["p_raw"],
                "direction": "more_errors" if r["b"] > r["c"] else ("fewer_errors" if r["b"] < r["c"] else "equal"),
            })

    if not rows:
        return []
    df = pd.DataFrame(rows)
    df["p_holm"] = np.nan
    for _grp_key, grp in df.groupby(["contrast_family", "eval_role", "tau_mode", "test", "class"], sort=False):
        df.loc[grp.index, "p_holm"] = holm_adjust(grp["p_raw"].tolist())
    df["n_hypotheses_family"] = df.groupby(["contrast_family", "eval_role", "tau_mode", "test", "class"])["p_raw"].transform("count").astype(int)
    df["significant_holm_0.05"] = df["p_holm"] < 0.05
    df["evaluation_label"] = EVAL_LABEL
    return df.to_dict("records")


# ---------------------------------------------------------------------------
# Figures (PNG 300 DPI + SVG)
# ---------------------------------------------------------------------------
def make_figures(summary_df: pd.DataFrame, anchor_df: pd.DataFrame, cfg: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
        "legend.fontsize": 7.5, "xtick.labelsize": 8, "ytick.labelsize": 8,
        "axes.grid": True, "grid.alpha": 0.3, "figure.dpi": 100, "savefig.dpi": 300,
    })

    targets = [c["condition_id"] for c in cfg["conditions"]["targets"]]
    short_t = {
        "brightness_0.60": "b0.60 (gelap)",
        "brightness_1.10": "b1.10 (transisi)",
        "brightness_1.25": "b1.25 (saturasi)",
        "brightness_1.40": "b1.40 (ekstrem)",
        "contrast_1.30": "c1.30 (kontras)",
    }

    # Fig 1: FPR & FNR scaling across n={0, 5, 10, 20} for AD1 & AD2 (Scheme A seed=42, T1 vs T2) on Target vs Reference
    fig, axes = plt.subplots(2, 5, figsize=(17.5, 7.6), sharey=True, sharex=True)
    m0_df = summary_df[summary_df["bank_id"] == "M0_baseline_frozen"].set_index("eval_condition")
    m0_ref = m0_df.loc["reference_1.00"]
    n_vals = [0, 5, 10, 20]

    for col_i, tc in enumerate(targets):
        m0_tgt = m0_df.loc[tc]
        sub_ad1 = summary_df[(summary_df["scheme"] == "Scheme_A_train_subset") & (summary_df["strategy"] == "AD1_append_coreset") & (summary_df["target_condition"] == tc) & (summary_df["seed"] == 42)]
        sub_ad2 = summary_df[(summary_df["scheme"] == "Scheme_A_train_subset") & (summary_df["strategy"] == "AD2_fixed_budget_K5000") & (summary_df["target_condition"] == tc) & (summary_df["seed"] == 42)]

        series_specs = [
            ("AD1 Target (T1 frozen)", sub_ad1, "target", "T1_tau_frozen", "#1f77b4", "-", "o"),
            ("AD1 Target (T2 recal)", sub_ad1, "target", "T2_tau_recal", "#1f77b4", "--", "s"),
            ("AD2 Target (T2 recal)", sub_ad2, "target", "T2_tau_recal", "#2ca02c", "--", "^"),
            ("AD1 Ref 1.00 (T2 recal)", sub_ad1, "reference", "T2_tau_recal", "#ff7f0e", ":", "d"),
            ("AD2 Ref 1.00 (T2 recal)", sub_ad2, "reference", "T2_tau_recal", "#d62728", ":", "v"),
        ]
        for lab, df_src, erole, tmode, col, ls, mk in series_specs:
            base_row = m0_ref if erole == "reference" else m0_tgt
            fpr_pts = [float(base_row["fpr"]) * 100.0]
            fnr_pts = [float(base_row["fnr"]) * 100.0]
            for n in (5, 10, 20):
                row = df_src[(df_src["n"] == n) & (df_src["eval_role"] == erole) & (df_src["tau_mode"] == tmode)].iloc[0]
                fpr_pts.append(float(row["fpr"]) * 100.0)
                fnr_pts.append(float(row["fnr"]) * 100.0)
            axes[0, col_i].plot(n_vals, fpr_pts, color=col, linestyle=ls, marker=mk, markersize=4.5, linewidth=1.5, label=lab)
            axes[1, col_i].plot(n_vals, fnr_pts, color=col, linestyle=ls, marker=mk, markersize=4.5, linewidth=1.5, label=lab)

        axes[0, col_i].set_title(short_t[tc])
        axes[1, col_i].axhline(5.0, color="red", linestyle="-.", linewidth=1.1, label="Guardrail FNR 5%" if col_i == 0 else None)
        axes[1, col_i].set_xticks(n_vals)
        axes[1, col_i].set_xlabel("n citra adaptasi")
    axes[0, 0].set_ylabel("FPR (%)")
    axes[1, 0].set_ylabel("FNR (%)")
    axes[0, 0].set_ylim(-3, 106)
    handles, labels = axes[1, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.94), ncol=6, framealpha=0.95)
    fig.suptitle("EXP005 - Scaling FPR (atas) & FNR (bawah) terhadap n={0,5,10,20} (Skema A seed=42)\nSimulasi Adaptasi Terkontrol — Evaluasi Diagnostik-Eksploratori pada Previously Exposed Test Set (n=870)", fontsize=10.5, y=0.995)
    fig.tight_layout(rect=[0, 0, 1, 0.89])
    for ext in ("png", "svg"):
        fig.savefig(FIG_DIR / f"fig1_exp005_fpr_fnr_scaling_target_vs_ref.{ext}", bbox_inches="tight")
    plt.close(fig)

    # Fig 2: Saturation regime FPR vs FNR trade-off (b1.25, b1.40, c1.30)
    sat_conds = ["brightness_1.25", "brightness_1.40", "contrast_1.30"]
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 5.2), sharex=True, sharey=True)
    m1_df = summary_df[summary_df["bank_id"] == "M1_global_zscore_align"].set_index("eval_condition")
    for ax, sc in zip(axes, sat_conds):
        r0 = m0_df.loc[sc]
        r1 = m1_df.loc[sc]
        ax.scatter(r0["fpr"] * 100, r0["fnr"] * 100, s=110, marker="X", color="#333333", label="M0 frozen", zorder=5)
        ax.scatter(r1["fpr"] * 100, r1["fnr"] * 100, s=110, marker="P", color="#9467bd", label="M1 EXP004", zorder=5)
        for strat, col, mk, lab in (
            ("AD1_append_coreset", "#1f77b4", "o", "AD1 (T2 recal)"),
            ("AD2_fixed_budget_K5000", "#2ca02c", "^", "AD2 K5000 (T2 recal)"),
            ("AD3_M1_plus_append", "#d62728", "s", "AD3 M1+append (T2 recal)"),
        ):
            g = summary_df[
                (summary_df["scheme"] == "Scheme_A_train_subset")
                & (summary_df["strategy"] == strat)
                & (summary_df["target_condition"] == sc)
                & (summary_df["eval_role"] == "target")
                & (summary_df["tau_mode"] == "T2_tau_recal")
                & (summary_df["seed"] == 42)
            ].sort_values("n")
            if len(g):
                ax.plot(g["fpr"] * 100, g["fnr"] * 100, color=col, marker=mk, linewidth=1.6, markersize=6, label=lab)
                for _, rr in g.iterrows():
                    ax.annotate(f"n={int(rr['n'])}", (rr["fpr"] * 100, rr["fnr"] * 100), textcoords="offset points", xytext=(4, 3), fontsize=7.5)
        ax.axhline(5.0, color="red", linestyle="--", linewidth=1.1, label="Guardrail FNR = 5%")
        ax.set_title(short_t[sc])
        ax.set_xlabel("FPR pada kondisi target (%)")
    axes[0].set_ylabel("FNR pada kondisi target (%)")
    axes[0].set_xlim(-5, 105)
    axes[0].set_ylim(-3, 75)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.92), ncol=6, framealpha=0.95)
    fig.suptitle("EXP005 - Trade-off FPR vs FNR pada Rezim Saturasi & Kontras Ekstrem (n=5->10->20, Skema A seed=42)\nEvaluasi Diagnostik-Eksploratori pada Previously Exposed Test Set (n=870)", fontsize=10.5, y=0.995)
    fig.tight_layout(rect=[0, 0, 1, 0.85])
    for ext in ("png", "svg"):
        fig.savefig(FIG_DIR / f"fig2_exp005_fpr_fnr_tradeoff_saturation.{ext}", bbox_inches="tight")
    plt.close(fig)

    # Fig 3: AD1 vs AD2 reference forgetting & New-Anchor Hit Rate (normal vs defective) at n=20
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.2))
    xx = np.arange(len(targets))
    w = 0.24
    # Left panel: Reference_1.00 FPR at n=20 (T2_tau_recal) for AD1_A, AD2_A, AD1_B vs M0 ref
    for j, (sch, st, lab, col) in enumerate((
        ("Scheme_A_train_subset", "AD1_append_coreset", "AD1 Skema A (n=20)", "#1f77b4"),
        ("Scheme_A_train_subset", "AD2_fixed_budget_K5000", "AD2 K=5000 (n=20)", "#2ca02c"),
        ("Scheme_B_val_disjoint", "AD1_append_coreset", "AD1 Skema B (n=20)", "#ff7f0e"),
    )):
        vals = []
        for tc in targets:
            row = summary_df[
                (summary_df["scheme"] == sch) & (summary_df["strategy"] == st)
                & (summary_df["target_condition"] == tc) & (summary_df["n"] == 20)
                & (summary_df["seed"] == 42) & (summary_df["eval_role"] == "reference")
                & (summary_df["tau_mode"] == "T2_tau_recal")
            ].iloc[0]
            vals.append(float(row["fpr"]) * 100.0)
        axes[0].bar(xx + (j - 1) * w, vals, width=w, color=col, label=lab)
    axes[0].axhline(float(m0_ref["fpr"]) * 100.0, color="#333333", linestyle="--", label=f"M0 ref FPR ({float(m0_ref['fpr'])*100:.2f}%)")
    axes[0].set_xticks(xx)
    axes[0].set_xticklabels([short_t[t] for t in targets], rotation=15)
    axes[0].set_ylabel("FPR pada reference_1.00 (%)")
    axes[0].set_title("(a) Retensi reference_1.00 (Forgetting Check, n=20, T2 recal)")
    axes[0].legend()

    # Right panel: New-Anchor Hit Rate (max patch) on target at n=20 for AD1_A
    ad1_hit = anchor_df[
        (anchor_df["scheme"] == "Scheme_A_train_subset")
        & (anchor_df["strategy"] == "AD1_append_coreset")
        & (anchor_df["n"] == 20) & (anchor_df["seed"] == 42)
        & (anchor_df["eval_role"] == "target")
    ].set_index("target_condition").loc[targets]
    w2 = 0.34
    axes[1].bar(xx - w2 / 2, ad1_hit["max_patch_hit_new_normal"] * 100.0, width=w2, color="#1f77b4", label="Normal (max patch -> anchor baru)")
    axes[1].bar(xx + w2 / 2, ad1_hit["max_patch_hit_new_defective"] * 100.0, width=w2, color="#d62728", label="Defek (max patch -> anchor baru)")
    axes[1].set_xticks(xx)
    axes[1].set_xticklabels([short_t[t] for t in targets], rotation=15)
    axes[1].set_ylabel("New-Anchor Max-Patch Hit Rate (%)")
    axes[1].set_title("(b) Serapan Anchor Baru pada Kondisi Target (AD1 Skema A, n=20)")
    axes[1].set_ylim(0, 108)
    axes[1].legend()

    fig.suptitle("EXP005 - Retensi Referensi (AD1 vs AD2 vs Skema B) & Mekanistik Serapan Anchor Baru\nEvaluasi Diagnostik-Eksploratori pada Previously Exposed Test Set (n=870)", fontsize=10.5)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(FIG_DIR / f"fig3_exp005_ad1_vs_ad2_and_anchor_hits.{ext}", bbox_inches="tight")
    plt.close(fig)

    # Fig 4: Blok B latency & VRAM
    b_path = TAB_DIR / "exp005_latency_vram_benchmark.csv"
    if b_path.exists():
        bdf = pd.read_csv(b_path)
        if len(bdf):
            fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.0))
            n10 = bdf[bdf["N_roi"] == 10].copy()
            cfgs = list(dict.fromkeys(n10["config_id"].tolist()))
            xx = np.arange(len(cfgs))
            w = 0.35
            seq = n10[n10["mode"] == "sequential_batch1"].set_index("config_id").loc[cfgs]
            bat = n10[n10["mode"] == "batched"].set_index("config_id").loc[cfgs]
            axes[0].bar(xx - w / 2, seq["total_median_ms"], width=w, color="#ff7f0e", label="Sequential batch=1 x 10")
            axes[0].bar(xx + w / 2, bat["total_median_ms"], width=w, color="#1f77b4", label="Batched batch=10")
            axes[0].set_xticks(xx)
            axes[0].set_xticklabels(cfgs, rotation=20, fontsize=7.5)
            axes[0].set_ylabel("Latensi total median N=10 (ms)")
            axes[0].set_title("(a) Latensi N=10 RoI per konfigurasi & K")
            axes[0].legend()

            axes[1].bar(xx - w / 2, bat["peak_vram_allocated_mib"], width=w, color="#2ca02c", label="Peak allocated (MiB)")
            axes[1].bar(xx + w / 2, bat["peak_vram_reserved_mib"], width=w, color="#d62728", label="Peak reserved (MiB)")
            axes[1].axhline(4096, color="red", linestyle=":", label="Batas aman 4096 MiB")
            axes[1].set_xticks(xx)
            axes[1].set_xticklabels(cfgs, rotation=20, fontsize=7.5)
            axes[1].set_ylabel("VRAM (MiB)")
            axes[1].set_title("(b) Puncak VRAM N=10 batched (bebas reference cycle)")
            axes[1].legend()

            fig.suptitle(f"EXP005 Blok B - {cfg['blokB_benchmark']['label']}\nRTX 3050 6GB Laptop, 20 warmup + 50 iterasi terukur", fontsize=10)
            fig.tight_layout()
            for ext in ("png", "svg"):
                fig.savefig(FIG_DIR / f"fig4_exp005_latency_vram_profile.{ext}", bbox_inches="tight")
            plt.close(fig)


# ---------------------------------------------------------------------------
# Manifest & Immutability Audit
# ---------------------------------------------------------------------------
def build_manifest(cfg: dict) -> int:
    audit = run_immutability_audit()

    smoke_path = EXP_DIR / "logs" / "smoke_test_exp005.json"
    smoke_info = {}
    if smoke_path.exists():
        s = json.loads(smoke_path.read_text(encoding="utf-8"))
        smoke_info = {"status": s.get("status"), "checks": s.get("checks"), "scope_decision": s.get("details", {}).get("timing_and_scope_gate", {}).get("scope_decision")}

    required = [
        "protocol/EXP005_PROTOCOL_v1.md",
        "configs/config_exp005.yaml",
        "manifests/environment_manifest.json",
        "manifests/INPUT_HASHES_BEFORE.json",
        "manifests/INPUT_IMMUTABILITY_AUDIT.json",
        "manifests/ADAPTATION_SUBSETS_MANIFEST.json",
        "logs/smoke_test_exp005.json",
        "scores/val_scores_float64.npz",
        "scores/exp005_test_scores.csv",
        "scores/exp005_test_scores.npz",
        "tables/exp005_adaptation_summary.csv",
        "tables/exp005_paired_tests_holm.csv",
        "tables/exp005_anchor_hit_rate_diagnostics.csv",
        "tables/exp005_tau_sensitivity.csv",
        "tables/exp005_repeated_capture_sensitivity.csv",
        "tables/exp005_subset_seed_variability.csv",
        "tables/exp005_latency_vram_benchmark.csv",
        "tables/exp005_latency_raw_iterations.csv",
        "figures/fig1_exp005_fpr_fnr_scaling_target_vs_ref.png",
        "figures/fig1_exp005_fpr_fnr_scaling_target_vs_ref.svg",
        "figures/fig2_exp005_fpr_fnr_tradeoff_saturation.png",
        "figures/fig2_exp005_fpr_fnr_tradeoff_saturation.svg",
        "figures/fig3_exp005_ad1_vs_ad2_and_anchor_hits.png",
        "figures/fig3_exp005_ad1_vs_ad2_and_anchor_hits.svg",
        "figures/fig4_exp005_latency_vram_profile.png",
        "figures/fig4_exp005_latency_vram_profile.svg",
        "EXP005_REPORT_ID.md",
    ]
    req_status = {}
    for r in required:
        p = EXP_DIR / r
        req_status[r] = {"exists": p.exists() and p.stat().st_size > 0, "bytes": p.stat().st_size if p.exists() else 0}

    main_tables = [
        "tables/exp005_adaptation_summary.csv",
        "tables/exp005_paired_tests_holm.csv",
        "tables/exp005_anchor_hit_rate_diagnostics.csv",
        "tables/exp005_tau_sensitivity.csv",
        "tables/exp005_repeated_capture_sensitivity.csv",
        "tables/exp005_subset_seed_variability.csv",
        "tables/exp005_latency_vram_benchmark.csv",
    ]
    nan_audit = {}
    for t in main_tables:
        p = EXP_DIR / t
        if not p.exists():
            nan_audit[t] = {"exists": False, "ok": False}
            continue
        df = pd.read_csv(p)
        num = df.select_dtypes(include=[np.number])
        bad = {c: int((~np.isfinite(num[c].to_numpy(dtype=float))).sum()) for c in num.columns}
        bad = {k: v for k, v in bad.items() if v > 0}
        nan_audit[t] = {"exists": True, "rows": int(len(df)), "columns": int(len(df.columns)), "nonfinite_by_column": bad, "ok": len(bad) == 0 and len(df) > 0}

    files = {}
    for p in sorted(EXP_DIR.rglob("*")):
        if not p.is_file():
            continue
        rel = str(p.relative_to(EXP_DIR)).replace("\\", "/")
        if rel == "manifests/SHA256_MANIFEST.json" or rel.endswith(".tmp"):
            continue
        files[rel] = {"sha256": sha256_file(p), "bytes": p.stat().st_size}

    ckpts = sorted(p.name for p in (EXP_DIR / "checkpoints").glob("*.pt"))
    manifest = {
        "experiment_id": cfg["experiment_id"],
        "generated_utc": now_utc(),
        "evaluation_label": cfg["evaluation_label"],
        "n_files": len(files),
        "total_bytes": int(sum(v["bytes"] for v in files.values())),
        "files": files,
        "required_artifacts_status": req_status,
        "all_required_present": bool(all(v["exists"] for v in req_status.values())),
        "n_checkpoints": len(ckpts),
        "main_tables_finite_audit": nan_audit,
        "all_main_tables_finite": bool(all(v.get("ok", False) for v in nan_audit.values())),
        "smoke_test": smoke_info,
        "input_immutability_audit": audit,
    }
    (MAN_DIR / "SHA256_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(
        f"[manifest] files={len(files)} required_all={manifest['all_required_present']} "
        f"finite_all={manifest['all_main_tables_finite']} immutability={audit['status']}",
        flush=True,
    )
    return 0


# ---------------------------------------------------------------------------
# Main analysis pipeline
# ---------------------------------------------------------------------------
def main(only_manifest: bool = False) -> int:
    t_all = time.perf_counter()
    ensure_dirs()
    cfg = load_config()
    if only_manifest:
        return build_manifest(cfg)

    df_test = pd.read_csv(BASE_DIR / cfg["paths"]["split_test"])
    y = df_test["numeric_label"].to_numpy(dtype=int)
    test_ids = df_test["image_id"].astype(str).to_numpy()
    idx_n = np.where(y == 0)[0]
    idx_d = np.where(y == 1)[0]
    rng = np.random.default_rng(SEED)
    bn = rng.integers(0, len(idx_n), size=(R_BOOT, len(idx_n)))
    bd = rng.integers(0, len(idx_d), size=(R_BOOT, len(idx_d)))

    refs, adapted = load_all_raw()
    print(f"[load] refs={len(refs)} adapted_banks={len(adapted)}", flush=True)

    # ---------------- 1. Compile unified test score CSV & NPZ ----------------
    test_npz = {
        "created_utc": np.array(now_utc()),
        "evaluation_label": np.array(EVAL_LABEL),
        "test_image_ids": test_ids,
        "y_true": y,
    }
    csv_rows: List[Tuple[Any, ...]] = []

    # Reference M0 & M1
    ref_score_map: Dict[Tuple[str, str], np.ndarray] = {}
    ref_tau_map: Dict[str, float] = {}
    for vid, z in refs.items():
        tau = float(z["tau"])
        ref_tau_map[vid] = tau
        cids = [str(c) for c in z["condition_ids"]]
        test_npz[f"condition_ids__{vid}"] = np.array(cids)
        test_npz[f"test_scores__{vid}"] = np.asarray(z["test_scores"], dtype=np.float64)
        test_npz[f"tau__{vid}"] = np.array(tau, dtype=np.float64)
        for ci, cid in enumerate(cids):
            sc = np.asarray(z["test_scores"][ci], dtype=np.float64)
            ref_score_map[(vid, cid)] = sc
            for i in range(len(df_test)):
                csv_rows.append((
                    vid, "reference_baseline", "baseline", vid, vid.split("_")[0], "all", 0, 0,
                    cid, "baseline", 5000, tau, tau, str(test_ids[i]), int(y[i]), float(sc[i]),
                    int(sc[i] >= tau), int(sc[i] >= tau), False, 0.0, EVAL_LABEL,
                ))

    # Adapted banks
    for bid, z in adapted.items():
        cids = [str(c) for c in z["condition_ids"]]
        t_cond = str(z["target_condition"])
        tau_f = float(z["tau_frozen"])
        tau_r = float(z["tau_recal"])
        test_npz[f"condition_ids__{bid}"] = np.array(cids)
        test_npz[f"test_scores__{bid}"] = np.asarray(z["test_scores"], dtype=np.float64)
        test_npz[f"tau_frozen__{bid}"] = np.array(tau_f, dtype=np.float64)
        test_npz[f"tau_recal__{bid}"] = np.array(tau_r, dtype=np.float64)
        test_npz[f"max_patch_hit_new__{bid}"] = np.asarray(z["max_patch_hit_new"], dtype=bool)
        test_npz[f"mean_patch_hit_new__{bid}"] = np.asarray(z["mean_patch_hit_new"], dtype=np.float32)

        for ci, cid in enumerate(cids):
            sc = np.asarray(z["test_scores"][ci], dtype=np.float64)
            mh = np.asarray(z["max_patch_hit_new"][ci], dtype=bool)
            ah = np.asarray(z["mean_patch_hit_new"][ci], dtype=np.float32)
            erole = "target" if cid == t_cond else ("reference" if cid == "reference_1.00" else "spillover")
            for i in range(len(df_test)):
                csv_rows.append((
                    bid, "adapted", str(z["scheme"]), str(z["strategy"]), str(z["base_kind"]),
                    t_cond, int(z["n"]), int(z["seed"]), cid, erole, int(z["k_total"]),
                    tau_f, tau_r, str(test_ids[i]), int(y[i]), float(sc[i]),
                    int(sc[i] >= tau_f), int(sc[i] >= tau_r), bool(mh[i]), float(ah[i]), EVAL_LABEL,
                ))

    np.savez_compressed(SCORE_DIR / "exp005_test_scores.npz", **test_npz)
    df_all_scores = pd.DataFrame(csv_rows, columns=[
        "bank_id", "role", "scheme", "strategy", "base_kind", "target_condition", "n", "seed",
        "eval_condition", "eval_role", "k_total", "tau_frozen", "tau_recal", "image_id", "y_true",
        "anomaly_score", "pred_T1_tau_frozen", "pred_T2_tau_recal", "max_patch_hit_new",
        "mean_patch_hit_new", "evaluation_label",
    ])
    df_all_scores.to_csv(SCORE_DIR / "exp005_test_scores.csv", index=False, float_format="%.10f")
    print(f"[assemble] test score rows={len(df_all_scores)}", flush=True)

    # ---------------- 2. Precompute bootstrap arrays for refs & adapted ----------------
    ref_boot_auroc: Dict[Tuple[str, str], np.ndarray] = {}
    ref_boot_m: Dict[Tuple[str, str], Dict[str, np.ndarray]] = {}
    ref_pm: Dict[Tuple[str, str], Dict[str, float]] = {}
    for (vid, cid), sc in ref_score_map.items():
        tau = ref_tau_map[vid]
        au_b = boot_auroc_only(sc, idx_n, idx_d, bn, bd)
        ref_boot_auroc[(vid, cid)] = au_b
        ref_boot_m[(vid, cid)] = boot_threshold_metrics(sc, tau, idx_n, idx_d, bn, bd, au_b)
        ref_pm[(vid, cid)] = point_metrics(sc, y, tau)

    # ---------------- 3. Build Paired Tests & Holm Table ----------------
    contrasts: List[Dict[str, Any]] = []
    for bid, z in adapted.items():
        cids = [str(c) for c in z["condition_ids"]]
        t_cond = str(z["target_condition"])
        tau_f = float(z["tau_frozen"])
        tau_r = float(z["tau_recal"])
        for ci, cid in enumerate(cids):
            sc = np.asarray(z["test_scores"][ci], dtype=np.float64)
            erole = "target" if cid == t_cond else ("reference" if cid == "reference_1.00" else "spillover")
            for tmode, tau_v in (("T1_tau_frozen", tau_f), ("T2_tau_recal", tau_r)):
                pred = sc >= tau_v
                # vs M0 on same eval_condition
                m0_sc = ref_score_map[("M0_baseline_frozen", cid)]
                m0_pr = m0_sc >= ref_tau_map["M0_baseline_frozen"]
                fam_m0 = "adapted_vs_M0_on_target" if erole == "target" else ("adapted_vs_M0_on_reference" if erole == "reference" else "spillover_vs_M0")
                contrasts.append({
                    "contrast_family": fam_m0, "eval_role": erole, "tau_mode": tmode,
                    "contrast_id": f"{bid}__{cid}__{tmode}__vs__M0__{cid}",
                    "candidate_id": bid, "candidate_condition": cid,
                    "reference_id": "M0_baseline_frozen", "reference_condition": cid,
                    "cand_scores": sc, "ref_scores": m0_sc, "cand_pred": pred, "ref_pred": m0_pr,
                })
                # vs M1 on same eval_condition
                m1_sc = ref_score_map[("M1_global_zscore_align", cid)]
                m1_pr = m1_sc >= ref_tau_map["M1_global_zscore_align"]
                fam_m1 = "adapted_vs_M1_on_target" if erole == "target" else ("adapted_vs_M1_on_reference" if erole == "reference" else "spillover_vs_M1")
                contrasts.append({
                    "contrast_family": fam_m1, "eval_role": erole, "tau_mode": tmode,
                    "contrast_id": f"{bid}__{cid}__{tmode}__vs__M1__{cid}",
                    "candidate_id": bid, "candidate_condition": cid,
                    "reference_id": "M1_global_zscore_align", "reference_condition": cid,
                    "cand_scores": sc, "ref_scores": m1_sc, "cand_pred": pred, "ref_pred": m1_pr,
                })

    # Sample size scaling family: n=10 vs n=5, n=20 vs n=10, n=20 vs n=5
    groups: Dict[Tuple[str, str, str, int], Dict[int, Dict[str, Any]]] = {}
    for bid, z in adapted.items():
        gk = (str(z["scheme"]), str(z["strategy"]), str(z["target_condition"]), int(z["seed"]))
        groups.setdefault(gk, {})[int(z["n"])] = z

    for gk, by_n in sorted(groups.items()):
        for n_hi, n_lo in ((10, 5), (20, 10), (20, 5)):
            if n_hi not in by_n or n_lo not in by_n:
                continue
            zhi, zlo = by_n[n_hi], by_n[n_lo]
            cids_hi = [str(c) for c in zhi["condition_ids"]]
            cids_lo = [str(c) for c in zlo["condition_ids"]]
            t_cond = gk[2]
            for cid in (t_cond, "reference_1.00"):
                if cid not in cids_hi or cid not in cids_lo:
                    continue
                erole = "target" if cid == t_cond else "reference"
                sc_hi = np.asarray(zhi["test_scores"][cids_hi.index(cid)], dtype=np.float64)
                sc_lo = np.asarray(zlo["test_scores"][cids_lo.index(cid)], dtype=np.float64)
                for tmode, tk in (("T1_tau_frozen", "tau_frozen"), ("T2_tau_recal", "tau_recal")):
                    pr_hi = sc_hi >= float(zhi[tk])
                    pr_lo = sc_lo >= float(zlo[tk])
                    contrasts.append({
                        "contrast_family": "sample_size_scaling", "eval_role": erole, "tau_mode": tmode,
                        "contrast_id": f"{zhi['bank_id']}__{cid}__{tmode}__vs__{zlo['bank_id']}__{cid}",
                        "candidate_id": str(zhi["bank_id"]), "candidate_condition": cid,
                        "reference_id": str(zlo["bank_id"]), "reference_condition": cid,
                        "cand_scores": sc_hi, "ref_scores": sc_lo, "cand_pred": pr_hi, "ref_pred": pr_lo,
                    })

    paired_rows = build_paired_rows(contrasts, y)
    df_paired = pd.DataFrame(paired_rows)
    df_paired.to_csv(TAB_DIR / "exp005_paired_tests_holm.csv", index=False, float_format="%.10g")
    print(f"[paired] rows={len(df_paired)}", flush=True)

    # Lookup defective McNemar vs M0 p_holm for guardrail
    mcn_def_vs_m0 = {}
    sub_mcn = df_paired[
        (df_paired["test"] == "mcnemar_exact_2sided")
        & (df_paired["class"] == "defective")
        & (df_paired["reference_id"] == "M0_baseline_frozen")
    ]
    for _, r in sub_mcn.iterrows():
        mcn_def_vs_m0[(str(r["candidate_id"]), str(r["candidate_condition"]), str(r["tau_mode"]))] = float(r["p_holm"])

    # ---------------- 4. Build Summary Table & Anchor Diagnostics ----------------
    summary_rows: List[Dict[str, Any]] = []
    anchor_rows: List[Dict[str, Any]] = []

    # Baseline M0 & M1 rows
    for vid, z in refs.items():
        cids = [str(c) for c in z["condition_ids"]]
        tau = float(z["tau"])
        for ci, cid in enumerate(cids):
            pm = ref_pm[(vid, cid)]
            bm = ref_boot_m[(vid, cid)]
            m0_pm = ref_pm[("M0_baseline_frozen", cid)]
            m0_bm = ref_boot_m[("M0_baseline_frozen", cid)]
            m1_pm = ref_pm[("M1_global_zscore_align", cid)]
            m1_bm = ref_boot_m[("M1_global_zscore_align", cid)]
            row = {
                "bank_id": vid, "role": "reference_baseline", "scheme": "baseline",
                "strategy": vid, "base_kind": vid.split("_")[0], "target_condition": "all",
                "n": 0, "seed": 0, "eval_condition": cid, "eval_role": "baseline",
                "tau_mode": "T1_tau_frozen", "tau_value": tau,
                "k_base": 5000, "k_add": 0, "k_total": 5000,
                "n_base_retained": 5000, "n_new_retained": 0,
                "adapt_seconds": 0.0, "ckpt_size_mib": 0.0,
            }
            row.update(pm)
            for k in ("fpr", "fnr", "auroc", "balanced_accuracy"):
                lo, hi = ci95(bm[k])
                row[f"{k}_ci95_low"], row[f"{k}_ci95_high"] = lo, hi
                d0 = bm[k] - m0_bm[k]
                l0, h0 = ci95(d0)
                kshort = "ba" if k == "balanced_accuracy" else k
                row[f"delta_{kshort}_vs_M0"] = pm[k] - m0_pm[k]
                row[f"delta_{kshort}_vs_M0_ci95_low"], row[f"delta_{kshort}_vs_M0_ci95_high"] = l0, h0
                d1 = bm[k] - m1_bm[k]
                l1, h1 = ci95(d1)
                row[f"delta_{kshort}_vs_M1"] = pm[k] - m1_pm[k]
                row[f"delta_{kshort}_vs_M1_ci95_low"], row[f"delta_{kshort}_vs_M1_ci95_high"] = l1, h1
            row["max_patch_hit_new_normal"] = 0.0
            row["max_patch_hit_new_defective"] = 0.0
            row["mean_patch_hit_new_normal"] = 0.0
            row["mean_patch_hit_new_defective"] = 0.0
            row["flag_over_permissive_fnr"] = bool(pm["fnr"] > 0.05)
            row["flag_reason"] = "fnr>5%" if pm["fnr"] > 0.05 else "none"
            row["evaluation_label"] = EVAL_LABEL
            summary_rows.append(row)

    # Adapted rows
    fnr_max_abs = float(cfg["thresholds"]["fnr_guardrail"]["max_fnr_absolute"])
    fnr_max_d = float(cfg["thresholds"]["fnr_guardrail"]["max_delta_fnr_vs_M0_sig"])
    fnr_alpha = float(cfg["thresholds"]["fnr_guardrail"]["sig_alpha_holm"])

    for bid, z in adapted.items():
        cids = [str(c) for c in z["condition_ids"]]
        t_cond = str(z["target_condition"])
        tau_f = float(z["tau_frozen"])
        tau_r = float(z["tau_recal"])

        # Precompute point metrics and boot per eval condition & tau mode for joint target/ref guardrail check
        per_cond_cache = {}
        for ci, cid in enumerate(cids):
            sc = np.asarray(z["test_scores"][ci], dtype=np.float64)
            mh = np.asarray(z["max_patch_hit_new"][ci], dtype=bool)
            ah = np.asarray(z["mean_patch_hit_new"][ci], dtype=np.float32)
            au_b = boot_auroc_only(sc, idx_n, idx_d, bn, bd)
            erole = "target" if cid == t_cond else ("reference" if cid == "reference_1.00" else "spillover")

            pm_t1 = point_metrics(sc, y, tau_f)
            pm_t2 = point_metrics(sc, y, tau_r)
            bm_t1 = boot_threshold_metrics(sc, tau_f, idx_n, idx_d, bn, bd, au_b)
            bm_t2 = boot_threshold_metrics(sc, tau_r, idx_n, idx_d, bn, bd, au_b)

            hit_stats = {
                "max_patch_hit_new_normal": float(np.mean(mh[idx_n])),
                "max_patch_hit_new_defective": float(np.mean(mh[idx_d])),
                "mean_patch_hit_new_normal": float(np.mean(ah[idx_n])),
                "mean_patch_hit_new_defective": float(np.mean(ah[idx_d])),
            }
            per_cond_cache[cid] = {
                "erole": erole, "hit": hit_stats,
                "T1_tau_frozen": (tau_f, pm_t1, bm_t1),
                "T2_tau_recal": (tau_r, pm_t2, bm_t2),
            }
            anchor_rows.append({
                "bank_id": bid, "scheme": str(z["scheme"]), "strategy": str(z["strategy"]),
                "base_kind": str(z["base_kind"]), "target_condition": t_cond,
                "n": int(z["n"]), "seed": int(z["seed"]),
                "eval_condition": cid, "eval_role": erole,
                "k_base": int(z["k_base"]), "k_add": int(z["k_add"]), "k_total": int(z["k_total"]),
                "n_base_retained": int(z["n_base_retained"]), "n_new_retained": int(z["n_new_retained"]),
                **hit_stats,
                "fpr_T1_frozen": pm_t1["fpr"], "fnr_T1_frozen": pm_t1["fnr"],
                "fpr_T2_recal": pm_t2["fpr"], "fnr_T2_recal": pm_t2["fnr"],
                "auroc": pm_t1["auroc"], "separation_margin": pm_t1["separation_margin"],
                "evaluation_label": EVAL_LABEL,
            })

        # Evaluate joint guardrail per tau_mode across target & reference_1.00
        guardrail_by_mode = {}
        for tmode in ("T1_tau_frozen", "T2_tau_recal"):
            reasons = []
            for check_cond, tag in ((t_cond, "target"), ("reference_1.00", "ref")):
                if check_cond not in per_cond_cache:
                    continue
                _, pm_c, _ = per_cond_cache[check_cond][tmode]
                m0_fnr = ref_pm[("M0_baseline_frozen", check_cond)]["fnr"]
                d_fnr = pm_c["fnr"] - m0_fnr
                ph = mcn_def_vs_m0.get((bid, check_cond, tmode), 1.0)
                if pm_c["fnr"] > fnr_max_abs:
                    reasons.append(f"{tag}_fnr={pm_c['fnr']*100:.2f}%>5%")
                if d_fnr > fnr_max_d and ph < fnr_alpha:
                    reasons.append(f"{tag}_delta_fnr=+{d_fnr*100:.2f}pp(p_holm={ph:.3g})")
            guardrail_by_mode[tmode] = (len(reasons) > 0, "; ".join(reasons) if reasons else "none")

        for cid, cinfo in per_cond_cache.items():
            m0_pm = ref_pm[("M0_baseline_frozen", cid)]
            m0_bm = ref_boot_m[("M0_baseline_frozen", cid)]
            m1_pm = ref_pm[("M1_global_zscore_align", cid)]
            m1_bm = ref_boot_m[("M1_global_zscore_align", cid)]
            for tmode in ("T1_tau_frozen", "T2_tau_recal"):
                tau_v, pm, bm = cinfo[tmode]
                flagged, reason = guardrail_by_mode[tmode]
                row = {
                    "bank_id": bid, "role": "adapted", "scheme": str(z["scheme"]),
                    "strategy": str(z["strategy"]), "base_kind": str(z["base_kind"]),
                    "target_condition": t_cond, "n": int(z["n"]), "seed": int(z["seed"]),
                    "eval_condition": cid, "eval_role": cinfo["erole"],
                    "tau_mode": tmode, "tau_value": tau_v,
                    "k_base": int(z["k_base"]), "k_add": int(z["k_add"]), "k_total": int(z["k_total"]),
                    "n_base_retained": int(z["n_base_retained"]), "n_new_retained": int(z["n_new_retained"]),
                    "adapt_seconds": float(z["adapt_seconds"]), "ckpt_size_mib": float(z["ckpt_size_mib"]),
                }
                row.update(pm)
                for k in ("fpr", "fnr", "auroc", "balanced_accuracy"):
                    lo, hi = ci95(bm[k])
                    row[f"{k}_ci95_low"], row[f"{k}_ci95_high"] = lo, hi
                    kshort = "ba" if k == "balanced_accuracy" else k
                    d0 = bm[k] - m0_bm[k]
                    l0, h0 = ci95(d0)
                    row[f"delta_{kshort}_vs_M0"] = pm[k] - m0_pm[k]
                    row[f"delta_{kshort}_vs_M0_ci95_low"], row[f"delta_{kshort}_vs_M0_ci95_high"] = l0, h0
                    d1 = bm[k] - m1_bm[k]
                    l1, h1 = ci95(d1)
                    row[f"delta_{kshort}_vs_M1"] = pm[k] - m1_pm[k]
                    row[f"delta_{kshort}_vs_M1_ci95_low"], row[f"delta_{kshort}_vs_M1_ci95_high"] = l1, h1
                row.update(cinfo["hit"])
                row["flag_over_permissive_fnr"] = bool(flagged)
                row["flag_reason"] = reason
                row["evaluation_label"] = EVAL_LABEL
                summary_rows.append(row)

    df_summary = pd.DataFrame(summary_rows)
    df_summary.to_csv(TAB_DIR / "exp005_adaptation_summary.csv", index=False, float_format="%.10g")
    df_anchor = pd.DataFrame(anchor_rows)
    df_anchor.to_csv(TAB_DIR / "exp005_anchor_hit_rate_diagnostics.csv", index=False, float_format="%.10g")
    print(f"[summary] rows={len(df_summary)} | anchor_rows={len(df_anchor)}", flush=True)

    # ---------------- 5. Tau Calibration Sensitivity ----------------
    trows: List[Dict[str, Any]] = []
    val_rng = np.random.default_rng(SEED)
    val_boot_80 = val_rng.integers(0, 80, size=(R_BOOT, 80))
    val_boot_60 = np.random.default_rng(SEED).integers(0, 60, size=(R_BOOT, 60))

    # Include M0, M1, and all seed=42 adapted banks
    for vid, z in refs.items():
        vs = np.asarray(z["val_scores"], dtype=np.float64)
        tb_all = {q: np.percentile(vs[val_boot_80], q, axis=1) for q in (90.0, 95.0, 97.5, 99.0)}
        cids = [str(c) for c in z["condition_ids"]]
        for ci, cid in enumerate(cids):
            sc = np.asarray(z["test_scores"][ci], dtype=np.float64)
            sn = sc[idx_n]
            for qname, q in (("p90", 90.0), ("p95", 95.0), ("p97.5", 97.5), ("p99", 99.0)):
                tau = float(np.percentile(vs, q))
                pm = point_metrics(sc, y, tau)
                tb = tb_all[q]
                fpr_b = (sn[None, :] >= tb[:, None]).mean(axis=1)
                lo_t, hi_t = ci95(tb)
                lo_f, hi_f = ci95(fpr_b)
                trows.append({
                    "bank_id": vid, "scheme": "baseline", "strategy": vid, "target_condition": "all",
                    "n": 0, "seed": 0, "eval_condition": cid, "eval_role": "baseline",
                    "val_n": 80, "tau_policy": qname, "tau_value": tau,
                    "tau_val_boot_ci95_low": lo_t, "tau_val_boot_ci95_high": hi_t,
                    "fpr": pm["fpr"], "fpr_ci95_low_at_val_boot_tau": lo_f, "fpr_ci95_high_at_val_boot_tau": hi_f,
                    "fpr_mean_at_val_boot_tau": float(fpr_b.mean()),
                    "fnr": pm["fnr"], "balanced_accuracy": pm["balanced_accuracy"], "auroc": pm["auroc"],
                    "evaluation_label": EVAL_LABEL,
                })

    for bid, z in adapted.items():
        if int(z["seed"]) != 42:
            continue
        vs = np.asarray(z["val_scores"], dtype=np.float64)
        vb_idx = val_boot_60 if len(vs) == 60 else val_boot_80
        tb_all = {q: np.percentile(vs[vb_idx], q, axis=1) for q in (90.0, 95.0, 97.5, 99.0)}
        cids = [str(c) for c in z["condition_ids"]]
        t_cond = str(z["target_condition"])
        for ci, cid in enumerate(cids):
            sc = np.asarray(z["test_scores"][ci], dtype=np.float64)
            sn = sc[idx_n]
            erole = "target" if cid == t_cond else ("reference" if cid == "reference_1.00" else "spillover")
            for qname, q in (("p90", 90.0), ("p95", 95.0), ("p97.5", 97.5), ("p99", 99.0)):
                tau = float(np.percentile(vs, q))
                pm = point_metrics(sc, y, tau)
                tb = tb_all[q]
                fpr_b = (sn[None, :] >= tb[:, None]).mean(axis=1)
                lo_t, hi_t = ci95(tb)
                lo_f, hi_f = ci95(fpr_b)
                trows.append({
                    "bank_id": bid, "scheme": str(z["scheme"]), "strategy": str(z["strategy"]),
                    "target_condition": t_cond, "n": int(z["n"]), "seed": int(z["seed"]),
                    "eval_condition": cid, "eval_role": erole,
                    "val_n": int(len(vs)), "tau_policy": qname, "tau_value": tau,
                    "tau_val_boot_ci95_low": lo_t, "tau_val_boot_ci95_high": hi_t,
                    "fpr": pm["fpr"], "fpr_ci95_low_at_val_boot_tau": lo_f, "fpr_ci95_high_at_val_boot_tau": hi_f,
                    "fpr_mean_at_val_boot_tau": float(fpr_b.mean()),
                    "fnr": pm["fnr"], "balanced_accuracy": pm["balanced_accuracy"], "auroc": pm["auroc"],
                    "evaluation_label": EVAL_LABEL,
                })

    pd.DataFrame(trows).to_csv(TAB_DIR / "exp005_tau_sensitivity.csv", index=False, float_format="%.10g")
    print(f"[tau_sens] rows={len(trows)}", flush=True)

    # ---------------- 6. Repeated-Capture Sensitivity (S0 / S3a / S3b) ----------------
    gm = pd.read_csv(cfg["paths"]["repeated_capture_group_membership"])
    g_test = gm[gm["split"] == "test"]
    test_id_set = set(test_ids)
    excl_strong = set(g_test[(g_test["graph"] == "strong") & (g_test["train_connected"] == True)]["image_id"].astype(str)) & test_id_set  # noqa: E712
    excl_broad = set(g_test[(g_test["graph"] == "broad") & (g_test["train_connected"] == True)]["image_id"].astype(str)) & test_id_set  # noqa: E712
    scen_masks = {
        "S0_full": np.ones(len(test_ids), dtype=bool),
        "S3a_strong_exclusion_image": ~np.isin(test_ids, list(excl_strong)),
        "S3b_broad_exclusion_image": ~np.isin(test_ids, list(excl_broad)),
    }

    rrows: List[Dict[str, Any]] = []
    for sname, mask in scen_masks.items():
        ys = y[mask]
        isn = np.where(ys == 0)[0]
        isd = np.where(ys == 1)[0]
        r_s = np.random.default_rng(SEED)
        bns = r_s.integers(0, len(isn), size=(R_BOOT, len(isn)))
        bds = r_s.integers(0, len(isd), size=(R_BOOT, len(isd)))

        for vid, z in refs.items():
            tau = float(z["tau"])
            for ci, cid in enumerate([str(c) for c in z["condition_ids"]]):
                ss = np.asarray(z["test_scores"][ci], dtype=np.float64)[mask]
                pm = point_metrics(ss, ys, tau)
                aub = boot_auroc_only(ss, isn, isd, bns, bds)
                bm = boot_threshold_metrics(ss, tau, isn, isd, bns, bds, aub)
                row = {
                    "scenario": sname, "excluded_from_test": int((~mask).sum()),
                    "bank_id": vid, "scheme": "baseline", "strategy": vid, "target_condition": "all",
                    "n": 0, "seed": 0, "eval_condition": cid, "eval_role": "baseline",
                    "tau_mode": "T1_tau_frozen", "tau_value": tau, **pm,
                }
                for k in ("fpr", "fnr", "auroc", "balanced_accuracy"):
                    lo, hi = ci95(bm[k])
                    row[f"{k}_ci95_low"], row[f"{k}_ci95_high"] = lo, hi
                row["evaluation_label"] = EVAL_LABEL
                rrows.append(row)

        for bid, z in adapted.items():
            if int(z["seed"]) != 42:
                continue
            t_cond = str(z["target_condition"])
            for ci, cid in enumerate([str(c) for c in z["condition_ids"]]):
                ss = np.asarray(z["test_scores"][ci], dtype=np.float64)[mask]
                aub = boot_auroc_only(ss, isn, isd, bns, bds)
                erole = "target" if cid == t_cond else ("reference" if cid == "reference_1.00" else "spillover")
                for tmode, tk in (("T1_tau_frozen", "tau_frozen"), ("T2_tau_recal", "tau_recal")):
                    tau = float(z[tk])
                    pm = point_metrics(ss, ys, tau)
                    bm = boot_threshold_metrics(ss, tau, isn, isd, bns, bds, aub)
                    row = {
                        "scenario": sname, "excluded_from_test": int((~mask).sum()),
                        "bank_id": bid, "scheme": str(z["scheme"]), "strategy": str(z["strategy"]),
                        "target_condition": t_cond, "n": int(z["n"]), "seed": int(z["seed"]),
                        "eval_condition": cid, "eval_role": erole,
                        "tau_mode": tmode, "tau_value": tau, **pm,
                    }
                    for k in ("fpr", "fnr", "auroc", "balanced_accuracy"):
                        lo, hi = ci95(bm[k])
                        row[f"{k}_ci95_low"], row[f"{k}_ci95_high"] = lo, hi
                    row["evaluation_label"] = EVAL_LABEL
                    rrows.append(row)

    pd.DataFrame(rrows).to_csv(TAB_DIR / "exp005_repeated_capture_sensitivity.csv", index=False, float_format="%.10g")
    print(f"[repeated_capture] rows={len(rrows)} | excl strong={len(excl_strong)} broad={len(excl_broad)}", flush=True)

    # ---------------- 7. Subset Seed Variability (R=3) ----------------
    seed_rows: List[Dict[str, Any]] = []
    ad1_a = df_summary[(df_summary["scheme"] == "Scheme_A_train_subset") & (df_summary["strategy"] == "AD1_append_coreset")]
    for (tc, n_val, ec, erole, tmode), grp in ad1_a.groupby(["target_condition", "n", "eval_condition", "eval_role", "tau_mode"], sort=False):
        if len(grp) < 2:
            continue
        seed_rows.append({
            "scheme": "Scheme_A_train_subset", "strategy": "AD1_append_coreset",
            "target_condition": tc, "n": int(n_val), "eval_condition": ec, "eval_role": erole,
            "tau_mode": tmode, "n_seeds": int(len(grp)),
            "seeds": ",".join(str(int(s)) for s in sorted(grp["seed"].tolist())),
            "fpr_mean": float(grp["fpr"].mean()), "fpr_std": float(grp["fpr"].std(ddof=1)),
            "fpr_min": float(grp["fpr"].min()), "fpr_max": float(grp["fpr"].max()),
            "fnr_mean": float(grp["fnr"].mean()), "fnr_std": float(grp["fnr"].std(ddof=1)),
            "fnr_min": float(grp["fnr"].min()), "fnr_max": float(grp["fnr"].max()),
            "auroc_mean": float(grp["auroc"].mean()), "auroc_std": float(grp["auroc"].std(ddof=1)),
            "auroc_min": float(grp["auroc"].min()), "auroc_max": float(grp["auroc"].max()),
            "ba_mean": float(grp["balanced_accuracy"].mean()), "ba_std": float(grp["balanced_accuracy"].std(ddof=1)),
            "ba_min": float(grp["balanced_accuracy"].min()), "ba_max": float(grp["balanced_accuracy"].max()),
            "n_flagged_over_permissive": int(grp["flag_over_permissive_fnr"].sum()),
            "evaluation_label": EVAL_LABEL,
        })
    pd.DataFrame(seed_rows).to_csv(TAB_DIR / "exp005_subset_seed_variability.csv", index=False, float_format="%.10g")
    print(f"[seed_var] rows={len(seed_rows)}", flush=True)

    # ---------------- 8. Figures + Compact Summary JSON ----------------
    make_figures(df_summary, df_anchor, cfg)
    (EXP_DIR / "analysis" / "summary_highlights.json").write_text(
        json.dumps({
            "generated_utc": now_utc(),
            "n_adapted_banks": len(adapted),
            "n_summary_rows": len(df_summary),
            "n_flagged_rows": int(df_summary["flag_over_permissive_fnr"].sum()),
            "n_paired_rows": len(df_paired),
        }, indent=2),
        encoding="utf-8",
    )

    rc = build_manifest(cfg)
    print(f"[analysis] completed in {time.perf_counter()-t_all:.1f}s", flush=True)
    return rc


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only-manifest", action="store_true")
    args = ap.parse_args()
    raise SystemExit(main(only_manifest=args.only_manifest))
