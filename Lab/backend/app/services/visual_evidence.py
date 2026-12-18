"""Bounded readers for separately generated visualization evidence; no model imports."""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import numpy as np
from fastapi import HTTPException
from app.core.config import settings
from app.security.paths import resolve_relative_in_root


def store_root():
    root = (settings.runtime_dir / "visualizations/explorer").resolve()
    if not root.is_relative_to(settings.lab_root.resolve()):
        raise HTTPException(403, "Visualization store escapes Lab")
    return root


@lru_cache(maxsize=128)
def verified_hash(path_string, size, modified_ns):
    h = hashlib.sha256()
    with Path(path_string).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def check_hash(path, expected):
    try:
        stat = path.stat()
        actual = verified_hash(str(path), stat.st_size, stat.st_mtime_ns)
    except OSError:
        raise HTTPException(409, "Registered visualization source or artifact is missing")
    if actual != expected:
        raise HTTPException(409, "Visualization provenance/hash mismatch; evidence withheld")


def manifest():
    root = store_root()
    pointer = root / "current.json"
    if not pointer.is_file():
        return None
    try:
        current = json.loads(pointer.read_text(encoding="utf-8"))
        generation = current["generation"]
        if not re.fullmatch(r"[0-9]{8}T[0-9]{12}Z", generation):
            raise ValueError("Invalid generation")
        directory = (root / generation).resolve()
        if not directory.is_relative_to(root):
            raise ValueError("Generation escapes store")
        path = directory / "manifest.json"
        check_hash(path, current["manifest_sha256"])
        data = json.loads(path.read_text(encoding="utf-8"))
        if data["generation"] != generation:
            raise ValueError("Generation identity mismatch")
        for source, digest in data["source_hashes"].items():
            check_hash(resolve_relative_in_root("casting_active", source), digest)
        return directory, data
    except (ValueError, KeyError, OSError, TypeError):
        raise HTTPException(409, "Visualization manifest is invalid or incomplete")


def artifact_path(directory, data, filename):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", filename) or filename not in data["files"]:
        raise HTTPException(404, "Unregistered visualization artifact")
    path = (directory / filename).resolve()
    if not path.is_relative_to(directory):
        raise HTTPException(403, "Artifact escapes its generation")
    check_hash(path, data["files"][filename])
    return path


@lru_cache(maxsize=4)
def load_npz(path_string, modified_ns):
    try:
        with np.load(path_string, allow_pickle=False) as arrays:
            return {key: arrays[key] for key in arrays.files}
    except (OSError, ValueError):
        raise HTTPException(409, "Visualization tensor artifact is unreadable")


def read_arrays(directory, data, entry):
    path = artifact_path(directory, data, entry["filename"])
    return load_npz(str(path), path.stat().st_mtime_ns)


def trace_pair(image_id, condition):
    result = manifest()
    if not result:
        raise HTTPException(404, "No visualization generation exists; no model is run by this request")
    directory, data = result
    shifted = next((t for t in data["traces"] if t["image_id"] == image_id and t["condition_id"] == condition), None)
    original = next((t for t in data["traces"] if t["image_id"] == image_id and t["condition_id"] == "reference_1.00"), None)
    if not shifted or not original:
        raise HTTPException(404, "Intermediate tensors unavailable for this sample/condition; select a generated trace. No inference was started.")
    for entry in (original, shifted):
        check_hash(resolve_relative_in_root("casting_active", entry["source_path"]), entry["source_sha256"])
    return directory, data, original, shifted, read_arrays(directory, data, original), read_arrays(directory, data, shifted)


def stats(array):
    return {"shape": list(array.shape), "dtype": str(array.dtype), "min": float(array.min()), "max": float(array.max()), "mean": float(array.mean()), "std": float(array.std())}


def sampled(array, count=64):
    values = np.asarray(array).ravel()
    indices = np.linspace(0, values.size - 1, min(count, values.size), dtype=int)
    return {"indices": indices.tolist(), "values": values[indices].tolist(), "full_length": values.size}
