"""Non-destructive HSV and CIE Lab chromatic scoring for small aerial person crops."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import cv2
import numpy as np

from sar_vision.common.schemas import BoundingBox, DetectionCandidate

ChromaticSpace = Literal["HSV", "CIE_LAB"]


@dataclass(frozen=True)
class ColorProfile:
    """Target clothing colour definition in HSV (OpenCV 0-179) and CIE Lab (a*, b*) angle."""

    name: str
    hsvRanges: tuple[tuple[tuple[int, int, int], tuple[int, int, int]], ...]
    labTargetAb: tuple[float, float]
    labMaxAngleDeg: float = 22.0
    labMinChroma: float = 18.0


DEFAULT_COLOR_PROFILES: dict[str, ColorProfile] = {
    "rescue_orange": ColorProfile(
        name="rescue_orange",
        hsvRanges=(((5, 90, 60), (24, 255, 255)),),
        labTargetAb=(166.0, 188.0),
        labMaxAngleDeg=20.0,
        labMinChroma=20.0,
    ),
    "rescue_red": ColorProfile(
        name="rescue_red",
        hsvRanges=(
            ((0, 90, 60), (10, 255, 255)),
            ((168, 90, 60), (179, 255, 255)),
        ),
        labTargetAb=(194.0, 175.0),
        labMaxAngleDeg=22.0,
        labMinChroma=18.0,
    ),
    "hi_vis_yellow": ColorProfile(
        name="hi_vis_yellow",
        hsvRanges=(((24, 90, 70), (42, 255, 255)),),
        labTargetAb=(118.0, 198.0),
        labMaxAngleDeg=20.0,
        labMinChroma=22.0,
    ),
    "cobalt_blue": ColorProfile(
        name="cobalt_blue",
        hsvRanges=(((98, 85, 55), (128, 255, 255)),),
        labTargetAb=(136.0, 82.0),
        labMaxAngleDeg=24.0,
        labMinChroma=18.0,
    ),
}


def extractTorsoCrop(
    imageBgr: np.ndarray,
    box: BoundingBox,
    insetRatio: float = 0.15,
    minSizePx: int = 4,
) -> np.ndarray:
    """Extract the central torso region with a guaranteed minimum window for tiny targets."""
    imgH, imgW = imageBgr.shape[:2]
    bw = box.width
    bh = box.height
    padX = bw * insetRatio
    padY = bh * insetRatio

    x1 = box.x1 + padX
    x2 = box.x2 - padX
    y1 = box.y1 + padY
    y2 = box.y2 - padY

    cx = (box.x1 + box.x2) / 2.0
    cy = (box.y1 + box.y2) / 2.0
    if (x2 - x1) < minSizePx:
        half = minSizePx / 2.0
        x1 = cx - half
        x2 = cx + half
    if (y2 - y1) < minSizePx:
        half = minSizePx / 2.0
        y1 = cy - half
        y2 = cy + half

    ix1 = max(0, min(imgW - 1, round(x1)))
    iy1 = max(0, min(imgH - 1, round(y1)))
    ix2 = max(ix1 + 1, min(imgW, round(x2)))
    iy2 = max(iy1 + 1, min(imgH, round(y2)))
    return imageBgr[iy1:iy2, ix1:ix2]


def computeHsvMatchRatio(cropBgr: np.ndarray, profile: ColorProfile) -> float:
    """Return fraction of pixels inside the crop matching HSV ranges."""
    if cropBgr.size == 0:
        return 0.0
    hsv = cv2.cvtColor(cropBgr, cv2.COLOR_BGR2HSV)
    mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
    for lo, hi in profile.hsvRanges:
        sub = cv2.inRange(hsv, np.array(lo, dtype=np.uint8), np.array(hi, dtype=np.uint8))
        mask = cv2.bitwise_or(mask, sub)
    return float(np.count_nonzero(mask)) / float(mask.size)


def computeLabMatchRatio(cropBgr: np.ndarray, profile: ColorProfile) -> float:
    """Return shadow-tolerant colour match score using hue angle in the CIE Lab (a*, b*) plane."""
    if cropBgr.size == 0:
        return 0.0
    lab = cv2.cvtColor(cropBgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    da = lab[:, :, 1] - 128.0
    db = lab[:, :, 2] - 128.0

    # El ángulo cromático en (a*, b*) varía poco en sombra frente a la distancia euclídea
    chroma = np.sqrt(da**2 + db**2)
    tDa = profile.labTargetAb[0] - 128.0
    tDb = profile.labTargetAb[1] - 128.0
    tNorm = float(np.hypot(tDa, tDb))
    if tNorm < 1e-6:
        return 0.0

    cosSim = (da * tDa + db * tDb) / np.maximum(chroma * tNorm, 1e-6)
    cosThresh = float(np.cos(np.deg2rad(profile.labMaxAngleDeg)))
    matched = (chroma >= profile.labMinChroma) & (cosSim >= cosThresh)
    return float(np.count_nonzero(matched)) / float(matched.size)


def applyAdditiveChromaticBonus(
    rawConfidence: float,
    chromaticScore: float,
    alpha: float,
) -> float:
    """Apply non-destructive additive boost: never lowers confidence of dark/neutral clothing."""
    s = max(0.0, min(1.0, float(rawConfidence)))
    r = max(0.0, min(1.0, float(chromaticScore)))
    a = max(0.0, min(1.0, float(alpha)))
    return min(1.0, s + a * r * (1.0 - s))


class ChromaticConfidenceBooster:
    """Candidate re-ranker adding adjustable HSV or CIE Lab confidence bonuses."""

    def __init__(
        self,
        profile: ColorProfile | str = "rescue_orange",
        colorSpace: ChromaticSpace = "CIE_LAB",
        alpha: float = 0.25,
        insetRatio: float = 0.15,
    ) -> None:
        if isinstance(profile, str):
            if profile not in DEFAULT_COLOR_PROFILES:
                raise ValueError(f"Unknown colour profile: {profile!r}")
            self.profile = DEFAULT_COLOR_PROFILES[profile]
        else:
            self.profile = profile
        self.colorSpace = colorSpace
        self.alpha = float(alpha)
        self.insetRatio = float(insetRatio)

    def rerank(
        self,
        imageBgr: np.ndarray,
        candidates: list[DetectionCandidate],
    ) -> list[DetectionCandidate]:
        """Return candidates enriched with chromaticScore and adjustedConfidence."""
        scoreFn = computeLabMatchRatio if self.colorSpace == "CIE_LAB" else computeHsvMatchRatio
        out: list[DetectionCandidate] = []
        for cand in candidates:
            crop = extractTorsoCrop(imageBgr, cand.box, insetRatio=self.insetRatio)
            chromaScore = scoreFn(crop, self.profile)
            adjConf = applyAdditiveChromaticBonus(cand.rawConfidence, chromaScore, self.alpha)
            out.append(
                cand.model_copy(
                    update={
                        "chromaticSpace": self.colorSpace,
                        "chromaticScore": chromaScore,
                        "alphaBonus": self.alpha,
                        "adjustedConfidence": adjConf,
                    }
                )
            )
        out.sort(key=lambda c: c.adjustedConfidence, reverse=True)
        return out
