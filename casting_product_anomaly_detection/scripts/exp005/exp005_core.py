"""Shared core helpers for EXP005 (Limited-Normal-Sample Memory Bank Adaptation).

Experimental code lives only under scripts/exp005/ and writes only under
experiments/006_exp005_memory_bank_adaptation_v1/.
src/models/patchcore.py is imported read-only and never modified.
"""
from __future__ import annotations

import ctypes
import gc
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
import torch
import yaml
from PIL import Image
from torchvision import transforms

BASE_DIR = Path(r"F:\SkripsiIndo\casting_product_anomaly_detection")
ROOT_DIR = Path(r"F:\SkripsiIndo")
EXP_DIR = BASE_DIR / "experiments" / "006_exp005_memory_bank_adaptation_v1"
CONFIG_PATH = EXP_DIR / "configs" / "config_exp005.yaml"
PROTOCOL_PATH = EXP_DIR / "protocol" / "EXP005_PROTOCOL_v1.md"

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.models.patchcore import PatchCore  # noqa: E402

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]
EVAL_LABEL = "Simulasi Adaptasi Terkontrol — Evaluasi Diagnostik-Eksploratori pada Previously Exposed Test Set (n=870)"


def ensure_dirs() -> None:
    for sub in (
        "protocol", "configs", "manifests", "logs", "checkpoints",
        "scores", "scores/raw", "tables", "figures", "analysis",
    ):
        (EXP_DIR / sub).mkdir(parents=True, exist_ok=True)


def load_config() -> Dict[str, Any]:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _json_default(o: Any):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, Path):
        return str(o)
    raise TypeError(f"Not JSON serializable: {type(o)}")


def atomic_write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, default=_json_default)
    os.replace(tmp, path)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def sha256_tensor(t: torch.Tensor) -> str:
    arr = np.ascontiguousarray(t.detach().cpu().numpy())
    return hashlib.sha256(arr.tobytes()).hexdigest()


class StageTimer:
    """Append-only stage timing log (seconds) stored as JSON."""

    def __init__(self, path: Optional[Path] = None, stage: str = "general"):
        self.path = path or (EXP_DIR / "logs" / "stage_timings.json")
        self.stage = stage
        self.entries: List[Dict[str, Any]] = []
        if self.path.exists():
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    self.entries = json.load(f)
            except Exception:
                self.entries = []

    def add(self, name: str, seconds: float, **extra: Any) -> None:
        self.entries.append(
            {
                "stage": self.stage,
                "name": name,
                "seconds": round(float(seconds), 3),
                "finished_utc": now_utc(),
                **extra,
            }
        )
        atomic_write_json(self.path, self.entries)


def get_environment_manifest(cfg: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    import cv2
    import matplotlib
    import scipy
    import sklearn
    import torchvision

    if cfg is None:
        cfg = load_config()
    dev_props = None
    if torch.cuda.is_available():
        p = torch.cuda.get_device_properties(0)
        dev_props = {
            "name": p.name,
            "major": p.major,
            "minor": p.minor,
            "total_memory_bytes": int(p.total_memory),
            "total_memory_mib": round(p.total_memory / 1024**2, 1),
            "multi_processor_count": int(p.multi_processor_count),
        }

    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    mem = MEMORYSTATUSEX()
    mem.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
    try:
        nvidia_smi = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,memory.used,memory.free,driver_version", "--format=csv"],
            capture_output=True, text=True, timeout=15,
        ).stdout.strip()
    except Exception as exc:
        nvidia_smi = f"unavailable: {exc}"

    return {
        "created_utc": now_utc(),
        "experiment_id": cfg["experiment_id"],
        "authorized_local": cfg["authorized_local"],
        "python_executable": sys.executable,
        "python_version": sys.version,
        "platform": platform.platform(),
        "processor": platform.processor(),
        "cpu_count": os.cpu_count(),
        "torch_num_threads": torch.get_num_threads(),
        "ram_total_gib": round(mem.ullTotalPhys / 1024**3, 2),
        "ram_available_gib_at_manifest": round(mem.ullAvailPhys / 1024**3, 2),
        "packages": {
            "torch": torch.__version__,
            "torchvision": torchvision.__version__,
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": scipy.__version__,
            "sklearn": sklearn.__version__,
            "cv2": cv2.__version__,
            "PIL": Image.__version__,
            "matplotlib": matplotlib.__version__,
            "pyyaml": yaml.__version__,
        },
        "cuda": {
            "available": bool(torch.cuda.is_available()),
            "torch_cuda_version": torch.version.cuda,
            "cudnn_version": torch.backends.cudnn.version() if torch.cuda.is_available() else None,
            "device": dev_props,
            "nvidia_smi": nvidia_smi,
        },
        "config_sha256": sha256_file(CONFIG_PATH),
        "protocol_sha256": sha256_file(PROTOCOL_PATH),
    }


