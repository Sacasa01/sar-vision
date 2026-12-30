"""Prepare the official Zenodo HERIDAL archive without leakage or silent edits."""

from __future__ import annotations

import argparse
import json
import random
import shutil
import zipfile
from collections import Counter
from pathlib import Path

import cv2
import numpy as np
import yaml
from PIL import Image
from tqdm import tqdm

from sar_vision.common.config import (
    REPO_ROOT,
    computeFileHash,
    loadLocalPaths,
    setGlobalSeed,
)
from sar_vision.common.schemas import SplitEntry, SplitsManifest
from sar_vision.data.splits import (
    assignGroupedTrainVal,
    checkSplitLeakage,
    extractFlightGroupKey,
    loadManifest,
    saveManifest,
)
from sar_vision.data.tiling import buildTileGrid, clipBoxesForTile
from sar_vision.data.voc_parser import boxToYoloLine, parseVocXml

IMAGE_EXTENSIONS = frozenset({".jpg", ".jpeg", ".png"})


def verifyMd5(path: Path, expectedMd5: str) -> None:
    actual = computeFileHash(path, algorithm="md5").lower()
    if actual != expectedMd5.lower():
        raise RuntimeError(
            f"MD5 mismatch for {path.name}: expected {expectedMd5}, got {actual}. "
            "Refusing to proceed with a corrupted or modified archive."
        )
    print(f"[OK] MD5 verified for {path.name}: {actual}")


def extractZipIfNeeded(zipPath: Path, extractDir: Path) -> None:
    if extractDir.exists() and any(extractDir.rglob("*.jpg")):
        print(f"[SKIP] Already extracted at {extractDir}")
        return
    extractDir.mkdir(parents=True, exist_ok=True)
    print(f"[EXTRACT] Extracting {zipPath} -> {extractDir} ...")
    with zipfile.ZipFile(zipPath, "r") as zf:
        zf.extractall(extractDir)
    print("[OK] Extraction finished.")


def discoverHeridalPairs(
    extractedDir: Path,
) -> tuple[list[tuple[Path, Path | None, str]], list[str]]:
    """Discover real HERIDAL images (skipping __MACOSX metadata) and matching VOC XMLs."""
    vocRoot = extractedDir / "heridal_keras_retinanet_voc"
    searchRoot = vocRoot if vocRoot.exists() else extractedDir

    # Cargar test.txt oficial si existe para respetar al 100% el test set de HERIDAL
    officialTestStems: set[str] = set()
    testListPath = searchRoot / "ImageSets" / "Main" / "test.txt"
    if testListPath.exists():
        officialTestStems = {
            line.strip().lower()
            for line in testListPath.read_text(encoding="utf-8").splitlines()
            if line.strip()
        }

    allImages = sorted(
        p
        for p in searchRoot.rglob("*")
        if p.is_file()
        and p.suffix.lower() in IMAGE_EXTENSIONS
        and "__MACOSX" not in p.parts
        and not p.name.startswith("._")
    )
    xmlByStem: dict[str, Path] = {
        xp.stem.lower(): xp
        for xp in searchRoot.rglob("*.xml")
        if xp.is_file() and "__MACOSX" not in xp.parts and not xp.name.startswith("._")
    }

    pairs: list[tuple[Path, Path | None, str]] = []
    skippedReasons: list[str] = []
    for imgPath in allImages:
        stemLow = imgPath.stem.lower()
        nameLow = imgPath.name.lower()
        if stemLow in officialTestStems or nameLow.startswith("test_"):
            sourcePart = "testImages"
        elif nameLow.startswith("train_") or "train" in str(imgPath.relative_to(searchRoot)).lower():
            sourcePart = "trainImages"
        else:
            skippedReasons.append(f"Unclassified path: {imgPath.relative_to(extractedDir)}")
            continue

        xmlPath = xmlByStem.get(stemLow)
        pairs.append((imgPath, xmlPath, sourcePart))
    return pairs, skippedReasons


