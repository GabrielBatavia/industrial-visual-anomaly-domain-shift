"""Shared core for EXP006 (Mechanistic B4 / AD3 / zone provenance).

Experimental code is isolated under scripts/exp006/ and writes only under
experiments/007_exp006_mechanistic_b4_v1/. Historical EXP001-EXP005 artifacts
are read-only inputs.
"""
from __future__ import annotations

import ctypes
import gc
import hashlib
import json
import math
import os
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import cv2
import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
import yaml
from PIL import Image
from torchvision import transforms

BASE_DIR = Path(r"F:\SkripsiIndo\casting_product_anomaly_detection")
ROOT_DIR = Path(r"F:\SkripsiIndo")
EXP_DIR = BASE_DIR / "experiments" / "007_exp006_mechanistic_b4_v1"
CONFIG_PATH = EXP_DIR / "configs" / "config_exp006.yaml"
PROTOCOL_PATH = EXP_DIR / "protocol" / "EXP006_PROTOCOL_v1.md"

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))
from src.models.patchcore import PatchCore  # noqa: E402

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]
EVAL_LABEL = (
    "Simulasi Adaptasi Terkontrol - Evaluasi Diagnostik-Eksploratori Mekanistik "
    "pada Previously Exposed Test Set (n=870)"
)


def ensure_dirs() -> None:
    for sub in (
        "protocol", "configs", "manifests", "logs", "checkpoints", "scores",
        "scores/raw", "scores/capacity", "tables", "figures", "analysis",
        "provenance",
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
    def __init__(self, stage: str = "general", path: Optional[Path] = None):
        self.path = path or (EXP_DIR / "logs" / "stage_timings.json")
        self.stage = stage
        self.entries: List[Dict[str, Any]] = []
        if self.path.exists():
            try:
                self.entries = json.loads(self.path.read_text(encoding="utf-8"))
            except Exception:
                self.entries = []

    def add(self, name: str, seconds: float, **extra: Any) -> None:
        self.entries.append({
            "stage": self.stage, "name": name,
            "seconds": round(float(seconds), 3),
            "finished_utc": now_utc(), **extra,
        })
        atomic_write_json(self.path, self.entries)


def get_environment_manifest(cfg: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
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
            "name": p.name, "major": p.major, "minor": p.minor,
            "total_memory_bytes": int(p.total_memory),
            "total_memory_mib": round(p.total_memory / 1024**2, 1),
            "multi_processor_count": int(p.multi_processor_count),
        }

    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    mem = MEMORYSTATUSEX()
    mem.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
    try:
        smi = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,memory.used,memory.free,driver_version", "--format=csv"],
            capture_output=True, text=True, timeout=15,
        ).stdout.strip()
    except Exception as exc:
        smi = f"unavailable: {exc}"
    return {
        "created_utc": now_utc(), "experiment_id": cfg["experiment_id"],
        "authorized_local": cfg["authorized_local"],
        "python_executable": sys.executable, "python_version": sys.version,
        "platform": platform.platform(), "processor": platform.processor(),
        "cpu_count": os.cpu_count(), "torch_num_threads": torch.get_num_threads(),
        "ram_total_gib": round(mem.ullTotalPhys / 1024**3, 2),
        "ram_available_gib_at_manifest": round(mem.ullAvailPhys / 1024**3, 2),
        "packages": {
            "torch": torch.__version__, "torchvision": torchvision.__version__,
            "numpy": np.__version__, "pandas": pd.__version__,
            "scipy": scipy.__version__, "sklearn": sklearn.__version__,
            "cv2": cv2.__version__, "PIL": Image.__version__,
            "matplotlib": matplotlib.__version__, "pyyaml": yaml.__version__,
        },
        "cuda": {
            "available": bool(torch.cuda.is_available()),
            "torch_cuda_version": torch.version.cuda,
            "cudnn_version": torch.backends.cudnn.version() if torch.cuda.is_available() else None,
            "device": dev_props, "nvidia_smi": smi,
        },
        "config_sha256": sha256_file(CONFIG_PATH),
        "protocol_sha256": sha256_file(PROTOCOL_PATH),
    }


# ---------------------------------------------------------------------------
# Input hashes / immutability
# ---------------------------------------------------------------------------
def _collect_protected_files() -> List[Path]:
    targets = [
        ROOT_DIR / "AGENTS.md", ROOT_DIR / "RESEARCH_SCOPE.md",
        ROOT_DIR / "RESEARCH_STATUS.md", ROOT_DIR / "RESEARCH_SCOPE_REGISTRY.json",
        BASE_DIR / "src", BASE_DIR / "configs", BASE_DIR / "data" / "splits",
        BASE_DIR / "scripts" / "exp004", BASE_DIR / "scripts" / "exp005",
        BASE_DIR / "outputs" / "audit002",
        ROOT_DIR / "Lab" / "research_continuation",
        ROOT_DIR / "research_reanalysis",
        BASE_DIR / "experiments" / "007_exp006_mechanistic_b4_v1" / "protocol",
        BASE_DIR / "experiments" / "007_exp006_mechanistic_b4_v1" / "configs",
    ]
    for exp_prefix in ("001_", "002_", "003_", "004_", "005_", "006_"):
        for p in sorted((BASE_DIR / "experiments").glob(f"{exp_prefix}*")):
            targets.append(p)
    # Explicit baseline checkpoints required by the gate (avoid missing paths)
    targets += [
        BASE_DIR / "experiments" / "001_patchcore_baseline" / "checkpoints" / "patchcore_model.pt",
        BASE_DIR / "experiments" / "005_exp004_mitigation_calibration_ablation_2026-12-18_v1" / "checkpoints" / "blok1_M1_global_zscore_align.pt",
        BASE_DIR / "experiments" / "005_exp004_mitigation_calibration_ablation_2026-12-18_v1" / "checkpoints" / "blok2_B4_Mbest_layer3_K5000.pt",
        ROOT_DIR / "research_reanalysis" / "casting_final_reanalysis_2026-12-12_v1" / "artifacts" / "group_membership.csv",
    ]
    files: List[Path] = []
    seen = set()
    for t in targets:
        if not t.exists():
            continue
        cand = [t] if t.is_file() else sorted(t.rglob("*"))
        for p in cand:
            if p.is_file() and "__pycache__" not in p.parts and p.suffix not in (".pyc",):
                rp = str(p.resolve())
                if rp not in seen:
                    seen.add(rp)
                    files.append(p)
    return files