# ---------------------------------------------------------------------------
# Input hashes & immutability audit
# ---------------------------------------------------------------------------
def _collect_protected_files() -> List[Path]:
    targets = [
        ROOT_DIR / "AGENTS.md",
        ROOT_DIR / "RESEARCH_SCOPE.md",
        ROOT_DIR / "RESEARCH_STATUS.md",
        ROOT_DIR / "RESEARCH_SCOPE_REGISTRY.json",
        BASE_DIR / "src",
        BASE_DIR / "configs",
        BASE_DIR / "data" / "splits",
        BASE_DIR / "scripts" / "run_exp003_illumination_shift.py",
        BASE_DIR / "scripts" / "exp004",
        BASE_DIR / "outputs" / "audit002",
        ROOT_DIR / "Lab" / "research_continuation",
        ROOT_DIR / "research_reanalysis",
    ]
    for exp_prefix in ("001_", "002_", "003_", "004_", "005_"):
        for p in sorted((BASE_DIR / "experiments").glob(f"{exp_prefix}*")):
            targets.append(p)

    files: List[Path] = []
    for t in targets:
        if not t.exists():
            continue
        if t.is_file():
            files.append(t)
        elif t.is_dir():
            for p in sorted(t.rglob("*")):
                if p.is_file():
                    if "__pycache__" in p.parts:
                        continue
                    files.append(p)
    # deduplicate preserving order
    seen = set()
    uniq: List[Path] = []
    for p in files:
        rp = str(p.resolve())
        if rp not in seen:
            seen.add(rp)
            uniq.append(p)
    return uniq


def build_input_hashes_before() -> Dict[str, Any]:
    out_path = EXP_DIR / "manifests" / "INPUT_HASHES_BEFORE.json"
    if out_path.exists():
        with open(out_path, "r", encoding="utf-8") as f:
            return json.load(f)
    files = _collect_protected_files()
    sha_map: Dict[str, str] = {}
    total_bytes = 0
    for p in files:
        rel = str(p.relative_to(ROOT_DIR))
        sha_map[rel] = sha256_file(p)
        total_bytes += p.stat().st_size
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT_DIR), capture_output=True, text=True).stdout.strip()
    status_lines = subprocess.run(["git", "status", "--porcelain"], cwd=str(ROOT_DIR), capture_output=True, text=True).stdout.splitlines()
    obj = {
        "created_utc": now_utc(),
        "n_files": len(sha_map),
        "total_mib": round(total_bytes / 1024**2, 2),
        "git_head": head,
        "git_status_porcelain": status_lines,
        "sha256": sha_map,
    }
    atomic_write_json(out_path, obj)
    return obj


def run_immutability_audit() -> Dict[str, Any]:
    before_path = EXP_DIR / "manifests" / "INPUT_HASHES_BEFORE.json"
    before = json.loads(before_path.read_text(encoding="utf-8"))
    changed: List[str] = []
    missing: List[str] = []
    for rel, h in before["sha256"].items():
        p = ROOT_DIR / rel
        if not p.exists():
            missing.append(rel)
        elif sha256_file(p) != h:
            changed.append(rel)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT_DIR), capture_output=True, text=True).stdout.strip()
    after_lines = subprocess.run(["git", "status", "--porcelain"], cwd=str(ROOT_DIR), capture_output=True, text=True).stdout.splitlines()
    before_lines = before.get("git_status_porcelain", [])
    added = [l for l in after_lines if l not in before_lines]
    removed = [l for l in before_lines if l not in after_lines]

    def allowed(line: str) -> bool:
        s = line[3:].strip().strip('"').replace("\\", "/")
        return (
            "casting_product_anomaly_detection/scripts/exp005" in s
            or "casting_product_anomaly_detection/experiments/006_exp005_memory_bank_adaptation_v1" in s
        )

    disallowed_added = [l for l in added if not allowed(l)]
    exp001_rel = r"casting_product_anomaly_detection\experiments\001_patchcore_baseline\checkpoints\patchcore_model.pt"
    splits_ok = all(
        (r"casting_product_anomaly_detection\data\splits\\"[:-1] + f) not in [c.replace("/", "\\") for c in changed + missing]
        for f in ("train.csv", "validation.csv", "test.csv", "split_config.json")
    )
    audit = {
        "audit_utc": now_utc(),
        "n_input_files_hashed_before": len(before["sha256"]),
        "n_changed_after": len(changed),
        "changed_files": changed,
        "missing_files": missing,
        "exp001_checkpoint_unchanged": (exp001_rel not in changed and exp001_rel not in missing),
        "splits_unchanged": splits_ok,
        "git_head_before": before.get("git_head"),
        "git_head_after": head,
        "git_head_unchanged": head == before.get("git_head"),
        "git_status_new_lines": added,
        "git_status_removed_lines": removed,
        "git_status_new_lines_outside_exp005": disallowed_added,
        "status": "PASS" if (len(changed) == 0 and len(missing) == 0 and len(disallowed_added) == 0 and head == before.get("git_head")) else "FAIL",
    }
    atomic_write_json(EXP_DIR / "manifests" / "INPUT_IMMUTABILITY_AUDIT.json", audit)
    return audit


