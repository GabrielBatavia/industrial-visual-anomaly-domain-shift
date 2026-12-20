"""EXP006 Blok 1: non-oracle split-conformal calibration on val_calib_holdout_60.

Uses only validation holdout images (never test.csv). Writes:
  scores/val_shifted_scores_float64.npz
  tables/exp006_calibration_taus.csv
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp006_core import (  # noqa: E402
    EVAL_LABEL, EXP_DIR, StageTimer, atomic_write_json, conformal_tau,
    create_model, ensure_dirs, get_condition_spec, get_m1_params,
    load_bank_checkpoint, load_config, load_splits, max_condition_scores,
    now_utc, release_model, score_multi_bank,
)


def load_json(name: str) -> Dict[str, Any]:
    return json.loads((EXP_DIR / "manifests" / name).read_text(encoding="utf-8"))


def build_jobs(cfg: Dict[str, Any]) -> Tuple[Dict[str, Dict[str, Any]], List[Tuple[Tuple[str, Tuple[str, ...], bool, str], List[str]]]]:
    C6 = list(cfg["conditions"]["C6"])
    info: Dict[str, Dict[str, Any]] = {}
    jobs_by_bank: Dict[str, List[str]] = {}

    def add_bank(bid: str, scheme: str, layers: Tuple[str, ...], use_m1: bool, conds: List[str], primary_cond: str, kind: str):
        info[bid] = {"scheme": scheme, "layers": list(layers), "use_m1": use_m1,
                     "conditions": list(dict.fromkeys(conds)), "primary_condition": primary_cond, "kind": kind}
        jobs_by_bank[bid] = list(dict.fromkeys(conds))

    # Base banks all C6
    for scheme, suffix in (("A", "330"), ("B", "350")):
        add_bank(f"M0_{suffix}", scheme, ("layer2", "layer3"), False, C6, "reference_1.00", "base")
        add_bank(f"M1_{suffix}", scheme, ("layer2", "layer3"), True, C6, "reference_1.00", "base")
        add_bank(f"B4_{suffix}", scheme, ("layer3",), True, C6, "reference_1.00", "base")

    # Capacity arms: target condition only (tau_conf_target operational gate)
    cap = load_json("CAPACITY_CONTROL_MANIFEST.json")
    for s in cap["arms"]:
        add_bank(s["bank_id"], s["scheme"], tuple(s["layers"]), bool(s["use_m1"]),
                 [s["target_condition"]], s["target_condition"], f"capacity_{s['arm']}")

    # Block4 symmetry banks: target + reference; Scheme-B primary additionally full C6
    b4 = load_json("B4_AD1_SYMMETRY_MANIFEST.json")
    for s in b4["specs"]:
        conds = [s["target_condition"], "reference_1.00"]
        if s["scheme"] == "B" and s["primary"]:
            conds = C6
        add_bank(s["bank_id"], s["scheme"], tuple(s["layers"]), True,
                 conds, s["target_condition"], f"b4_{'primary' if s['primary'] else 'sensitivity'}")

    # Group by (scheme, layers, use_m1, condition)
    groups: Dict[Tuple[str, Tuple[str, ...], bool, str], List[str]] = {}
    for bid, d in info.items():
        for c in d["conditions"]:
            key = (d["scheme"], tuple(d["layers"]), bool(d["use_m1"]), c)
            groups.setdefault(key, []).append(bid)
    return info, sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2], C6.index(kv[0][3])))


def main() -> int:
    ensure_dirs()
    smoke = json.loads((EXP_DIR / "logs" / "smoke_test_exp006.json").read_text(encoding="utf-8"))
    if smoke.get("status") != "PASSED":
        raise SystemExit("smoke_test_exp006 not PASSED")
    if not (EXP_DIR / "manifests" / "LOCKED_MARGINS_EXP006.json").exists():
        raise SystemExit("LOCKED_MARGINS_EXP006.json missing; refusing calibration/test phase")
    cfg = load_config()
    manifest = load_json("EXP006_SPLIT_MANIFEST.json")
    _, va, _ = load_splits(cfg)
    val_idx = manifest["scheme_B"]["val_calib_holdout_indices"]
    val60 = va.iloc[val_idx].reset_index(drop=True)
    info, groups = build_jobs(cfg)
    C6 = list(cfg["conditions"]["C6"])
    print(f"EXP006 calibration: banks={len(info)} groups={len(groups)} val_n={len(val60)} start={now_utc()}", flush=True)
    device = torch.device("cuda")
    model23 = create_model(("layer2", "layer3"), device)
    model3 = create_model(("layer3",), device)
    timer = StageTimer(stage="block1_calibration")
    t_all = time.perf_counter()
    accum: Dict[str, Dict[str, np.ndarray]] = {bid: {} for bid in info}
    try:
        for gi, ((scheme, layers, use_m1, cond), bank_ids) in enumerate(groups, start=1):
            fam, par = get_condition_spec(cfg, cond)
            mdl = model3 if layers == ("layer3",) else model23
            m1 = get_m1_params(cfg, scheme) if use_m1 else None
            # Chunk banks to bound VRAM
            for c0 in range(0, len(bank_ids), 18):
                chunk = bank_ids[c0:c0 + 18]
                entries = []
                for bid in chunk:
                    bank, ck, prov = load_bank_checkpoint(bid)
                    entries.append({"key": bid, "bank_cpu": bank})
                res = score_multi_bank(
                    mdl, val60, fam, par, use_m1, m1, entries, cfg,
                    batch_size=int(cfg["environment"]["batch_size_validation"]),
                )
                for bid in chunk:
                    accum[bid][cond] = res[bid]["scores"].astype(np.float64)
                del entries, res
                torch.cuda.empty_cache()
            if gi % 10 == 0 or gi == len(groups):
                print(f"[calib {gi}/{len(groups)}] {scheme}/{layers}/{use_m1}/{cond} banks={len(bank_ids)}", flush=True)
        timer.add("calibration_forward", time.perf_counter() - t_all, n_banks=len(info))
    finally:
        release_model(model23)
        release_model(model3)

    # Assemble NPZ and tau tables
    zip_out: Dict[str, Any] = {
        "created_utc": np.array(now_utc()),
        "evaluation_label": np.array(EVAL_LABEL),
        "val_calib_holdout_image_ids_60": val60["image_id"].astype(str).to_numpy(dtype="U96"),
        "condition_ids_C6": np.asarray(C6, dtype="U32"),
        "condition_ids_C4": np.asarray(cfg["conditions"]["C4"], dtype="U32"),
    }
    rows: List[Dict[str, Any]] = []
    for bid, d in info.items():
        conds = d["conditions"]
        mat = np.stack([accum[bid][c] for c in conds], axis=0) if len(conds) > 1 else accum[bid][conds[0]][None, :]
        zip_out[f"condition_order__{bid}"] = np.asarray(conds, dtype="U32")
        zip_out[f"val_shift_scores__{bid}"] = mat
        for j, c in enumerate(conds):
            arr = mat[j].astype(np.float64)
            zip_out[f"val_shift_scores__{bid}__{c}"] = arr
            t5, k5, n5, q5 = conformal_tau(arr, 0.05)
            t10, k10, n10, q10 = conformal_tau(arr, 0.10)
            zip_out[f"tau_conf_p5__{bid}__{c}"] = np.array(t5, dtype=np.float64)
            zip_out[f"tau_conf_p10__{bid}__{c}"] = np.array(t10, dtype=np.float64)
        primary = d["primary_condition"]
        arr_p = accum[bid][primary].astype(np.float64)
        t5, k5, n5, q5 = conformal_tau(arr_p, 0.05)
        t10, k10, n10, q10 = conformal_tau(arr_p, 0.10)
        zip_out[f"primary_condition__{bid}"] = np.array(primary)
        zip_out[f"tau_conf_p5__{bid}"] = np.array(t5, dtype=np.float64)
        zip_out[f"tau_conf_p10__{bid}"] = np.array(t10, dtype=np.float64)
        row = {
            "bank_id": bid, "kind": d["kind"], "scheme": d["scheme"],
            "condition_id": primary, "val_n": len(arr_p),
            "tau_conf_p5": t5, "k_p5": k5, "q_p5": q5,
            "tau_conf_p10": t10, "k_p10": k10, "q_p10": q10,
            "quantile_linear_p95": float(np.percentile(arr_p, 95.0, method="linear")),
            "quantile_linear_p90": float(np.percentile(arr_p, 90.0, method="linear")),
            "conformal_marginal_bound_p5": 3.0 / 61.0,
            "conformal_marginal_bound_p10": 6.0 / 61.0,
            "evaluation_label": EVAL_LABEL,
        }
        if set(C6).issubset(set(conds)):
            M6 = np.max(mat[[conds.index(c) for c in C6]], axis=0).astype(np.float64)
            tj5, kj5, nj5, qj5 = conformal_tau(M6, 0.05)
            tj10, kj10, nj10, qj10 = conformal_tau(M6, 0.10)
            zip_out[f"joint_C6_vals__{bid}"] = M6
            zip_out[f"tau_conf_joint_p5__{bid}"] = np.array(tj5, dtype=np.float64)
            zip_out[f"tau_conf_joint_p10__{bid}"] = np.array(tj10, dtype=np.float64)
            row.update({"tau_joint_C6_p5": tj5, "q_joint_C6_p5": qj5,
                        "tau_joint_C6_p10": tj10, "q_joint_C6_p10": qj10})
            C4 = list(cfg["conditions"]["C4"])
            M4 = np.max(mat[[conds.index(c) for c in C4]], axis=0).astype(np.float64)
            tj45, _, _, qj45 = conformal_tau(M4, 0.05)
            tj410, _, _, qj410 = conformal_tau(M4, 0.10)
            zip_out[f"tau_conf_joint_C4_p5__{bid}"] = np.array(tj45, dtype=np.float64)
            zip_out[f"tau_conf_joint_C4_p10__{bid}"] = np.array(tj410, dtype=np.float64)
            row.update({"tau_joint_C4_p5": tj45, "tau_joint_C4_p10": tj410})
        rows.append(row)
    np.savez_compressed(EXP_DIR / "scores" / "val_shifted_scores_float64.npz", **zip_out)
    pd.DataFrame(rows).to_csv(EXP_DIR / "tables" / "exp006_calibration_taus.csv", index=False)
    timer.add("calibration_total", time.perf_counter() - t_all, n_banks=len(info))
    atomic_write_json(EXP_DIR / "manifests" / "CALIBRATION_MANIFEST.json", {
        "created_utc": now_utc(), "n_banks": len(info), "n_groups": len(groups),
        "val_n": int(len(val60)), "val_image_ids": val60["image_id"].astype(str).tolist(),
        "condition_ids_C6": C6, "alpha": [0.05, 0.10], "k_p5": 58, "k_p10": 55,
        "estimator": "split_conformal_nextafter_float64",
        "test_csv_scored": False, "evaluation_label": EVAL_LABEL,
    })
    print(f"Calibration DONE in {time.perf_counter()-t_all:.1f}s banks={len(info)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