def build_input_hashes_before() -> Dict[str, Any]:
    out_path = EXP_DIR / "manifests" / "INPUT_HASHES_BEFORE.json"
    if out_path.exists():
        return json.loads(out_path.read_text(encoding="utf-8"))
    files = _collect_protected_files()
    sha_map: Dict[str, str] = {}
    total = 0
    for p in files:
        rel = str(p.relative_to(ROOT_DIR))
        sha_map[rel] = sha256_file(p)
        total += p.stat().st_size
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT_DIR), capture_output=True, text=True).stdout.strip()
    status_lines = subprocess.run(["git", "status", "--porcelain"], cwd=str(ROOT_DIR), capture_output=True, text=True).stdout.splitlines()
    obj = {
        "created_utc": now_utc(), "n_files": len(sha_map),
        "total_mib": round(total / 1024**2, 2), "git_head": head,
        "git_status_porcelain": status_lines, "sha256": sha_map,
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
            "casting_product_anomaly_detection/scripts/exp006" in s
            or "casting_product_anomaly_detection/experiments/007_exp006_mechanistic_b4_v1" in s
        )

    disallowed_added = [l for l in added if not allowed(l)]
    audit = {
        "audit_utc": now_utc(),
        "n_input_files_hashed_before": len(before["sha256"]),
        "n_changed_after": len(changed), "changed_files": changed,
        "missing_files": missing,
        "git_head_before": before.get("git_head"), "git_head_after": head,
        "git_head_unchanged": head == before.get("git_head"),
        "git_status_new_lines": added, "git_status_removed_lines": removed,
        "git_status_new_lines_outside_exp006": disallowed_added,
        "status": "PASS" if (not changed and not missing and not disallowed_added and head == before.get("git_head")) else "FAIL",
    }
    atomic_write_json(EXP_DIR / "manifests" / "INPUT_IMMUTABILITY_AUDIT.json", audit)
    return audit


# ---------------------------------------------------------------------------
# Splits / conditions / subsets
# ---------------------------------------------------------------------------
def get_condition_spec(cfg: Dict[str, Any], condition_id: str) -> Tuple[str, float]:
    ctrl = cfg["conditions"]["control"]
    if condition_id == ctrl["condition_id"]:
        return str(ctrl["family"]), float(ctrl["param"])
    for c in cfg["conditions"]["targets"]:
        if c["condition_id"] == condition_id:
            return str(c["family"]), float(c["param"])
    raise ValueError(f"Unknown condition_id: {condition_id}")


def load_splits(cfg: Dict[str, Any]) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    tr = pd.read_csv(BASE_DIR / cfg["paths"]["split_train"])
    va = pd.read_csv(BASE_DIR / cfg["paths"]["split_validation"])
    te = pd.read_csv(BASE_DIR / cfg["paths"]["split_test"])
    return tr, va, te


def build_exp006_subsets_manifest(cfg: Dict[str, Any]) -> Dict[str, Any]:
    """Deterministic split/provenance manifest. Reads test.csv metadata only for leakage zero checks."""
    tr, va, te = load_splits(cfg)
    sub5 = json.loads((BASE_DIR / cfg["paths"]["exp005_subsets"]).read_text(encoding="utf-8"))
    # Canonical Scheme A s42 nested subsets
    scheme_a = {}
    for seed in (42, 100, 2026):
        info20 = sub5["scheme_A_train_subset"][f"seed_{seed}"]["20"]
        idx20 = list(map(int, info20["train_indices"]))
        for n in (5, 10, 20):
            idxs = idx20[:n]
            ids = tr.iloc[idxs]["image_id"].astype(str).tolist()
            scheme_a.setdefault(f"seed_{seed}", {})[str(n)] = {
                "train_indices": idxs,
                "image_ids": ids,
                "n": n,
            }
    adapt20_s42 = set(scheme_a["seed_42"]["20"]["image_ids"])
    df_base330 = tr[~tr["image_id"].astype(str).isin(adapt20_s42)].reset_index(drop=True)
    assert len(df_base330) == 330 and len(adapt20_s42) == 20

    # Scheme B val pool from EXP005 manifest
    bman = sub5["scheme_B_val_disjoint"]
    val_pool_idx = list(map(int, bman["val_adapt_pool_indices"]))
    val_cal_idx = list(map(int, bman["val_calib_holdout_indices"]))
    scheme_b = {}
    for n in (5, 10, 20):
        idxs = val_pool_idx[:n]
        scheme_b[str(n)] = {
            "val_indices": idxs,
            "image_ids": va.iloc[idxs]["image_id"].astype(str).tolist(),
            "n": n,
        }

    # Leakage checks on image_id, sha256, decoded_pixel_hash
    sets = {
        "train_base_330": df_base330,
        "train_adapt_20_s42": tr[tr["image_id"].astype(str).isin(adapt20_s42)],
        "train_adapt_20_s100": tr[tr["image_id"].astype(str).isin(scheme_a["seed_100"]["20"]["image_ids"])],
        "train_adapt_20_s2026": tr[tr["image_id"].astype(str).isin(scheme_a["seed_2026"]["20"]["image_ids"])],
        "val_adapt_pool_20": va.iloc[val_pool_idx],
        "val_calib_holdout_60": va.iloc[val_cal_idx],
    }
    test_cols = {c: set(te[c].astype(str)) for c in ("image_id", "sha256", "decoded_pixel_hash")}
    checks: Dict[str, Any] = {}
    all_zero = True
    for name, dfx in sets.items():
        for c in ("image_id", "sha256", "decoded_pixel_hash"):
            ov = len(set(dfx[c].astype(str)) & test_cols[c])
            checks[f"{name}__vs__test__{c}"] = ov
            if ov != 0:
                all_zero = False
    # Primary hard gate: train_base_330 disjoint from train_adapt_20 s42.
    # Extra sensitivity seeds 100/2026 sample from train-350 and are reported descriptively.
    base_cols = {c: set(df_base330[c].astype(str)) for c in ("image_id", "sha256", "decoded_pixel_hash")}
    for seed in (42, 100, 2026):
        dfx = tr[tr["image_id"].astype(str).isin(scheme_a[f"seed_{seed}"]["20"]["image_ids"])]
        for c in ("image_id", "sha256", "decoded_pixel_hash"):
            ov = len(base_cols[c] & set(dfx[c].astype(str)))
            checks[f"train_base_330__vs__train_adapt20_s{seed}__{c}"] = ov
            if seed == 42 and ov != 0:
                all_zero = False
    # val adapt pool vs calib holdout
    for c in ("image_id", "sha256", "decoded_pixel_hash"):
        ov = len(set(sets["val_adapt_pool_20"][c].astype(str)) & set(sets["val_calib_holdout_60"][c].astype(str)))
        checks[f"val_adapt_pool_20__vs__val_calib_holdout_60__{c}"] = ov
        if ov != 0:
            all_zero = False
    checks["all_zero_leakage"] = bool(all_zero)
    checks["split_counts_ok"] = bool(len(tr) == 350 and len(va) == 80 and len(te) == 870)

    manifest = {
        "created_utc": now_utc(), "experiment_id": cfg["experiment_id"],
        "evaluation_label": EVAL_LABEL,
        "split_counts": {"train": int(len(tr)), "validation": int(len(va)), "test": int(len(te)),
                         "test_normal": int((te["numeric_label"] == 0).sum()),
                         "test_defective": int((te["numeric_label"] == 1).sum())},
        "leakage_checks": checks,
        "scheme_A": {
            "base_n": 330,
            "base_image_ids": df_base330["image_id"].astype(str).tolist(),
            "adapt_n": 20, "adapt_seed": 42,
            "subsets": scheme_a,
        },
        "scheme_B": {
            "base_n": 350, "base_image_ids": tr["image_id"].astype(str).tolist(),
            "val_adapt_pool_indices": val_pool_idx,
            "val_calib_holdout_indices": val_cal_idx,
            "val_calib_holdout_image_ids": va.iloc[val_cal_idx]["image_id"].astype(str).tolist(),
            "subsets": scheme_b,
        },
    }
    atomic_write_json(EXP_DIR / "manifests" / "EXP006_SPLIT_MANIFEST.json", manifest)
    return manifest