# ---------------------------------------------------------------------------
# Subset selection & anti-leakage manifest
# ---------------------------------------------------------------------------
def build_adaptation_subsets_manifest(cfg: Dict[str, Any]) -> Dict[str, Any]:
    df_train = pd.read_csv(BASE_DIR / cfg["paths"]["split_train"])
    df_val = pd.read_csv(BASE_DIR / cfg["paths"]["split_validation"])
    df_test = pd.read_csv(BASE_DIR / cfg["paths"]["split_test"])
    gm = pd.read_csv(cfg["paths"]["repeated_capture_group_membership"])

    # Build lookup of repeated-capture info per image_id
    strong_map = {}
    broad_map = {}
    for _, r in gm.iterrows():
        iid = str(r["image_id"])
        info = {"group_id": str(r["group_id"]), "train_connected": bool(r["train_connected"])}
        if str(r["graph"]) == "strong":
            strong_map[iid] = info
        elif str(r["graph"]) == "broad":
            broad_map[iid] = info

    test_ids = set(df_test["image_id"].astype(str))
    test_sha = set(df_test["sha256"].astype(str))
    test_pix = set(df_test["decoded_pixel_hash"].astype(str))

    def row_entry(row: pd.Series) -> Dict[str, Any]:
        iid = str(row["image_id"])
        st = strong_map.get(iid, {"group_id": None, "train_connected": False})
        br = broad_map.get(iid, {"group_id": None, "train_connected": False})
        return {
            "image_id": iid,
            "relative_path": str(row["relative_path"]),
            "split": str(row["split"]),
            "sha256": str(row["sha256"]),
            "decoded_pixel_hash": str(row["decoded_pixel_hash"]),
            "strong_group_id": st["group_id"],
            "strong_train_connected": st["train_connected"],
            "broad_group_id": br["group_id"],
            "broad_train_connected": br["train_connected"],
        }

    # Test strong/broad group ids connected to test for cross-split awareness
    test_strong_groups = {strong_map[i]["group_id"] for i in test_ids if i in strong_map}
    test_broad_groups = {broad_map[i]["group_id"] for i in test_ids if i in broad_map}

    n_values = [int(n) for n in cfg["adaptation"]["n_values"]]
    max_n = max(n_values)

    scheme_a: Dict[str, Any] = {}
    all_adapt_entries: List[Dict[str, Any]] = []
    nested_ok = True
    for seed in cfg["adaptation"]["scheme_A"]["seeds"]:
        seed = int(seed)
        rng = np.random.default_rng(seed)
        perm = rng.permutation(len(df_train)).tolist()
        top20 = perm[:max_n]
        subsets_by_n: Dict[str, Any] = {}
        prev_ids: Optional[List[str]] = None
        for n in sorted(n_values):
            idxs = top20[:n]
            entries = []
            for idx in idxs:
                e = row_entry(df_train.iloc[idx])
                e["in_test_strong_group"] = bool(e["strong_group_id"] in test_strong_groups)
                e["in_test_broad_group"] = bool(e["broad_group_id"] in test_broad_groups)
                entries.append(e)
            cur_ids = [e["image_id"] for e in entries]
            if prev_ids is not None:
                if cur_ids[: len(prev_ids)] != prev_ids:
                    nested_ok = False
            prev_ids = cur_ids
            subsets_by_n[str(n)] = {
                "train_indices": idxs,
                "n": n,
                "image_ids": cur_ids,
                "n_in_test_strong_group": int(sum(e["in_test_strong_group"] for e in entries)),
                "n_in_test_broad_group": int(sum(e["in_test_broad_group"] for e in entries)),
                "images": entries,
            }
            if n == max_n:
                all_adapt_entries.extend(entries)
        scheme_a[f"seed_{seed}"] = subsets_by_n

    # Scheme B: split validation (80) disjointly into 20 adapt pool + 60 calib holdout
    b_seed = int(cfg["adaptation"]["scheme_B"]["split_seed"])
    rng_b = np.random.default_rng(b_seed)
    perm_b = rng_b.permutation(len(df_val)).tolist()
    adapt_pool_idx = perm_b[:max_n]
    calib_holdout_idx = perm_b[max_n:]

    val_adapt_subsets: Dict[str, Any] = {}
    prev_ids = None
    for n in sorted(n_values):
        idxs = adapt_pool_idx[:n]
        entries = []
        for idx in idxs:
            e = row_entry(df_val.iloc[idx])
            e["in_test_strong_group"] = bool(e["strong_group_id"] in test_strong_groups)
            e["in_test_broad_group"] = bool(e["broad_group_id"] in test_broad_groups)
            entries.append(e)
        cur_ids = [e["image_id"] for e in entries]
        if prev_ids is not None and cur_ids[: len(prev_ids)] != prev_ids:
            nested_ok = False
        prev_ids = cur_ids
        val_adapt_subsets[str(n)] = {
            "val_indices": idxs,
            "n": n,
            "image_ids": cur_ids,
            "n_in_test_strong_group": int(sum(e["in_test_strong_group"] for e in entries)),
            "n_in_test_broad_group": int(sum(e["in_test_broad_group"] for e in entries)),
            "images": entries,
        }
        if n == max_n:
            all_adapt_entries.extend(entries)

    calib_entries = [row_entry(df_val.iloc[idx]) for idx in calib_holdout_idx]
    adapt_pool_ids = {e["image_id"] for e in val_adapt_subsets[str(max_n)]["images"]}
    calib_ids = {e["image_id"] for e in calib_entries}
    adapt_pool_sha = {e["sha256"] for e in val_adapt_subsets[str(max_n)]["images"]}
    calib_sha = {e["sha256"] for e in calib_entries}
    adapt_pool_pix = {e["decoded_pixel_hash"] for e in val_adapt_subsets[str(max_n)]["images"]}
    calib_pix = {e["decoded_pixel_hash"] for e in calib_entries}

    all_adapt_ids = {e["image_id"] for e in all_adapt_entries}
    all_adapt_sha = {e["sha256"] for e in all_adapt_entries}
    all_adapt_pix = {e["decoded_pixel_hash"] for e in all_adapt_entries}

    leakage_checks = {
        "adapt_vs_test_image_id_overlap": len(all_adapt_ids & test_ids),
        "adapt_vs_test_sha256_overlap": len(all_adapt_sha & test_sha),
        "adapt_vs_test_decoded_pixel_hash_overlap": len(all_adapt_pix & test_pix),
        "schemeB_adapt_vs_calib_image_id_overlap": len(adapt_pool_ids & calib_ids),
        "schemeB_adapt_vs_calib_sha256_overlap": len(adapt_pool_sha & calib_sha),
        "schemeB_adapt_vs_calib_decoded_pixel_hash_overlap": len(adapt_pool_pix & calib_pix),
        "nested_subsets_verified": bool(nested_ok),
        "schemeB_counts_ok": len(adapt_pool_idx) == 20 and len(calib_holdout_idx) == 60,
    }
    leakage_checks["all_zero_leakage"] = bool(
        leakage_checks["adapt_vs_test_image_id_overlap"] == 0
        and leakage_checks["adapt_vs_test_sha256_overlap"] == 0
        and leakage_checks["adapt_vs_test_decoded_pixel_hash_overlap"] == 0
        and leakage_checks["schemeB_adapt_vs_calib_image_id_overlap"] == 0
        and leakage_checks["schemeB_adapt_vs_calib_sha256_overlap"] == 0
        and leakage_checks["schemeB_adapt_vs_calib_decoded_pixel_hash_overlap"] == 0
        and leakage_checks["nested_subsets_verified"]
        and leakage_checks["schemeB_counts_ok"]
    )

    manifest = {
        "created_utc": now_utc(),
        "experiment_id": cfg["experiment_id"],
        "leakage_checks": leakage_checks,
        "scheme_A_train_subset": scheme_a,
        "scheme_B_val_disjoint": {
            "split_seed": b_seed,
            "val_adapt_pool_indices": adapt_pool_idx,
            "val_calib_holdout_indices": calib_holdout_idx,
            "val_calib_holdout_image_ids": [e["image_id"] for e in calib_entries],
            "val_adapt_subsets": val_adapt_subsets,
        },
    }
    atomic_write_json(EXP_DIR / "manifests" / "ADAPTATION_SUBSETS_MANIFEST.json", manifest)
    return manifest