def writeYoloDatasetYaml(outPath: Path, rootDir: Path, hasVal: bool = True) -> None:
    payload = {
        "path": str(rootDir).replace("\\", "/"),
        "train": "images/train",
        "val": "images/val" if hasVal else "images/train",
        "nc": 1,
        "names": ["person"],
    }
    if (rootDir / "images" / "test").exists():
        payload["test"] = "images/test"
    outPath.parent.mkdir(parents=True, exist_ok=True)
    with outPath.open("w", encoding="utf-8") as fh:
        yaml.safe_dump(payload, fh, sort_keys=False)


def linkOrCopy(src: Path, dst: Path) -> None:
    """Use hardlink when possible to save disk space; fall back to copy."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        return
    try:
        dst.hardlink_to(src)
    except OSError:
        shutil.copy2(src, dst)


def buildOutputs(
    manifest: SplitsManifest,
    extractedDir: Path,
    fullDir: Path,
    tilesDir: Path,
    tileSize: int = 640,
    tileOverlap: float = 0.20,
    minVisibleRatio: float = 0.35,
    negToPosRatio: float = 2.0,
    seed: int = 42,
) -> dict[str, int]:
    """Export full-frame YOLO dataset and train/val-only tiled YOLO dataset (never slice test)."""
    rng = random.Random(seed)
    stats = Counter()

    for split in ("train", "val", "test"):
        (fullDir / "images" / split).mkdir(parents=True, exist_ok=True)
        (fullDir / "labels" / split).mkdir(parents=True, exist_ok=True)

    # REGLA: test jamás se pre-recorta en teselas en disco
    for split in ("train", "val"):
        (tilesDir / "images" / split).mkdir(parents=True, exist_ok=True)
        (tilesDir / "labels" / split).mkdir(parents=True, exist_ok=True)

    for entry in tqdm(manifest.entries, desc="Exporting YOLO full & tiles"):
        imgPath = extractedDir / entry.relativePath
        boxes = []
        if entry.annotationPath:
            parsed = parseVocXml(
                extractedDir / entry.annotationPath,
                actualWidth=entry.width,
                actualHeight=entry.height,
            )
            boxes = parsed.boxes

        # 1) Vista full-frame (train, val, test)
        dstImg = fullDir / "images" / entry.split / entry.filename
        dstLbl = fullDir / "labels" / entry.split / f"{Path(entry.filename).stem}.txt"
        linkOrCopy(imgPath, dstImg)
        lines = [boxToYoloLine(b, entry.width, entry.height) for b in boxes]
        dstLbl.write_text("\n".join(lines), encoding="utf-8")
        stats[f"full_{entry.split}_images"] += 1
        stats[f"full_{entry.split}_boxes"] += len(boxes)

        # 2) Vista de teselas 640x640 SOLO para train y val
        if entry.split == "test":
            continue

        imgBgr = cv2.imread(str(imgPath))
        if imgBgr is None:
            raise RuntimeError(f"Failed to decode image: {imgPath}")
        tiles = buildTileGrid(entry.width, entry.height, tileSize=tileSize, overlapRatio=tileOverlap)
        posTiles = []
        negTiles = []
        for idx, tile in enumerate(tiles):
            keptBoxes = clipBoxesForTile(boxes, tile, minVisibleRatio=minVisibleRatio)
            if keptBoxes:
                posTiles.append((idx, tile, keptBoxes))
            else:
                negTiles.append((idx, tile, []))

        # Conservar TODAS las teselas positivas y muestrear negativas en proporción controlada
        rng.shuffle(negTiles)
        maxNeg = round(max(1, len(posTiles)) * negToPosRatio) if posTiles else min(2, len(negTiles))
        selectedTiles = posTiles + negTiles[:maxNeg]

        stem = Path(entry.filename).stem
        for idx, tile, keptBoxes in selectedTiles:
            crop = imgBgr[tile.y1 : tile.y2, tile.x1 : tile.x2]
            # Rellenar borde solo si la imagen original fuese más pequeña que tileSize
            if crop.shape[0] != tileSize or crop.shape[1] != tileSize:
                padded = np.zeros((tileSize, tileSize, 3), dtype=crop.dtype)
                padded[: crop.shape[0], : crop.shape[1]] = crop
                crop = padded

            tileName = f"{stem}_t{idx:03d}.jpg"
            tImgPath = tilesDir / "images" / entry.split / tileName
            tLblPath = tilesDir / "labels" / entry.split / f"{stem}_t{idx:03d}.txt"
            if not tImgPath.exists():
                cv2.imwrite(str(tImgPath), crop, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
            tLines = [boxToYoloLine(b, tileSize, tileSize) for b in keptBoxes]
            tLblPath.write_text("\n".join(tLines), encoding="utf-8")
            stats[f"tiles_{entry.split}_total"] += 1
            if keptBoxes:
                stats[f"tiles_{entry.split}_pos"] += 1
                stats[f"tiles_{entry.split}_boxes"] += len(keptBoxes)
            else:
                stats[f"tiles_{entry.split}_neg"] += 1

    writeYoloDatasetYaml(REPO_ROOT / "configs" / "dataset-heridal-full.yaml", fullDir)
    writeYoloDatasetYaml(REPO_ROOT / "configs" / f"dataset-heridal-tiles-{tileSize}.yaml", tilesDir)
    return dict(stats)


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare official HERIDAL dataset for SAR-VISION.")
    parser.add_argument("--skip-md5", action="store_true", help="Skip ZIP MD5 verification (not recommended).")
    parser.add_argument("--skip-tiles", action="store_true", help="Only build manifest and full-frame links.")
    parser.add_argument(
        "--tiles-only",
        action="store_true",
        help="Reuse existing frozen manifest and only export tiled train/val dataset for --tile-size.",
    )
    parser.add_argument("--val-ratio", type=float, default=0.175)
    parser.add_argument("--tile-size", type=int, default=640)
    parser.add_argument("--tile-overlap", type=float, default=0.20)
    parser.add_argument("--neg-pos-ratio", type=float, default=2.0)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    setGlobalSeed(args.seed)
    paths = loadLocalPaths()
    zipPath = Path(paths["raw_heridal_zip"])
    extractedDir = Path(paths["raw_heridal_dir"])
    fullDir = Path(paths["processed_full_dir"])
    tilesBase = Path(paths["processed_tiles_dir"])
    tilesDir = tilesBase if args.tile_size == 640 else tilesBase.parent / f"heridal-yolo-tiles-{args.tile_size}"
    manifestPath = REPO_ROOT / "configs" / "heridal-splits-manifest.json"

    if args.tiles_only:
        manifest = loadManifest(manifestPath)
        stats = buildOutputs(
            manifest=manifest,
            extractedDir=extractedDir,
            fullDir=fullDir,
            tilesDir=tilesDir,
            tileSize=args.tile_size,
            tileOverlap=args.tile_overlap,
            negToPosRatio=args.neg_pos_ratio,
            seed=args.seed,
        )
        statsOut = REPO_ROOT / "results" / "tables" / f"heridal_export_stats_{args.tile_size}.json"
        statsOut.write_text(json.dumps(stats, indent=2), encoding="utf-8")
        print(f"[OK] Exported tiles ({args.tile_size}px, overlap={args.tile_overlap}) to {tilesDir}")
        print(json.dumps(stats, indent=2))
        return

    if not zipPath.exists():
        raise FileNotFoundError(f"Official HERIDAL zip not found at {zipPath}")

    if not args.skip_md5:
        expectedMd5 = paths["zenodo_sources"]["heridal_voc"]["expected_md5"]
        verifyMd5(zipPath, expectedMd5)

    extractZipIfNeeded(zipPath, extractedDir)
    pairs, skipped = discoverHeridalPairs(extractedDir)
    print(f"[DISCOVER] Found {len(pairs)} images ({len(skipped)} skipped/unclassified).")
    if skipped:
        print("  Sample skipped:", skipped[:5])

    trainRaw: list[SplitEntry] = []
    testRaw: list[SplitEntry] = []
    anomalyLog: list[str] = []

    for imgPath, xmlPath, sourcePart in tqdm(pairs, desc="Hashing & validating HERIDAL"):
        with Image.open(imgPath) as im:
            w, h = im.size
        sha256 = computeFileHash(imgPath, algorithm="sha256")
        numPersons = 0
        annRel = None
        if xmlPath is not None:
            parsed = parseVocXml(xmlPath, actualWidth=w, actualHeight=h)
            numPersons = len(parsed.boxes)
            annRel = str(xmlPath.relative_to(extractedDir)).replace("\\", "/")
            anomalyLog.extend(parsed.invalidBoxes)

        relImg = str(imgPath.relative_to(extractedDir)).replace("\\", "/")
        entry = SplitEntry(
            relativePath=relImg,
            filename=imgPath.name,
            split="test" if sourcePart == "testImages" else "train",
            groupKey=extractFlightGroupKey(imgPath.name),
            sha256=sha256,
            width=w,
            height=h,
            numPersons=numPersons,
            annotationPath=annRel,
            sourcePartition=sourcePart,
        )
        (testRaw if sourcePart == "testImages" else trainRaw).append(entry)

    # Deduplicación exacta por SHA-256 si test y train comparten idéntica imagen de origen
    testHashes = {e.sha256 for e in testRaw}
    dedupTrain = [e for e in trainRaw if e.sha256 not in testHashes]
    removedDupes = len(trainRaw) - len(dedupTrain)
    if removedDupes:
        msg = f"[WARN] Removed {removedDupes} exact SHA-256 duplicates from train that appeared in official test."
        print(msg)
        anomalyLog.append(msg)

    # Eliminar duplicados internos dentro de train preservando orden
    seenTrainHashes: set[str] = set()
    uniqueTrain: list[SplitEntry] = []
    internalDupes = 0
    for e in dedupTrain:
        if e.sha256 in seenTrainHashes:
            internalDupes += 1
            continue
        seenTrainHashes.add(e.sha256)
        uniqueTrain.append(e)
    if internalDupes:
        print(f"[WARN] Removed {internalDupes} internal duplicate images in train.")

    trainFinal, valFinal = assignGroupedTrainVal(uniqueTrain, valRatio=args.val_ratio, seed=args.seed)
    allEntries = sorted(trainFinal + valFinal + testRaw, key=lambda e: (e.split, e.filename))

    manifest = SplitsManifest(
        seed=args.seed,
        valRatioOfTrain=args.val_ratio,
        entries=allEntries,
    )
    collisions = checkSplitLeakage(manifest)
    if collisions:
        raise RuntimeError(f"Leakage detected across splits! Collisions: {collisions}")

    saveManifest(manifest, manifestPath)
    print(f"[OK] Saved zero-leakage manifest to {manifestPath}")
    print(
        f"     train={len(trainFinal)} | val={len(valFinal)} | test={len(testRaw)} "
        f"| anomalies={len(anomalyLog)}"
    )

    anomaliesOut = REPO_ROOT / "results" / "tables" / "heridal_xml_anomalies.json"
    anomaliesOut.parent.mkdir(parents=True, exist_ok=True)
    anomaliesOut.write_text(json.dumps(anomalyLog, indent=2), encoding="utf-8")

    if not args.skip_tiles:
        stats = buildOutputs(
            manifest=manifest,
            extractedDir=extractedDir,
            fullDir=fullDir,
            tilesDir=tilesDir,
            tileSize=args.tile_size,
            tileOverlap=args.tile_overlap,
            negToPosRatio=args.neg_pos_ratio,
            seed=args.seed,
        )
        statsOut = REPO_ROOT / "results" / "tables" / "heridal_export_stats.json"
        statsOut.write_text(json.dumps(stats, indent=2), encoding="utf-8")
        print("[OK] Export stats:", json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