# ---------------------------------------------------------------------------
# Preprocessing (identical to EXP003/EXP004/EXP005)
# ---------------------------------------------------------------------------
_TF_CACHE: Dict[str, transforms.Compose] = {}


def pil_tensor_transform() -> transforms.Compose:
    if "tf" not in _TF_CACHE:
        _TF_CACHE["tf"] = transforms.Compose([
            transforms.Resize((256, 256), interpolation=transforms.InterpolationMode.BILINEAR),
            transforms.ToTensor(),
            transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ])
    return _TF_CACHE["tf"]


def apply_illumination_shift(img_f32: np.ndarray, family: str, param: float) -> np.ndarray:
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


def apply_m1_alignment(img_f32: np.ndarray, m1: Dict[str, Any]) -> np.ndarray:
    mu_t = float(m1["mu_train"])
    sd_t = float(m1["sigma_train"])
    eps = float(m1.get("eps", 1.0e-6))
    x = img_f32.astype(np.float32, copy=False)
    mu, sd = float(x.mean()), float(x.std())
    out = ((x - mu) / (sd + eps)) * sd_t + mu_t
    return np.clip(out, 0.0, 1.0).astype(np.float32)


def to_pil_tensor(img_f32: np.ndarray) -> torch.Tensor:
    u8 = np.round(np.clip(img_f32, 0.0, 1.0) * 255.0).astype(np.uint8)
    pil = Image.fromarray(u8, mode="RGB")
    return pil_tensor_transform()(pil)


def preprocess_uint8_batch(
    imgs_u8: Sequence[np.ndarray], family: str, param: float,
    use_m1: bool, m1: Optional[Dict[str, Any]],
) -> torch.Tensor:
    ts = []
    for u8 in imgs_u8:
        a = u8.astype(np.float32) / 255.0
        shifted = apply_illumination_shift(a, family, param)
        if use_m1:
            if m1 is None:
                raise ValueError("use_m1=True requires m1 params")
            shifted = apply_m1_alignment(shifted, m1)
        ts.append(to_pil_tensor(shifted))
    return torch.stack(ts, dim=0)


def load_image_u8(row: pd.Series) -> np.ndarray:
    with Image.open(BASE_DIR / str(row["relative_path"])) as im:
        return np.asarray(im.convert("RGB"), dtype=np.uint8)


def load_uint8_images(df: pd.DataFrame) -> List[np.ndarray]:
    return [load_image_u8(r) for _, r in df.iterrows()]


def get_m1_params(cfg: Dict[str, Any], scheme: str) -> Dict[str, Any]:
    if scheme == "A":
        return dict(cfg["preprocessing"]["m1_global_zscore_align_330"])
    return dict(cfg["preprocessing"]["m1_global_zscore_align_350"])


# ---------------------------------------------------------------------------
# Flex PatchCore model (layer2+layer3 1536-d, layer3 1024-d)
# ---------------------------------------------------------------------------
class FlexPatchCore006(PatchCore):
    def __init__(self, layers: Sequence[str] = ("layer2", "layer3"), target_capacity: int = 5000,
                 dimension_reduction: int = 128, random_seed: int = 42,
                 device: Optional[torch.device] = None, backbone_name: str = "wide_resnet50_2"):
        super().__init__(
            backbone_name=backbone_name, layers=tuple(layers), input_size=256,
            coreset_ratio=0.1, target_capacity=int(target_capacity),
            dimension_reduction=int(dimension_reduction), random_seed=int(random_seed),
            device=device,
        )

    def extract_patch_features(self, x: torch.Tensor):
        self.features.clear()
        _ = self.backbone(x)
        layers = tuple(self.layers)
        if layers == ("layer2", "layer3"):
            f2 = self.features["layer2"]
            f3 = self.features["layer3"]
            f3_up = F.interpolate(f3, size=f2.shape[-2:], mode="bilinear", align_corners=False)
            f_cat = torch.cat([f2, f3_up], dim=1)
        elif layers == ("layer3",):
            f3 = self.features["layer3"]
            f_cat = F.interpolate(f3, size=(32, 32), mode="bilinear", align_corners=False)
        else:
            raise ValueError(f"Unsupported layers: {layers}")
        f_pooled = self.patch_pool(f_cat)
        B, C, H, W = f_pooled.shape
        patches = f_pooled.permute(0, 2, 3, 1).reshape(B, H * W, C)
        return patches, (H, W)


def release_model(model: Optional[torch.nn.Module]) -> None:
    if model is not None:
        if hasattr(model, "hooks"):
            for h in getattr(model, "hooks"):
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