# ---------------------------------------------------------------------------
# Image preprocessing pipeline (identical to EXP001/EXP003/EXP004)
# ---------------------------------------------------------------------------
_TF_CACHE: Dict[str, transforms.Compose] = {}


def pil_tensor_transform() -> transforms.Compose:
    if "tf" not in _TF_CACHE:
        _TF_CACHE["tf"] = transforms.Compose(
            [
                transforms.Resize((256, 256), interpolation=transforms.InterpolationMode.BILINEAR),
                transforms.ToTensor(),
                transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
            ]
        )
    return _TF_CACHE["tf"]


def apply_illumination_shift(img_f32: np.ndarray, family: str, param: float) -> np.ndarray:
    """Exact copy of EXP003/EXP004 apply_illumination_shift on [0,1] float32 [H,W,3]."""
    if family == "reference" or abs(param - 1.0) < 1e-9:
        raw = img_f32.copy()
    elif family == "brightness":
        raw = param * img_f32
    elif family == "gamma":
        raw = np.power(np.clip(img_f32, 0.0, 1.0), param)
    elif family == "contrast":
        mu = float(np.mean(img_f32))
        raw = mu + param * (img_f32 - mu)
    else:
        raise ValueError(f"Unsupported family: {family}")
    return np.clip(raw, 0.0, 1.0).astype(np.float32)


