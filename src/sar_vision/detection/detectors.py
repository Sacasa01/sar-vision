"""Unified PersonDetector protocol and YOLOv11 full-frame / SAHI tiled implementations."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Protocol

import numpy as np

from sar_vision.common.schemas import BoundingBox, DetectionCandidate, TimingBreakdown
from sar_vision.data.tiling import buildTileGrid, greedyNmmMerge, weightedBoxesFusion


class PersonDetector(Protocol):
    """Common interface implemented by full-frame, SAHI tiled, and edge runtimes."""

    def detectFrame(
        self,
        imageBgr: np.ndarray,
        confThreshold: float = 0.25,
    ) -> tuple[list[DetectionCandidate], TimingBreakdown]:
        """Run detection on a BGR image and return candidates plus timing breakdown."""
        ...


class FullFrameYoloDetector:
    """Standard Ultralytics YOLOv11 detector operating on downsampled full frames."""

    def __init__(
        self,
        modelPath: str | Path,
        imgSize: int = 640,
        device: str = "cuda:0",
        iouThreshold: float = 0.50,
        half: bool = False,
        targetClassIds: list[int] | None = None,
    ) -> None:
        from ultralytics import YOLO

        self.modelPath = str(modelPath)
        self.imgSize = imgSize
        self.device = device
        self.iouThreshold = iouThreshold
        self.half = half
        self.targetClassIds = targetClassIds if targetClassIds is not None else [0]
        self.model = YOLO(self.modelPath)

    def detectFrame(
        self,
        imageBgr: np.ndarray,
        confThreshold: float = 0.25,
    ) -> tuple[list[DetectionCandidate], TimingBreakdown]:
        import torch

        if self.device.startswith("cuda") and torch.cuda.is_available():
            torch.cuda.synchronize()
        t0 = time.perf_counter()

        results = self.model.predict(
            source=imageBgr,
            imgsz=self.imgSize,
            conf=confThreshold,
            iou=self.iouThreshold,
            classes=self.targetClassIds,
            device=self.device,
            half=self.half,
            verbose=False,
        )

        if self.device.startswith("cuda") and torch.cuda.is_available():
            torch.cuda.synchronize()
        tForward = (time.perf_counter() - t0) * 1000.0

        candidates: list[DetectionCandidate] = []
        boxes = results[0].boxes if results else None
        if boxes is not None and len(boxes) > 0:
            xyxy = boxes.xyxy.detach().cpu().numpy()
            confs = boxes.conf.detach().cpu().numpy()
            clss = boxes.cls.detach().cpu().numpy()
            for idx, (coords, score, clsId) in enumerate(zip(xyxy, confs, clss)):
                x1, y1, x2, y2 = (float(v) for v in coords)
                if x2 <= x1 or y2 <= y1:
                    continue
                confVal = max(0.0, min(1.0, float(score)))
                candidates.append(
                    DetectionCandidate(
                        candidateId=f"det-{idx:04d}",
                        bboxXyxy=(max(0.0, x1), max(0.0, y1), x2, y2),
                        rawConfidence=confVal,
                        adjustedConfidence=confVal,
                        classId=int(clsId),
                        className="person",
                    )
                )

        timing = TimingBreakdown(
            gpuForwardMs=tForward,
            totalMs=tForward,
        )
        return candidates, timing


class SahiTiledYoloDetector:
    """SAHI-style overlapping tiled YOLOv11 detector with batched GPU inference."""

    def __init__(
        self,
        modelPath: str | Path,
        tileSize: int = 640,
        overlapRatio: float = 0.25,
        batchSize: int = 8,
        device: str = "cuda:0",
        mergeMethod: str = "GREEDY_NMM",
        mergeMetric: str = "IOS",
        mergeThreshold: float = 0.50,
        tileNmsIou: float = 0.50,
        half: bool = False,
        targetClassIds: list[int] | None = None,
    ) -> None:
        from ultralytics import YOLO

        self.modelPath = str(modelPath)
        self.tileSize = tileSize
        self.overlapRatio = overlapRatio
        self.batchSize = max(1, batchSize)
        self.device = device
        self.mergeMethod = mergeMethod.upper()
        self.mergeMetric = mergeMetric
        self.mergeThreshold = mergeThreshold
        self.tileNmsIou = tileNmsIou
        self.half = half
        self.targetClassIds = targetClassIds if targetClassIds is not None else [0]
        self.model = YOLO(self.modelPath)

    def detectFrame(
        self,
        imageBgr: np.ndarray,
        confThreshold: float = 0.25,
    ) -> tuple[list[DetectionCandidate], TimingBreakdown]:
        import torch

        imgH, imgW = imageBgr.shape[:2]
        tSliceStart = time.perf_counter()
        tiles = buildTileGrid(imgW, imgH, tileSize=self.tileSize, overlapRatio=self.overlapRatio)
        crops = [imageBgr[t.y1 : t.y2, t.x1 : t.x2] for t in tiles]
        slicingMs = (time.perf_counter() - tSliceStart) * 1000.0

        if self.device.startswith("cuda") and torch.cuda.is_available():
            torch.cuda.synchronize()
        tFwdStart = time.perf_counter()

        rawItems: list[tuple[BoundingBox, float]] = []
        for start in range(0, len(crops), self.batchSize):
            batchCrops = crops[start : start + self.batchSize]
            batchTiles = tiles[start : start + self.batchSize]
            results = self.model.predict(
                source=batchCrops,
                imgsz=self.tileSize,
                conf=confThreshold,
                iou=self.tileNmsIou,
                classes=self.targetClassIds,
                device=self.device,
                half=self.half,
                verbose=False,
            )
            for tile, res in zip(batchTiles, results):
                boxes = res.boxes
                if boxes is None or len(boxes) == 0:
                    continue
                xyxy = boxes.xyxy.detach().cpu().numpy()
                confs = boxes.conf.detach().cpu().numpy()
                for coords, score in zip(xyxy, confs):
                    lx1, ly1, lx2, ly2 = (float(v) for v in coords)
                    gx1 = max(0.0, min(float(imgW), lx1 + tile.x1))
                    gy1 = max(0.0, min(float(imgH), ly1 + tile.y1))
                    gx2 = max(0.0, min(float(imgW), lx2 + tile.x1))
                    gy2 = max(0.0, min(float(imgH), ly2 + tile.y1))
                    if gx2 <= gx1 or gy2 <= gy1:
                        continue
                    rawItems.append((BoundingBox(x1=gx1, y1=gy1, x2=gx2, y2=gy2), float(score)))

        if self.device.startswith("cuda") and torch.cuda.is_available():
            torch.cuda.synchronize()
        gpuForwardMs = (time.perf_counter() - tFwdStart) * 1000.0

        tMergeStart = time.perf_counter()
        if self.mergeMethod == "WBF":
            mergedItems = weightedBoxesFusion(
                rawItems,
                matchThreshold=self.mergeThreshold,
                metric=self.mergeMetric,
            )
        else:
            mergedItems = greedyNmmMerge(
                rawItems,
                matchThreshold=self.mergeThreshold,
                metric=self.mergeMetric,
            )
        nmsMergeMs = (time.perf_counter() - tMergeStart) * 1000.0

        candidates = [
            DetectionCandidate(
                candidateId=f"det-{idx:04d}",
                bboxXyxy=box.asTuple(),
                rawConfidence=max(0.0, min(1.0, score)),
                adjustedConfidence=max(0.0, min(1.0, score)),
                classId=0,
                className="person",
            )
            for idx, (box, score) in enumerate(mergedItems)
        ]
        timing = TimingBreakdown(
            slicingMs=slicingMs,
            gpuForwardMs=gpuForwardMs,
            nmsMergeMs=nmsMergeMs,
            totalMs=slicingMs + gpuForwardMs + nmsMergeMs,
        )
        return candidates, timing
