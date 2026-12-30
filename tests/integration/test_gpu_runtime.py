"""Layer 3 GPU runtime stability test on local RTX 4050 (6 GB VRAM)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from sar_vision.common.config import loadLocalPaths


@pytest.mark.gpu_real
def test_rtx4050_cuda_memory_stability() -> None:
    """T-INT-01: Repeated SAHI 640 passes stay under 4.5 GB VRAM without memory leaks."""
    import torch

    if not torch.cuda.is_available():
        pytest.skip("CUDA GPU not available on this host.")

    paths = loadLocalPaths()
    weights = Path(paths["weights_dir"]) / "yolo11n.pt"
    if not weights.exists():
        pytest.skip("Base weight yolo11n.pt not cached locally yet.")

    from sar_vision.detection.detectors import SahiTiledYoloDetector

    detector = SahiTiledYoloDetector(modelPath=weights, tileSize=640, overlapRatio=0.20, batchSize=8)
    synthetic4k = np.full((3000, 4000, 3), 120, dtype=np.uint8)

    torch.cuda.reset_peak_memory_stats()
    memAfterWarmup = 0.0
    for step in range(6):
        detector.detectFrame(synthetic4k, confThreshold=0.25)
        curMb = torch.cuda.memory_allocated() / (1024.0 * 1024.0)
        if step == 2:
            memAfterWarmup = curMb
    peakMb = torch.cuda.max_memory_allocated() / (1024.0 * 1024.0)
    finalMb = torch.cuda.memory_allocated() / (1024.0 * 1024.0)

    assert peakMb < 4500.0, f"VRAM peak exceeded safe RTX 4050 limit: {peakMb:.1f} MB"
    assert (finalMb - memAfterWarmup) < 25.0, (
        f"Possible VRAM leak: grew from {memAfterWarmup:.1f} to {finalMb:.1f} MB"
    )
