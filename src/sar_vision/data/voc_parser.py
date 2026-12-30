"""Pascal VOC XML annotation parsing and YOLO coordinate conversions."""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

from sar_vision.common.schemas import BoundingBox

PERSON_LABELS = frozenset({"person", "human", "people", "pedestrian"})


@dataclass(frozen=True)
class ParsedAnnotation:
    """Validated bounding boxes plus anomaly log extracted from one VOC XML file."""

    xmlPath: Path
    imageWidth: int | None
    imageHeight: int | None
    boxes: list[BoundingBox] = field(default_factory=list)
    invalidBoxes: list[str] = field(default_factory=list)
    ignoredLabels: list[str] = field(default_factory=list)


def parseVocXml(
    xmlPath: Path,
    actualWidth: int,
    actualHeight: int,
    clipTolerancePx: float = 2.0,
) -> ParsedAnnotation:
    """Parse a Pascal VOC XML file and validate every box against real image dimensions."""
    tree = ET.parse(xmlPath)
    root = tree.getroot()

    sizeNode = root.find("size")
    xmlW = int(float(sizeNode.findtext("width", "0"))) if sizeNode is not None else None
    xmlH = int(float(sizeNode.findtext("height", "0"))) if sizeNode is not None else None

    validBoxes: list[BoundingBox] = []
    invalidBoxes: list[str] = []
    ignoredLabels: list[str] = []

    for obj in root.findall("object"):
        rawName = (obj.findtext("name") or "").strip().lower()
        if rawName not in PERSON_LABELS:
            ignoredLabels.append(rawName or "<empty>")
            continue

        bndbox = obj.find("bndbox")
        if bndbox is None:
            invalidBoxes.append(f"{xmlPath.name}: missing <bndbox>")
            continue

        try:
            x1 = float(bndbox.findtext("xmin", "nan"))
            y1 = float(bndbox.findtext("ymin", "nan"))
            x2 = float(bndbox.findtext("xmax", "nan"))
            y2 = float(bndbox.findtext("ymax", "nan"))
        except ValueError:
            invalidBoxes.append(f"{xmlPath.name}: non-numeric box coordinate")
            continue

        if not all(math.isfinite(v) for v in (x1, y1, x2, y2)):
            invalidBoxes.append(f"{xmlPath.name}: non-finite coordinate ({x1},{y1},{x2},{y2})")
            continue

        # Permitir ajuste leve en bordes solo dentro de la tolerancia explícita y dejar rastro
        if (
            x1 < -clipTolerancePx
            or y1 < -clipTolerancePx
            or x2 > actualWidth + clipTolerancePx
            or y2 > actualHeight + clipTolerancePx
        ):
            invalidBoxes.append(
                f"{xmlPath.name}: out-of-bounds box ({x1:.1f},{y1:.1f},{x2:.1f},{y2:.1f}) "
                f"for {actualWidth}x{actualHeight}"
            )
            continue

        cx1 = max(0.0, min(float(actualWidth), x1))
        cy1 = max(0.0, min(float(actualHeight), y1))
        cx2 = max(0.0, min(float(actualWidth), x2))
        cy2 = max(0.0, min(float(actualHeight), y2))

        if (cx2 - cx1) <= 1.0 or (cy2 - cy1) <= 1.0:
            invalidBoxes.append(
                f"{xmlPath.name}: degenerate box ({cx1:.1f},{cy1:.1f},{cx2:.1f},{cy2:.1f})"
            )
            continue

        if (cx1, cy1, cx2, cy2) != (x1, y1, x2, y2):
            invalidBoxes.append(
                f"{xmlPath.name}: border-clamped ({x1:.1f},{y1:.1f},{x2:.1f},{y2:.1f}) "
                f"-> ({cx1:.1f},{cy1:.1f},{cx2:.1f},{cy2:.1f})"
            )

        validBoxes.append(BoundingBox(x1=cx1, y1=cy1, x2=cx2, y2=cy2))

    return ParsedAnnotation(
        xmlPath=xmlPath,
        imageWidth=xmlW,
        imageHeight=xmlH,
        boxes=validBoxes,
        invalidBoxes=invalidBoxes,
        ignoredLabels=ignoredLabels,
    )


def boxToYoloLine(box: BoundingBox, imgW: int, imgH: int, classId: int = 0) -> str:
    """Convert an absolute pixel BoundingBox into a normalized YOLO annotation line."""
    cx = ((box.x1 + box.x2) / 2.0) / imgW
    cy = ((box.y1 + box.y2) / 2.0) / imgH
    bw = box.width / imgW
    bh = box.height / imgH
    return f"{classId} {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}"


def yoloLineToBox(line: str, imgW: int, imgH: int) -> tuple[int, BoundingBox]:
    """Convert a normalized YOLO annotation line back to an absolute pixel BoundingBox."""
    parts = line.strip().split()
    if len(parts) != 5:
        raise ValueError(f"Expected 5 fields in YOLO line, got {len(parts)}: {line!r}")
    classId = int(parts[0])
    cx, cy, bw, bh = (float(v) for v in parts[1:])
    x1 = (cx - bw / 2.0) * imgW
    y1 = (cy - bh / 2.0) * imgH
    x2 = (cx + bw / 2.0) * imgW
    y2 = (cy + bh / 2.0) * imgH
    return classId, BoundingBox(x1=max(0.0, x1), y1=max(0.0, y1), x2=x2, y2=y2)


def classifyScaleBucket(scalePx: float) -> str:
    """Map target characteristic size sqrt(w*h) into standard SAR evaluation buckets."""
    if scalePx < 15.0:
        return "<15px"
    if scalePx < 25.0:
        return "15-25px"
    if scalePx <= 40.0:
        return "25-40px"
    return ">40px"
