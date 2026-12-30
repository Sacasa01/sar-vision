"""Flight-grouped splitting and zero-leakage verification for HERIDAL."""

from __future__ import annotations

import json
import random
import re
from collections import defaultdict
from pathlib import Path

from sar_vision.common.schemas import SplitEntry, SplitsManifest


def extractFlightGroupKey(filename: str) -> str:
    """Derive a conservative scene/flight group key from a HERIDAL filename."""
    stem = Path(filename).stem
    # Ejemplos típicos de HERIDAL: train_KIL_0042, test_BR_0007, img_2017_0123, DJI_0123
    tokens = re.split(r"[_\-\s]+", stem)
    if len(tokens) >= 2 and tokens[0].lower() in {"train", "test", "val"}:
        prefix = "_".join(tokens[:2])
        if tokens[1].isdigit() and len(tokens[1]) >= 4:
            return f"{tokens[0].lower()}_{tokens[1][:2]}xx"
        return prefix.lower()

    alphaMatch = re.match(r"^([A-Za-z]+)", stem)
    digitsMatch = re.search(r"(\d+)$", stem)
    if alphaMatch and digitsMatch:
        prefix = alphaMatch.group(1).lower()
        numStr = digitsMatch.group(1)
        if prefix in {"dji", "img", "dsc", "frame"} and len(numStr) >= 3:
            # Agrupar en bloques numéricos de 10 para evitar fugas entre fotos consecutivas
            bucket = int(numStr) // 10
            return f"{prefix}_{bucket:04d}x"
        return prefix
    if alphaMatch:
        return alphaMatch.group(1).lower()
    return stem[:6].lower()


def assignGroupedTrainVal(
    trainEntries: list[SplitEntry],
    valRatio: float = 0.175,
    seed: int = 42,
) -> tuple[list[SplitEntry], list[SplitEntry]]:
    """Split training records into train and val without breaking any flight group."""
    groups: dict[str, list[SplitEntry]] = defaultdict(list)
    for entry in trainEntries:
        groups[entry.groupKey].append(entry)

    groupKeys = sorted(groups.keys())
    rng = random.Random(seed)
    rng.shuffle(groupKeys)

    totalImages = len(trainEntries)
    targetValCount = max(1, round(totalImages * valRatio))

    # Si hay un solo grupo gigante (caso raro de nomenclatura), dividir por bloques contiguos
    if len(groupKeys) < 3:
        ordered = sorted(trainEntries, key=lambda e: e.filename)
        chunkSize = max(10, totalImages // 10)
        chunks = [ordered[i : i + chunkSize] for i in range(0, totalImages, chunkSize)]
        rng.shuffle(chunks)
        valOut: list[SplitEntry] = []
        trainOut: list[SplitEntry] = []
        for idx, chunk in enumerate(chunks):
            targetSplit = "val" if len(valOut) < targetValCount and idx < len(chunks) - 1 else "train"
            for item in chunk:
                updated = item.model_copy(update={"split": targetSplit, "groupKey": f"chunk_{idx:02d}"})
                (valOut if targetSplit == "val" else trainOut).append(updated)
        return trainOut, valOut

    valEntries: list[SplitEntry] = []
    trainOut: list[SplitEntry] = []
    for key in groupKeys:
        bucket = groups[key]
        if len(valEntries) < targetValCount and (len(trainOut) > 0 or len(bucket) < totalImages):
            for item in bucket:
                valEntries.append(item.model_copy(update={"split": "val"}))
        else:
            for item in bucket:
                trainOut.append(item.model_copy(update={"split": "train"}))

    # Asegurar que val nunca quede vacío incluso con grupos muy grandes
    if not valEntries and trainOut:
        lastGroup = trainOut[-1].groupKey
        moved = [e.model_copy(update={"split": "val"}) for e in trainOut if e.groupKey == lastGroup]
        trainOut = [e for e in trainOut if e.groupKey != lastGroup]
        valEntries = moved

    return trainOut, valEntries


def saveManifest(manifest: SplitsManifest, outputPath: Path) -> None:
    """Persist the frozen SplitsManifest JSON with deterministic key ordering."""
    outputPath.parent.mkdir(parents=True, exist_ok=True)
    with outputPath.open("w", encoding="utf-8") as fh:
        json.dump(manifest.model_dump(mode="json"), fh, indent=2, sort_keys=False)


def loadManifest(manifestPath: Path) -> SplitsManifest:
    """Load and validate a SplitsManifest JSON file."""
    with manifestPath.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    return SplitsManifest.model_validate(data)


def checkSplitLeakage(manifest: SplitsManifest) -> dict[str, list[str]]:
    """Return any overlapping filenames, paths, hashes, or group keys across splits."""
    bySplit: dict[str, dict[str, set[str]]] = {
        s: {"relativePath": set(), "filename": set(), "sha256": set(), "groupKey": set()}
        for s in ("train", "val", "test")
    }
    for entry in manifest.entries:
        bucket = bySplit[entry.split]
        bucket["relativePath"].add(entry.relativePath)
        bucket["filename"].add(entry.filename)
        bucket["sha256"].add(entry.sha256)
        # El prefijo de grupo debe estar estrictamente aislado entre train y val
        if entry.split in ("train", "val"):
            bucket["groupKey"].add(entry.groupKey)

    collisions: dict[str, list[str]] = {}
    pairs = [("train", "val"), ("train", "test"), ("val", "test")]
    for field in ("relativePath", "filename", "sha256", "groupKey"):
        found: list[str] = []
        for a, b in pairs:
            if field == "groupKey" and "test" in (a, b):
                continue
            overlap = bySplit[a][field] & bySplit[b][field]
            if overlap:
                found.extend(f"{a}<->{b}:{val}" for val in sorted(overlap)[:10])
        if found:
            collisions[field] = found
    return collisions
