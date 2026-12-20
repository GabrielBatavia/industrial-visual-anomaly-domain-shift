"""Build EXP006 split/leakage manifest, input hashes, mask/zone caches and QC summary."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp006_core import (  # noqa: E402
    BASE_DIR, EXP_DIR, PROTOCOL_PATH, atomic_write_json, build_exp006_subsets_manifest,
    build_input_hashes_before, compute_zones_for_dataframe, ensure_dirs,
    get_environment_manifest, load_config, load_splits, now_utc, sha256_file,
)


def main() -> int:
    ensure_dirs()
    cfg = load_config()
    tr, va, te = load_splits(cfg)
    input_before = build_input_hashes_before()
    env = get_environment_manifest(cfg)
    env["protocol_sha256_actual"] = sha256_file(PROTOCOL_PATH)
    atomic_write_json(EXP_DIR / "manifests" / "environment_manifest.json", env)
    manifest = build_exp006_subsets_manifest(cfg)
    lk = manifest["leakage_checks"]
    assert lk["all_zero_leakage"], lk
    assert lk["split_counts_ok"], lk
    assert env["protocol_sha256_actual"] == cfg["protocol_sha256"]

    # Base330 and full train350 zone maps (Scheme A thresholds for train/adapt provenance)
    r1 = float(cfg["locked_constants"]["r1"])
    r2A = float(cfg["locked_constants"]["r2_scheme_A"])
    r2B = float(cfg["locked_constants"]["r2_scheme_B"])
    tol = float(cfg["locked_constants"]["r_tolerance"])
    base_ids = set(manifest["scheme_A"]["base_image_ids"])
    df_base330 = tr[tr["image_id"].astype(str).isin(base_ids)].set_index("image_id").loc[
        manifest["scheme_A"]["base_image_ids"]
    ].reset_index()
    z330 = compute_zones_for_dataframe(df_base330, r1, r2A, "train_base330_A", save_cache=True, return_radii=True)
    z350A = compute_zones_for_dataframe(tr, r1, r2A, "train_350_A", save_cache=True, return_radii=False)
    z350B = compute_zones_for_dataframe(tr, r1, r2B, "train_350_B", save_cache=True, return_radii=True)
    # Also cache 330 with Scheme B thresholds for completeness
    z330B = compute_zones_for_dataframe(df_base330, r1, r2B, "train_base330_B", save_cache=True, return_radii=False)
    zvalB = compute_zones_for_dataframe(va, r1, r2B, "validation_B", save_cache=True, return_radii=False)
    ztestA = compute_zones_for_dataframe(te, r1, r2A, "test_A", save_cache=True, return_radii=False)
    ztestB = compute_zones_for_dataframe(te, r1, r2B, "test_B", save_cache=True, return_radii=False)

    qc330 = int(np.sum(z330["qc_pass"]))
    qc350 = int(np.sum(z350B["qc_pass"]))
    r1_330 = float(z330["radial_r1_hat"])
    r2_330 = float(z330["radial_r2_hat"])
    r1_350 = float(z350B["radial_r1_hat"])
    r2_350 = float(z350B["radial_r2_hat"])
    summary = {
        "created_utc": now_utc(),
        "protocol_sha256": sha256_file(PROTOCOL_PATH),
        "config_sha256": sha256_file(EXP_DIR / "configs" / "config_exp006.yaml"),
        "input_hashes_n_files": int(input_before["n_files"]),
        "leakage_checks": lk,
        "mask_qc": {
            "train_base330_pass": f"{qc330}/330", "train_base330_n_pass": qc330,
            "train_base330_area_frac_min": float(z330["area_frac"].min()),
            "train_base330_area_frac_max": float(z330["area_frac"].max()),
            "train_base330_corner_occupancy_sum": int(z330["corner_occupancy"].sum()),
            "train_base330_r1_hat": r1_330, "train_base330_r2_hat": r2_330,
            "train_base330_r1_locked": r1, "train_base330_r2_locked": r2A,
            "train_base330_r1_abs_err": abs(r1_330 - r1),
            "train_base330_r2_abs_err": abs(r2_330 - r2A),
            "train_350_pass": f"{qc350}/350", "train_350_n_pass": qc350,
            "train_350_area_frac_min": float(z350B["area_frac"].min()),
            "train_350_area_frac_max": float(z350B["area_frac"].max()),
            "train_350_corner_occupancy_sum": int(z350B["corner_occupancy"].sum()),
            "train_350_r1_hat": r1_350, "train_350_r2_hat": r2_350,
            "train_350_r1_locked": r1, "train_350_r2_locked": r2B,
            "train_350_r1_abs_err": abs(r1_350 - r1),
            "train_350_r2_abs_err": abs(r2_350 - r2B),
            "validation_B_pass": f"{int(np.sum(zvalB['qc_pass']))}/{len(va)}",
            "validation_B_fail_n": int(np.sum(~zvalB['qc_pass'])),
            "test_A_pass": f"{int(np.sum(ztestA['qc_pass']))}/{len(te)}",
            "test_A_fail_n": int(np.sum(~ztestA['qc_pass'])),
            "test_B_pass": f"{int(np.sum(ztestB['qc_pass']))}/{len(te)}",
            "test_B_fail_n": int(np.sum(~ztestB['qc_pass'])),
            "tolerance": tol,
        },
        "status": "PASS" if (qc330 == 330 and qc350 == 350 and abs(r1_330 - r1) <= tol and abs(r2_330 - r2A) <= tol and abs(r1_350 - r1) <= tol and abs(r2_350 - r2B) <= tol) else "FAIL",
    }
    atomic_write_json(EXP_DIR / "manifests" / "MASK_ZONE_BLUEPRINT.json", summary)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    if summary["status"] != "PASS":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
