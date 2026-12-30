"""Tile grid computation, edge-safe slicing, and training crop filtering."""

from __future__ import annotations

from dataclasses import dataclass

from sar_vision.common.schemas import BoundingBox


@dataclass(frozen=True)
class TileWindow:
    """Absolute pixel coordinates (x1, y1, x2, y2) of a single square tile."""

    x1: int
    y1: int
    x2: int
    y2: int

    @property
    def width(self) -> int:
        return self.x2 - self.x1

    @property
    def height(self) -> int:
        return self.y2 - self.y1


def computeAxisOffsets(length: int, tileSize: int, overlapRatio: float) -> list[int]:
    """Compute tile start offsets guaranteeing 100% coverage including the far edge."""
    if tileSize <= 0:
        raise ValueError("tileSize must be positive")
    if not (0.0 <= overlapRatio < 1.0):
        raise ValueError("overlapRatio must be in [0.0, 1.0)")
    if length <= tileSize:
        return [0]

    stride = max(1, round(tileSize * (1.0 - overlapRatio)))
    offsets: list[int] = []
    pos = 0
    while pos + tileSize < length:
        offsets.append(pos)
        pos += stride

    lastOffset = length - tileSize
    if not offsets or offsets[-1] != lastOffset:
        offsets.append(lastOffset)
    return offsets


def buildTileGrid(
    imgWidth: int,
    imgHeight: int,
    tileSize: int = 640,
    overlapRatio: float = 0.20,
) -> list[TileWindow]:
    """Generate overlapping square tiles covering every pixel of an image."""
    xs = computeAxisOffsets(imgWidth, tileSize, overlapRatio)
    ys = computeAxisOffsets(imgHeight, tileSize, overlapRatio)
    tw = min(tileSize, imgWidth)
    th = min(tileSize, imgHeight)
    return [TileWindow(x1=x, y1=y, x2=x + tw, y2=y + th) for y in ys for x in xs]


def clipBoxesForTile(
    boxes: list[BoundingBox],
    tile: TileWindow,
    minVisibleRatio: float = 0.35,
) -> list[BoundingBox]:
    """Project ground-truth boxes into tile coordinates, dropping heavily truncated ones."""
    kept: list[BoundingBox] = []
    for box in boxes:
        ix1 = max(box.x1, float(tile.x1))
        iy1 = max(box.y1, float(tile.y1))
        ix2 = min(box.x2, float(tile.x2))
        iy2 = min(box.y2, float(tile.y2))
        if ix2 <= ix1 or iy2 <= iy1:
            continue

        interArea = (ix2 - ix1) * (iy2 - iy1)
        if (interArea / box.area) < minVisibleRatio:
            continue

        localX1 = ix1 - tile.x1
        localY1 = iy1 - tile.y1
        localX2 = ix2 - tile.x1
        localY2 = iy2 - tile.y1
        if (localX2 - localX1) <= 1.0 or (localY2 - localY1) <= 1.0:
            continue
        kept.append(BoundingBox(x1=localX1, y1=localY1, x2=localX2, y2=localY2))
    return kept


def computeBoxIoU(boxA: BoundingBox, boxB: BoundingBox) -> float:
    """Compute standard Intersection-over-Union (IoU) between two boxes."""
    ix1 = max(boxA.x1, boxB.x1)
    iy1 = max(boxA.y1, boxB.y1)
    ix2 = min(boxA.x2, boxB.x2)
    iy2 = min(boxA.y2, boxB.y2)
    if ix2 <= ix1 or iy2 <= iy1:
        return 0.0
    inter = (ix2 - ix1) * (iy2 - iy1)
    union = boxA.area + boxB.area - inter
    return inter / union if union > 0.0 else 0.0


def computeBoxIoS(boxA: BoundingBox, boxB: BoundingBox) -> float:
    """Compute Intersection-over-Smaller-area (IoS), suited for tile-seam merging."""
    ix1 = max(boxA.x1, boxB.x1)
    iy1 = max(boxA.y1, boxB.y1)
    ix2 = min(boxA.x2, boxB.x2)
    iy2 = min(boxA.y2, boxB.y2)
    if ix2 <= ix1 or iy2 <= iy1:
        return 0.0
    inter = (ix2 - ix1) * (iy2 - iy1)
    smaller = min(boxA.area, boxB.area)
    return inter / smaller if smaller > 0.0 else 0.0


