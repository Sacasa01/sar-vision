"""Strict 1-to-1 IoU matching, AP/mAP, FPR, scale slices, and bootstrap CIs."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from sar_vision.common.schemas import BoundingBox, MetricWithCI
from sar_vision.data.tiling import computeBoxIoU
from sar_vision.data.voc_parser import classifyScaleBucket

SCALE_BUCKETS = ("<15px", "15-25px", "25-40px", ">40px")


@dataclass(frozen=True)
class ImageEvalSample:
    """Predictions and ground truths for a single image frame."""

    imageId: str
    gtBoxes: list[BoundingBox]
    preds: list[tuple[BoundingBox, float]]  # (box, confidence)


@dataclass(frozen=True)
class DetectionMetrics:
    """Summary detection metrics at a chosen confidence threshold and IoU thresholds."""

    precision: float
    recall: float
    f1Score: float
    map50: float
    map50_95: float
    truePositives: int
    falsePositives: int
    falseNegatives: int
    falsePositivesPerImage: float
    recallByScalePx: dict[str, float]


def matchImagePredictions(
    gtBoxes: list[BoundingBox],
    preds: list[tuple[BoundingBox, float]],
    iouThreshold: float = 0.50,
) -> tuple[list[bool], list[bool]]:
    """Strict greedy 1-to-1 matching sorted by descending confidence."""
    ordered = sorted(preds, key=lambda item: item[1], reverse=True)
    matchedGt = [False] * len(gtBoxes)
    predIsTp: list[bool] = []

    for predBox, _ in ordered:
        bestIoU = -1.0
        bestIdx = -1
        for gtIdx, gtBox in enumerate(gtBoxes):
            if matchedGt[gtIdx]:
                continue
            iou = computeBoxIoU(predBox, gtBox)
            if iou >= iouThreshold and iou > bestIoU:
                bestIoU = iou
                bestIdx = gtIdx
        if bestIdx >= 0:
            matchedGt[bestIdx] = True
            predIsTp.append(True)
        else:
            predIsTp.append(False)

    return predIsTp, matchedGt


def computeAveragePrecision(
    samples: list[ImageEvalSample],
    iouThreshold: float = 0.50,
) -> float:
    """Compute continuous all-point interpolated Average Precision (VOC 2010+ / COCO style)."""
    totalGt = sum(len(s.gtBoxes) for s in samples)
    if totalGt == 0:
        return 0.0

    allRecords: list[tuple[float, bool]] = []
    for sample in samples:
        ordered = sorted(sample.preds, key=lambda item: item[1], reverse=True)
        tpFlags, _ = matchImagePredictions(sample.gtBoxes, ordered, iouThreshold=iouThreshold)
        for (_, conf), isTp in zip(ordered, tpFlags):
            allRecords.append((conf, isTp))

    if not allRecords:
        return 0.0

    allRecords.sort(key=lambda item: item[0], reverse=True)
    tpCum = np.cumsum([1.0 if r[1] else 0.0 for r in allRecords])
    fpCum = np.cumsum([0.0 if r[1] else 1.0 for r in allRecords])
    recalls = tpCum / float(totalGt)
    precisions = tpCum / np.maximum(tpCum + fpCum, 1e-12)

    # Envolvente monótona decreciente (all-point interpolation)
    mrec = np.concatenate(([0.0], recalls, [1.0]))
    mpre = np.concatenate(([1.0], precisions, [0.0]))
    for idx in range(len(mpre) - 2, -1, -1):
        mpre[idx] = max(mpre[idx], mpre[idx + 1])
    changeIdx = np.where(mrec[1:] != mrec[:-1])[0]
    ap = float(np.sum((mrec[changeIdx + 1] - mrec[changeIdx]) * mpre[changeIdx + 1]))
    return ap


def evaluateSamples(
    samples: list[ImageEvalSample],
    confThreshold: float = 0.25,
    iouThreshold: float = 0.50,
) -> DetectionMetrics:
    """Evaluate predictions across all images (including empty frames)."""
    tpTotal = 0
    fpTotal = 0
    fnTotal = 0
    scaleHits = {b: 0 for b in SCALE_BUCKETS}
    scaleTotals = {b: 0 for b in SCALE_BUCKETS}

    for sample in samples:
        filtered = [p for p in sample.preds if p[1] >= confThreshold]
        tpFlags, matchedGt = matchImagePredictions(
            sample.gtBoxes, filtered, iouThreshold=iouThreshold
        )
        tpImg = sum(1 for flag in tpFlags if flag)
        fpImg = len(tpFlags) - tpImg
        fnImg = sum(1 for hit in matchedGt if not hit)
        tpTotal += tpImg
        fpTotal += fpImg
        fnTotal += fnImg

        for gtBox, wasHit in zip(sample.gtBoxes, matchedGt):
            bucket = classifyScaleBucket(gtBox.scalePx)
            scaleTotals[bucket] += 1
            if wasHit:
                scaleHits[bucket] += 1

    precision = tpTotal / (tpTotal + fpTotal) if (tpTotal + fpTotal) > 0 else 0.0
    recall = tpTotal / (tpTotal + fnTotal) if (tpTotal + fnTotal) > 0 else 0.0
    f1 = (2.0 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    fprPerImg = fpTotal / len(samples) if samples else 0.0

    map50 = computeAveragePrecision(samples, iouThreshold=0.50)
    iouRange = [0.50 + 0.05 * i for i in range(10)]
    map50_95 = float(np.mean([computeAveragePrecision(samples, iouThreshold=t) for t in iouRange]))

    recallByScale = {
        b: (scaleHits[b] / scaleTotals[b] if scaleTotals[b] > 0 else float("nan"))
        for b in SCALE_BUCKETS
    }

    return DetectionMetrics(
        precision=precision,
        recall=recall,
        f1Score=f1,
        map50=map50,
        map50_95=map50_95,
        truePositives=tpTotal,
        falsePositives=fpTotal,
        falseNegatives=fnTotal,
        falsePositivesPerImage=fprPerImg,
        recallByScalePx=recallByScale,
    )


def findBestConfOnVal(
    samples: list[ImageEvalSample],
    iouThreshold: float = 0.50,
    thresholds: list[float] | None = None,
) -> tuple[float, DetectionMetrics]:
    """Select the confidence threshold maximizing F1 strictly on validation samples."""
    grid = thresholds if thresholds is not None else [round(0.05 * i, 2) for i in range(1, 18)]
    bestConf = 0.25
    bestMetrics = evaluateSamples(samples, confThreshold=bestConf, iouThreshold=iouThreshold)
    for conf in grid:
        metrics = evaluateSamples(samples, confThreshold=conf, iouThreshold=iouThreshold)
        if metrics.f1Score > bestMetrics.f1Score:
            bestConf = conf
            bestMetrics = metrics
    return bestConf, bestMetrics


def bootstrapMetricsCi95(
    samples: list[ImageEvalSample],
    confThreshold: float = 0.25,
    iouThreshold: float = 0.50,
    numResamples: int = 1000,
    seed: int = 42,
) -> dict[str, MetricWithCI]:
    """Compute non-parametric 95% bootstrap confidence intervals over image samples."""
    if not samples:
        return {}
    rng = np.random.default_rng(seed)
    n = len(samples)

    # Precalcular conteos por imagen para acelerar 1.000 remuestreos en milisegundos
    perImg = []
    for s in samples:
        filtered = [p for p in s.preds if p[1] >= confThreshold]
        tpFlags, matchedGt = matchImagePredictions(s.gtBoxes, filtered, iouThreshold=iouThreshold)
        tp = sum(1 for f in tpFlags if f)
        fp = len(tpFlags) - tp
        fn = sum(1 for h in matchedGt if not h)
        perImg.append((tp, fp, fn))
    arr = np.array(perImg, dtype=np.float64)

    precisions = np.empty(numResamples, dtype=np.float64)
    recalls = np.empty(numResamples, dtype=np.float64)
    f1s = np.empty(numResamples, dtype=np.float64)
    fprs = np.empty(numResamples, dtype=np.float64)

    for b in range(numResamples):
        idx = rng.integers(0, n, size=n)
        sums = arr[idx].sum(axis=0)
        tp, fp, fn = sums[0], sums[1], sums[2]
        p = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        r = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f = (2.0 * p * r / (p + r)) if (p + r) > 0 else 0.0
        precisions[b] = p
        recalls[b] = r
        f1s[b] = f
        fprs[b] = fp / float(n)

    def summarize(vals: np.ndarray) -> MetricWithCI:
        return MetricWithCI(
            mean=float(np.mean(vals)),
            ciLow=float(np.percentile(vals, 2.5)),
            ciHigh=float(np.percentile(vals, 97.5)),
        )

    return {
        "precision": summarize(precisions),
        "recall": summarize(recalls),
        "f1Score": summarize(f1s),
        "falsePositivesPerImage": summarize(fprs),
    }
