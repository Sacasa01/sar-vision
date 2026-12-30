"""Unit tests for tiling geometry, seam merging, VOC roundtrip, and strict IoU metrics."""

from __future__ import annotations

import numpy as np
import pytest

from sar_vision.common.schemas import BoundingBox
from sar_vision.data.tiling import (
    buildTileGrid,
    clipBoxesForTile,
    greedyNmmMerge,
    weightedBoxesFusion,
)
from sar_vision.data.voc_parser import boxToYoloLine, yoloLineToBox
from sar_vision.evaluation.metrics import (
    ImageEvalSample,
    bootstrapMetricsCi95,
    evaluateSamples,
    matchImagePredictions,
)


@pytest.mark.unit
@pytest.mark.parametrize("imgW,imgH", [(4000, 3000), (3840, 2160), (1920, 1080), (500, 400)])
@pytest.mark.parametrize("tileSize,overlap", [(512, 0.15), (640, 0.20), (640, 0.25), (1024, 0.35)])
def test_tile_grid_full_canvas_coverage(imgW: int, imgH: int, tileSize: int, overlap: float) -> None:
    """T-UNI-01: Every pixel in the canvas is covered by at least one tile."""
    tiles = buildTileGrid(imgW, imgH, tileSize=tileSize, overlapRatio=overlap)
    assert tiles
    covered = np.zeros((imgH, imgW), dtype=bool)
    expW = min(tileSize, imgW)
    expH = min(tileSize, imgH)
    for t in tiles:
        assert t.width == expW
        assert t.height == expH
        assert 0 <= t.x1 < t.x2 <= imgW
        assert 0 <= t.y1 < t.y2 <= imgH
        covered[t.y1 : t.y2, t.x1 : t.x2] = True
    assert covered.all(), f"Uncovered pixels remain for {imgW}x{imgH} tile={tileSize} overlap={overlap}"


@pytest.mark.unit
def test_seam_boundary_box_merging() -> None:
    """T-UNI-02: Split predictions across a tile seam merge into one clean bounding box."""
    # Persona de 24x32 px cruzando el borde x=640 entre dos teselas solapadas
    partA = BoundingBox(x1=628.0, y1=1000.0, x2=640.0, y2=1032.0)
    partB = BoundingBox(x1=630.0, y1=1001.0, x2=654.0, y2=1031.0)
    farBox = BoundingBox(x1=1500.0, y1=800.0, x2=1524.0, y2=830.0)

    merged = greedyNmmMerge(
        [(partB, 0.82), (partA, 0.65), (farBox, 0.77)],
        matchThreshold=0.50,
        metric="IOS",
    )
    assert len(merged) == 2
    seamBox, seamScore = merged[0]
    assert seamBox.x1 == 628.0 and seamBox.x2 == 654.0
    assert seamBox.y1 == 1000.0 and seamBox.y2 == 1032.0
    assert seamScore == pytest.approx(0.82)


@pytest.mark.unit
def test_weighted_boxes_fusion_averaging_and_consensus() -> None:
    """T-UNI-09: WBF averages overlapping tile coordinates and boosts multi-tile consensus."""
    boxA = BoundingBox(x1=100.0, y1=200.0, x2=160.0, y2=260.0)
    boxB = BoundingBox(x1=106.0, y1=204.0, x2=166.0, y2=264.0)
    soloBox = BoundingBox(x1=900.0, y1=900.0, x2=950.0, y2=950.0)

    fused = weightedBoxesFusion(
        [(boxA, 0.80), (boxB, 0.40), (soloBox, 0.70)],
        matchThreshold=0.50,
        metric="IOS",
        consensusBoost=0.08,
    )
    assert len(fused) == 2
    wbfBox, wbfScore = fused[0]
    # Coordenadas ponderadas: (100*0.8 + 106*0.4) / 1.2 = 102.0 (evita inflar como min/max)
    assert wbfBox.x1 == pytest.approx(102.0, abs=0.05)
    assert wbfBox.x2 == pytest.approx(162.0, abs=0.05)
    assert wbfScore > 0.80 and wbfScore <= 1.0
    # Una detección sin consenso mantiene intacta su puntuación original
    assert fused[1][1] == pytest.approx(0.70)


@pytest.mark.unit
def test_tile_dataset_truncation_filter() -> None:
    """T-UNI-04: Keep boxes with >=35% visible area inside tile and drop tiny edge slivers."""
    tile = buildTileGrid(1000, 1000, tileSize=640, overlapRatio=0.0)[0]  # [0,0,640,640]
    box10pct = BoundingBox(x1=638.0, y1=100.0, x2=658.0, y2=140.0)  # 2/20 = 10%
    box34pct = BoundingBox(x1=633.2, y1=100.0, x2=653.2, y2=140.0)  # 6.8/20 = 34%
    box36pct = BoundingBox(x1=632.8, y1=100.0, x2=652.8, y2=140.0)  # 7.2/20 = 36%
    boxFull = BoundingBox(x1=100.0, y1=100.0, x2=130.0, y2=140.0)  # 100%

    kept = clipBoxesForTile([box10pct, box34pct, box36pct, boxFull], tile, minVisibleRatio=0.35)
    assert len(kept) == 2
    assert kept[0].x2 == pytest.approx(640.0)
    assert kept[1].x1 == pytest.approx(100.0)


@pytest.mark.unit
def test_voc_to_yolo_roundtrip_math() -> None:
    """YOLO normalized conversion roundtrips within 0.01 px."""
    orig = BoundingBox(x1=1842.0, y1=1105.0, x2=1868.0, y2=1139.0)
    line = boxToYoloLine(orig, 4000, 3000)
    clsId, back = yoloLineToBox(line, 4000, 3000)
    assert clsId == 0
    assert back.x1 == pytest.approx(orig.x1, abs=0.01)
    assert back.y1 == pytest.approx(orig.y1, abs=0.01)
    assert back.x2 == pytest.approx(orig.x2, abs=0.01)
    assert back.y2 == pytest.approx(orig.y2, abs=0.01)


@pytest.mark.unit
def test_strict_one_to_one_iou_matching() -> None:
    """T-UNI-03: Duplicate detections yield 1 TP + 1 FP; empty frames yield pure FPs."""
    gt = [BoundingBox(x1=100, y1=100, x2=130, y2=140)]
    preds = [
        (BoundingBox(x1=101, y1=101, x2=131, y2=141), 0.90),
        (BoundingBox(x1=102, y1=100, x2=132, y2=140), 0.70),
    ]
    tpFlags, matchedGt = matchImagePredictions(gt, preds, iouThreshold=0.50)
    assert tpFlags == [True, False]
    assert matchedGt == [True]

    # Imagen vacía con 2 falsas alarmas
    samples = [
        ImageEvalSample(imageId="pos", gtBoxes=gt, preds=preds),
        ImageEvalSample(
            imageId="empty",
            gtBoxes=[],
            preds=[(BoundingBox(x1=500, y1=500, x2=520, y2=520), 0.60)],
        ),
    ]
    metrics = evaluateSamples(samples, confThreshold=0.50, iouThreshold=0.50)
    assert metrics.truePositives == 1
    assert metrics.falsePositives == 2
    assert metrics.falseNegatives == 0
    assert metrics.falsePositivesPerImage == pytest.approx(1.0)
    assert metrics.precision == pytest.approx(1.0 / 3.0)
    assert metrics.recall == pytest.approx(1.0)

    cis = bootstrapMetricsCi95(samples, confThreshold=0.50, numResamples=200, seed=42)
    assert "recall" in cis and 0.0 <= cis["recall"].ciLow <= cis["recall"].ciHigh <= 1.0
