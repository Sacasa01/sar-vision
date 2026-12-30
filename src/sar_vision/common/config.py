"""Configuration loaders, deterministic seeding, and provenance helpers."""

from __future__ import annotations

import hashlib
import os
import random
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
import yaml

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_LOCAL_PATHS_CONFIG = REPO_ROOT / "configs" / "local-paths.yaml"


def loadYamlConfig(path: Path | str) -> dict[str, Any]:
    """Load a YAML configuration file as a dictionary."""
    target = Path(path)
    with target.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return data if isinstance(data, dict) else {}


def loadLocalPaths(configPath: Path | str = DEFAULT_LOCAL_PATHS_CONFIG) -> dict[str, Any]:
    """Load local out-of-OneDrive paths with optional environment override."""
    cfg = loadYamlConfig(configPath)
    envOverride = os.environ.get("SAR_VISION_DATA_DIR")
    if envOverride:
        base = Path(envOverride)
        cfg["data_dir"] = str(base)
        cfg["raw_heridal_zip"] = str(base / "raw" / "heridal" / "heridal_keras_retinanet_voc.zip")
        cfg["raw_heridal_dir"] = str(base / "raw" / "heridal" / "extracted")
        cfg["raw_air_demo_zip"] = str(base / "raw" / "air-demo" / "test.zip")
        cfg["raw_air_demo_dir"] = str(base / "raw" / "air-demo" / "extracted")
        cfg["processed_full_dir"] = str(base / "processed" / "heridal-yolo-full")
        cfg["processed_tiles_dir"] = str(base / "processed" / "heridal-yolo-tiles-640")
        cfg["weights_dir"] = str(base / "weights")
        cfg["vapepa_videos_dir"] = str(base / "vapepa-videos")
        cfg["map_tiles_dir"] = str(base / "map-tiles")
    return cfg


def computeFileHash(path: Path | str, algorithm: str = "sha256", chunkSize: int = 1024 * 1024) -> str:
    """Compute hex digest for any file in streaming chunks."""
    hasher = hashlib.new(algorithm)
    with Path(path).open("rb") as fh:
        while chunk := fh.read(chunkSize):
            hasher.update(chunk)
    return hasher.hexdigest()


def getGitCommitShort() -> str:
    """Return short HEAD commit hash or 'uncommitted' if repo has no commits yet."""
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(REPO_ROOT),
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=5,
        )
        return out.strip()
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        return "uncommitted"


def setGlobalSeed(seed: int = 42) -> None:
    """Synchronize random seeds across Python, NumPy, and PyTorch (when available)."""
    random.seed(seed)
    np.random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    try:
        import torch

        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
            torch.backends.cudnn.deterministic = True
            torch.backends.cudnn.benchmark = False
    except ImportError:
        pass
