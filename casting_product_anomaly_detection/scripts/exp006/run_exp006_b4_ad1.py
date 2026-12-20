"""EXP006 Blok 4: symmetric B4+AD1 vs AD3 across Scheme A (330+20) and Scheme B (350+20).

Build phase writes only EXP006 adaptation checkpoints from train/validation
sources (no test scoring). Eval phase scores the previously-exposed test set and
writes per-bank float64 score NPZs for the primary Holm family.
"""
from __future__ import annotations

import argparse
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
    BASE_DIR, EVAL_LABEL, EXP_DIR, StageTimer, append_adapted_bank,
    atomic_write_json, create_model, ensure_dirs, get_condition_spec,
    get_m1_params, load_bank_checkpoint, load_config, load_splits, now_utc,
    release_model, score_multi_bank, sha256_file,
)


def cond_tag(c: str) -> str:
    return c.replace(".", "p")


def load_manifest(name: str) -> Dict[str, Any]:
    return json.loads((EXP_DIR / "manifests" / name).read_text(encoding="utf-8"))


def assert_smoke_passed() -> Dict[str, Any]:
    smoke = json.loads((EXP_DIR / "logs" / "smoke_test_exp006.json").read_text(encoding="utf-8"))
    if smoke.get("status") != "PASSED":
        raise SystemExit(f"smoke_test_exp006 status={smoke.get('status')}; refusing execution")
    return smoke


def generate_b4_ad1_specs(cfg: Dict[str, Any]) -> List[Dict[str, Any]]:
    targets = [c["condition_id"] for c in cfg["conditions"]["targets"]]
    specs: List[Dict[str, Any]] = []
    for scheme, suffix in (("A", "330"), ("B", "350")):
        seeds_by_n = {
            5: [42], 10: [42],
            20: ([42, 100, 2026] if scheme == "A" else [42]),
        }
        for arch in ("AD3", "B4_AD1"):
            base_id = ("M1_" if arch == "AD3" else "B4_") + suffix
            for c in targets:
                for n in (5, 10, 20):
                    for seed in seeds_by_n[n]:
                        bank_id = f"{arch}_{scheme}_{cond_tag(c)}_n{n}_s{seed}"
                        specs.append({
                            "bank_id": bank_id, "scheme": scheme, "arch": arch,
                            "base_bank_id": base_id, "target_condition": c,
                            "n": int(n), "seed": int(seed),
                            "adapt_condition": c,
                            "layers": ["layer3"] if arch == "B4_AD1" else ["layer2", "layer3"],
                            "primary": bool(n == 20 and seed == 42),
                        })
    return specs


def build_banks(cfg: Dict[str, Any], manifest: Dict[str, Any], specs: List[Dict[str, Any]], model23, model3) -> None:
    tr, va, _ = load_splits(cfg)
    ztrA = np.load(EXP_DIR / "manifests" / "ZONES_train_350_A.npz", allow_pickle=False)
    zvaB = np.load(EXP_DIR / "manifests" / "ZONES_validation_B.npz", allow_pickle=False)
    zones_A = ztrA["zones"]; ids_A = ztrA["image_ids"].astype(str).tolist()
    zones_B = zvaB["zones"]; ids_B = zvaB["image_ids"].astype(str).tolist()
    assert ids_A == tr["image_id"].astype(str).tolist()
    assert ids_B == va["image_id"].astype(str).tolist()
    bases: Dict[str, Any] = {}
    for scheme, suffix in (("A", "330"), ("B", "350")):
        for arch in ("M1", "B4"):
            bid = f"{arch}_{suffix}"
            bank, ck, prov = load_bank_checkpoint(bid)
            bases[bid] = {"bank_id": bid, "bank_cpu": bank, "meta": ck["meta"], "provenance": prov}
    for i, s in enumerate(specs, start=1):
        mdl = model3 if s["arch"] == "B4_AD1" else model23
        zones = zones_A if s["scheme"] == "A" else zones_B
        ids = ids_A if s["scheme"] == "A" else ids_B
        out = append_adapted_bank(
            mdl, cfg, manifest, bases[s["base_bank_id"]], s["bank_id"], s["arch"],
            s["scheme"], s["n"], s["seed"], s["adapt_condition"], zones, ids, overwrite=False,
        )
        meta = out["meta"]
        meta["target_condition"] = s["target_condition"]
        meta["primary"] = s["primary"]
        atomic_write_json(EXP_DIR / "logs" / f"bank_meta_{s['bank_id']}.json", meta)
        if i % 10 == 0 or i == len(specs):
            print(f"[b4 build {i}/{len(specs)}] {s['bank_id']} {out['meta']['build_seconds']:.2f}s", flush=True)
    man = {
        "created_utc": now_utc(), "experiment_id": cfg["experiment_id"],
        "evaluation_label": EVAL_LABEL, "n_banks": len(specs), "specs": specs,
        "base_banks": {k: v["meta"] for k, v in bases.items()},
    }
    atomic_write_json(EXP_DIR / "manifests" / "B4_AD1_SYMMETRY_MANIFEST.json", man)