def apply_m1_alignment(img_f32: np.ndarray, cfg: Dict[str, Any]) -> np.ndarray:
    m1 = cfg["preprocessing"]["m1_global_zscore_align"]
    mu_t = float(m1["mu_train"])
    sd_t = float(m1["sigma_train"])
    eps = float(m1["eps"])
    x = img_f32.astype(np.float32, copy=False)
    mu, sd = float(x.mean()), float(x.std())
    out = ((x - mu) / (sd + eps)) * sd_t + mu_t
    return np.clip(out, 0.0, 1.0).astype(np.float32)


def to_pil_tensor(img_f32: np.ndarray) -> torch.Tensor:
    u8 = np.round(np.clip(img_f32, 0.0, 1.0) * 255.0).astype(np.uint8)
    pil = Image.fromarray(u8, mode="RGB")
    return pil_tensor_transform()(pil)


def preprocess_uint8_batch(
    imgs_u8: Sequence[np.ndarray],
    family: str,
    param: float,
    use_m1: bool,
    cfg: Dict[str, Any],
) -> torch.Tensor:
    tensors: List[torch.Tensor] = []
    for u8 in imgs_u8:
        a = u8.astype(np.float32) / 255.0
        shifted = apply_illumination_shift(a, family, param)
        if use_m1:
            shifted = apply_m1_alignment(shifted, cfg)
        tensors.append(to_pil_tensor(shifted))
    return torch.stack(tensors, dim=0)


def load_uint8_images(df: pd.DataFrame, base_dir: Path = BASE_DIR) -> List[np.ndarray]:
    imgs: List[np.ndarray] = []
    for _, row in df.iterrows():
        with Image.open(base_dir / row["relative_path"]) as im:
            imgs.append(np.asarray(im.convert("RGB"), dtype=np.uint8))
    return imgs


# ---------------------------------------------------------------------------
# Model & Memory Bank helpers
# ---------------------------------------------------------------------------
def release_model(model: Optional[PatchCore]) -> None:
    """Break forward-hook closure cycle and release VRAM cleanly."""
    if model is not None:
        if hasattr(model, "hooks"):
            for h in model.hooks:
                try:
                    h.remove()
                except Exception:
                    pass
            model.hooks.clear()
        if hasattr(model, "features"):
            model.features.clear()
        if hasattr(model, "memory_bank"):
            model.memory_bank = None
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()


def create_frozen_backbone_model(device: torch.device) -> PatchCore:
    model = PatchCore(
        backbone_name="wide_resnet50_2",
        layers=("layer2", "layer3"),
        input_size=256,
        coreset_ratio=0.1,
        target_capacity=5000,
        dimension_reduction=128,
        device=device,
        random_seed=42,
    )
    model.eval()
    for p in model.backbone.parameters():
        p.requires_grad = False
    return model