def greedyNmmMerge(
    boxesWithScores: list[tuple[BoundingBox, float]],
    matchThreshold: float = 0.50,
    metric: str = "IOS",
) -> list[tuple[BoundingBox, float]]:
    """Merge overlapping detections across tile boundaries via GreedyNMM."""
    if not boxesWithScores:
        return []

    sortedItems = sorted(boxesWithScores, key=lambda item: item[1], reverse=True)
    metricFn = computeBoxIoS if metric.upper() == "IOS" else computeBoxIoU
    merged: list[tuple[BoundingBox, float]] = []

    while sortedItems:
        seedBox, seedScore = sortedItems.pop(0)
        curBox = seedBox
        bestScore = seedScore
        changed = True

        # Iteramos hasta estabilizar por si un recorte adyacente enlaza con la caja fusionada
        pool = sortedItems
        while changed:
            changed = False
            nextPool: list[tuple[BoundingBox, float]] = []
            for candBox, candScore in pool:
                if metricFn(curBox, candBox) >= matchThreshold:
                    curBox = BoundingBox(
                        x1=min(curBox.x1, candBox.x1),
                        y1=min(curBox.y1, candBox.y1),
                        x2=max(curBox.x2, candBox.x2),
                        y2=max(curBox.y2, candBox.y2),
                    )
                    bestScore = max(bestScore, candScore)
                    changed = True
                else:
                    nextPool.append((candBox, candScore))
            pool = nextPool

        sortedItems = pool
        merged.append((curBox, bestScore))

    return merged


def weightedBoxesFusion(
    boxesWithScores: list[tuple[BoundingBox, float]],
    matchThreshold: float = 0.50,
    metric: str = "IOS",
    consensusBoost: float = 0.08,
) -> list[tuple[BoundingBox, float]]:
    """Fuse overlapping multi-tile detections via confidence-weighted box averaging (WBF)."""
    if not boxesWithScores:
        return []

    sortedItems = sorted(boxesWithScores, key=lambda item: item[1], reverse=True)
    metricFn = computeBoxIoS if metric.upper() == "IOS" else computeBoxIoU

    # Cada clúster guarda [(box, score), ...] y su caja fusionada ponderada actual
    clusters: list[list[tuple[BoundingBox, float]]] = []
    fusedBoxes: list[BoundingBox] = []

    def _computeWeightedBox(members: list[tuple[BoundingBox, float]]) -> BoundingBox:
        totalWeight = sum(max(1e-6, s) for _, s in members)
        x1 = sum(b.x1 * max(1e-6, s) for b, s in members) / totalWeight
        y1 = sum(b.y1 * max(1e-6, s) for b, s in members) / totalWeight
        x2 = sum(b.x2 * max(1e-6, s) for b, s in members) / totalWeight
        y2 = sum(b.y2 * max(1e-6, s) for b, s in members) / totalWeight
        return BoundingBox(x1=x1, y1=y1, x2=x2, y2=y2)

    for candBox, candScore in sortedItems:
        bestIdx = -1
        bestOverlap = matchThreshold
        for idx, fused in enumerate(fusedBoxes):
            ov = metricFn(fused, candBox)
            if ov >= bestOverlap:
                bestOverlap = ov
                bestIdx = idx

        if bestIdx == -1:
            clusters.append([(candBox, candScore)])
            fusedBoxes.append(candBox)
        else:
            clusters[bestIdx].append((candBox, candScore))
            fusedBoxes[bestIdx] = _computeWeightedBox(clusters[bestIdx])

    results: list[tuple[BoundingBox, float]] = []
    for members, fused in zip(clusters, fusedBoxes):
        maxScore = max(s for _, s in members)
        if len(members) > 1 and consensusBoost > 0.0:
            # Premia el consenso entre múltiples teselas solapadas sin superar 1.0
            agreementFactor = 1.0 - (1.0 / len(members))
            finalScore = min(1.0, maxScore + consensusBoost * (1.0 - maxScore) * agreementFactor)
        else:
            finalScore = maxScore
        results.append((fused, finalScore))

    results.sort(key=lambda item: item[1], reverse=True)
    return results
