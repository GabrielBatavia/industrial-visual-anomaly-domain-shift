"""Shared helpers for EXP004 (mitigation, calibration, ablation, latency).

Experimental code lives only under scripts/exp004/ and writes only under
experiments/005_exp004_mitigation_calibration_ablation_2026-12-18_v1/.
src/models/patchcore.py is imported read-only; FlexPatchCore subclasses it
without modifying it.
"""
from __future__ import annotations

import ctypes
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

import cv2
import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
import yaml
from PIL import Image
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms

BASE_DIR = Path(r"F:\SkripsiIndo\casting_product_anomaly_detection")
ROOT_DIR = Path(r"F:\SkripsiIndo")
EXP_DIR = BASE_DIR / "experiments" / "005_exp004_mitigation_calibration_ablation_2026-12-18_v1"
CONFIG_PATH = EXP_DIR / "configs" / "config_exp004.yaml"

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.models.patchcore import PatchCore  # noqa: E402
from src.utils.provenance import compute_file_sha256  # noqa: E402

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]
EVAL_LABEL = "Evaluasi Diagnostik-Eksploratori pada Previously Exposed Test Set"


# ---------------------------------------------------------------------------
# Generic utilities
# ---------------------------------------------------------------------------
def load_config() -> Dict[str, Any]:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def atomic_write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, default=_json_default)
    os.replace(tmp, path)


def _json_default(o: Any):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, Path):
        return str(o)
    raise TypeError(f"Not JSON serializable: {type(o)}")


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


class timed:
    def __init__(self, timer: StageTimer, name: str, **extra: Any):
        self.timer, self.name, self.extra = timer, name, extra

    def __enter__(self):
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc, tb):
        self.timer.add(self.name, time.perf_counter() - self.t0, **self.extra)
        return False


def get_environment_manifest() -> Dict[str, Any]:
    import matplotlib
    import scipy
    import sklearn
    import torchvision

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
    nvidia_smi = ""
    try:
        nvidia_smi = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,memory.used,memory.free,driver_version", "--format=csv"],
            capture_output=True, text=True, timeout=15,
        ).stdout.strip()
    except Exception as exc:  # pragma: no cover
        nvidia_smi = f"unavailable: {exc}"
    return {
        "created_utc": now_utc(),
        "experiment_id": "EXP004_MITIGATION_CALIBRATION_ABLATION_2026-12-18_v1",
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
        "protocol_sha256": sha256_file(EXP_DIR / "protocol" / "EXP004_PROTOCOL_v1.md"),
    }


# ---------------------------------------------------------------------------
# Preprocessing pipeline
# ---------------------------------------------------------------------------
_TF_CACHE: Dict[str, transforms.Compose] = {}
_CLAHE_CACHE: Dict[Tuple[float, Tuple[int, int]], Any] = {}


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


def apply_illumination_shift(img_f32: np.ndarray, family: str, param: float):
    """Exact copy of EXP003 apply_illumination_shift on [0,1] float32 [H,W,3]."""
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
    frac_clip_low = float(np.mean(raw < 0.0))
    frac_clip_high = float(np.mean(raw > 1.0))
    shifted = np.clip(raw, 0.0, 1.0).astype(np.float32)
    frac_at_zero = float(np.mean(shifted <= 0.0))
    frac_at_one = float(np.mean(shifted >= 1.0))
    return shifted, frac_clip_low, frac_clip_high, frac_at_zero, frac_at_one