def load_base_bank_cpu(base_kind: str, cfg: Dict[str, Any]) -> Tuple[torch.Tensor, str, Path]:
    if base_kind == "M0":
        ckpt_path = BASE_DIR / cfg["paths"]["exp001_checkpoint"]
        ck = torch.load(ckpt_path, map_location="cpu", weights_only=False)
        bank = ck["memory_bank"].detach().cpu().float().contiguous()
        sha = sha256_tensor(bank)
        assert sha == cfg["paths"]["exp001_bank_sha256"], f"M0 bank sha mismatch: {sha}"
        return bank, sha, ckpt_path
    elif base_kind == "M1":
        ckpt_path = BASE_DIR / cfg["paths"]["exp004_m1_checkpoint"]
        ck = torch.load(ckpt_path, map_location="cpu", weights_only=False)
        bank = ck["memory_bank"].detach().cpu().float().contiguous()
        sha = sha256_tensor(bank)
        assert sha == cfg["paths"]["exp004_m1_bank_sha256"], f"M1 bank sha mismatch: {sha}"
        return bank, sha, ckpt_path
    else:
        raise ValueError(f"Unknown base_kind: {base_kind}")


def minimax_greedy_coreset_with_indices(
    features: torch.Tensor,
    n_samples: int,
    dimension_reduction: int = 128,
    random_seed: int = 42,
    device: Optional[torch.device] = None,
) -> Tuple[torch.Tensor, List[int]]:
    """Exact match to PatchCore._minimax_greedy_coreset, also returning selected indices."""
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    N, d_feat = features.shape
    if n_samples >= N:
        return features.clone(), list(range(N))

    torch.manual_seed(random_seed)
    np.random.seed(random_seed)

    if 0 < dimension_reduction < d_feat:
        proj = torch.randn(d_feat, dimension_reduction, device=device) / np.sqrt(dimension_reduction)
        projected_list = []
        chunk_size = 10000
        for i in range(0, N, chunk_size):
            chunk = features[i : i + chunk_size].to(device)
            projected_list.append(torch.matmul(chunk, proj))
        projected = torch.cat(projected_list, dim=0)
    else:
        projected = features.to(device)

    first_idx = int(torch.randint(0, N, (1,), device=device).item())
    selected_indices = [first_idx]
    first_feat = projected[first_idx : first_idx + 1]
    min_distances = torch.norm(projected - first_feat, dim=1)

    for _step in range(1, n_samples):
        new_idx = int(torch.argmax(min_distances).item())
        selected_indices.append(new_idx)
        new_feat = projected[new_idx : new_idx + 1]
        dist_to_new = torch.norm(projected - new_feat, dim=1)
        min_distances = torch.minimum(min_distances, dist_to_new)

    selected_tensor = torch.tensor(selected_indices, dtype=torch.long)
    out = features[selected_tensor].detach().cpu().contiguous()
    del projected, min_distances
    return out, selected_indices


@torch.no_grad()
def extract_patches_for_images(
    model: PatchCore,
    imgs_u8: Sequence[np.ndarray],
    family: str,
    param: float,
    use_m1: bool,
    cfg: Dict[str, Any],
    batch_size: int = 16,
) -> torch.Tensor:
    model.eval()
    all_patches: List[torch.Tensor] = []
    for i in range(0, len(imgs_u8), batch_size):
        xb = preprocess_uint8_batch(imgs_u8[i : i + batch_size], family, param, use_m1, cfg).to(model.device)
        patches, _ = model.extract_patch_features(xb)
        all_patches.append(patches.reshape(-1, patches.shape[-1]).detach().cpu())
    return torch.cat(all_patches, dim=0).contiguous()