def _save_bank_scores(path: Path, bid: str, spec: Dict[str, Any], cond_map: Dict[str, int],
                      test_scores: np.ndarray, val_scores: np.ndarray, cond_ids: List[str]) -> None:
    np.savez_compressed(
        path, bank_id=np.array(bid), scheme=np.array(spec["scheme"]),
        arch=np.array(spec["arch"]), target_condition=np.array(spec["target_condition"]),
        n=np.array(spec["n"], dtype=np.int32), seed=np.array(spec["seed"], dtype=np.int32),
        primary=np.array(spec["primary"], dtype=bool),
        condition_ids=np.asarray(cond_ids, dtype="U32"),
        test_scores=test_scores.astype(np.float64),
        val_scores=val_scores.astype(np.float64),
        image_ids=np.asarray(cond_ids, dtype="U1")[:0],  # placeholder replaced by caller data
        evaluation_label=np.array(EVAL_LABEL),
    )


def eval_banks(cfg: Dict[str, Any], manifest: Dict[str, Any], specs: List[Dict[str, Any]], model23, model3) -> None:
    _, va, te = load_splits(cfg)
    val_idx = manifest["scheme_B"]["val_calib_holdout_indices"]
    val60 = va.iloc[val_idx].reset_index(drop=True)
    assert val60["image_id"].astype(str).tolist() == manifest["scheme_B"]["val_calib_holdout_image_ids"]
    y_test = te["numeric_label"].to_numpy(dtype=int)
    out_dir = EXP_DIR / "scores" / "b4_ad1"
    out_dir.mkdir(parents=True, exist_ok=True)
    C6 = list(cfg["conditions"]["C6"])
    cidx = {c: j for j, c in enumerate(C6)}
    base_suffix = {"A": "330", "B": "350"}

    # Base banks: all C6 conditions, test + val60
    for scheme in ("A", "B"):
        for arch in ("M1", "B4"):
            bid = f"{arch}_{base_suffix[scheme]}"
            bank, ck, prov = load_bank_checkpoint(bid)
            mdl = model3 if arch == "B4" else model23
            m1 = get_m1_params(cfg, scheme)
            test_arr = np.full((len(C6), len(te)), np.nan, dtype=np.float64)
            val_arr = np.full((len(C6), len(val60)), np.nan, dtype=np.float64)
            for c in C6:
                fam, par = get_condition_spec(cfg, c)
                res = score_multi_bank(mdl, te, fam, par, True, m1,
                                       [{"key": bid, "bank_cpu": bank}], cfg,
                                       batch_size=int(cfg["environment"]["batch_size_inference"]))
                test_arr[cidx[c]] = res[bid]["scores"]
                resv = score_multi_bank(mdl, val60, fam, par, True, m1,
                                        [{"key": bid, "bank_cpu": bank}], cfg,
                                        batch_size=int(cfg["environment"]["batch_size_validation"]))
                val_arr[cidx[c]] = resv[bid]["scores"]
                print(f"[base {bid}/{c}] done", flush=True)
            np.savez_compressed(
                out_dir / f"BASE_{scheme}_{arch}.npz", bank_id=np.array(bid),
                scheme=np.array(scheme), arch=np.array(arch),
                condition_ids=np.asarray(C6, dtype="U32"),
                test_scores=test_arr, val_scores=val_arr,
                test_image_ids=te["image_id"].astype(str).to_numpy(dtype="U96"),
                val_image_ids=val60["image_id"].astype(str).to_numpy(dtype="U96"),
                y_test=y_test.astype(np.int8), evaluation_label=np.array(EVAL_LABEL),
            )

    # Evaluate adapted banks by (scheme, arch, condition); include C6 for primary Scheme B banks
    tasks: Dict[Tuple[str, str, str], List[Dict[str, Any]]] = {}
    for s in specs:
        conds = {s["target_condition"], "reference_1.00"}
        if s["scheme"] == "B" and s["primary"]:
            conds |= set(C6)
        for c in conds:
            tasks.setdefault((s["scheme"], s["arch"], c), []).append(s)

    # Accumulators loaded from existing per-bank NPZ when possible
    accum: Dict[str, Dict[str, Any]] = {}
    for s in specs:
        p = out_dir / f"{s['bank_id']}.npz"
        if p.exists():
            try:
                z = np.load(p, allow_pickle=False)
                conds = [str(x) for x in z["condition_ids"]]
                accum[s["bank_id"]] = {
                    "conds": conds, "test": {c: z["test_scores"][j] for j, c in enumerate(conds)},
                    "val": {c: z["val_scores"][j] for j, c in enumerate(conds)},
                    "spec": s,
                }
                continue
            except Exception:
                pass
        accum[s["bank_id"]] = {"conds": [], "test": {}, "val": {}, "spec": s}

    # Group small chunks to respect VRAM; extraction is repeated per chunk.
    for ti, ((scheme, arch, cond), group) in enumerate(sorted(tasks.items()), start=1):
        fam, par = get_condition_spec(cfg, cond)
        mdl = model3 if arch == "B4_AD1" else model23
        m1 = get_m1_params(cfg, scheme)
        # Skip banks already holding this condition
        pending = [s for s in group if cond not in accum[s["bank_id"]]["test"]]
        if not pending:
            continue
        chunk_n = 10
        for c0 in range(0, len(pending), chunk_n):
            chunk = pending[c0:c0 + chunk_n]
            entries = []
            for s in chunk:
                bank, ck, prov = load_bank_checkpoint(s["bank_id"])
                entries.append({"key": s["bank_id"], "bank_cpu": bank})
            res = score_multi_bank(
                mdl, te, fam, par, True, m1, entries, cfg,
                batch_size=int(cfg["environment"]["batch_size_inference"]),
            )
            resv = score_multi_bank(
                mdl, val60, fam, par, True, m1, entries, cfg,
                batch_size=int(cfg["environment"]["batch_size_validation"]),
            )
            for s, e in zip(chunk, entries):
                bid = s["bank_id"]
                accum[bid]["conds"].append(cond)
                accum[bid]["test"][cond] = res[bid]["scores"]
                accum[bid]["val"][cond] = resv[bid]["scores"]
            del entries, res, resv
            torch.cuda.empty_cache()
        print(f"[b4 eval {ti}/{len(tasks)}] {scheme}/{arch}/{cond} pending={len(pending)}", flush=True)

    # Save all bank NPZs
    for bid, a in accum.items():
        conds = a["conds"]
        if not conds:
            continue
        order = sorted(range(len(conds)), key=lambda j: (C6.index(conds[j]) if conds[j] in C6 else 99))
        conds = [conds[j] for j in order]
        tmat = np.stack([a["test"][c] for c in conds], axis=0)
        vmat = np.stack([a["val"][c] for c in conds], axis=0)
        s = a["spec"]
        np.savez_compressed(
            out_dir / f"{bid}.npz", bank_id=np.array(bid), scheme=np.array(s["scheme"]),
            arch=np.array(s["arch"]), target_condition=np.array(s["target_condition"]),
            n=np.array(s["n"], dtype=np.int32), seed=np.array(s["seed"], dtype=np.int32),
            primary=np.array(s["primary"], dtype=bool),
            condition_ids=np.asarray(conds, dtype="U32"),
            test_scores=tmat, val_scores=vmat,
            test_image_ids=te["image_id"].astype(str).to_numpy(dtype="U96"),
            val_image_ids=val60["image_id"].astype(str).to_numpy(dtype="U96"),
            y_test=y_test.astype(np.int8), evaluation_label=np.array(EVAL_LABEL),
        )
    print(f"[b4 eval] saved {len(accum)} bank NPZs", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["build", "eval", "all"], default="all")
    args = ap.parse_args()
    ensure_dirs()
    assert_smoke_passed()
    cfg = load_config()
    manifest = load_manifest("EXP006_SPLIT_MANIFEST.json")
    specs = generate_b4_ad1_specs(cfg)
    timer = StageTimer(stage="block4_b4_ad1")
    device = torch.device("cuda")
    print(f"EXP006 Block4 phase={args.phase} banks={len(specs)} start={now_utc()}", flush=True)
    t_all = time.perf_counter()
    model23 = create_model(("layer2", "layer3"), device)
    model3 = create_model(("layer3",), device)
    try:
        if args.phase in ("build", "all"):
            t0 = time.perf_counter()
            build_banks(cfg, manifest, specs, model23, model3)
            timer.add("build_b4_ad1", time.perf_counter() - t0, n_banks=len(specs))
        if args.phase in ("eval", "all"):
            t0 = time.perf_counter()
            eval_banks(cfg, manifest, specs, model23, model3)
            timer.add("eval_b4_ad1", time.perf_counter() - t0, n_banks=len(specs))
    finally:
        release_model(model23)
        release_model(model3)
    timer.add("block4_total", time.perf_counter() - t_all, phase=args.phase)
    print(f"EXP006 Block4 phase={args.phase} DONE {time.perf_counter()-t_all:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
