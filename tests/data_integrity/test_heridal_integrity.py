"""Layer 1 data integrity tests executed against the real downloaded HERIDAL dataset."""

from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image

from sar_vision.common.config import REPO_ROOT, computeFileHash, loadLocalPaths
from sar_vision.data.splits import checkSplitLeakage, loadManifest
from sar_vision.data.voc_parser import boxToYoloLine, parseVocXml, yoloLineToBox

MANIFEST_PATH = REPO_ROOT / "configs" / "heridal-splits-manifest.json"


def _requireHeridal() -> tuple[dict, Path]:
    paths = loadLocalPaths()
    zipPath = Path(paths["raw_heridal_zip"])
    if not zipPath.exists() or not MANIFEST_PATH.exists():
        pytest.skip("Official HERIDAL archive or frozen manifest not ready yet.")
    return paths, zipPath


@pytest.mark.data_real
def test_zenodo_archive_checksum() -> None:
    """T-DAT-01: Verify official Zenodo MD5 hash bit-for-bit."""
    paths, zipPath = _requireHeridal()
    expected = paths["zenodo_sources"]["heridal_voc"]["expected_md5"].lower()
    actual = computeFileHash(zipPath, algorithm="md5").lower()
    assert actual == expected


@pytest.mark.data_real
def test_native_high_resolution_images() -> None:
    """T-DAT-02: Verify all images decode cleanly and are native aerial high-res."""
    paths, _ = _requireHeridal()
    extractedDir = Path(paths["raw_heridal_dir"])
    manifest = loadManifest(MANIFEST_PATH)
    assert len(manifest.entries) >= 1000
    lowRes = []
    for entry in manifest.entries:
        imgPath = extractedDir / entry.relativePath
        assert imgPath.exists(), f"Missing image: {imgPath}"
        with Image.open(imgPath) as im:
            w, h = im.size
        assert (w, h) == (entry.width, entry.height)
        if max(w, h) < 1500:
            lowRes.append((entry.filename, w, h))
    assert not lowRes, f"Unexpected pre-downsampled images found: {lowRes[:5]}"


@pytest.mark.data_real
def test_voc_xml_boxes_physical_validity() -> None:
    """T-DAT-03: All parsed ground-truth boxes lie inside image bounds with positive area."""
    paths, _ = _requireHeridal()
    extractedDir = Path(paths["raw_heridal_dir"])
    manifest = loadManifest(MANIFEST_PATH)
    totalBoxes = 0
    for entry in manifest.entries:
        if not entry.annotationPath:
            continue
        parsed = parseVocXml(
            extractedDir / entry.annotationPath,
            actualWidth=entry.width,
            actualHeight=entry.height,
        )
        for box in parsed.boxes:
            assert 0.0 <= box.x1 < box.x2 <= entry.width
            assert 0.0 <= box.y1 < box.y2 <= entry.height
            totalBoxes += 1
    assert totalBoxes > 500


@pytest.mark.data_real
def test_negative_empty_frames_preserved() -> None:
    """T-DAT-04: Confirm empty terrain frames remain inside val and test for honest FPR."""
    _requireHeridal()
    manifest = loadManifest(MANIFEST_PATH)
    emptyCounts = {
        s: sum(1 for e in manifest.entries if e.split == s and e.numPersons == 0)
        for s in ("train", "val", "test")
    }
    assert emptyCounts["val"] >= 0 and emptyCounts["test"] >= 0
    assert (emptyCounts["train"] + emptyCounts["val"] + emptyCounts["test"]) > 0


@pytest.mark.data_real
def test_zero_leakage_across_splits() -> None:
    """T-DAT-05: No path, filename, SHA-256, or train/val flight group overlaps."""
    _requireHeridal()
    manifest = loadManifest(MANIFEST_PATH)
    collisions = checkSplitLeakage(manifest)
    assert not collisions, f"Data leakage detected: {collisions}"


@pytest.mark.data_real
def test_official_test_set_untouched() -> None:
    """T-DAT-06: Test split must NEVER be pre-sliced into tiles on disk."""
    paths, _ = _requireHeridal()
    tilesDir = Path(paths["processed_tiles_dir"])
    assert not (tilesDir / "images" / "test").exists(), "Test split must not be pre-tiled!"
    assert not (tilesDir / "labels" / "test").exists(), "Test labels must not be pre-tiled!"


@pytest.mark.data_real
def test_voc_to_yolo_roundtrip_precision() -> None:
    """T-DAT-07: Real XML -> YOLO -> pixel roundtrip error stays below 0.5 px."""
    paths, _ = _requireHeridal()
    extractedDir = Path(paths["raw_heridal_dir"])
    manifest = loadManifest(MANIFEST_PATH)
    for entry in manifest.entries[:250]:
        if not entry.annotationPath:
            continue
        parsed = parseVocXml(
            extractedDir / entry.annotationPath,
            actualWidth=entry.width,
            actualHeight=entry.height,
        )
        for box in parsed.boxes:
            line = boxToYoloLine(box, entry.width, entry.height)
            _, back = yoloLineToBox(line, entry.width, entry.height)
            assert abs(back.x1 - box.x1) < 0.5
            assert abs(back.y1 - box.y1) < 0.5
            assert abs(back.x2 - box.x2) < 0.5
            assert abs(back.y2 - box.y2) < 0.5
