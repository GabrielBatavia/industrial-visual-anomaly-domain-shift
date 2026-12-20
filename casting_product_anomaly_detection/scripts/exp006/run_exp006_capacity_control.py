"""EXP006 Blok 2: capacity-matched controls (330+20 & 350+20), locked margins, decomposition.

Build phase never scores test.csv. It writes LOCKED_MARGINS_EXP006.json after
computing Scheme-A base margins on val_calib_holdout_60 at reference_1.00.
Eval phase scores test.csv (acknowledged previously exposed set) and writes
capacity arm/decomposition tables and raw per-bank arrays for analysis.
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
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp006_core import (  # noqa: E402
    BASE_DIR, EVAL_LABEL, EXP_DIR, StageTimer, append_adapted_bank,
    atomic_write_json, build_base_bank, conformal_tau, create_model,
    ensure_dirs, get_condition_spec, get_m1_params, load_bank_checkpoint,
    load_config, load_splits, now_utc, release_model, resolve_scheme_subset,
    score_multi_bank, score_single_bank, sha256_file, sha256_tensor,
)


def cond_tag(c: str) -> str:
    return c.replace(".", "p")


def load_manifest(name: str) -> Dict[str, Any]:
    return json.loads((EXP_DIR / "manifests" / name).read_text(encoding="utf-8"))


def assert_smoke_passed() -> Dict[str, Any]:
    smoke = json.loads((EXP_DIR / "logs" / "smoke_test_exp006.json").read_text(encoding="utf-8"))
    if smoke.get("status") != "PASSED":
        raise SystemExit(f"smoke_test_exp006 status={smoke.get('status')}; refusing GPU execution")
    return smoke


def generate_capacity_control_specs(cfg: Dict[str, Any]) -> List[Dict[str, Any]]:
    targets = [c["condition_id"] for c in cfg["conditions"]["targets"]]
    specs: List[Dict[str, Any]] = []
    for scheme, base_suffix, adapt_n, adapt_seed in (("A", "330", 20, 42), ("B", "350", 20, 42)):
        for arch in ("M0", "M1", "B4"):
            base_id = f"{arch}_{base_suffix}"
            for c in targets:
                arm_cond = {
                    "target": c,
                    "clean": "reference_1.00",
                    "opposite": cfg["conditions"]["opposite_map"][c],
                }
                if arch in ("M1", "B4") and c in cfg["conditions"]["cross_clip_map"]:
                    arm_cond["cross_clip"] = cfg["conditions"]["cross_clip_map"][c]
                for arm, adapt_cond in arm_cond.items():
                    bank_id = f"CAP{scheme}_{arch}_{cond_tag(c)}_{arm}"
                    specs.append({
                        "bank_id": bank_id, "scheme": scheme, "arch": arch,
                        "base_bank_id": base_id, "target_condition": c,
                        "arm": arm, "adapt_condition": adapt_cond,
                        "n": int(adapt_n), "seed": int(adapt_seed),
                        "use_m1": arch != "M0",
                        "layers": ["layer3"] if arch == "B4" else ["layer2", "layer3"],
                    })
    return specs


def get_base_bank_info(cfg: Dict[str, Any], manifest: Dict[str, Any], scheme: str, arch: str) -> Dict[str, Any]:
    suffix = "330" if scheme == "A" else "350"
    bank_id = f"{arch}_{suffix}"
    if scheme == "A":
        tr, _, _ = load_splits(cfg)
        ids = manifest["scheme_A"]["base_image_ids"]
        if arch == "M0":
            z = np.load(EXP_DIR / "manifests" / "ZONES_train_base330_A.npz", allow_pickle=False)
            zmsg = {k: z[k] for k in z.files}
        else:
            z = np.load(EXP_DIR / "manifests" / "ZONES_train_base330_A.npz", allow_pickle=False)
            zmsg = {k: z[k] for k in z.files}
        dfb = tr[tr["image_id"].astype(str).isin(set(ids))].set_index("image_id").loc[ids].reset_index()
        # build_base_bank loads from its saved checkpoint; if missing, caller builds first.
        bank, ck, prov = load_bank_checkpoint(bank_id)
        return {"bank_id": bank_id, "bank_cpu": bank, "meta": ck["meta"], "provenance": prov}
    else:
        # historical base bank: use local metadata file if present, otherwise lightweight load
        bank, ck, prov = load_bank_checkpoint(bank_id) if (EXP_DIR / "checkpoints" / f"{bank_id}.pt").exists() else (None, None, None)
        if bank is not None:
            return {"bank_id": bank_id, "bank_cpu": bank, "meta": ck["meta"], "provenance": prov}
        meta_path = EXP_DIR / "logs" / f"base_{bank_id}_meta.json"
        if meta_path.exists():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        else:
            meta = {}
        return {"bank_id": bank_id, "bank_cpu": None, "meta": meta, "provenance": {}}


def ensure_base_banks(cfg: Dict[str, Any], manifest: Dict[str, Any], model23, model3) -> Dict[str, Any]:
    bases: Dict[str, Any] = {}
    z = np.load(EXP_DIR / "manifests" / "ZONES_train_base330_A.npz", allow_pickle=False)
    zones330 = z["zones"]
    ids330 = manifest["scheme_A"]["base_image_ids"]
    for scheme in ("A", "B"):
        for arch in ("M0", "M1", "B4"):
            suffix = "330" if scheme == "A" else "350"
            bank_id = f"{arch}_{suffix}"
            if scheme == "B":
                # build_base_bank for B returns historical bank and legacy provenance, no GPU build.
                b = build_base_bank(model23 if arch != "B4" else model3, cfg, manifest, "B", arch, zones330, ids330)
                # write local metadata log for convenience
                atomic_write_json(EXP_DIR / "logs" / f"base_{bank_id}_meta.json", b["meta"])
                bases[bank_id] = b
            else:
                mdl = model3 if arch == "B4" else model23
                b = build_base_bank(mdl, cfg, manifest, "A", arch, zones330, ids330)
                bases[bank_id] = b
    return bases


def lock_margins(cfg: Dict[str, Any], manifest: Dict[str, Any], bases: Dict[str, Any], model23, model3) -> Dict[str, Any]:
    lock_path = EXP_DIR / "manifests" / "LOCKED_MARGINS_EXP006.json"
    if lock_path.exists():
        return json.loads(lock_path.read_text(encoding="utf-8"))
    _, va, _ = load_splits(cfg)
    val_idx = manifest["scheme_B"]["val_calib_holdout_indices"]
    val60 = va.iloc[val_idx].reset_index(drop=True)
    assert val60["image_id"].astype(str).tolist() == manifest["scheme_B"]["val_calib_holdout_image_ids"]
    scheme_a_vals: Dict[str, Any] = {}
    for arch in ("M0", "M1", "B4"):
        bank_id = f"{arch}_330"
        b = bases[bank_id]
        mdl = model3 if arch == "B4" else model23
        use_m1 = arch != "M0"
        m1 = get_m1_params(cfg, "A") if use_m1 else None
        sc = score_single_bank(mdl, val60, "reference", 1.0, use_m1, m1, b["bank_cpu"], batch_size=16)["scores"]
        q25, q75 = np.percentile(sc, [25.0, 75.0], method="linear")
        iqr = float(q75 - q25)
        delta = 0.5 * iqr
        scheme_a_vals[arch] = {
            "bank_id": bank_id,
            "mean_val60": float(np.mean(sc)), "sd_val60": float(np.std(sc, ddof=1)),
            "iqr_val60": iqr, "delta_A": delta, "delta_G": delta,
            "theta_A": delta, "theta_G": delta,
        }
    # Verify Scheme-B locked values against EXP004 validation scores (no test.csv)
    z4 = np.load(BASE_DIR / cfg["paths"]["exp004_val_scores"], allow_pickle=True)
    key_map = {
        "M0": "val_scores__M0_baseline_frozen",
        "M1": "val_scores__M1_global_zscore_align",
        "B4": "val_scores__B4_Mbest_layer3_K5000",
    }
    scheme_b_check: Dict[str, Any] = {}
    locked_b = cfg["locked_constants"]["locked_margins_scheme_B"]
    for arch, key in key_map.items():
        arr80 = np.asarray(z4[key], dtype=np.float64)
        arr60 = arr80[np.asarray(val_idx, dtype=int)]
        q25, q75 = np.percentile(arr60, [25.0, 75.0], method="linear")
        delta = 0.5 * float(q75 - q25)
        scheme_b_check[arch] = {
            "mean_val60": float(np.mean(arr60)), "sd_val60": float(np.std(arr60, ddof=1)),
            "iqr_val60": float(q75 - q25), "delta_computed": delta,
            "delta_locked": float(locked_b[arch]),
            "rounded_4dp_matches": bool(round(delta, 4) == float(locked_b[arch])),
        }
    ok_b = all(v["rounded_4dp_matches"] for v in scheme_b_check.values())
    if not ok_b:
        raise RuntimeError(f"Scheme-B locked margin verification failed: {scheme_b_check}")
    bp = load_manifest("MASK_ZONE_BLUEPRINT.json")
    locked = {
        "created_utc": now_utc(),
        "experiment_id": cfg["experiment_id"],
        "locked_before_test_scoring": True,
        "test_csv_accessed_for_scores_or_metrics": False,
        "formula": "delta_A = delta_G = 0.50 * IQR(S_val_calib_holdout_60 on base_bank at reference_1.00); float64 linear percentiles",
        "epsilon_fnr": float(cfg["locked_constants"]["epsilon_fnr"]),
        "scheme_A_330": scheme_a_vals,
        "scheme_B_350": {
            arch: {
                "delta_A": float(cfg["locked_constants"]["locked_margins_scheme_B"][arch]),
                "delta_G": float(cfg["locked_constants"]["locked_margins_scheme_B"][arch]),
                **scheme_b_check[arch],
            } for arch in ("M0", "M1", "B4")
        },
        "scheme_B_verification_from_EXP004_val_scores": scheme_b_check,
        "mask_qc": bp["mask_qc"],
        "config_sha256": sha256_file(EXP_DIR / "configs" / "config_exp006.yaml"),
        "protocol_sha256": sha256_file(EXP_DIR / "protocol" / "EXP006_PROTOCOL_v1.md"),
    }
    atomic_write_json(lock_path, locked)
    return locked


def build_arms(cfg: Dict[str, Any], manifest: Dict[str, Any], bases: Dict[str, Any], model23, model3, specs: List[Dict[str, Any]]) -> None:
    # Zone maps for provenance
    tr, va, _ = load_splits(cfg)
    ztrA = np.load(EXP_DIR / "manifests" / "ZONES_train_350_A.npz", allow_pickle=False)
    zvaB = np.load(EXP_DIR / "manifests" / "ZONES_validation_B.npz", allow_pickle=False)
    zones_A = ztrA["zones"]; ids_A = ztrA["image_ids"].astype(str).tolist()
    zones_B = zvaB["zones"]; ids_B = zvaB["image_ids"].astype(str).tolist()
    # Check row ordering matches dataframes
    assert ids_A == tr["image_id"].astype(str).tolist()
    assert ids_B == va["image_id"].astype(str).tolist()
    built_meta: List[Dict[str, Any]] = []
    for i, s in enumerate(specs, start=1):
        mdl = model3 if s["layers"] == ["layer3"] else model23
        base = bases[s["base_bank_id"]]
        zones = zones_A if s["scheme"] == "A" else zones_B
        ids = ids_A if s["scheme"] == "A" else ids_B
        t0 = time.perf_counter()
        out = append_adapted_bank(
            mdl, cfg, manifest, base, s["bank_id"], s["arch"], s["scheme"],
            s["n"], s["seed"], s["adapt_condition"], zones, ids, overwrite=False,
        )
        meta = out["meta"]
        meta["target_condition"] = s["target_condition"]
        meta["arm"] = s["arm"]
        meta["adapt_condition"] = s["adapt_condition"]
        meta["base_bank_id"] = s["base_bank_id"]
        atomic_write_json(EXP_DIR / "logs" / f"bank_meta_{s['bank_id']}.json", meta)
        built_meta.append(meta)
        if i % 10 == 0 or i == len(specs):
            print(f"[build arms {i}/{len(specs)}] {s['bank_id']} {time.perf_counter()-t0:.2f}s", flush=True)
    cap_manifest = {
        "created_utc": now_utc(), "experiment_id": cfg["experiment_id"],
        "evaluation_label": EVAL_LABEL, "n_arms": len(specs),
        "arms": specs,
        "base_banks": {k: {kk: vv for kk, vv in v["meta"].items() if kk != "m1_params"} for k, v in bases.items()},
        "checkpoint_dir": "checkpoints/",
    }
    atomic_write_json(EXP_DIR / "manifests" / "CAPACITY_CONTROL_MANIFEST.json", cap_manifest)


def eval_arms(cfg: Dict[str, Any], manifest: Dict[str, Any], specs: List[Dict[str, Any]], model23, model3) -> None:
    tr, va, te = load_splits(cfg)
    y_test = te["numeric_label"].to_numpy(dtype=int)
    val_idx = manifest["scheme_B"]["val_calib_holdout_indices"]
    val60 = va.iloc[val_idx].reset_index(drop=True)
    cap_dir = EXP_DIR / "scores" / "capacity"
    cap_dir.mkdir(parents=True, exist_ok=True)
    lock = load_manifest("LOCKED_MARGINS_EXP006.json")

    # Group specs by (scheme, arch, target_condition)
    groups: Dict[Tuple[str, str, str], List[Dict[str, Any]]] = {}
    for s in specs:
        groups.setdefault((s["scheme"], s["arch"], s["target_condition"]), []).append(s)

    arm_rows: List[Dict[str, Any]] = []
    decomp_rows: List[Dict[str, Any]] = []
    for gi, ((scheme, arch, target_cond), group_specs) in enumerate(sorted(groups.items()), start=1):
        suffix = "330" if scheme == "A" else "350"
        base_id = f"{arch}_{suffix}"
        base_npz_path = cap_dir / f"BASE_{scheme}_{arch}_{cond_tag(target_cond)}.npz"
        all_cached = base_npz_path.exists() and all((cap_dir / f"{s['bank_id']}.npz").exists() for s in group_specs)
        t0 = time.perf_counter()
        arm_metrics: Dict[str, Dict[str, Any]] = {}
        if all_cached:
            try:
                for s in group_specs:
                    bid = s["bank_id"]
                    z = np.load(cap_dir / f"{bid}.npz", allow_pickle=False)
                    arm_test = z["test_scores"].astype(np.float64)
                    arm_val = z["val_scores"].astype(np.float64)
                    R = z["R"].astype(np.float64)
                    Rold = z["Rold"].astype(np.float64)
                    Rnew = z["Rnew"].astype(np.float64)
                    meta_p = EXP_DIR / "logs" / f"bank_meta_{bid}.json"
                    k_tot = int(json.loads(meta_p.read_text(encoding="utf-8"))["K_total"]) if meta_p.exists() else 7048
                    tau5, k5, n5, q5 = conformal_tau(arm_val, 0.05)
                    tau10, k10, n10, q10 = conformal_tau(arm_val, 0.10)
                    pred_def = arm_test >= tau5
                    fpr = float(np.mean(pred_def[y_test == 0]))
                    fnr = float(np.mean(~pred_def[y_test == 1]))
                    arm_rows.append({
                        "bank_id": bid, "base_bank_id": base_id, "scheme": scheme, "arch": arch,
                        "target_condition": target_cond, "arm": s["arm"],
                        "adapt_condition": s["adapt_condition"], "n": s["n"], "seed": s["seed"],
                        "K_total": k_tot,
                        "tau_conf_p5": tau5, "tau_conf_p10": tau10,
                        "val_calib_n": n5, "k_p5": k5,
                        "test_FPR_at_tau_p5": fpr, "test_FNR_at_tau_p5": fnr,
                        "mean_R_normal": float(np.mean(R[y_test == 0])),
                        "mean_R_defective": float(np.mean(R[y_test == 1])),
                        "mean_Rold_normal": float(np.mean(Rold[y_test == 0])),
                        "mean_Rold_defective": float(np.mean(Rold[y_test == 1])),
                        "mean_Rnew_normal": float(np.mean(Rnew[y_test == 0])),
                        "mean_Rnew_defective": float(np.mean(Rnew[y_test == 1])),
                        "n_test_normal": int(np.sum(y_test == 0)), "n_test_defective": int(np.sum(y_test == 1)),
                        "evaluation_label": EVAL_LABEL,
                    })
                    arm_metrics[s["arm"]] = {
                        "bank_id": bid, "test_scores": arm_test, "R": R, "Rold": Rold, "Rnew": Rnew,
                        "fpr": fpr, "fnr": fnr, "tau5": tau5, "tau10": tau10,
                    }
            except Exception as exc:
                print(f"[resume miss {scheme}/{arch}/{target_cond}] {exc}; recomputing", flush=True)
                all_cached = False
                arm_metrics.clear()
        if not all_cached:
            model = model3 if arch == "B4" else model23
            use_m1 = arch != "M0"
            m1 = get_m1_params(cfg, scheme) if use_m1 else None
            fam, par = get_condition_spec(cfg, target_cond)
            # Load base bank and arm banks
            base_bank, base_ck, base_prov = load_bank_checkpoint(base_id)
            entries = [{"key": base_id, "bank_cpu": base_bank}]
            for s in group_specs:
                bank, ck, prov = load_bank_checkpoint(s["bank_id"])
                entries.append({"key": s["bank_id"], "bank_cpu": bank})
            # Validation scores at target condition (for T_conf_target operational gate)
            val_res = score_multi_bank(
                model, val60, fam, par, use_m1, m1, entries, cfg,
                batch_size=int(cfg["environment"]["batch_size_validation"]),
            )
            # Test scores with patch scores for decomposition
            for e in entries:
                e.pop("bank_gpu", None); e.pop("_scores", None); e.pop("_patches", None)
            test_res = score_multi_bank(
                model, te, fam, par, use_m1, m1, entries, cfg,
                batch_size=int(cfg["environment"]["batch_size_inference"]),
                return_patch_scores=True,
            )
            base_patch = test_res[base_id]["patch_scores"]
            base_test_scores = test_res[base_id]["scores"]
            base_val_scores = val_res[base_id]["scores"]
            # Save base group reference scores
            np.savez_compressed(
                base_npz_path,
                bank_id=np.array(base_id), scheme=np.array(scheme), arch=np.array(arch),
                condition_id=np.array(target_cond), val_scores=base_val_scores.astype(np.float64),
                test_scores=base_test_scores.astype(np.float64),
            )
            # Decomposition and arm metrics
            max0 = np.max(base_patch, axis=1).astype(np.float64)
            p0 = np.argmax(base_patch, axis=1).astype(np.int64)
            for s in group_specs:
                bid = s["bank_id"]
                entry = entries[[e["key"] for e in entries].index(bid)]
                da_patch = test_res[bid]["patch_scores"]
                arm_test = test_res[bid]["scores"]
                arm_val = val_res[bid]["scores"]
                maxa = np.max(da_patch, axis=1).astype(np.float64)
                pa = np.argmax(da_patch, axis=1).astype(np.int64)
                rows = np.arange(len(te))
                d0_p0 = base_patch[rows, p0].astype(np.float64)
                da_p0 = da_patch[rows, p0].astype(np.float64)
                d0_pa = base_patch[rows, pa].astype(np.float64)
                da_pa = maxa
                R = max0 - maxa
                Rold = d0_p0 - da_p0
                Rnew = d0_pa - da_pa
                # Save raw decomposition arrays
                np.savez_compressed(
                    cap_dir / f"{bid}.npz",
                    bank_id=np.array(bid), base_bank_id=np.array(base_id),
                    scheme=np.array(scheme), arch=np.array(arch), arm=np.array(s["arm"]),
                    target_condition=np.array(target_cond), adapt_condition=np.array(s["adapt_condition"]),
                    image_ids=te["image_id"].astype(str).to_numpy(dtype="U96"),
                    y_true=y_test.astype(np.int8),
                    test_scores=arm_test.astype(np.float64), val_scores=arm_val.astype(np.float64),
                    base_test_scores=base_test_scores.astype(np.float64),
                    base_val_scores=base_val_scores.astype(np.float64),
                    R=R, Rold=Rold, Rnew=Rnew, max0=max0, maxa=maxa,
                    p0=p0, pa=pa, d0_p0=d0_p0, da_p0=da_p0, d0_pa=d0_pa, da_pa=da_pa,
                )
                tau5, k5, n5, q5 = conformal_tau(arm_val, 0.05)
                tau10, k10, n10, q10 = conformal_tau(arm_val, 0.10)
                pred_def = arm_test >= tau5
                fpr = float(np.mean(pred_def[y_test == 0]))
                fnr = float(np.mean(~pred_def[y_test == 1]))
                row = {
                    "bank_id": bid, "base_bank_id": base_id, "scheme": scheme, "arch": arch,
                    "target_condition": target_cond, "arm": s["arm"],
                    "adapt_condition": s["adapt_condition"], "n": s["n"], "seed": s["seed"],
                    "K_total": int(len(entry["bank_cpu"])),
                    "tau_conf_p5": tau5, "tau_conf_p10": tau10,
                    "val_calib_n": n5, "k_p5": k5,
                    "test_FPR_at_tau_p5": fpr, "test_FNR_at_tau_p5": fnr,
                    "mean_R_normal": float(np.mean(R[y_test == 0])),
                    "mean_R_defective": float(np.mean(R[y_test == 1])),
                    "mean_Rold_normal": float(np.mean(Rold[y_test == 0])),
                    "mean_Rold_defective": float(np.mean(Rold[y_test == 1])),
                    "mean_Rnew_normal": float(np.mean(Rnew[y_test == 0])),
                    "mean_Rnew_defective": float(np.mean(Rnew[y_test == 1])),
                    "n_test_normal": int(np.sum(y_test == 0)), "n_test_defective": int(np.sum(y_test == 1)),
                    "evaluation_label": EVAL_LABEL,
                }
                arm_rows.append(row)
                arm_metrics[s["arm"]] = {
                    "bank_id": bid, "test_scores": arm_test, "R": R, "Rold": Rold, "Rnew": Rnew,
                    "fpr": fpr, "fnr": fnr, "tau5": tau5, "tau10": tau10,
                }
            del test_res, val_res, entries, base_patch
            torch.cuda.empty_cache()
        # Decomposition comparative rows for target vs clean/opposite/cross_clip
        if "target" in arm_metrics:
            target_R = arm_metrics["target"]["R"]
            for j in ("clean", "opposite", "cross_clip"):
                if j not in arm_metrics:
                    continue
                Rj = arm_metrics[j]["R"]
                D = target_R - Rj
                A_j = float(np.mean(D[y_test == 0]))
                A_j_def = float(np.mean(D[y_test == 1]))
                G_j = float(A_j - A_j_def)
                delta_A = float(
                    (lock["scheme_A_330"][arch]["delta_A"] if scheme == "A" else lock["scheme_B_350"][arch]["delta_A"])
                )
                delta_G = delta_A
                # Operational gate at tau_conf own target calibration for each arm
                fnr_arm = arm_metrics[j]["fnr"]
                fnr_target = arm_metrics["target"]["fnr"]
                decomp_rows.append({
                    "scheme": scheme, "arch": arch, "target_condition": target_cond,
                    "target_bank_id": arm_metrics["target"]["bank_id"],
                    "comparator_arm": j, "comparator_bank_id": arm_metrics[j]["bank_id"],
                    "A_j_normal_mean_D": A_j, "D_defective_mean": A_j_def, "G_j": G_j,
                    "delta_A_locked": delta_A, "delta_G_locked": delta_G,
                    "A_j_above_delta": bool(A_j > delta_A), "G_j_above_delta": bool(G_j > delta_G),
                    "FNR_target_at_tau_p5": fnr_target, "FNR_comparator_at_tau_p5": fnr_arm,
                    "FNR_diff_target_minus_comparator": float(fnr_target - fnr_arm),
                    "B_equiv_seed42": True, "evaluation_label": EVAL_LABEL,
                })
        print(f"[eval group {gi}/{len(groups)}] {scheme}/{arch}/{target_cond} K_arms={len(group_specs)} cached={all_cached} {time.perf_counter()-t0:.1f}s", flush=True)
    pd.DataFrame(arm_rows).to_csv(EXP_DIR / "tables" / "exp006_capacity_arms.csv", index=False)
    pd.DataFrame(decomp_rows).to_csv(EXP_DIR / "tables" / "exp006_capacity_decomposition.csv", index=False)
    print(f"Saved capacity tables: arms={len(arm_rows)}, decomp={len(decomp_rows)}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["build", "eval", "all"], default="all")
    args = ap.parse_args()
    ensure_dirs()
    smoke = assert_smoke_passed()
    cfg = load_config()
    manifest = load_manifest("EXP006_SPLIT_MANIFEST.json")
    timer = StageTimer(stage="block2_capacity")
    t0 = time.perf_counter()
    specs = generate_capacity_control_specs(cfg)
    device = torch.device("cuda")
    print(f"EXP006 Block2 phase={args.phase} specs={len(specs)} start={now_utc()}", flush=True)
    model23 = create_model(("layer2", "layer3"), device)
    model3 = create_model(("layer3",), device)
    try:
        if args.phase in ("build", "all"):
            t1 = time.perf_counter()
            bases = ensure_base_banks(cfg, manifest, model23, model3)
            print(f"[base330] built/loaded in {time.perf_counter()-t1:.1f}s", flush=True)
            timer.add("ensure_base_banks_and_blocks", time.perf_counter() - t1)
            t1 = time.perf_counter()
            locked = lock_margins(cfg, manifest, bases, model23, model3)
            print(f"[locked margins] {json.dumps(locked['scheme_A_330'])}", flush=True)
            timer.add("lock_margins", time.perf_counter() - t1)
            t1 = time.perf_counter()
            build_arms(cfg, manifest, bases, model23, model3, specs)
            timer.add("build_capacity_arms", time.perf_counter() - t1, n_arms=len(specs))
        if args.phase in ("eval", "all"):
            t1 = time.perf_counter()
            eval_arms(cfg, manifest, specs, model23, model3)
            timer.add("eval_capacity_arms", time.perf_counter() - t1, n_arms=len(specs))
    finally:
        release_model(model23)
        release_model(model3)
    timer.add("block2_total", time.perf_counter() - t0, phase=args.phase)
    print(f"EXP006 Block2 phase={args.phase} DONE in {time.perf_counter()-t0:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