def create_model(layers: Sequence[str], device: torch.device) -> FlexPatchCore006:
    model = FlexPatchCore006(layers=tuple(layers), device=device, random_seed=42)
    model.eval()
    for p in model.backbone.parameters():
        p.requires_grad = False
    return model


# ---------------------------------------------------------------------------
# Exact EXP006 coreset: JL random projection explicitly on CPU generator
# ---------------------------------------------------------------------------
def minimax_greedy_coreset_with_indices(
    features: torch.Tensor, n_samples: int, dimension_reduction: int = 128,
    random_seed: int = 42, device: Optional[torch.device] = None,
) -> Tuple[torch.Tensor, List[int]]:
    """Custom implementation returning selected indices. CPU JL generator seed=42.

    All random draws (JL projection and first seed) come from an explicit
    torch.Generator(device='cpu').manual_seed(random_seed).
    """
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    N, d_feat = features.shape
    if n_samples >= N:
        return features.clone().detach().cpu(), list(range(N))
    gen = torch.Generator(device="cpu")
    gen.manual_seed(int(random_seed))
    if 0 < dimension_reduction < d_feat:
        proj_cpu = torch.randn(d_feat, int(dimension_reduction), generator=gen, device="cpu", dtype=torch.float32) / math.sqrt(float(dimension_reduction))
        proj = proj_cpu.to(device)
        projected_list = []
        chunk_size = 10000
        for i in range(0, N, chunk_size):
            chunk = features[i : i + chunk_size].to(device=device, dtype=torch.float32)
            projected_list.append(torch.matmul(chunk, proj))
        projected = torch.cat(projected_list, dim=0)
        del projected_list
    else:
        projected = features.to(device=device, dtype=torch.float32)
    first_idx = int(torch.randint(0, N, (1,), generator=gen, device="cpu").item())
    selected_indices = [first_idx]
    first_feat = projected[first_idx : first_idx + 1]
    min_distances = torch.norm(projected - first_feat, dim=1)
    for _step in range(1, int(n_samples)):
        new_idx = int(torch.argmax(min_distances).item())
        selected_indices.append(new_idx)
        new_feat = projected[new_idx : new_idx + 1]
        dist_to_new = torch.norm(projected - new_feat, dim=1)
        min_distances = torch.minimum(min_distances, dist_to_new)
    sel = torch.tensor(selected_indices, dtype=torch.long)
    out = features[sel].detach().cpu().float().contiguous()
    del projected, min_distances
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return out, selected_indices


# ---------------------------------------------------------------------------
# Extraction and bank construction
# ---------------------------------------------------------------------------
@torch.no_grad()
def extract_for_dataframe(
    model: FlexPatchCore006, df: pd.DataFrame, family: str, param: float,
    use_m1: bool, m1: Optional[Dict[str, Any]], batch_size: int = 16,
) -> torch.Tensor:
    model.eval()
    outs: List[torch.Tensor] = []
    for i in range(0, len(df), batch_size):
        rows = [df.iloc[j] for j in range(i, min(i + batch_size, len(df)))]
        imgs = [load_image_u8(r) for r in rows]
        xb = preprocess_uint8_batch(imgs, family, param, use_m1, m1).to(model.device)
        patches, _ = model.extract_patch_features(xb)
        outs.append(patches.reshape(-1, patches.shape[-1]).detach().cpu())
        del xb, patches
    out = torch.cat(outs, dim=0).contiguous()
    del outs
    return out


def save_bank_checkpoint(
    bank_id: str, bank_cpu: torch.Tensor, layers: Sequence[str], use_m1: bool,
    scheme: str, meta: Dict[str, Any], provenance: Dict[str, np.ndarray],
) -> Tuple[Path, str]:
    ckpt_dir = EXP_DIR / "checkpoints"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    sha = sha256_tensor(bank_cpu)
    ck = {
        "format": "exp006_bank_v1", "bank_id": bank_id,
        "backbone_name": "wide_resnet50_2", "layers": list(layers),
        "input_size": 256, "feature_dim": int(bank_cpu.shape[1]),
        "patch_spatial_shape": [32, 32], "use_m1": bool(use_m1),
        "scheme": scheme, "memory_bank": bank_cpu.detach().cpu().float().contiguous(),
        "memory_bank_sha256": sha, "meta": meta,
    }
    path = ckpt_dir / f"{bank_id}.pt"
    torch.save(ck, path)
    side = ckpt_dir / f"{bank_id}_provenance.npz"
    np.savez_compressed(
        side,
        source_image_id=np.asarray(provenance["source_image_id"], dtype="U96"),
        patch_row=np.asarray(provenance["patch_row"], dtype=np.int16),
        patch_col=np.asarray(provenance["patch_col"], dtype=np.int16),
        zone_id=np.asarray(provenance["zone_id"], dtype=np.int8),
        role=np.asarray(provenance["role"], dtype="U16"),
    )
    return path, sha


def load_bank_checkpoint(bank_id: str) -> Tuple[torch.Tensor, Dict[str, Any], Dict[str, np.ndarray]]:
    path = EXP_DIR / "checkpoints" / f"{bank_id}.pt"
    ck = torch.load(path, map_location="cpu", weights_only=False)
    bank = ck["memory_bank"].detach().cpu().float().contiguous()
    sha = sha256_tensor(bank)
    if sha != ck.get("memory_bank_sha256"):
        raise RuntimeError(f"Bank sha mismatch for {bank_id}: {sha} != {ck.get('memory_bank_sha256')}")
    side = EXP_DIR / "checkpoints" / f"{bank_id}_provenance.npz"
    if side.exists():
        z = np.load(side, allow_pickle=False)
        prov = {k: z[k] for k in z.files}
    else:
        prov = {}
    return bank, ck, prov


def resolve_scheme_subset(cfg: Dict[str, Any], split_manifest: Dict[str, Any], scheme: str,
                          n: int, seed: int) -> Tuple[pd.DataFrame, List[str]]:
    tr, va, _ = load_splits(cfg)
    if scheme == "A":
        ids = split_manifest["scheme_A"]["subsets"][f"seed_{seed}"][str(n)]["image_ids"]
        dfx = tr[tr["image_id"].astype(str).isin(ids)].copy()
        # preserve canonical order from manifest
        order = {iid: j for j, iid in enumerate(ids)}
        dfx["_ord"] = dfx["image_id"].astype(str).map(order)
        dfx = dfx.sort_values("_ord").drop(columns=["_ord"]).reset_index(drop=True)
        return dfx, ids
    if scheme == "B":
        idxs = split_manifest["scheme_B"]["subsets"][str(n)]["val_indices"]
        dfx = va.iloc[idxs].reset_index(drop=True)
        return dfx, dfx["image_id"].astype(str).tolist()
    raise ValueError(scheme)