def build_adapted_bank(
    model: PatchCore,
    base_bank_cpu: torch.Tensor,
    adapt_imgs_u8: Sequence[np.ndarray],
    family: str,
    param: float,
    strategy: str,
    cfg: Dict[str, Any],
) -> Dict[str, Any]:
    """Build adapted bank for AD1_append_coreset, AD2_fixed_budget_K5000, or AD3_M1_plus_append."""
    t0 = time.perf_counter()
    use_m1 = strategy == "AD3_M1_plus_append"
    n = len(adapt_imgs_u8)
    bs = int(cfg["environment"]["batch_size_adapt_extract"])
    dim_red = int(cfg["adaptation"]["coreset_dimension_reduction"])
    c_seed = int(cfg["adaptation"]["coreset_seed"])
    ratio = float(cfg["adaptation"]["coreset_ratio"])
    k_base = int(base_bank_cpu.shape[0])

    raw_patches = extract_patches_for_images(model, adapt_imgs_u8, family, param, use_m1, cfg, batch_size=bs)
    k_add = int(round(ratio * raw_patches.shape[0]))
    new_anchors, new_local_indices = minimax_greedy_coreset_with_indices(
        raw_patches, n_samples=k_add, dimension_reduction=dim_red, random_seed=c_seed, device=model.device
    )

    if strategy in ("AD1_append_coreset", "AD3_M1_plus_append"):
        adapted_bank = torch.cat([base_bank_cpu, new_anchors], dim=0).contiguous()
        is_new_mask = np.zeros(adapted_bank.shape[0], dtype=bool)
        is_new_mask[k_base:] = True
        n_base_retained = k_base
        n_new_retained = k_add
    elif strategy == "AD2_fixed_budget_K5000":
        combined = torch.cat([base_bank_cpu, new_anchors], dim=0).contiguous()
        adapted_bank, sel_idx = minimax_greedy_coreset_with_indices(
            combined, n_samples=k_base, dimension_reduction=dim_red, random_seed=c_seed, device=model.device
        )
        sel_arr = np.asarray(sel_idx, dtype=np.int64)
        is_new_mask = sel_arr >= k_base
        n_base_retained = int(np.sum(~is_new_mask))
        n_new_retained = int(np.sum(is_new_mask))
    else:
        raise ValueError(f"Unknown strategy: {strategy}")

    adapt_seconds = time.perf_counter() - t0
    return {
        "adapted_bank_cpu": adapted_bank,
        "is_new_mask": is_new_mask,
        "bank_sha256": sha256_tensor(adapted_bank),
        "new_anchors_sha256": sha256_tensor(new_anchors),
        "n_adapt_images": n,
        "n_raw_patches": int(raw_patches.shape[0]),
        "k_base": k_base,
        "k_add": k_add,
        "k_total": int(adapted_bank.shape[0]),
        "n_base_retained": n_base_retained,
        "n_new_retained": n_new_retained,
        "adapt_seconds": round(float(adapt_seconds), 4),
    }


def save_adapted_checkpoint(bank_cpu: torch.Tensor, is_new_mask: np.ndarray, filename: str, meta: Dict[str, Any]) -> Tuple[Path, str, float]:
    path = EXP_DIR / "checkpoints" / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    bank_sha = sha256_tensor(bank_cpu)
    ck = {
        "format": "exp005_adapted_patchcore_v1",
        "backbone_name": "wide_resnet50_2",
        "layers": ["layer2", "layer3"],
        "input_size": 256,
        "feature_dim": 1536,
        "patch_spatial_shape": [32, 32],
        "memory_bank": bank_cpu.detach().cpu(),
        "memory_bank_sha256": bank_sha,
        "is_new_anchor_mask": is_new_mask.astype(bool),
        "meta": meta,
    }
    torch.save(ck, path)
    size_mib = path.stat().st_size / (1024**2)
    return path, bank_sha, round(float(size_mib), 4)


def load_adapted_checkpoint(filename: str) -> Tuple[torch.Tensor, np.ndarray, Dict[str, Any]]:
    path = EXP_DIR / "checkpoints" / filename
    ck = torch.load(path, map_location="cpu", weights_only=False)
    return ck["memory_bank"].float(), np.asarray(ck["is_new_anchor_mask"], dtype=bool), ck["meta"]


# ---------------------------------------------------------------------------
# Scoring with anchor-hit diagnostics
# ---------------------------------------------------------------------------
@torch.no_grad()
def score_patches_with_anchor_diag(
    patches: torch.Tensor,
    memory_bank_gpu: torch.Tensor,
    is_new_mask_gpu: Optional[torch.Tensor] = None,
    chunk_size: int = 2048,
) -> Tuple[np.ndarray, Optional[np.ndarray], Optional[np.ndarray]]:
    """Score [B, P, C] patches against [K, C] bank using exact chunked 1-NN L2.

    Returns (img_scores float64 [B], max_patch_hit_new bool [B] | None, mean_patch_hit_new float32 [B] | None).
    """
    B, P, C = patches.shape
    flat = patches.reshape(B * P, C)
    min_vals_list: List[torch.Tensor] = []
    nn_idx_list: List[torch.Tensor] = []
    for i in range(0, flat.shape[0], chunk_size):
        chunk = flat[i : i + chunk_size]
        dists = torch.cdist(chunk, memory_bank_gpu)
        vals, idx = torch.min(dists, dim=1)
        min_vals_list.append(vals)
        if is_new_mask_gpu is not None:
            nn_idx_list.append(idx)

    patch_scores = torch.cat(min_vals_list, dim=0).reshape(B, P)
    img_scores, max_pos = torch.max(patch_scores, dim=1)
    scores_np = img_scores.detach().cpu().numpy().astype(np.float64)

    if is_new_mask_gpu is None:
        return scores_np, None, None

    nn_indices = torch.cat(nn_idx_list, dim=0).reshape(B, P)
    hit_new_patch = is_new_mask_gpu[nn_indices]  # [B, P] bool
    max_nn_idx = torch.gather(nn_indices, 1, max_pos.unsqueeze(1)).squeeze(1)
    max_hit_new = is_new_mask_gpu[max_nn_idx].detach().cpu().numpy().astype(bool)
    mean_hit_new = hit_new_patch.float().mean(dim=1).detach().cpu().numpy().astype(np.float32)
    return scores_np, max_hit_new, mean_hit_new


