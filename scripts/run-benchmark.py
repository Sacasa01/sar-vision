"""Run reproducible real benchmarks (Full-Frame vs SAHI) on frozen HERIDAL splits."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

import cv2
import numpy as np
from tqdm import tqdm

from sar_vision.common.config import (
    REPO_ROOT,
    getGitCommitShort,
    loadLocalPaths,
    setGlobalSeed,
)
from sar_vision.common.schemas import BenchmarkRecord, BoundingBox, TimingBreakdown
from sar_vision.data.splits import loadManifest
from sar_vision.data.voc_parser import parseVocXml
from sar_vision.detection.detectors import FullFrameYoloDetector, SahiTiledYoloDetector
from sar_vision.evaluation.metrics import (
    ImageEvalSample,
    bootstrapMetricsCi95,
    evaluateSamples,
    findBestConfOnVal,
)


def _loadSplitGroundTruth(split: str, extractedDir: Path, limit: int | None = None):
    manifest = loadManifest(REPO_ROOT / "configs" / "heridal-splits-manifest.json")
    entries = [e for e in manifest.entries if e.split == split]
    if limit is not None:
        entries = entries[:limit]
    loaded = []
    for entry in entries:
        boxes: list[BoundingBox] = []
        if entry.annotationPath:
            parsed = parseVocXml(
                extractedDir / entry.annotationPath,
                actualWidth=entry.width,
                actualHeight=entry.height,
            )
            boxes = parsed.boxes
        loaded.append((entry, extractedDir / entry.relativePath, boxes))
    return loaded


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark YOLOv11 Full-Frame vs SAHI on real HERIDAL.")
    parser.add_argument("--experiment-name", type=str, required=True)
    parser.add_argument("--model", type=str, required=True)
    parser.add_argument("--mode", choices=("full", "sahi"), required=True)
    parser.add_argument("--split", choices=("val", "test"), default="test")
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--tile-size", type=int, default=640)
    parser.add_argument("--overlap", type=float, default=0.25)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--merge-method", choices=("GREEDY_NMM", "WBF"), default="GREEDY_NMM")
    parser.add_argument("--merge-metric", choices=("IOS", "IOU"), default="IOS")
    parser.add_argument("--merge-threshold", type=float, default=0.50)
    parser.add_argument("--conf", type=float, default=None, help="Fixed conf; if omitted, calibrated on val.")
    parser.add_argument("--infer-conf", type=float, default=0.05, help="Low floor saved for PR/AP curve.")
    parser.add_argument("--iou", type=float, default=0.50)
    parser.add_argument("--device", type=str, default="cuda:0")
    parser.add_argument("--half", action="store_true")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--warmup", type=int, default=5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--save-preds", action="store_true")
    parser.add_argument("--notes", type=str, default="")
    args = parser.parse_args()

    setGlobalSeed(args.seed)
    paths = loadLocalPaths()
    extractedDir = Path(paths["raw_heridal_dir"])

    import sahi
    import torch
    import ultralytics

    if args.mode == "full":
        detector = FullFrameYoloDetector(
            modelPath=args.model,
            imgSize=args.imgsz,
            device=args.device,
            half=args.half,
        )
    else:
        detector = SahiTiledYoloDetector(
            modelPath=args.model,
            tileSize=args.tile_size,
            overlapRatio=args.overlap,
            batchSize=args.batch_size,
            device=args.device,
            mergeMethod=args.merge_method,
            mergeMetric=args.merge_metric,
            mergeThreshold=args.merge_threshold,
            half=args.half,
        )

    gpuName = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU"
    records = _loadSplitGroundTruth(args.split, extractedDir, limit=args.limit)
    if not records:
        raise RuntimeError(f"No images found for split={args.split}")

    # Calentamiento de CUDA descartado del cronómetro (T-SCI-06)
    warmupImg = cv2.imread(str(records[0][1]))
    for _ in range(min(args.warmup, 20)):
        detector.detectFrame(warmupImg, confThreshold=args.infer_conf)
    if torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats()

    samples: list[ImageEvalSample] = []
    timings: list[TimingBreakdown] = []
    rawPredDump: dict[str, list[dict]] = {}

    for entry, imgPath, gtBoxes in tqdm(records, desc=f"Eval {args.experiment_name} [{args.split}]"):
        imgBgr = cv2.imread(str(imgPath))
        if imgBgr is None:
            raise RuntimeError(f"Failed to read {imgPath}")
        cands, timing = detector.detectFrame(imgBgr, confThreshold=args.infer_conf)
        preds = [(c.box, c.adjustedConfidence) for c in cands]
        samples.append(ImageEvalSample(imageId=entry.filename, gtBoxes=gtBoxes, preds=preds))
        timings.append(timing)
        if args.save_preds:
            rawPredDump[entry.filename] = [
                {"bbox": list(c.bboxXyxy), "conf": c.adjustedConfidence} for c in cands
            ]

    peakVramMb = (
        float(torch.cuda.max_memory_allocated() / (1024.0 * 1024.0))
        if torch.cuda.is_available()
        else 0.0
    )

    if args.conf is not None:
        chosenConf = args.conf
    elif args.split == "val":
        chosenConf, _ = findBestConfOnVal(samples, iouThreshold=args.iou)
        print(f"[CALIBRATED ON VAL] Best F1 conf = {chosenConf:.2f}")
    else:
        chosenConf = 0.25

    metrics = evaluateSamples(samples, confThreshold=chosenConf, iouThreshold=args.iou)
    ci95 = bootstrapMetricsCi95(samples, confThreshold=chosenConf, iouThreshold=args.iou, seed=args.seed)

    meanTotalMs = float(np.mean([t.totalMs for t in timings]))
    meanTiming = TimingBreakdown(
        ioDecodeMs=float(np.mean([t.ioDecodeMs for t in timings])),
        slicingMs=float(np.mean([t.slicingMs for t in timings])),
        gpuForwardMs=float(np.mean([t.gpuForwardMs for t in timings])),
        nmsMergeMs=float(np.mean([t.nmsMergeMs for t in timings])),
        totalMs=meanTotalMs,
    )
    avgFps = 1000.0 / meanTotalMs if meanTotalMs > 0 else 0.0

    ts = datetime.now(UTC).strftime("%Y-%m-%dT%H-%M-%SZ")
    runId = f"{ts}_{args.experiment_name}_{args.split}"
    record = BenchmarkRecord(
        runId=runId,
        experimentName=args.experiment_name,
        timestampUtc=ts,
        gitCommit=getGitCommitShort(),
        seed=args.seed,
        split=args.split,
        modelName=Path(args.model).name,
        detectorMode=args.mode,
        imgSize=args.imgsz,
        tileSize=args.tile_size if args.mode == "sahi" else None,
        tileOverlap=args.overlap if args.mode == "sahi" else None,
        postprocessType=(
            f"{'WBF' if args.merge_method == 'WBF' else 'GreedyNMM'}-{args.merge_metric}"
            if args.mode == "sahi"
            else "YOLO-NMS"
        ),
        confThreshold=chosenConf,
        iouThreshold=args.iou,
        hardwareGpu=gpuName,
        pythonVersion=f"{__import__('sys').version_info.major}.{__import__('sys').version_info.minor}.{__import__('sys').version_info.micro}",
        torchVersion=torch.__version__,
        ultralyticsVersion=ultralytics.__version__,
        sahiVersion=sahi.__version__,
        numImages=len(samples),
        numPositiveImages=sum(1 for s in samples if s.gtBoxes),
        numEmptyImages=sum(1 for s in samples if not s.gtBoxes),
        numGroundTruthBoxes=sum(len(s.gtBoxes) for s in samples),
        precision=metrics.precision,
        recall=metrics.recall,
        f1Score=metrics.f1Score,
        map50=metrics.map50,
        map50_95=metrics.map50_95,
        falsePositivesPerImage=metrics.falsePositivesPerImage,
        avgFps=avgFps,
        meanTotalMs=meanTotalMs,
        peakVramMb=peakVramMb,
        recallByScalePx={k: (0.0 if np.isnan(v) else float(v)) for k, v in metrics.recallByScalePx.items()},
        bootstrapCi95=ci95,
        meanTiming=meanTiming,
        notes=args.notes,
    )

    runsDir = REPO_ROOT / "results" / "runs"
    runsDir.mkdir(parents=True, exist_ok=True)
    outJson = runsDir / f"{runId}.json"
    outJson.write_text(json.dumps(record.model_dump(mode="json"), indent=2), encoding="utf-8")
    if args.save_preds:
        predsDir = Path(paths["local_root"]) / "predictions"
        predsDir.mkdir(parents=True, exist_ok=True)
        (predsDir / f"{runId}_preds.json").write_text(json.dumps(rawPredDump), encoding="utf-8")

    print(f"[OK] Saved benchmark record to {outJson}")
    print(
        f"     P={record.precision*100:.1f}% | R={record.recall*100:.1f}% | "
        f"F1={record.f1Score*100:.1f}% | mAP@50={record.map50*100:.1f}% | "
        f"FP/img={record.falsePositivesPerImage:.2f} | FPS={record.avgFps:.2f} | "
        f"VRAM={record.peakVramMb:.0f} MB | conf={record.confThreshold:.2f}"
    )


if __name__ == "__main__":
    main()