def apply_mitigation(img: np.ndarray, variant: str, cfg: Dict[str, Any]) -> Tuple[np.ndarray, Dict[str, Any]]:
    """Apply locked mitigation to float32 [0,1] [H,W,3] image. Returns (img_f32, diag)."""
    mcfg = cfg["blok1"]["mitigations"][variant]
    typ = mcfg["type"]
    x = img.astype(np.float32, copy=False)
    fallback = False

    if typ == "none":
        out = np.clip(x, 0.0, 1.0)

    elif typ == "global_mean_std_align":
        eps = float(mcfg["eps"])
        mu, sd = float(x.mean()), float(x.std())
        z = (x - mu) / (sd + eps)
        out = z * float(mcfg["sigma_train"]) + float(mcfg["mu_train"])
        out = np.clip(out, 0.0, 1.0).astype(np.float32)

    elif typ == "foreground_masked_mean_std_align":
        eps = float(mcfg["eps"])
        thr = float(mcfg["fg_threshold"])
        gray = x[:, :, 0]
        mask = gray >= thr
        area = float(mask.mean())
        if mask.any():
            vals = x[mask]
            fg_mu, fg_sd = float(vals.mean()), float(vals.std())
        else:
            fg_mu, fg_sd = 0.0, 0.0
        degenerate = (
            area < float(mcfg["guard_min_area_frac"])
            or area > float(mcfg["guard_max_area_frac"])
            or fg_sd < float(mcfg["guard_min_fg_std"])
            or (not mask.any())
        )
        if degenerate:
            fallback = True
            fg_mu, fg_sd = float(x.mean()), float(x.std())
        z = (x - fg_mu) / (fg_sd + eps)
        out = z * float(mcfg["fg_sigma_train"]) + float(mcfg["fg_mu_train"])
        out = np.clip(out, 0.0, 1.0).astype(np.float32)

    elif typ == "clahe_grayscale":
        key = (float(mcfg["clipLimit"]), tuple(int(v) for v in mcfg["tileGridSize"]))
        if key not in _CLAHE_CACHE:
            _CLAHE_CACHE[key] = cv2.createCLAHE(clipLimit=key[0], tileGridSize=key[1])
        gray_u8 = np.round(np.clip(x, 0.0, 1.0) * 255.0).astype(np.uint8)[:, :, 0]
        out_u8 = _CLAHE_CACHE[key].apply(gray_u8)
        out = (np.repeat(out_u8[:, :, None], 3, axis=2).astype(np.float32)) / 255.0
    else:
        raise ValueError(f"Unknown mitigation type: {typ}")

    post_low = float(np.mean(out <= 0.0))
    post_high = float(np.mean(out >= 1.0))
    return out, {"post_clip_low": post_low, "post_clip_high": post_high, "fallback": bool(fallback)}


def to_pil_tensor(img_f32: np.ndarray) -> torch.Tensor:
    u8 = np.round(np.clip(img_f32, 0.0, 1.0) * 255.0).astype(np.uint8)
    pil = Image.fromarray(u8, mode="RGB")
    return pil_tensor_transform()(pil)


# ---------------------------------------------------------------------------
# Datasets
# ---------------------------------------------------------------------------
class TrainMitigatedDataset(Dataset):
    def __init__(self, df_train: pd.DataFrame, variant: str, cfg: Dict[str, Any], base_dir: Path = BASE_DIR):
        self.paths = [(base_dir / r["relative_path"]) for _, r in df_train.iterrows()]
        self.variant = variant
        self.cfg = cfg

    def __len__(self) -> int:
        return len(self.paths)

    def __getitem__(self, idx: int):
        with Image.open(self.paths[idx]) as im:
            u8 = np.asarray(im.convert("RGB"), dtype=np.uint8)
        x = u8.astype(np.float32) / 255.0
        out, _ = apply_mitigation(x, self.variant, self.cfg)
        return {"image": to_pil_tensor(out)}


def load_uint8_images(df: pd.DataFrame, base_dir: Path = BASE_DIR) -> List[np.ndarray]:
    imgs: List[np.ndarray] = []
    for _, row in df.iterrows():
        with Image.open(base_dir / row["relative_path"]) as im:
            imgs.append(np.asarray(im.convert("RGB"), dtype=np.uint8))
    return imgs


# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------
class FlexPatchCore(PatchCore):
    """PatchCore subclass supporting layer2-only / layer3-only / concat and
    keeping the exact concat computation of src/models/patchcore.py."""

    def __init__(
        self,
        layers: Sequence[str] = ("layer2", "layer3"),
        target_capacity: int = 5000,
        dimension_reduction: int = 128,
        random_seed: int = 42,
        device: Optional[torch.device] = None,
        backbone_name: str = "wide_resnet50_2",
    ):
        super().__init__(
            backbone_name=backbone_name,
            layers=tuple(layers),
            input_size=256,
            coreset_ratio=0.1,
            target_capacity=int(target_capacity),
            dimension_reduction=int(dimension_reduction),
            device=device,
            random_seed=int(random_seed),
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
        elif layers == ("layer2",):
            f_cat = self.features["layer2"]
        elif layers == ("layer3",):
            f3 = self.features["layer3"]
            f_cat = F.interpolate(f3, size=(32, 32), mode="bilinear", align_corners=False)
        else:
            raise ValueError(f"Unsupported layers for EXP004: {layers}")
        f_pooled = self.patch_pool(f_cat)
        B, C, H, W = f_pooled.shape
        patches = f_pooled.permute(0, 2, 3, 1).reshape(B, H * W, C)
        return patches, (H, W)


def make_flex_model(layers=("layer2", "layer3"), K: int = 5000, device=None, seed: int = 42) -> FlexPatchCore:
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return FlexPatchCore(layers=tuple(layers), target_capacity=int(K), dimension_reduction=128, random_seed=int(seed), device=device)


def load_exp001_m0_model(device) -> PatchCore:
    cfg_path = EXP_DIR / "configs" / "config_exp004.yaml"
    cfg = load_config()
    ckpt = BASE_DIR / cfg["paths"]["exp001_checkpoint"]
    model = PatchCore(backbone_name="wide_resnet50_2", device=device)
    model.load_checkpoint(str(ckpt))
    model.eval()
    return model


def fit_variant_bank(variant_id: str, base_mitigation: str, layers: Sequence[str], K: int, cfg: Dict[str, Any], device) -> FlexPatchCore:
    model = make_flex_model(layers=layers, K=K, device=device, seed=int(cfg["seed"]))
    df_train = pd.read_csv(BASE_DIR / cfg["paths"]["split_train"])
    ds = TrainMitigatedDataset(df_train, base_mitigation, cfg)
    loader = DataLoader(ds, batch_size=int(cfg["environment"]["batch_size_bank_build"]), shuffle=False, num_workers=0)
    model.fit_memory_bank(loader)
    model.eval()
    return model


def save_variant_checkpoint(model: FlexPatchCore, filename: str, meta: Dict[str, Any]) -> Tuple[Path, str]:
    path = EXP_DIR / "checkpoints" / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    bank_sha = sha256_tensor(model.memory_bank)
    ckpt = {
        "format": "exp004_flex_patchcore_v1",
        "backbone_name": model.backbone_name,
        "layers": list(model.layers),
        "input_size": int(model.input_size),
        "coreset_ratio": float(model.coreset_ratio),
        "random_seed": int(model.random_seed),
        "target_capacity": int(model.target_capacity),
        "dimension_reduction": int(model.dimension_reduction),
        "feature_dim": int(model.feature_dim),
        "patch_spatial_shape": list(model.patch_spatial_shape),
        "memory_bank": model.memory_bank.detach().cpu(),
        "memory_bank_sha256": bank_sha,
        "meta": meta,
    }
    torch.save(ckpt, path)
    return path, bank_sha


def load_variant_checkpoint(filename: str, device) -> Tuple[FlexPatchCore, Dict[str, Any]]:
    path = EXP_DIR / "checkpoints" / filename
    ck = torch.load(path, map_location="cpu", weights_only=False)
    model = make_flex_model(layers=tuple(ck["layers"]), K=int(ck["target_capacity"]), device=device, seed=int(ck["random_seed"]))
    model.feature_dim = int(ck["feature_dim"])
    model.patch_spatial_shape = tuple(ck["patch_spatial_shape"])
    model.memory_bank = ck["memory_bank"].to(device)
    model.eval()
    return model, ck["meta"]


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------
@torch.no_grad()
def score_patches(patches: torch.Tensor, memory_bank: torch.Tensor, scoring: str = "1nn_L2", b: int = 9, chunk_size: int = 2048) -> np.ndarray:
    B, P, C = patches.shape
    flat = patches.reshape(B * P, C)
    outs = []
    for i in range(0, flat.shape[0], chunk_size):
        chunk = flat[i : i + chunk_size]
        dists = torch.cdist(chunk, memory_bank)  # float32
        if scoring == "1nn_L2":
            vals, _ = torch.min(dists, dim=1)
        elif scoring == "b9_density_reweight":
            top = torch.topk(dists, k=int(b), largest=False, dim=1).values
            d0 = top[:, 0]
            factor = 1.0 - 1.0 / torch.exp(top - d0.unsqueeze(1)).sum(dim=1)
            vals = factor * d0
        else:
            raise ValueError(f"Unknown scoring: {scoring}")
        outs.append(vals)
    patch_scores = torch.cat(outs, dim=0).reshape(B, P)
    img_scores, _ = torch.max(patch_scores, dim=1)
    return img_scores.detach().cpu().numpy().astype(np.float64)


@torch.no_grad()
def score_tensor(model, x: torch.Tensor, scoring: str = "1nn_L2", b: int = 9, chunk_size: int = 2048) -> np.ndarray:
    model.eval()
    x = x.to(model.device)
    patches, _ = model.extract_patch_features(x)
    return score_patches(patches, model.memory_bank, scoring=scoring, b=b, chunk_size=chunk_size)


def score_validation(model, val_images_u8: List[np.ndarray], mitigation: str, scoring: str, cfg: Dict[str, Any], device) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
    bs = int(cfg["environment"]["batch_size_validation"])
    chunk = int(cfg["environment"]["cdist_chunk_size"])
    b = int(cfg["blok2"]["scoring_modes"]["b9_density_reweight"]["b"])
    out: List[np.ndarray] = []
    diag = {k: [] for k in ["post_clip_low", "post_clip_high", "fallback"]}
    with torch.no_grad():
        for i in range(0, len(val_images_u8), bs):
            tensors = []
            for u8 in val_images_u8[i : i + bs]:
                x = u8.astype(np.float32) / 255.0
                y, d = apply_mitigation(x, mitigation, cfg)
                tensors.append(to_pil_tensor(y))
                diag["post_clip_low"].append(d["post_clip_low"])
                diag["post_clip_high"].append(d["post_clip_high"])
                diag["fallback"].append(d["fallback"])
            xb = torch.stack(tensors, dim=0)
            out.append(score_tensor(model, xb, scoring=scoring, b=b, chunk_size=chunk))
    scores = np.concatenate(out).astype(np.float64)
    diag_np = {k: np.asarray(v) for k, v in diag.items()}
    return scores, diag_np


def score_test_conditions(
    model,
    test_images_u8: List[np.ndarray],
    y_true: np.ndarray,
    conditions: List[Dict[str, Any]],
    mitigation: str,
    scoring: str,
    tau: Optional[float],
    cfg: Dict[str, Any],
    device,
    log_prefix: str = "",
) -> Tuple[Dict[str, np.ndarray], Dict[str, Dict[str, np.ndarray]]]:
    bs = int(cfg["environment"]["batch_size_inference"])
    chunk = int(cfg["environment"]["cdist_chunk_size"])
    b = int(cfg["blok2"]["scoring_modes"]["b9_density_reweight"]["b"])
    out_scores: Dict[str, np.ndarray] = {}
    out_diag: Dict[str, Dict[str, np.ndarray]] = {}
    for ci, c in enumerate(conditions):
        t0 = time.perf_counter()
        cid, fam, par = c["condition_id"], c["family"], float(c["param"])
        scores_l: List[np.ndarray] = []
        d_low, d_high, d_fb, pre_zero, pre_one = [], [], [], [], []
        with torch.no_grad():
            for i in range(0, len(test_images_u8), bs):
                tensors = []
                for u8 in test_images_u8[i : i + bs]:
                    a = u8.astype(np.float32) / 255.0
                    shifted, _cl, _ch, f0, f1 = apply_illumination_shift(a, fam, par)
                    y, d = apply_mitigation(shifted, mitigation, cfg)
                    tensors.append(to_pil_tensor(y))
                    d_low.append(d["post_clip_low"])
                    d_high.append(d["post_clip_high"])
                    d_fb.append(d["fallback"])
                    pre_zero.append(f0)
                    pre_one.append(f1)
                xb = torch.stack(tensors, dim=0)
                scores_l.append(score_tensor(model, xb, scoring=scoring, b=b, chunk_size=chunk))
        sc = np.concatenate(scores_l).astype(np.float64)
        out_scores[cid] = sc
        out_diag[cid] = {
            "post_clip_low": np.asarray(d_low),
            "post_clip_high": np.asarray(d_high),
            "fallback": np.asarray(d_fb, dtype=bool),
            "pre_frac_zero": np.asarray(pre_zero),
            "pre_frac_one": np.asarray(pre_one),
        }
        dt = time.perf_counter() - t0
        msg = f"[{log_prefix}] [{ci+1:02d}/{len(conditions)}] {cid:18s} mean={sc.mean():.5f} min={sc.min():.5f} max={sc.max():.5f} {dt:.1f}s"
        if tau is not None:
            pred = sc >= tau
            fpr = float(np.mean(pred[y_true == 0]))
            fnr = float(np.mean(~pred[y_true == 1]))
            msg += f" | FPR={fpr*100:.2f}% FNR={fnr*100:.2f}%"
        print(msg, flush=True)
    return out_scores, out_diag


def load_conditions(cfg: Dict[str, Any], subset: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    conds = cfg["conditions"]
    if subset is not None:
        lookup = {c["condition_id"]: c for c in conds}
        return [lookup[cid] for cid in subset]
    return conds
