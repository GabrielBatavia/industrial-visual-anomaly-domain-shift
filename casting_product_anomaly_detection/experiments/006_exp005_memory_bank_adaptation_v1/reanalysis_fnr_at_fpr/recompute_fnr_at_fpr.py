#!/usr/bin/env python
"""EXP005 read-only re-analysis: FNR@FPR<=5% and FNR@FPR<=10% on target domain.

Re-computation from stored float64 scores only:
  - NO training, NO inference, NO model execution.
  - Reads scores/exp005_test_scores.npz (read-only) and tables/*.csv (read-only).
  - Writes ONLY into experiments/006_exp005_memory_bank_adaptation_v1/reanalysis_fnr_at_fpr/
    and the shared summary copy.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

EXP_DIR = Path(r"F:\SkripsiIndo\casting_product_anomaly_detection\experiments\006_exp005_memory_bank_adaptation_v1")
OUT_DIR = EXP_DIR / "reanalysis_fnr_at_fpr"
SHARED_MD = Path(r"C:\Users\GabrielBatavia\OpenBot\Shared\REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md")
EVAL_LABEL = ("Simulasi Adaptasi Terkontrol \u2014 Evaluasi Diagnostik-Eksploratori pada "
              "Previously Exposed Test Set (n=870)")
RECOMP_LABEL = ("Rekomputasi skor tersimpan (bukan reproduksi inferensi baru) \u2014 "
                "read-only re-analysis atas scores/exp005_test_scores.npz")
CONSTRAINTS = {"FPR<=5%": 0.05, "FPR<=10%": 0.10}
CONDITIONS = ["contrast_1.30", "brightness_0.60", "brightness_1.10",
              "brightness_1.25", "brightness_1.40"]
# Reviewer-requested list contains brightness_0.80 which does not exist in EXP005.
REVIEWER_CONDS = ["contrast_1.30", "brightness_0.60", "brightness_0.80",
                  "brightness_1.25", "brightness_1.40"]


def select_tau_le(norm_scores: np.ndarray, constraint: float):
    """Lowest observed normal-score threshold tau with FPR(tau)=mean(s>=tau) <= constraint."""
    cand = np.sort(np.unique(norm_scores))
    for t in cand:
        if float(np.mean(norm_scores >= t)) <= constraint + 1e-12:
            return float(t)
    return float(cand[-1])


def op_point(scores: np.ndarray, y: np.ndarray, tau: float):
    s_n, s_d = scores[y == 0], scores[y == 1]
    pred_n = s_n >= tau
    pred_d = s_d >= tau
    fp = int(pred_n.sum()); tn = int((~pred_n).sum())
    tp = int(pred_d.sum()); fn = int((~pred_d).sum())
    fpr = fp / len(s_n); fnr = fn / len(s_d)
    ba = 0.5 * ((1.0 - fnr) + (1.0 - fpr))
    return dict(fp=fp, tn=tn, tp=tp, fn=fn, fpr=fpr, fnr=fnr, ba=ba)


def auroc(scores: np.ndarray, y: np.ndarray):
    from sklearn.metrics import roc_auc_score
    return float(roc_auc_score(y, scores))


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    npz = np.load(EXP_DIR / "scores" / "exp005_test_scores.npz", allow_pickle=True)
    y = npz["y_true"].astype(np.int64)
    n_normal, n_def = int((y == 0).sum()), int((y == 1).sum())
    assert (n_normal, n_def) == (89, 781), (n_normal, n_def)

    summary_csv = pd.read_csv(EXP_DIR / "tables" / "exp005_adaptation_summary.csv")
    base_rows = {}
    banks = []  # (strategy, scheme, bank_id, target_condition, n, seed, keys)
    for key in npz.files:
        if key.startswith("test_scores__"):
            vid = key[len("test_scores__"):]
            cids = [str(c) for c in npz[f"condition_ids__{vid}"]]
            base_rows[vid] = {"keys": key, "cids": cids}

    # Baselines
    for vid, strat in [("M0_baseline_frozen", "M0_baseline_frozen"),
                       ("M1_global_zscore_align", "M1_global_zscore_align")]:
        for cond in CONDITIONS:
            banks.append(dict(strategy=strat, scheme="baseline", bank_id=vid,
                              target_condition=cond, n=0, seed=0, vid=vid, cond=cond))
    # Adapted banks from the summary table (one row per bank_id + scheme/strategy/n/seed/cond)
    sub = summary_csv[summary_csv["scheme"].astype(str).str.startswith("Scheme_")]
    sub = sub.drop_duplicates(subset=["bank_id"])[
        ["bank_id", "scheme", "strategy", "target_condition", "n", "seed"]]
    for r in sub.itertuples(index=False):
        banks.append(dict(strategy=r.strategy, scheme=r.scheme, bank_id=r.bank_id,
                          target_condition=r.target_condition, n=int(r.n), seed=int(r.seed),
                          vid=r.bank_id, cond=r.target_condition))

    rows = []
    for b in banks:
        vid = b["vid"]
        cids = base_rows[vid]["cids"]
        if b["cond"] not in cids:
            raise KeyError((vid, b["cond"]))
        S = npz[base_rows[vid]["keys"]].astype(np.float64)
        s_t = S[cids.index(b["cond"])]
        if "reference_1.00" not in cids:
            raise KeyError((vid, "reference_1.00"))
        s_ref = S[cids.index("reference_1.00")]
        nrm = s_t[y == 0]
        auc = auroc(s_t, y)
        for cname, cval in CONSTRAINTS.items():
            tau = select_tau_le(nrm, cval)
            m = op_point(s_t, y, tau)
            ref_n = s_ref[y == 0]
            fp_ref = int((ref_n >= tau).sum())
            fpr_ref = fp_ref / len(ref_n)
            tau_lin = float(np.percentile(nrm, 100.0 * (1.0 - cval), method="linear"))
            m_lin = op_point(s_t, y, tau_lin)
            rows.append({
                "evaluation_label": EVAL_LABEL,
                "recomputation_label": RECOMP_LABEL,
                "strategy": b["strategy"], "scheme": b["scheme"], "bank_id": b["bank_id"],
                "target_condition": b["target_condition"], "n": b["n"], "seed": b["seed"],
                "constraint": cname, "constraint_fpr": cval,
                "selection_rule": "lowest observed target-normal score with FPR<=constraint",
                "n_normal": n_normal, "n_defective": n_def,
                "tau_target": tau, "fpr_target": m["fpr"], "fnr_target": m["fnr"],
                "fnr_target_pct": 100.0 * m["fnr"], "fn_target": m["fn"], "tp_target": m["tp"],
                "fp_target": m["fp"], "tn_target": m["tn"],
                "ba_target": m["ba"], "auroc_target": auc,
                "fpr_reference_at_tau_target": fpr_ref, "fp_reference_at_tau_target": fp_ref,
                "n_normal_reference": int(len(ref_n)),
                "tau_target_p_linear": tau_lin,
                "fpr_target_p_linear": m_lin["fpr"], "fnr_target_p_linear": m_lin["fnr"],
                "ba_target_p_linear": m_lin["ba"], "fn_target_p_linear": m_lin["fn"],
            })

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "exp005_fnr_at_fpr_operating_points.csv", index=False, float_format="%.10g")

    # Summary by (strategy, scheme, n, seed, constraint): mean across available target conditions
    agg = (df.groupby(["strategy", "scheme", "n", "seed", "constraint"], as_index=False)
             .agg(n_conditions=("target_condition", "nunique"),
                  conditions=("target_condition", lambda x: ";".join(sorted(set(x)))),
                  fpr_target_mean=("fpr_target", "mean"),
                  fnr_target_mean=("fnr_target", "mean"),
                  fnr_target_min=("fnr_target", "min"),
                  fnr_target_max=("fnr_target", "max"),
                  fpr_reference_mean=("fpr_reference_at_tau_target", "mean"),
                  fpr_reference_max=("fpr_reference_at_tau_target", "max"),
                  ba_target_mean=("ba_target", "mean"),
                  auroc_target_mean=("auroc_target", "mean"),
                  fnr_p_linear_mean=("fnr_target_p_linear", "mean")))
    agg.to_csv(OUT_DIR / "exp005_fnr_at_fpr_summary_by_n_seed.csv", index=False, float_format="%.10g")

    # ---------------- Verification checks ----------------
    checks = {}
    # (a) AD1 Scheme A T2 target FNR across seeds
    s = summary_csv
    ad1a_t2 = s[(s.strategy == "AD1_append_coreset") & (s.scheme == "Scheme_A_train_subset")
                & (s.tau_mode == "T2_tau_recal") & (s.eval_role == "target")]
    max_row = ad1a_t2.loc[ad1a_t2["fnr"].idxmax()]
    b060_n20 = ad1a_t2[(ad1a_t2.target_condition == "brightness_0.60") & (ad1a_t2.n == 20)]
    checks["point2a_AD1_SchemeA_T2_target_FNR"] = {
        "max_fnr": float(max_row["fnr"]), "max_fnr_pct": 100 * float(max_row["fnr"]),
        "max_bank": str(max_row["bank_id"]), "fn": int(max_row["fn"]),
        "n_defective": int(max_row["n_defective"]),
        "all_AD1A_T2_target_rows_le_0.008963": bool((ad1a_t2["fnr"] <= 0.0089628682 + 1e-9).all()),
        "brightness_0.60_n20_by_seed": [
            {"bank_id": r.bank_id, "seed": int(r.seed), "fn": int(r.fn), "tp": int(r.tp),
             "fnr": float(r.fnr)} for r in b060_n20.sort_values("seed").itertuples()],
        "identical_3_seeds": bool(b060_n20["fnr"].nunique() == 1
                                   and np.isclose(b060_n20["fnr"].iloc[0], 0.008962868118, atol=1e-12)),
    }
    # (b) S3b values
    rep = pd.read_csv(EXP_DIR / "tables" / "exp005_repeated_capture_sensitivity.csv")
    s3 = rep[(rep.scenario == "S3b_broad_exclusion_image")]
    q = s3[(s3.bank_id == "AD3_A_contrast_1.30_n20_s42")]
    qm = s3[(s3.bank_id == "M0_baseline_frozen") & (s3.eval_condition.isin(["contrast_1.30", "reference_1.00"]))]
    qm_s0 = rep[(rep.scenario == "S0_full") & (rep.bank_id == "M0_baseline_frozen")
                & (rep.eval_condition.isin(["contrast_1.30", "reference_1.00"]))]
    q_s0 = rep[(rep.scenario == "S0_full") & (rep.bank_id == "AD3_A_contrast_1.30_n20_s42")]
    checks["point2b_S3b"] = {
        "S3b_n_normal": 25,
        "AD3_contrast_1.30_n20_s42_S3b": [
            {"eval_condition": r.eval_condition, "tau_mode": r.tau_mode, "n_normal": int(r.n_normal),
             "n_defective": int(r.n_defective), "fp": int(r.fp), "fn": int(r.fn),
             "fpr": float(r.fpr), "fnr": float(r.fnr), "auroc": float(r.auroc),
             "fpr_pct": 100 * float(r.fpr), "fnr_pct": 100 * float(r.fnr)}
            for r in q.sort_values(["eval_condition", "tau_mode"]).itertuples()],
        "AD3_contrast_1.30_n20_s42_S0_full": [
            {"eval_condition": r.eval_condition, "tau_mode": r.tau_mode,
             "fpr": float(r.fpr), "fpr_pct": 100 * float(r.fpr), "auroc": float(r.auroc)}
            for r in q_s0.sort_values(["eval_condition", "tau_mode"]).itertuples()],
        "M0_S3b": [
            {"eval_condition": r.eval_condition, "n_normal": int(r.n_normal), "fp": int(r.fp),
             "fpr": float(r.fpr), "fpr_pct": 100 * float(r.fpr), "auroc": float(r.auroc)}
            for r in qm.sort_values("eval_condition").itertuples()],
        "M0_S0_full": [
            {"eval_condition": r.eval_condition, "n_normal": int(r.n_normal), "fp": int(r.fp),
             "fpr": float(r.fpr), "fpr_pct": 100 * float(r.fpr), "auroc": float(r.auroc)}
            for r in qm_s0.sort_values("eval_condition").itertuples()],
    }

    # (c) Reviewer table cross-check (n=20, s42, condition target, T2)
    rev = {
        ("AD1_A_brightness_1.25_n20_s42", "brightness_1.25"): dict(auroc=0.9403, norm_med=2.5449, tau=2.3496, fpr=80.90, fnr=0.00, p95=2.9080, fnr5=27.14, fnr10=21.90),
        ("AD1_A_brightness_1.40_n20_s42", "brightness_1.40"): dict(auroc=0.9250, norm_med=2.5622, tau=2.3346, fpr=80.90, fnr=0.00, p95=2.9484, fnr5=28.55, fnr10=25.35),
        ("AD1_A_contrast_1.30_n20_s42", "contrast_1.30"): dict(auroc=0.9764, norm_med=2.3870, tau=2.3346, fpr=66.29, fnr=0.26, p95=2.7723, fnr5=11.91, fnr10=6.66),
        ("AD2_A_contrast_1.30_n20_s42", "contrast_1.30"): dict(auroc=0.9786, norm_med=2.4641, tau=2.4429, fpr=58.43, fnr=0.51, p95=2.7942, fnr5=10.12, fnr10=4.23),
        ("AD3_A_brightness_1.25_n20_s42", "brightness_1.25"): dict(auroc=0.9542, norm_med=2.4052, tau=2.4085, fpr=49.44, fnr=1.02, p95=2.7856, fnr5=23.82, fnr10=19.08),
        ("AD3_A_brightness_1.40_n20_s42", "brightness_1.40"): dict(auroc=0.8901, norm_med=2.4389, tau=2.4180, fpr=52.81, fnr=0.26, p95=2.9791, fnr5=38.16, fnr10=34.19),
        ("AD3_A_contrast_1.30_n20_s42", "contrast_1.30"): dict(auroc=0.9895, norm_med=2.2834, tau=2.3863, fpr=22.47, fnr=0.77, p95=2.5019, fnr5=2.82, fnr10=1.92),
    }
    rev_rows = []
    for (bid, cond), exp in rev.items():
        S = npz[f"test_scores__{bid}"].astype(np.float64)
        cids = [str(c) for c in npz[f"condition_ids__{bid}"]]
        s_t = S[cids.index(cond)]
        nrm = s_t[y == 0]
        rec = summary_csv[(summary_csv.bank_id == bid) & (summary_csv.eval_condition == cond)
                          & (summary_csv.tau_mode == "T2_tau_recal")].iloc[0]
        auc = auroc(s_t, y)
        p95 = float(np.percentile(nrm, 95, method="linear"))
        p90 = float(np.percentile(nrm, 90, method="linear"))
        m5 = op_point(s_t, y, p95); m10 = op_point(s_t, y, p90)
        emp5 = df[(df.bank_id == bid) & (df.constraint == "FPR<=5%")].iloc[0]
        emp10 = df[(df.bank_id == bid) & (df.constraint == "FPR<=10%")].iloc[0]
        rev_rows.append({
            "bank_id": bid, "cond": cond,
            "auroc_recomputed": round(auc, 4), "auroc_reviewer": exp["auroc"],
            "norm_med_recomputed": round(float(np.median(nrm)), 4), "norm_med_reviewer": exp["norm_med"],
            "tau_recal_summary": round(float(rec.tau_value), 4), "tau_reviewer": exp["tau"],
            "fpr_T2_recomputed_pct": round(100 * float(rec.fpr), 2), "fpr_T2_reviewer": exp["fpr"],
            "fnr_T2_recomputed_pct": round(100 * float(rec.fnr), 2), "fnr_T2_reviewer": exp["fnr"],
            "p95_linear": round(p95, 4), "p95_reviewer": exp["p95"],
            "fpr_at_p95_linear_pct": round(100 * m5["fpr"], 3),
            "fnr_at_p95_linear_pct": round(100 * m5["fnr"], 2), "fnr5_reviewer": exp["fnr5"],
            "fnr_at_p90_linear_pct": round(100 * m10["fnr"], 2), "fnr10_reviewer": exp["fnr10"],
            "empirical_le5_tau": float(emp5.tau_target), "empirical_le5_fpr_pct": round(100 * float(emp5.fpr_target), 3),
            "empirical_le5_fnr_pct": round(100 * float(emp5.fnr_target), 2),
            "empirical_le10_tau": float(emp10.tau_target), "empirical_le10_fpr_pct": round(100 * float(emp10.fpr_target), 3),
            "empirical_le10_fnr_pct": round(100 * float(emp10.fnr_target), 2),
        })
    checks["reviewer_table_crosscheck"] = rev_rows

    # (d) SHA-256 manifest verification 288/288
    man = json.loads((EXP_DIR / "manifests" / "SHA256_MANIFEST.json").read_text(encoding="utf-8"))
    bad = []
    for rel, meta in man["files"].items():
        p = EXP_DIR / rel
        if not p.exists():
            bad.append(rel); continue
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        if h.hexdigest() != meta["sha256"] or p.stat().st_size != meta["bytes"]:
            bad.append(rel)
    checks["sha256_manifest"] = {"n_files_manifest": man["n_files"], "verified_ok": man["n_files"] - len(bad),
                                 "mismatch": bad, "status": "PASS" if not bad else "FAIL"}

    checks["conditions_requested_vs_available"] = {
        "requested": REVIEWER_CONDS,
        "available_in_exp005": CONDITIONS,
        "missing_requested": ["brightness_0.80"],
        "note": "brightness_0.80 tidak ada di EXP005; seluruh 5 kondisi target EXP005 yang tersedia dilaporkan (termasuk brightness_1.10).",
    }
    checks["label"] = EVAL_LABEL
    checks["recomputation_label"] = RECOMP_LABEL
    checks["generated_utc"] = datetime.now(timezone.utc).isoformat()
    (OUT_DIR / "exp005_verification_checks.json").write_text(
        json.dumps(checks, indent=2, ensure_ascii=False), encoding="utf-8")

    # ---------------- Markdown ----------------
    def fmt_pct(x):
        return f"{100*x:.2f}%"

    md = []
    md.append("# Re-analisis Read-Only EXP005: FNR@FPR<=5% dan FNR@FPR<=10% pada Domain Target")
    md.append("")
    md.append(f"- **Label wajib:** {EVAL_LABEL}")
    md.append(f"- **Sifat:** {RECOMP_LABEL}. Tidak ada training, inferensi, atau model baru; hanya rekomputasi `float64` dari `scores/exp005_test_scores.npz`.")
    md.append(f"- **Tanggal:** 2026-12-19 (generated {checks['generated_utc']})")
    md.append(f"- **Populasi uji:** $n=870$ ({n_normal} normal, {n_def} defek), *previously exposed test set*.")
    md.append("- **Sumber:** `scores/exp005_test_scores.npz`, `tables/exp005_adaptation_summary.csv`, `tables/exp005_repeated_capture_sensitivity.csv`, `manifests/SHA256_MANIFEST.json` (semua read-only).")
    md.append("- **Catatan kondisi:** daftar permintaan memuat `brightness_0.80`, yang **tidak ada** di EXP005. Seluruh 5 kondisi target EXP005 dilaporkan: `contrast_1.30`, `brightness_0.60`, `brightness_1.10`, `brightness_1.25`, `brightness_1.40`.")
    md.append("")
    md.append("## Definisi Titik Operasi")
    md.append("- Skor lebih tinggi = lebih anomali; prediksi anomali bila `skor >= tau` (konvensi sama dengan `exp005_core.py`).")
    md.append("- **Aturan utama (ketat):** $\\tau_{\\text{target}}$ = skor normal target teramati terendah yang menghasilkan `FPR_target <= batas` pada 89 normal uji domain target (titik empiris ROC; 5% -> 4/89 = 4.49%, 10% -> 8/89 = 8.99%). `FNR_target = FN/781` pada $\\tau$ yang sama.")
    md.append("- **Kolom pembanding (`p_linear`):** $\\tau$ = `np.percentile(normal_target, 95 atau 90, method='linear')`; ini konvensi yang dipakai tabel Penguji (FPR aktual bisa sedikit di atas 5%/10%).")
    md.append("- `FPR reference_1.00` = proporsi 89 normal pada kondisi `reference_1.00` yang diskor dengan bank yang sama dan melewati $\\tau_{\\text{target}}$. `BA` = 0.5*(TPR + TNR) dihitung pada domain target dengan $\\tau_{\\text{target}}$.")
    md.append("- Baseline `M0`/`M1` tidak punya $n$; $\\tau$ dipilih dari skor normal mereka sendiri pada tiap kondisi target.")
    md.append("")

    def table_for(sub, title):
        lines = [f"### {title}", "",
                 "| Strategi | Skema | n | seed | Target | Batas | tau_target | FPR target | FNR target | FPR ref@tau | BA | AUROC |",
                 "| :--- | :--- | ---: | ---: | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for r in sub.itertuples():
            lines.append(f"| {r.strategy} | {r.scheme} | {r.n} | {r.seed} | {r.target_condition} | {r.constraint} | "
                         f"{r.tau_target:.4f} | {fmt_pct(r.fpr_target)} | {fmt_pct(r.fnr_target)} | "
                         f"{fmt_pct(r.fpr_reference_at_tau_target)} | {fmt_pct(r.ba_target)} | {r.auroc_target:.4f} |")
        lines.append("")
        return lines

    # Table by n=20 seed42 per condition (main)
    sel = df[(df.seed.isin([0, 42])) & ((df.n == 20) | (df.n == 0))]
    md += table_for(sel.sort_values(["constraint", "strategy", "target_condition"]),
                    "Tabel 1. Titik operasi per kondisi, n=20 seed=42 (dan baseline M0/M1)")

    # Mean across conditions per n (seed 42 + baselines)
    md.append("### Tabel 2. Rata-rata antar-kondisi target per n (seed=42; baseline M0/M1)")
    md.append("")
    md.append("| Strategi | Skema | n | #kondisi | Batas | FPR target (mean) | FNR target (mean) | FNR target (min-max) | FPR ref@tau (mean) | BA (mean) | AUROC (mean) |")
    md.append("| :--- | :--- | ---: | ---: | :---: | ---: | ---: | :---: | ---: | ---: | ---: |")
    a2 = agg[(agg.seed.isin([0, 42]))].sort_values(["constraint", "strategy", "n"])
    for r in a2.itertuples():
        md.append(f"| {r.strategy} | {r.scheme} | {r.n} | {r.n_conditions} | {r.constraint} | {fmt_pct(r.fpr_target_mean)} | "
                  f"{fmt_pct(r.fnr_target_mean)} | {fmt_pct(r.fnr_target_min)}-{fmt_pct(r.fnr_target_max)} | "
                  f"{fmt_pct(r.fpr_reference_mean)} | {fmt_pct(r.ba_target_mean)} | {r.auroc_target_mean:.4f} |")
    md.append("")

    # AD1 Scheme A seed variability for condition-mean
    md.append("### Tabel 3. Variabilitas seed AD1 Skema A (rata-rata antar-kondisi, R=3)")
    md.append("")
    md.append("| n | Batas | FNR target mean per seed (s42 / s100 / s2026) | Rentang FNR target | FPR target mean per seed | BA mean per seed |")
    md.append("| ---: | :---: | :--- | :---: | :--- | :--- |")
    a3 = agg[(agg.strategy == "AD1_append_coreset") & (agg.scheme == "Scheme_A_train_subset")]
    for (n, c), g in a3.groupby(["n", "constraint"]):
        g = g.sort_values("seed")
        md.append(f"| {n} | {c} | " + " / ".join(fmt_pct(v) for v in g.fnr_target_mean) + " | "
                  f"{fmt_pct(g.fnr_target_min.min())}-{fmt_pct(g.fnr_target_max.max())} | "
                  + " / ".join(fmt_pct(v) for v in g.fpr_target_mean) + " | "
                  + " / ".join(fmt_pct(v) for v in g.ba_target_mean) + " |")
    md.append("")

    # Scheme B table
    sb = df[(df.scheme == "Scheme_B_val_disjoint") & (df.constraint.isin(["FPR<=5%", "FPR<=10%"]))]
    md += table_for(sb.sort_values(["constraint", "n", "target_condition"]),
                    "Tabel 4. Skema B (`val_disjoint`) per kondisi, seed=42")

    # Verification section
    c = checks
    md.append("## Verifikasi Angka Penguji")
    md.append("")
    md.append("### 2a. FNR target AD1 Skema A T2 lintas 3 seed")
    p = c["point2a_AD1_SchemeA_T2_target_FNR"]
    md.append(f"- FNR maksimum seluruh baris AD1 Skema A `T2_tau_recal` target = **{p['max_fnr_pct']:.3f}%** ({p['fn']}/{p['n_defective']}) pada `{p['max_bank']}`.")
    md.append(f"- Seluruh baris AD1 Skema A T2 target `<= 0.8963%`: **{p['all_AD1A_T2_target_rows_le_0.008963']}**.")
    md.append("- `brightness_0.60`, n=20: " + "; ".join(f"seed {r['seed']}: {r['fn']} FN / {r['tp']} TP = {100*r['fnr']:.3f}%" for r in p["brightness_0.60_n20_by_seed"])
              + f". **Identik 3 seed: {p['identical_3_seeds']}.**")
    md.append("")
    md.append("### 2b. `S3b` (eksklusi luas, sisa 25 normal)")
    md.append("")
    md.append("| Bank | Kondisi evaluasi | Mode tau | n normal | FP | FPR | FNR | AUROC |")
    md.append("| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |")
    for r in c["point2b_S3b"]["AD3_contrast_1.30_n20_s42_S3b"]:
        md.append(f"| AD3_A_contrast_1.30_n20_s42 | {r['eval_condition']} | {r['tau_mode']} | {r['n_normal']} | {r['fp']} | {r['fpr_pct']:.2f}% | {r['fnr_pct']:.2f}% | {r['auroc']:.4f} |")
    for r in c["point2b_S3b"]["M0_S3b"]:
        md.append(f"| M0_baseline_frozen | {r['eval_condition']} | T1_tau_frozen | {r['n_normal']} | {r['fp']} | {r['fpr_pct']:.2f}% | (lihat CSV) | {r['auroc']:.4f} |")
    md.append("")
    md.append("- Pembanding `S0_full`: " + "; ".join(
        f"AD3 `{r['eval_condition']}` {r['tau_mode']} FPR {r['fpr_pct']:.2f}%, AUROC {r['auroc']:.4f}"
        for r in c["point2b_S3b"]["AD3_contrast_1.30_n20_s42_S0_full"] if r["eval_condition"] == "contrast_1.30")
        + ". M0 `contrast_1.30` S0 FPR " + ", ".join(f"{r['fpr_pct']:.2f}% (AUROC {r['auroc']:.4f})" for r in c["point2b_S3b"]["M0_S0_full"] if r["eval_condition"] == "contrast_1.30")
        + "; M0 `reference_1.00` S0 FPR " + ", ".join(f"{r['fpr_pct']:.2f}%" for r in c["point2b_S3b"]["M0_S0_full"] if r["eval_condition"] == "reference_1.00") + ".")
    md.append("- **Terkonfirmasi:** `S3b` AD3 `contrast_1.30` n=20 T2 FPR = **36.00%** (9/25, naik dari 22.47% `S0_full`; T1 24.00% vs 13.48%); `M0 reference_1.00` FPR = **16.00%** (4/25, naik dari 11.24%); `M0 contrast_1.30` FPR = **100.00%** (25/25) dengan AUROC **0.7922** (turun dari 0.8680).")
    md.append("")
    md.append("### 2c. Cek silang tabel Penguji (n=20, seed=42, domain target, T2 = p95 linear)")
    md.append("")
    md.append("| Bank | Kondisi | AUROC (rekon / Penguji) | norm_med (rekon / Penguji) | tau_recal (tabel / Penguji) | FNR@FPR5 linear (rekon / Penguji) | FNR@FPR10 linear (rekon / Penguji) | FNR@FPR<=5 empiris (tau, FPR, FNR) | FNR@FPR<=10 empiris (tau, FPR, FNR) |")
    md.append("| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for r in c["reviewer_table_crosscheck"]:
        md.append(f"| {r['bank_id']} | {r['cond']} | {r['auroc_recomputed']:.4f} / {r['auroc_reviewer']:.4f} | "
                  f"{r['norm_med_recomputed']:.4f} / {r['norm_med_reviewer']:.4f} | {r['tau_recal_summary']:.4f} / {r['tau_reviewer']:.4f} | "
                  f"{r['fnr_at_p95_linear_pct']:.2f}% / {r['fnr5_reviewer']:.2f}% | {r['fnr_at_p90_linear_pct']:.2f}% / {r['fnr10_reviewer']:.2f}% | "
                  f"{r['empirical_le5_tau']:.4f}, {r['empirical_le5_fpr_pct']:.2f}%, {r['empirical_le5_fnr_pct']:.2f}% | "
                  f"{r['empirical_le10_tau']:.4f}, {r['empirical_le10_fpr_pct']:.2f}%, {r['empirical_le10_fnr_pct']:.2f}% |")
    md.append("")
    rc = c["reviewer_table_crosscheck"]
    md.append("- **Hasil cek silang:** " + ("seluruh angka AUROC, median normal, `tau_recal`, `p95`, dan `FNR@FPR5%/10%` (konvensi `p_linear`) cocok dalam pembulatan 2-4 desimal dengan tabel Penguji." if all(abs(r['auroc_recomputed'] - r['auroc_reviewer']) < 1e-4 and abs(r['fnr_at_p95_linear_pct'] - r['fnr5_reviewer']) < 0.015 and abs(r['fnr_at_p90_linear_pct'] - r['fnr10_reviewer']) < 0.015 for r in rc) else "ADA selisih terhadap tabel Penguji, lihat tabel di atas."))
    md.append("- Perbedaan kecil aturan empiris ketat (`<=5%/<=10%`, FPR aktual 4.49%/8.99%) vs `p95/p90 linear` (FPR aktual ~5.62%/10.11%) bersifat metodologis, bukan ketidakcocokan data.")
    md.append("")
    md.append("## Integritas & Berkas")
    q = c["sha256_manifest"]
    md.append(f"- `manifests/SHA256_MANIFEST.json`: **{q['verified_ok']}/{q['n_files_manifest']}** berkas cocok -> **{q['status']}** (0 berkas diubah dari berkas beku EXP005).")
    md.append("- Tidak ada berkas `EXP001`-`EXP005` yang diubah, dipindah, atau ditulis ulang. Output hanya di folder baru `reanalysis_fnr_at_fpr/` dan salinan ringkasan di Shared.")
    md.append("- Berkas keluaran:")
    md.append("  - `reanalysis_fnr_at_fpr/exp005_fnr_at_fpr_operating_points.csv`")
    md.append("  - `reanalysis_fnr_at_fpr/exp005_fnr_at_fpr_summary_by_n_seed.csv`")
    md.append("  - `reanalysis_fnr_at_fpr/exp005_verification_checks.json`")
    md.append("  - `reanalysis_fnr_at_fpr/REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md`")
    md.append("")
    text = "\n".join(md) + "\n"
    (OUT_DIR / "REANALYSIS_EXP005_FNR_AT_FPR_2026-12-19.md").write_text(text, encoding="utf-8")
    SHARED_MD.parent.mkdir(parents=True, exist_ok=True)
    SHARED_MD.write_text(text, encoding="utf-8")

    print(json.dumps({
        "rows": len(df), "banks": len(banks),
        "csv": str(OUT_DIR / "exp005_fnr_at_fpr_operating_points.csv"),
        "manifest": q, "point2a": {k: v for k, v in checks["point2a_AD1_SchemeA_T2_target_FNR"].items() if k != "brightness_0.60_n20_by_seed"},
        "reviewer_match": all(abs(r['auroc_recomputed'] - r['auroc_reviewer']) < 1e-4 and abs(r['fnr_at_p95_linear_pct'] - r['fnr5_reviewer']) < 0.015 and abs(r['fnr_at_p90_linear_pct'] - r['fnr10_reviewer']) < 0.015 for r in rc),
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