def build_base_bank(
    model: FlexPatchCore006, cfg: Dict[str, Any], split_manifest: Dict[str, Any],
    scheme: str, arch: str, zones: np.ndarray, zone_image_ids: List[str],
    overwrite: bool = False,
) -> Dict[str, Any]:
    """Build M0_330, M1_330, or B4_330 (Scheme A). Scheme B bases load historical checkpoints."""
    tr, _, _ = load_splits(cfg)
    if scheme == "A":
        bank_id = f"{arch}_330"
        meta_path = EXP_DIR / "checkpoints" / f"{bank_id}.pt"
        if meta_path.exists() and not overwrite:
            bank, ck, prov = load_bank_checkpoint(bank_id)
            return {"bank_id": bank_id, "bank_cpu": bank, "meta": ck["meta"], "provenance": prov}
        ids = set(split_manifest["scheme_A"]["base_image_ids"])
        dfb = tr[tr["image_id"].astype(str).isin(ids)].reset_index(drop=True)
        # keep deterministic base order matching zones
        dfb = dfb.set_index("image_id").loc[zone_image_ids].reset_index()
    elif scheme == "B":
        bank_id = f"{arch}_350"
        if arch == "M0":
            bank_id = "M0_350"
            path = BASE_DIR / cfg["paths"]["exp001_checkpoint"]
            ck = torch.load(path, map_location="cpu", weights_only=False)
            bank = ck["memory_bank"].detach().cpu().float().contiguous()
            sha = sha256_tensor(bank)
            assert sha == cfg["paths"]["exp001_bank_sha256"], f"M0_350 sha mismatch {sha}"
            layers = ["layer2", "layer3"]
            use_m1 = False
        elif arch == "M1":
            path = BASE_DIR / cfg["paths"]["exp004_m1_checkpoint"]
            ck = torch.load(path, map_location="cpu", weights_only=False)
            bank = ck["memory_bank"].detach().cpu().float().contiguous()
            sha = sha256_tensor(bank)
            assert sha == cfg["paths"]["exp004_m1_bank_sha256"], f"M1_350 sha mismatch {sha}"
            layers = ["layer2", "layer3"]
            use_m1 = True
        elif arch == "B4":
            path = BASE_DIR / cfg["paths"]["exp004_b4_checkpoint"]
            ck = torch.load(path, map_location="cpu", weights_only=False)
            bank = ck["memory_bank"].detach().cpu().float().contiguous()
            sha = sha256_tensor(bank)
            assert sha256_file(path) == cfg["paths"]["exp004_b4_checkpoint_sha256"], "B4_350 checkpoint file sha mismatch"
            assert sha == cfg["paths"]["exp004_b4_bank_sha256"], f"B4_350 sha mismatch {sha}"
            layers = ["layer3"]
            use_m1 = True
        else:
            raise ValueError(arch)
        # keep exact historical checkpoint and write unaltered copy? We do not rewrite history; load directly.
        # Provenance unavailable for historical anchors: legacy_unknown.
        K = int(bank.shape[0])
        prov = {
            "source_image_id": np.full(K, "legacy_unknown", dtype="U96"),
            "patch_row": np.full(K, -1, dtype=np.int16),
            "patch_col": np.full(K, -1, dtype=np.int16),
            "zone_id": np.full(K, -1, dtype=np.int8),
            "role": np.full(K, "legacy_unknown", dtype="U16"),
        }
        # Write a local metadata sidecar for convenient lookup (not a copy of the historical checkpoint).
        meta = {
            "bank_id": bank_id, "scheme": "B", "arch": arch, "role": "base",
            "base_kind": "historical", "source_checkpoint": str(path.relative_to(BASE_DIR)),
            "checkpoint_sha256": sha256_file(path), "bank_sha256": sha,
            "k": K, "layers": layers, "feature_dim": int(bank.shape[1]),
            "use_m1": use_m1, "provenance": "legacy_unknown",
            "created_utc": now_utc(),
        }
        local_ckpt = EXP_DIR / "checkpoints" / f"{bank_id}.pt"
        if not local_ckpt.exists():
            save_bank_checkpoint(bank_id, bank, layers, use_m1, "B", meta, prov)
        return {"bank_id": bank_id, "bank_cpu": bank, "meta": meta, "provenance": prov}
    else:
        raise ValueError(scheme)

    layers = ["layer3"] if arch == "B4" else ["layer2", "layer3"]
    use_m1 = arch in ("M1", "B4")
    m1 = get_m1_params(cfg, "A") if use_m1 else None
    t0 = time.perf_counter()
    feats = extract_for_dataframe(model, dfb, "reference", 1.0, use_m1, m1,
                                 batch_size=int(cfg["environment"]["batch_size_adapt_extract"]))
    K = int(cfg["data_scheme"]["base_K"])
    anchors, sel_idx = minimax_greedy_coreset_with_indices(
        feats, n_samples=K,
        dimension_reduction=int(cfg["data_scheme"]["coreset_dimension_reduction"]),
        random_seed=int(cfg["data_scheme"]["coreset_seed"]), device=model.device,
    )
    del feats
    # provenance map
    rows = [int(i) // 1024 for i in sel_idx]
    rem = [int(i) % 1024 for i in sel_idx]
    prow = [r // 32 for r in rem]
    pcol = [r % 32 for r in rem]
    src = [zone_image_ids[i] for i in rows]
    zmap = np.asarray(zones, dtype=np.int8)
    pzone = [int(zmap[i, r]) for i, r in zip(rows, rem)]
    prov = {
        "source_image_id": np.asarray(src, dtype="U96"),
        "patch_row": np.asarray(prow, dtype=np.int16),
        "patch_col": np.asarray(pcol, dtype=np.int16),
        "zone_id": np.asarray(pzone, dtype=np.int8),
        "role": np.asarray(["base"] * K, dtype="U16"),
    }
    meta = {
        "bank_id": bank_id, "scheme": "A", "arch": arch, "role": "base",
        "base_kind": "rebuilt_exp006", "source_split": "train_base_330",
        "n_base_images": int(len(dfb)), "k": K, "layers": layers,
        "feature_dim": int(anchors.shape[1]), "use_m1": use_m1,
        "m1_params": m1, "coreset_dimension_reduction": 128,
        "coreset_seed": 42, "coreset_jl_device": "cpu",
        "bank_sha256": sha256_tensor(anchors),
        "build_seconds": round(time.perf_counter() - t0, 3),
        "created_utc": now_utc(),
    }
    save_bank_checkpoint(bank_id, anchors, layers, use_m1, "A", meta, prov)
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return {"bank_id": bank_id, "bank_cpu": anchors, "meta": meta, "provenance": prov}


def append_adapted_bank(
    model: FlexPatchCore006, cfg: Dict[str, Any], split_manifest: Dict[str, Any],
    base: Dict[str, Any], bank_id: str, arch: str, scheme: str,
    n: int, seed: int, adapt_condition: str,
    zones: np.ndarray, zone_image_ids: List[str],
    overwrite: bool = False,
) -> Dict[str, Any]:
    """Build adapted bank: AD3 (M1+layer23, append to M1 base) or B4+AD1 (M1+layer3, append to B4 base)."""
    ckpt_path = EXP_DIR / "checkpoints" / f"{bank_id}.pt"
    meta_path = EXP_DIR / "logs" / f"bank_meta_{bank_id}.json"
    if ckpt_path.exists() and meta_path.exists() and not overwrite:
        bank, ck, prov = load_bank_checkpoint(bank_id)
        return {"bank_id": bank_id, "bank_cpu": bank, "meta": json.loads(meta_path.read_text(encoding="utf-8")), "provenance": prov}
    t0 = time.perf_counter()
    dfx, ids = resolve_scheme_subset(cfg, split_manifest, scheme, n, seed)
    fam, par = get_condition_spec(cfg, adapt_condition)
    layers = ["layer3"] if arch in ("B4", "B4_AD1") else ["layer2", "layer3"]
    use_m1 = arch not in ("M0",)
    m1 = get_m1_params(cfg, scheme) if use_m1 else None
    feats = extract_for_dataframe(model, dfx, fam, par, use_m1, m1,
                                 batch_size=int(cfg["environment"]["batch_size_adapt_extract"]))
    Kadd = int(cfg["data_scheme"]["append_K"])
    anchors, sel_idx = minimax_greedy_coreset_with_indices(
        feats, n_samples=Kadd,
        dimension_reduction=int(cfg["data_scheme"]["coreset_dimension_reduction"]),
        random_seed=int(cfg["data_scheme"]["coreset_seed"]), device=model.device,
    )
    del feats
    base_bank = base["bank_cpu"]
    Kbase = int(base_bank.shape[0])
    bank = torch.cat([base_bank, anchors], dim=0).contiguous()
    # base provenance copy
    bprov = base.get("provenance") or {}
    if not bprov:
        bprov = {
            "source_image_id": np.full(Kbase, "legacy_unknown", dtype="U96"),
            "patch_row": np.full(Kbase, -1, dtype=np.int16),
            "patch_col": np.full(Kbase, -1, dtype=np.int16),
            "zone_id": np.full(Kbase, -1, dtype=np.int8),
            "role": np.full(Kbase, "legacy_unknown", dtype="U16"),
        }
    # locate zone maps for adaptation images
    id_to_row = {iid: j for j, iid in enumerate(zone_image_ids)}
    rows = [int(i) // 1024 for i in sel_idx]
    rem = [int(i) % 1024 for i in sel_idx]
    prow = [r // 32 for r in rem]
    pcol = [r % 32 for r in rem]
    src = [ids[i] for i in rows]
    zmap = np.asarray(zones, dtype=np.int8)
    pzone = []
    for iid, r in zip(src, rem):
        if iid in id_to_row:
            pzone.append(int(zmap[id_to_row[iid], r]))
        else:
            pzone.append(-1)
    prov = {
        "source_image_id": np.concatenate([np.asarray(bprov["source_image_id"], dtype="U96"), np.asarray(src, dtype="U96")]),
        "patch_row": np.concatenate([np.asarray(bprov["patch_row"], dtype=np.int16), np.asarray(prow, dtype=np.int16)]),
        "patch_col": np.concatenate([np.asarray(bprov["patch_col"], dtype=np.int16), np.asarray(pcol, dtype=np.int16)]),
        "zone_id": np.concatenate([np.asarray(bprov["zone_id"], dtype=np.int8), np.asarray(pzone, dtype=np.int8)]),
        "role": np.concatenate([np.asarray(bprov["role"], dtype="U16"), np.asarray(["append"] * Kadd, dtype="U16")]),
    }
    meta = {
        "bank_id": bank_id, "scheme": scheme, "arch": arch, "role": "adapted",
        "base_bank_id": base["bank_id"], "base_bank_sha256": sha256_tensor(base_bank),
        "adapt_condition": adapt_condition, "n": int(n), "seed": int(seed),
        "adapt_source_split": "train_adapt_20" if scheme == "A" else "val_adapt_pool",
        "adapt_image_ids": ids, "K_base": Kbase, "K_add": Kadd,
        "K_total": int(bank.shape[0]), "layers": layers,
        "feature_dim": int(bank.shape[1]), "use_m1": use_m1,
        "m1_params": m1, "coreset_dimension_reduction": 128,
        "coreset_seed": 42, "coreset_jl_device": "cpu",
        "new_anchors_sha256": sha256_tensor(anchors),
        "bank_sha256": sha256_tensor(bank),
        "build_seconds": round(time.perf_counter() - t0, 3),
        "created_utc": now_utc(),
    }
    save_bank_checkpoint(bank_id, bank, layers, use_m1, scheme, meta, prov)
    atomic_write_json(meta_path, meta)
    del anchors
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return {"bank_id": bank_id, "bank_cpu": bank, "meta": meta, "provenance": prov}


# ---------------------------------------------------------------------------
# Scoring (exact 1-NN L2 on cached backbone features)
# ---------------------------------------------------------------------------
@torch.no_grad()
def score_single_bank(
    model: FlexPatchCore006, df: pd.DataFrame, family: str, param: float,
    use_m1: bool, m1: Optional[Dict[str, Any]], bank_cpu: torch.Tensor,
    batch_size: int = 32, chunk_size: int = 2048,
    return_patch_scores: bool = False, return_nn_idx: bool = False,
    topk: Optional[int] = None,
) -> Dict[str, Any]:
    model.eval()
    bank_gpu = bank_cpu.to(model.device)
    K = int(bank_cpu.shape[0])
    N = len(df)
    scores = np.empty(N, dtype=np.float64)
    patch_out = np.empty((N, 1024), dtype=np.float32) if return_patch_scores else None
    nn_out = np.empty((N, 1024), dtype=np.int32) if return_nn_idx else None
    topd_out = np.empty((N, 1024, topk), dtype=np.float32) if topk else None
    topi_out = np.empty((N, 1024, topk), dtype=np.int32) if topk else None
    for start in range(0, N, batch_size):
        rows = [df.iloc[j] for j in range(start, min(start + batch_size, N))]
        imgs = [load_image_u8(r) for r in rows]
        xb = preprocess_uint8_batch(imgs, family, param, use_m1, m1).to(model.device)
        patches, _ = model.extract_patch_features(xb)
        B, P, C = patches.shape
        flat = patches.reshape(B * P, C)
        if topk:
            k = min(int(topk), K)
            mind = torch.empty((B * P, k), dtype=torch.float32, device=model.device)
            mini = torch.empty((B * P, k), dtype=torch.int32, device=model.device)
            for c0 in range(0, flat.shape[0], chunk_size):
                ch = flat[c0:c0 + chunk_size]
                dists = torch.cdist(ch, bank_gpu)
                v, ii = torch.topk(dists, k=k, dim=1, largest=False, sorted=True)
                mind[c0:c0 + ch.shape[0]] = v
                mini[c0:c0 + ch.shape[0]] = ii.to(torch.int32)
            patch_sc = mind[:, 0].reshape(B, P)
            topd_out[start:start + B] = mind.reshape(B, P, k).cpu().numpy()
            topi_out[start:start + B] = mini.reshape(B, P, k).cpu().numpy()
            del mind, mini
        else:
            vals_list = []
            idx_list = [] if (return_patch_scores or return_nn_idx) else None
            for c0 in range(0, flat.shape[0], chunk_size):
                ch = flat[c0:c0 + chunk_size]
                dists = torch.cdist(ch, bank_gpu)
                v, ii = torch.min(dists, dim=1)
                vals_list.append(v)
                if idx_list is not None:
                    idx_list.append(ii)
                del dists
            patch_sc = torch.cat(vals_list, dim=0).reshape(B, P)
            if return_patch_scores or return_nn_idx:
                idx_all = torch.cat(idx_list, dim=0).reshape(B, P)
                if return_nn_idx:
                    nn_out[start:start + B] = idx_all.cpu().numpy().astype(np.int32)
            if return_patch_scores:
                patch_out[start:start + B] = patch_sc.cpu().numpy().astype(np.float32)
        img_sc, _ = torch.max(patch_sc, dim=1)
        scores[start:start + B] = img_sc.detach().cpu().numpy().astype(np.float64)
        del xb, patches, flat, patch_sc, img_sc
    del bank_gpu
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    out: Dict[str, Any] = {"scores": scores}
    if return_patch_scores:
        out["patch_scores"] = patch_out
    if return_nn_idx:
        out["nn_idx"] = nn_out
    if topk:
        out["topk_dist"] = topd_out
        out["topk_idx"] = topi_out
    return out


@torch.no_grad()
def score_multi_bank(
    model: FlexPatchCore006, df: pd.DataFrame, family: str, param: float,
    use_m1: bool, m1: Optional[Dict[str, Any]],
    bank_entries: List[Dict[str, Any]], cfg: Dict[str, Any],
    batch_size: Optional[int] = None, return_patch_scores: bool = False,
    max_stage_bytes: int = int(1.05 * 1024**3),
) -> Dict[str, Dict[str, np.ndarray]]:
    """Score several banks in one extraction pass if banks fit in VRAM staging budget."""
    if batch_size is None:
        batch_size = int(cfg["environment"]["batch_size_inference"])
    chunk_size = int(cfg["environment"]["cdist_chunk_size"])
    model.eval()
    N = len(df)
    with torch.no_grad():
        for e in bank_entries:
            if "bank_gpu" not in e:
                e["bank_gpu"] = e["bank_cpu"].to(model.device)
        for start in range(0, N, batch_size):
            rows = [df.iloc[j] for j in range(start, min(start + batch_size, N))]
            imgs = [load_image_u8(r) for r in rows]
            xb = preprocess_uint8_batch(imgs, family, param, use_m1, m1).to(model.device)
            patches, _ = model.extract_patch_features(xb)
            B, P, C = patches.shape
            flat = patches.reshape(B * P, C)
            for e in bank_entries:
                vals_list = []
                idx_list = [] if return_patch_scores else None
                for c0 in range(0, flat.shape[0], chunk_size):
                    ch = flat[c0:c0 + chunk_size]
                    dists = torch.cdist(ch, e["bank_gpu"])
                    v, ii = torch.min(dists, dim=1)
                    vals_list.append(v)
                    if return_patch_scores:
                        idx_list.append(ii)
                    del dists
                psc = torch.cat(vals_list, dim=0).reshape(B, P)
                isc, _ = torch.max(psc, dim=1)
                e.setdefault("_scores", []).append(isc.detach().cpu().numpy().astype(np.float64))
                if return_patch_scores:
                    e.setdefault("_patches", []).append(psc.detach().cpu().numpy().astype(np.float32))
                del psc, isc
            del xb, patches, flat
        out: Dict[str, Dict[str, np.ndarray]] = {}
        for e in bank_entries:
            key = e["key"]
            res = {"scores": np.concatenate(e.pop("_scores"))}
            if return_patch_scores:
                res["patch_scores"] = np.concatenate(e.pop("_patches"), axis=0)
            out[key] = res
            if "bank_gpu" in e:
                del e["bank_gpu"]
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return out


# ---------------------------------------------------------------------------
# Mask / radial zones / QC / provenance
# ---------------------------------------------------------------------------
_ZONE_NAMES = ["inner", "mid", "outer", "background"]


def body_mask_from_reference_u8(im_u8: np.ndarray) -> Dict[str, Any]:
    """Locked body-mask pipeline on reference_1.00. Returns 32x32 binary mask and QC diagnostics."""
    g = Image.fromarray(im_u8, mode="RGB").convert("L").resize((256, 256), Image.Resampling.BILINEAR)
    g_np = np.asarray(g, dtype=np.uint8)
    _, bw = cv2.threshold(g_np, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    m = cv2.morphologyEx(bw, cv2.MORPH_CLOSE, k)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k)
    # Hole fill: pad 1 px zero, flood fill background from (0,0)
    fp = np.zeros((m.shape[0] + 2, m.shape[1] + 2), dtype=np.uint8)
    fp[1:-1, 1:-1] = (m > 0).astype(np.uint8) * 255
    ffmask = np.zeros((fp.shape[0] + 2, fp.shape[1] + 2), dtype=np.uint8)
    cv2.floodFill(fp, ffmask, (0, 0), 255)
    holes = cv2.bitwise_not(fp)[1:-1, 1:-1]
    filled = cv2.bitwise_or(m, holes)
    nlab, lab, stats, _ = cv2.connectedComponentsWithStats((filled > 0).astype(np.uint8), connectivity=8)
    ncomp = max(0, int(nlab) - 1)
    if ncomp >= 1:
        idx = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        lcc = lab == idx
    else:
        lcc = np.zeros_like(filled, dtype=bool)
    occ = lcc.reshape(32, 8, 32, 8).mean(axis=(1, 3))
    M = occ >= 0.50
    area_frac = float(M.mean())
    corners = int(M[0, 0]) + int(M[0, 31]) + int(M[31, 0]) + int(M[31, 31])
    qc = bool((0.10 <= area_frac <= 0.80) and ncomp >= 1 and corners == 0)
    return {
        "mask": M, "area_frac": area_frac, "n_components_before_lcc": ncomp,
        "corner_occupancy": corners, "qc_pass": qc,
    }


def radial_radii_and_centroid(M: np.ndarray) -> Tuple[np.ndarray, np.ndarray, float, np.ndarray]:
    ys, xs = np.nonzero(M)
    if len(ys) == 0:
        return np.array([0.0]), np.array([0.0]), 0.0, np.array([0.0, 0.0])
    m = np.array([float(ys.mean()), float(xs.mean())], dtype=np.float64)
    R = math.sqrt(len(ys) / math.pi)
    r = np.sqrt((ys.astype(np.float64) - m[0]) ** 2 + (xs.astype(np.float64) - m[1]) ** 2) / R
    return r, np.stack([ys, xs], axis=1), R, m


def zone_map_from_mask(M: np.ndarray, r1: float, r2: float) -> np.ndarray:
    zones = np.full(1024, 3, dtype=np.int8)
    ys, xs = np.nonzero(M)
    if len(ys) == 0:
        return zones
    r, _, _, _ = radial_radii_and_centroid(M)
    z = np.full(len(ys), 2, dtype=np.int8)
    z[r <= r2] = 1
    z[r <= r1] = 0
    zones[ys * 32 + xs] = z
    return zones


def compute_zones_for_dataframe(
    df: pd.DataFrame, r1: float, r2: float, name: str,
    save_cache: bool = True, return_radii: bool = False,
) -> Dict[str, Any]:
    cache = EXP_DIR / "manifests" / f"ZONES_{name}.npz"
    if save_cache and cache.exists() and not return_radii:
        z = np.load(cache, allow_pickle=False)
        if list(z["image_ids"].astype(str)) == df["image_id"].astype(str).tolist() and int(z["n_images"]) == len(df):
            return {k: z[k] for k in z.files}
    N = len(df)
    zones = np.empty((N, 1024), dtype=np.int8)
    qc = np.zeros(N, dtype=bool)
    area = np.empty(N, dtype=np.float32)
    ncomp = np.empty(N, dtype=np.int16)
    corners = np.empty(N, dtype=np.int16)
    radii_list = []
    weights_list = []
    for i, (_, row) in enumerate(df.iterrows()):
        im = load_image_u8(row)
        res = body_mask_from_reference_u8(im)
        M = res["mask"]
        zones[i] = zone_map_from_mask(M, float(r1), float(r2))
        qc[i] = res["qc_pass"]
        area[i] = res["area_frac"]
        ncomp[i] = res["n_components_before_lcc"]
        corners[i] = res["corner_occupancy"]
        if return_radii and M.any():
            r, _, _, _ = radial_radii_and_centroid(M)
            radii_list.append(r.astype(np.float32))
            weights_list.append(np.full(len(r), 1.0 / len(r), dtype=np.float64))
    out = {
        "zones": zones, "qc_pass": qc, "area_frac": area, "n_components": ncomp,
        "corner_occupancy": corners, "n_images": np.array(N, dtype=np.int32),
        "image_ids": df["image_id"].astype(str).to_numpy(dtype="U96"),
    }
    if return_radii and radii_list:
        r_all = np.concatenate(radii_list)
        w_all = np.concatenate(weights_list)
        order = np.argsort(r_all, kind="mergesort")
        r_sorted = r_all[order]
        c = np.cumsum(w_all[order])
        c = c / c[-1]
        r1_hat = float(r_sorted[int(np.searchsorted(c, 1.0 / 3.0))])
        r2_hat = float(r_sorted[int(np.searchsorted(c, 2.0 / 3.0))])
        out["radial_r1_hat"] = np.array(r1_hat, dtype=np.float64)
        out["radial_r2_hat"] = np.array(r2_hat, dtype=np.float64)
        out["radial_weight_total"] = np.array(float(w_all.sum()), dtype=np.float64)
    if save_cache:
        # Save only compact arrays (exclude radii).
        save_d = {k: v for k, v in out.items()}
        np.savez_compressed(cache, **save_d)
    return out


def zone_names() -> List[str]:
    return list(_ZONE_NAMES)


# ---------------------------------------------------------------------------
# Split conformal & cluster helpers
# ---------------------------------------------------------------------------
def conformal_tau(scores: np.ndarray, alpha: float) -> Tuple[float, int, float, float]:
    """Smallest-tau split conformal quantile at level 1-alpha on float64 scores.

    k=ceil((n+1)(1-alpha)); tau=nextafter(S_(k), +inf) if k<=n else +inf.
    Returns (tau, k, n, q).
    """
    s = np.sort(np.asarray(scores, dtype=np.float64))
    n = int(len(s))
    k = int(math.ceil((n + 1) * (1.0 - float(alpha))))
    if k > n:
        return float("inf"), k, n, float("nan")
    q = float(s[k - 1])
    tau = float(np.nextafter(np.float64(q), np.float64(np.inf)))
    return tau, k, n, q


def max_condition_scores(mat: np.ndarray) -> np.ndarray:
    return np.max(np.asarray(mat, dtype=np.float64), axis=1)