def score_images_multi_bank(
    model: PatchCore,
    imgs_u8: Sequence[np.ndarray],
    family: str,
    param: float,
    use_m1: bool,
    bank_entries: List[Dict[str, Any]],
    cfg: Dict[str, Any],
    batch_size: int = 32,
) -> Dict[str, Dict[str, np.ndarray]]:
    """Extract patches once per batch and score all banks in `bank_entries` identically.

    Each item in `bank_entries` has: key, bank_cpu, is_new_mask (optional).
    Returns dict[key] -> {'scores': float64[N], 'max_patch_hit_new': bool[N], 'mean_patch_hit_new': float32[N]}.
    """
    model.eval()
    chunk_size = int(cfg["environment"]["cdist_chunk_size"])
    acc: Dict[str, Dict[str, List[np.ndarray]]] = {
        e["key"]: {"scores": [], "max_hit": [], "mean_hit": []} for e in bank_entries
    }

    # Pre-stage banks on GPU if total bank memory <= 1.2 GB, else stream per bank
    total_bank_bytes = sum(e["bank_cpu"].numel() * 4 for e in bank_entries)
    keep_on_gpu = total_bank_bytes <= int(1.2 * 1024**3)
    staged: List[Tuple[str, torch.Tensor, Optional[torch.Tensor]]] = []
    if keep_on_gpu:
        for e in bank_entries:
            bg = e["bank_cpu"].to(model.device)
            mg = torch.from_numpy(e["is_new_mask"]).to(model.device) if e.get("is_new_mask") is not None else None
            staged.append((e["key"], bg, mg))

    with torch.no_grad():
        for i in range(0, len(imgs_u8), batch_size):
            xb = preprocess_uint8_batch(imgs_u8[i : i + batch_size], family, param, use_m1, cfg).to(model.device)
            patches, _ = model.extract_patch_features(xb)
            if keep_on_gpu:
                for key, bg, mg in staged:
                    sc, mh, ah = score_patches_with_anchor_diag(patches, bg, mg, chunk_size=chunk_size)
                    acc[key]["scores"].append(sc)
                    if mh is not None:
                        acc[key]["max_hit"].append(mh)
                        acc[key]["mean_hit"].append(ah)
            else:
                for e in bank_entries:
                    bg = e["bank_cpu"].to(model.device)
                    mg = torch.from_numpy(e["is_new_mask"]).to(model.device) if e.get("is_new_mask") is not None else None
                    sc, mh, ah = score_patches_with_anchor_diag(patches, bg, mg, chunk_size=chunk_size)
                    acc[e["key"]]["scores"].append(sc)
                    if mh is not None:
                        acc[e["key"]]["max_hit"].append(mh)
                        acc[e["key"]]["mean_hit"].append(ah)
                    del bg, mg

    del staged
    out: Dict[str, Dict[str, np.ndarray]] = {}
    for key, d in acc.items():
        res: Dict[str, np.ndarray] = {"scores": np.concatenate(d["scores"]).astype(np.float64)}
        if d["max_hit"]:
            res["max_patch_hit_new"] = np.concatenate(d["max_hit"]).astype(bool)
            res["mean_patch_hit_new"] = np.concatenate(d["mean_hit"]).astype(np.float32)
        out[key] = res
    return out


def get_condition_spec(cfg: Dict[str, Any], condition_id: str) -> Tuple[str, float]:
    ctrl = cfg["conditions"]["control"]
    if condition_id == ctrl["condition_id"]:
        return str(ctrl["family"]), float(ctrl["param"])
    for c in cfg["conditions"]["targets"]:
        if c["condition_id"] == condition_id:
            return str(c["family"]), float(c["param"])
    raise ValueError(f"Unknown condition_id: {condition_id}")
