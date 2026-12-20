"""EXP006 Blok 3: rot-invariant radial zones, provenance 1-NN zone transitions,
and fixed-vector zone-label permutation test (B=1000, seed=42).

Primary candidates are fully-provenanced Scheme-A banks (rebuilt base 330 and
EXP006-adapted banks including capacity arms). Historical Scheme-B base banks
have legacy_unknown provenance and are excluded from same-zone scoring.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp006_core import (  # noqa: E402
    EVAL_LABEL, EXP_DIR, StageTimer, atomic_write_json, create_model,
    ensure_dirs, get_condition_spec, get_m1_params, load_bank_checkpoint,
    load_config, load_splits, now_utc, preprocess_uint8_batch, release_model,
    score_single_bank, sha256_file,
)
from PIL import Image  # noqa: E402
from exp006_core import load_image_u8  # noqa: E402

B_PERM = 1000
PERM_SEED = 42
TOPK_R = 192
ZONE_NAMES = ["inner", "mid", "outer", "background"]


def load_json(name: str) -> Dict[str, Any]:
    return json.loads((EXP_DIR / "manifests" / name).read_text(encoding="utf-8"))


def assert_smoke_passed() -> Dict[str, Any]:
    smoke = json.loads((EXP_DIR / "logs" / "smoke_test_exp006.json").read_text(encoding="utf-8"))
    if smoke.get("status") != "PASSED":
        raise SystemExit("smoke_test_exp006 not PASSED")
    return smoke


def cond_tag(c: str) -> str:
    return c.replace(".", "p")


def build_suites(cfg: Dict[str, Any]) -> List[Dict[str, Any]]:
    C6 = list(cfg["conditions"]["C6"])
    targets = [c["condition_id"] for c in cfg["conditions"]["targets"]]
    out: List[Dict[str, Any]] = []
    # Suite 1: fully-provenanced Scheme-A base banks across C6
    for arch, bid in (("M0", "M0_330"), ("M1", "M1_330"), ("B4", "B4_330")):
        for c in C6:
            out.append({"suite": "base_schemeA", "bank_id": bid, "scheme": "A", "arch": arch,
                        "condition": c, "is_primary": True, "pair_base": None})
    # Suite 2: main Scheme-A adapted banks n=20 seed=42 at target + reference
    for arch in ("AD3", "B4_AD1"):
        for c in targets:
            bid = f"{arch}_A_{cond_tag(c)}_n20_s42"
            pair_base = "M1_330" if arch == "AD3" else "B4_330"
            for cond in (c, "reference_1.00"):
                out.append({"suite": "main_adapt_schemeA", "bank_id": bid, "scheme": "A",
                            "arch": arch, "condition": cond, "is_primary": True,
                            "pair_base": pair_base})
    # Suite 3: capacity arms (mechanistic AD1/AD3-like append) target vs clean/opposite/cross_clip
    cap = load_json("CAPACITY_CONTROL_MANIFEST.json")
    for s in cap["arms"]:
        if s["scheme"] != "A":
            continue
        if s["arch"] not in ("M1", "B4"):
            continue
        out.append({"suite": "capacity_arms_schemeA", "bank_id": s["bank_id"], "scheme": "A",
                    "arch": s["arch"], "condition": s["target_condition"], "is_primary": True,
                    "pair_base": None, "arm": s["arm"]})
    return out


@torch.no_grad()
def compute_topk_arrays(
    model, df: pd.DataFrame, family: str, param: float, use_m1: bool,
    m1: Optional[Dict[str, Any]], bank_cpu: torch.Tensor, R: int,
    batch_size: int = 16, chunk_size: int = 2048,
) -> Tuple[np.ndarray, np.ndarray]:
    """Return top-R anchor indices (int16) and distances (float32) per test patch."""
    model.eval()
    bank_gpu = bank_cpu.to(model.device)
    N = len(df)
    K = int(bank_cpu.shape[0])
    k = min(int(R), K)
    idx_out = np.empty((N, 1024, k), dtype=np.int16)
    dist_out = np.empty((N, 1024, k), dtype=np.float32)
    for start in range(0, N, batch_size):
        rows = [df.iloc[j] for j in range(start, min(start + batch_size, N))]
        imgs = [load_image_u8(r) for r in rows]
        xb = preprocess_uint8_batch(imgs, family, param, use_m1, m1).to(model.device)
        patches, _ = model.extract_patch_features(xb)
        B, P, C = patches.shape
        flat = patches.reshape(B * P, C)
        mind = torch.empty((B * P, k), dtype=torch.float32, device=model.device)
        mini = torch.empty((B * P, k), dtype=torch.int32, device=model.device)
        for c0 in range(0, flat.shape[0], chunk_size):
            ch = flat[c0:c0 + chunk_size]
            dists = torch.cdist(ch, bank_gpu)
            v, ii = torch.topk(dists, k=k, dim=1, largest=False, sorted=True)
            mind[c0:c0 + ch.shape[0]] = v
            mini[c0:c0 + ch.shape[0]] = ii.to(torch.int32)
            del dists
        idx_out[start:start + B] = mini.reshape(B, P, k).cpu().numpy().astype(np.int16)
        dist_out[start:start + B] = mind.reshape(B, P, k).cpu().numpy().astype(np.float32)
        del xb, patches, flat, mind, mini
    del bank_gpu
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return idx_out, dist_out


def make_perm_labels(bank_id: str, provenance: Dict[str, np.ndarray], B: int = B_PERM,
                     seed: int = PERM_SEED) -> np.ndarray:
    """Permute anchor zone labels within each (source_image_id x role) stratum.

    One draw per permutation is shared across all queries/conditions for the bank.
    """
    src = np.asarray(provenance["source_image_id"]).astype(str)
    role = np.asarray(provenance["role"]).astype(str)
    zone = np.asarray(provenance["zone_id"], dtype=np.int8)
    K = len(zone)
    strata: Dict[Tuple[str, str], List[int]] = {}
    for j in range(K):
        strata.setdefault((src[j], role[j]), []).append(j)
    rng = np.random.Generator(np.random.PCG64(int(seed)))
    labels = np.empty((B, K), dtype=np.int8)
    for key in sorted(strata.keys()):
        arr = np.asarray(strata[key], dtype=np.int64)
        z = zone[arr]
        for b in range(B):
            perm = rng.permutation(len(arr))
            labels[b, arr] = z[perm]
    return labels


@torch.no_grad()
def permutation_test(
    idx_cpu: np.ndarray, dist_cpu: np.ndarray, query_zone_flat: np.ndarray,
    zone_labels: np.ndarray, perm_labels: Optional[np.ndarray],
    y_test: np.ndarray, B: int, device: torch.device,
) -> Dict[str, Any]:
    """Exact fixed-vector zone-label permutation test using top-R arrays.

    idx_cpu: (N,1024,R) int16; dist_cpu float32; query_zone_flat (N*1024,) int8;
    zone_labels: (K,) int8 for observed run; perm_labels: (B,K) int8 or None.
    """
    N = idx_cpu.shape[0]
    P = N * 1024
    R = idx_cpu.shape[2]
    idx = torch.from_numpy(idx_cpu.reshape(P, R)).to(device=device, dtype=torch.int32)
    dist = torch.from_numpy(dist_cpu.reshape(P, R)).to(device)
    zq = torch.from_numpy(np.asarray(query_zone_flat, dtype=np.int8)).to(device)
    y = torch.from_numpy(np.asarray(y_test, dtype=np.int64)).to(device)
    norm_mask = (y == 0)
    def_mask = (y == 1)

    def eval_labels(lab_np: np.ndarray) -> Tuple[float, float, float, int, np.ndarray]:
        lab = torch.from_numpy(lab_np.astype(np.int8)).to(device)
        lz = lab[idx]  # P x R
        hit = (lz == zq[:, None])
        any_hit = hit.any(dim=1)
        first = hit.to(torch.int8).argmax(dim=1)
        d = dist.gather(1, first[:, None]).squeeze(1)
        # empty-zone / top-R unresolved fallback to S_global (first column)
        unres = (~any_hit)
        n_unres = int(unres.sum().item())
        if n_unres > 0:
            d = torch.where(unres, dist[:, 0], d)
        d_img = d.reshape(N, 1024).amax(dim=1).to(torch.float64)
        g_img = dist[:, 0].reshape(N, 1024).amax(dim=1).to(torch.float64)
        E = d_img - g_img
        mean_e_norm = float(E[norm_mask].mean().item())
        mean_e_def = float(E[def_mask].mean().item())
        T = mean_e_def - mean_e_norm
        return T, mean_e_norm, mean_e_def, n_unres, E.cpu().numpy()

    T_obs, e_n, e_d, unres_obs, E_obs = eval_labels(zone_labels)
    T_perms = np.empty(B, dtype=np.float64)
    unres_total = 0
    t0 = time.perf_counter()
    for b in range(B):
        lab_b = perm_labels if perm_labels is not None else None
        Tp, _, _, nu, _ = eval_labels(lab_b[b])
        T_perms[b] = Tp
        unres_total += nu
    p_mc = float((1 + int(np.sum(T_perms >= T_obs))) / (B + 1))
    del idx, dist, zq, y
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return {
        "T_obs": float(T_obs), "mean_E_norm": float(e_n), "mean_E_def": float(e_d),
        "p_MC": p_mc, "perm_seconds": round(time.perf_counter() - t0, 2),
        "n_unresolved_observed": int(unres_obs), "n_unresolved_perm_total": int(unres_total),
        "T_perms": T_perms, "E_obs": E_obs,
        "T_perm_mean": float(np.mean(T_perms)), "T_perm_sd": float(np.std(T_perms, ddof=1)),
        "T_perm_q95": float(np.percentile(T_perms, 95.0)),
        "T_perm_q99": float(np.percentile(T_perms, 99.0)),
    }


def transition_stats(nn_idx: np.ndarray, zone_anchor: np.ndarray, query_zones: np.ndarray,
                     p_star: Optional[np.ndarray], y_test: np.ndarray) -> Dict[str, Any]:
    """nn_idx (N,1024); zone_anchor (K,) int8; query_zones (N,1024) int8."""
    N = len(y_test)
    zn = zone_anchor[nn_idx]  # N,1024
    mismatch = (zn != query_zones)
    rows: List[Dict[str, Any]] = []
    classes = {"normal": (y_test == 0), "defective": (y_test == 1), "all": np.ones(N, dtype=bool)}
    if p_star is not None:
        ii = np.arange(N)
        qz = query_zones[ii, p_star]
        az = zone_anchor[nn_idx[ii, p_star]]
        for cls, m in classes.items():
            for q in range(4):
                for a in range(4):
                    cnt = int(np.sum((qz[m] == q) & (az[m] == a)))
                    if cnt:
                        rows.append({"class": cls, "query_zone": ZONE_NAMES[q],
                                     "anchor_zone": ZONE_NAMES[a], "count": cnt,
                                     "denom": int(m.sum()), "prop": float(cnt / max(1, int(m.sum())))})
        pstar_mismatch = {cls: float(np.mean(qz[m] != az[m])) for cls, m in classes.items()}
    else:
        pstar_mismatch = {}
    patch_mismatch = {
        "overall_patch_prop": float(mismatch.mean()),
        "image_mean_patch_prop": float(mismatch.mean(axis=1).mean()),
        **{f"{cls}_image_mean_patch_prop": float(mismatch[m].mean(axis=1).mean()) for cls, m in classes.items()},
        **{f"{cls}_overall_patch_prop": float(mismatch[m].mean()) for cls, m in classes.items()},
    }
    return {"rows": rows, "pstar_mismatch": pstar_mismatch, "patch_mismatch": patch_mismatch}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", choices=["all", "base", "main", "arms"], default="all")
    ap.add_argument("--B", type=int, default=B_PERM)
    ap.add_argument("--topk-R", type=int, default=TOPK_R)
    args = ap.parse_args()
    ensure_dirs()
    assert_smoke_passed()
    cfg = load_config()
    manifest = load_json("EXP006_SPLIT_MANIFEST.json")
    lock = load_json("LOCKED_MARGINS_EXP006.json")
    _, va, te = load_splits(cfg)
    y_test = te["numeric_label"].to_numpy(dtype=int)
    ztest = np.load(EXP_DIR / "manifests" / "ZONES_test_A.npz", allow_pickle=False)
    query_zones = ztest["zones"].astype(np.int8)  # (870,1024)
    assert ztest["image_ids"].astype(str).tolist() == te["image_id"].astype(str).tolist()
    qc = ztest["qc_pass"].astype(bool)
    query_zone_flat = query_zones.reshape(-1)

    specs = build_suites(cfg)
    if args.suite == "base":
        specs = [s for s in specs if s["suite"] == "base_schemeA"]
    elif args.suite == "main":
        specs = [s for s in specs if s["suite"] == "main_adapt_schemeA"]
    elif args.suite == "arms":
        specs = [s for s in specs if s["suite"] == "capacity_arms_schemeA"]
    # Skip already-computed rows (resume)
    out_csv = EXP_DIR / "tables" / "exp006_zone_permutation.csv"
    done_keys = set()
    existing_rows: List[Dict[str, Any]] = []
    if out_csv.exists():
        d = pd.read_csv(out_csv)
        cond_col = "condition_id" if "condition_id" in d.columns else "condition"
        for _, r in d.iterrows():
            done_keys.add((str(r["bank_id"]), str(r[cond_col])))
            existing_rows.append(r.to_dict())
    desc_csv = EXP_DIR / "tables" / "exp006_zone_nn_transitions_summary.csv"
    desc_rows_existing: List[Dict[str, Any]] = []
    long_csv = EXP_DIR / "tables" / "exp006_zone_nn_transitions_long.csv"
    long_existing: List[Dict[str, Any]] = []
    if desc_csv.exists():
        desc_rows_existing = pd.read_csv(desc_csv).to_dict("records")
    if long_csv.exists():
        long_existing = pd.read_csv(long_csv).to_dict("records")

    device = torch.device("cuda")
    model23 = create_model(("layer2", "layer3"), device)
    model3 = create_model(("layer3",), device)
    timer = StageTimer(stage="block3_zone_rotation")

    # caches
    base_desc_cache: Dict[Tuple[str, str], Dict[str, Any]] = {}
    perm_labels_cache: Dict[str, np.ndarray] = {}
    t_all = time.perf_counter()
    new_rows: List[Dict[str, Any]] = []
    new_desc: List[Dict[str, Any]] = []
    new_long: List[Dict[str, Any]] = []
    null_dir = EXP_DIR / "scores" / "zone_permutation_nulls"
    null_dir.mkdir(parents=True, exist_ok=True)

    def arch_layers(arch: str) -> Tuple[str, ...]:
        return ("layer3",) if arch in ("B4", "B4_AD1") else ("layer2", "layer3")

    try:
        for si, spec in enumerate(specs, start=1):
            bid = spec["bank_id"]
            cond = spec["condition"]
            key = (bid, cond)
            if key in done_keys:
                continue
            arch = spec["arch"]
            scheme = spec["scheme"]
            layers = arch_layers(arch)
            mdl = model3 if layers == ("layer3",) else model23
            use_m1 = arch != "M0"
            m1 = get_m1_params(cfg, scheme) if use_m1 else None
            fam, par = get_condition_spec(cfg, cond)
            bank, ck, prov = load_bank_checkpoint(bid)
            if "zone_id" not in prov or int((prov["zone_id"] < 0).sum()) > 0:
                raise RuntimeError(f"Bank {bid} lacks complete provenance for Block3")
            zone_anchor = prov["zone_id"].astype(np.int8)
            t0 = time.perf_counter()
            idx_cpu, dist_cpu = compute_topk_arrays(
                mdl, te, fam, par, use_m1, m1, bank, args.topk_R,
                batch_size=int(cfg["environment"]["batch_size_inference"]),
            )
            t_top = time.perf_counter() - t0
            if bid not in perm_labels_cache:
                perm_labels_cache[bid] = make_perm_labels(bid, prov, args.B, PERM_SEED)
            perm_labels = perm_labels_cache[bid]
            t1 = time.perf_counter()
            res = permutation_test(idx_cpu, dist_cpu, query_zone_flat, zone_anchor,
                                   perm_labels, y_test, args.B, device)
            t_perm = time.perf_counter() - t1
            # observed image scores / normalized E summary
            norm = y_test == 0
            row = {
                "bank_id": bid, "suite": spec["suite"], "scheme": scheme, "arch": arch,
                "condition_id": cond, "is_primary": bool(spec.get("is_primary", True)),
                "arm": spec.get("arm", "main" if spec["suite"] != "capacity_arms_schemeA" else ""),
                "T_obs": res["T_obs"], "p_MC": res["p_MC"],
                "T_perm_mean": res["T_perm_mean"], "T_perm_sd": res["T_perm_sd"],
                "T_perm_q95": res["T_perm_q95"], "T_perm_q99": res["T_perm_q99"],
                "B": int(args.B), "perm_seed": PERM_SEED,
                "mean_E_norm": res["mean_E_norm"], "mean_E_def": res["mean_E_def"],
                "n_test": int(len(y_test)), "n_normal": int(norm.sum()),
                "n_defective": int((~norm).sum()),
                "n_unresolved_observed": res["n_unresolved_observed"],
                "n_unresolved_perm_total": res["n_unresolved_perm_total"],
                "topk_R": int(args.topk_R), "topk_seconds": round(t_top, 2),
                "perm_seconds": res["perm_seconds"], "total_seconds": round(time.perf_counter() - t0, 2),
                "evaluation_label": EVAL_LABEL,
            }
            new_rows.append(row)
            if spec["suite"] in ("base_schemeA", "main_adapt_schemeA") or (spec["suite"] == "capacity_arms_schemeA" and spec.get("arm") == "target"):
                np.savez_compressed(
                    null_dir / f"{bid}__{cond_tag(cond)}.npz",
                    T_perm=res["T_perms"].astype(np.float64),
                    E_obs=res["E_obs"].astype(np.float64),
                    T_obs=np.array(res["T_obs"]), p_MC=np.array(res["p_MC"]),
                )
            # store null fully for base/main suites (recompute cheap? permutation_test didn't return array)
            # descriptive transitions: global mismatch and p* mismatch
            N = len(y_test)
            nn_idx = idx_cpu[:, :, 0].astype(np.int64)
            patch_scores = dist_cpu[:, :, 0].astype(np.float32)
            p_star = np.argmax(patch_scores, axis=1).astype(np.int64)
            d = transition_stats(nn_idx, zone_anchor, query_zones, p_star, y_test)
            for rr in d["rows"]:
                new_long.append({"bank_id": bid, "suite": spec["suite"], "scheme": scheme,
                                 "arch": arch, "condition_id": cond, "stage": "pa",
                                 **rr})
            new_desc.append({
                "bank_id": bid, "suite": spec["suite"], "scheme": scheme, "arch": arch,
                "condition_id": cond, "stage": "pa",
                **{f"pstar_mismatch_{k}": v for k, v in d["pstar_mismatch"].items()},
                **d["patch_mismatch"],
            })
            # p0 from pair base bank (or the bank itself if base)
            pair_base = spec.get("pair_base") or (bid if spec["suite"] == "base_schemeA" else None)
            if pair_base is not None:
                bkey = (pair_base, cond)
                if bkey not in base_desc_cache:
                    base_bank, bck, bprov = load_bank_checkpoint(pair_base)
                    b_layers = arch_layers(pair_base.split("_")[0])
                    b_mdl = model3 if b_layers == ("layer3",) else model23
                    b_use_m1 = pair_base.split("_")[0] != "M0"
                    b_m1 = get_m1_params(cfg, scheme) if b_use_m1 else None
                    r0 = score_single_bank(
                        b_mdl, te, fam, par, b_use_m1, b_m1, base_bank,
                        batch_size=int(cfg["environment"]["batch_size_inference"]),
                        return_patch_scores=True, return_nn_idx=True,
                    )
                    bz = bprov["zone_id"].astype(np.int8)
                    p0 = np.argmax(r0["patch_scores"], axis=1).astype(np.int64)
                    dd = transition_stats(r0["nn_idx"].astype(np.int64), bz, query_zones, p0, y_test)
                    base_desc_cache[bkey] = {"stats": dd, "p0": p0}
                    del r0
                dd = base_desc_cache[bkey]["stats"]
                for rr in dd["rows"]:
                    new_long.append({"bank_id": bid, "pair_base_bank_id": pair_base,
                                     "suite": spec["suite"], "scheme": scheme, "arch": arch,
                                     "condition_id": cond, "stage": "p0", **rr})
                new_desc.append({
                    "bank_id": bid, "pair_base_bank_id": pair_base, "suite": spec["suite"],
                    "scheme": scheme, "arch": arch, "condition_id": cond, "stage": "p0",
                    **{f"pstar_mismatch_{k}": v for k, v in dd["pstar_mismatch"].items()},
                    **dd["patch_mismatch"],
                })
            del idx_cpu, dist_cpu, bank
            torch.cuda.empty_cache()
            print(f"[zone {si}/{len(specs)}] {bid}@{cond} T={row['T_obs']:.5f} p={row['p_MC']:.4f} "
                  f"unres={row['n_unresolved_observed']}/{row['n_unresolved_perm_total']} "
                  f"topk={t_top:.1f}s perm={t_perm:.1f}s", flush=True)
            # checkpoint save incrementally
            pd.concat([pd.DataFrame(existing_rows), pd.DataFrame(new_rows)], ignore_index=True).to_csv(out_csv, index=False)
            if new_desc:
                pd.concat([pd.DataFrame(desc_rows_existing), pd.DataFrame(new_desc)], ignore_index=True).to_csv(desc_csv, index=False)
            if new_long:
                pd.concat([pd.DataFrame(long_existing), pd.DataFrame(new_long)], ignore_index=True).to_csv(long_csv, index=False)
            timer.add("zone_pair", time.perf_counter() - t0, bank_id=bid, condition=cond)
    finally:
        release_model(model23)
        release_model(model3)
    timer.add("block3_total", time.perf_counter() - t_all)
    print(f"[zone] DONE rows={len(new_rows)} elapsed={time.perf_counter()-t_all:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
