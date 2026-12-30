"""Unit tests for non-destructive HSV and CIE Lab chromatic weighting (T-UNI-05..07)."""

from __future__ import annotations

import numpy as np
import pytest

from sar_vision.chromatic.filter import (
    DEFAULT_COLOR_PROFILES,
    ChromaticConfidenceBooster,
    applyAdditiveChromaticBonus,
    computeHsvMatchRatio,
    computeLabMatchRatio,
    extractTorsoCrop,
)
from sar_vision.common.schemas import BoundingBox, DetectionCandidate


@pytest.mark.unit
def test_chromatic_non_destructive_invariants() -> None:
    """T-UNI-05: Bonus never lowers confidence; alpha=0 or dark clothing leaves score intact."""
    rng = np.random.default_rng(42)
    for _ in range(500):
        s = float(rng.uniform(0.0, 1.0))
        r = float(rng.uniform(0.0, 1.0))
        a = float(rng.uniform(0.0, 0.5))
        out = applyAdditiveChromaticBonus(s, r, a)
        assert s <= out <= 1.0
        assert abs(applyAdditiveChromaticBonus(s, r, 0.0) - s) < 1e-7
        assert abs(applyAdditiveChromaticBonus(s, 0.0, a) - s) < 1e-7

    # Recorte negro/gris no cambia nunca la puntuación
    darkImg = np.full((100, 100, 3), 25, dtype=np.uint8)
    cand = DetectionCandidate(
        candidateId="d1",
        bboxXyxy=(20.0, 20.0, 44.0, 52.0),
        rawConfidence=0.38,
        adjustedConfidence=0.38,
    )
    for space in ("HSV", "CIE_LAB"):
        booster = ChromaticConfidenceBooster("rescue_orange", colorSpace=space, alpha=0.35)
        res = booster.rerank(darkImg, [cand])[0]
        assert res.chromaticScore == pytest.approx(0.0)
        assert res.adjustedConfidence == pytest.approx(0.38, abs=1e-7)


@pytest.mark.unit
@pytest.mark.parametrize("boxCoords", [(10, 10, 20, 22), (0, 0, 15, 25), (90, 88, 100, 100)])
def test_torso_inset_floor_on_tiny_targets(boxCoords: tuple[int, int, int, int]) -> None:
    """T-UNI-06: Tiny bounding boxes preserve a minimum 4x4 interior crop within bounds."""
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    box = BoundingBox(
        x1=float(boxCoords[0]),
        y1=float(boxCoords[1]),
        x2=float(boxCoords[2]),
        y2=float(boxCoords[3]),
    )
    crop = extractTorsoCrop(img, box, insetRatio=0.15, minSizePx=4)
    assert crop.shape[0] >= 4 and crop.shape[1] >= 4


@pytest.mark.unit
def test_cielab_shadow_stability_vs_hsv() -> None:
    """T-UNI-07: Under strong hill shadow, CIE Lab keeps higher match stability than fixed HSV."""
    profile = DEFAULT_COLOR_PROFILES["rescue_red"]
    # Rojo de rescate brillante en BGR
    litPatch = np.full((40, 40, 3), (35, 35, 215), dtype=np.uint8)
    # Sombra fuerte (~22% de brillo -> cae por debajo de V=60 de HSV fijo)
    shadowPatch = np.clip(litPatch.astype(np.float32) * 0.25, 0, 255).astype(np.uint8)

    hsvLit = computeHsvMatchRatio(litPatch, profile)
    hsvShadow = computeHsvMatchRatio(shadowPatch, profile)
    labLit = computeLabMatchRatio(litPatch, profile)
    labShadow = computeLabMatchRatio(shadowPatch, profile)

    hsvDrop = hsvLit - hsvShadow
    labDrop = labLit - labShadow
    assert hsvLit > 0.9 and labLit > 0.9
    assert labDrop < hsvDrop, f"Expected CIE Lab shadow drop ({labDrop:.2f}) < HSV drop ({hsvDrop:.2f})"
