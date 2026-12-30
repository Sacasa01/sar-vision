"""Generate publication-grade 300 DPI poster figures from REAL benchmark JSON outputs."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import ConnectionPatch, Rectangle

from sar_vision.common.config import REPO_ROOT, loadLocalPaths
from sar_vision.common.schemas import BoundingBox
from sar_vision.data.splits import loadManifest
from sar_vision.data.tiling import computeBoxIoU
from sar_vision.data.voc_parser import parseVocXml


def buildComparisonBarChart(records: list[dict], outPath: Path) -> None:
    """Create Figure 1 grouped bar chart with real 95% bootstrap CI error bars."""
    fig, ax = plt.subplots(figsize=(9.90, 4.30), dpi=300)
    fig.patch.set_facecolor("white")

    metrics = [("precision", "Precision"), ("recall", "Recall"), ("f1Score", "F1-Score"), ("map50", "mAP@50")]
    palette = ["#94A3B8", "#162A4C", "#D95D24", "#0F766E"]
    nModels = len(records)
    x = np.arange(len(metrics))
    width = 0.72 / max(1, nModels)

    for idx, rec in enumerate(records):
        offset = (idx - (nModels - 1) / 2.0) * width
        vals = [100.0 * rec[k] for k, _ in metrics]
        ciMap = rec.get("bootstrapCi95", {})
        yerrLow = []
        yerrHigh = []
        hasErr = False
        for k, _ in metrics:
            if k in ciMap:
                hasErr = True
                yerrLow.append(max(0.0, vals[len(yerrLow)] - 100.0 * ciMap[k]["ciLow"]))
                yerrHigh.append(max(0.0, 100.0 * ciMap[k]["ciHigh"] - vals[len(yerrHigh)]))
            else:
                yerrLow.append(0.0)
                yerrHigh.append(0.0)

        label = rec.get("label", rec["experimentName"])
        bars = ax.bar(
            x + offset,
            vals,
            width=width * 0.90,
            color=palette[idx % len(palette)],
            label=label,
            zorder=3,
        )
        # Dibujar barras de error solo donde exista IC 95% real (evita marcas planas en mAP@50)
        if hasErr:
            for j, (k, _) in enumerate(metrics):
                if k in ciMap:
                    ax.errorbar(
                        x[j] + offset,
                        vals[j],
                        yerr=[[yerrLow[j]], [yerrHigh[j]]],
                        fmt="none",
                        ecolor="#334155",
                        elinewidth=1.2,
                        capsize=3.5,
                        zorder=4,
                    )
        for j, bar in enumerate(bars):
            top = bar.get_height() + (yerrHigh[j] if (hasErr and metrics[j][0] in ciMap) else 0.0)
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                top + 1.8,
                f"{bar.get_height():.1f}%",
                ha="center",
                va="bottom",
                fontsize=12.5 if nModels >= 3 else 14.5,
                fontweight="bold",
                color="#1E293B",
            )

    ax.set_xticks(x)
    ax.set_xticklabels([lbl for _, lbl in metrics], fontsize=17, fontweight="bold", color="#162A4C")
    ax.set_ylabel("Score (%)", fontsize=17, fontweight="bold", color="#162A4C")
    ax.set_ylim(0, 114)
    ax.tick_params(axis="y", labelsize=15, colors="#334155")
    ax.grid(axis="y", linestyle="--", linewidth=0.8, alpha=0.4, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, 1.15),
        ncol=min(3, nModels),
        frameon=False,
        fontsize=12.5,
    )

    outPath.parent.mkdir(parents=True, exist_ok=True)
    plt.subplots_adjust(left=0.095, right=0.985, top=0.85, bottom=0.12)
    fig.savefig(outPath, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"[OK] Real Figure 1 saved to {outPath}")


def buildSideBySideRealCrop(
    ffPredsJson: Path,
    sahiPredsJson: Path,
    outPath: Path,
    confThreshold: float = 0.25,
) -> Path | None:
    """Pick a real HERIDAL test image where Full-Frame misses a GT person and SAHI hits it."""
    paths = loadLocalPaths()
    extractedDir = Path(paths["raw_heridal_dir"])
    manifest = loadManifest(REPO_ROOT / "configs" / "heridal-splits-manifest.json")
    ffPreds = json.loads(ffPredsJson.read_text(encoding="utf-8"))
    sahiPreds = json.loads(sahiPredsJson.read_text(encoding="utf-8"))

    bestCase = None
    bestScore = -1.0

    for entry in manifest.entries:
        if entry.split != "test" or not entry.annotationPath or entry.numPersons == 0:
            continue
        parsed = parseVocXml(
            extractedDir / entry.annotationPath,
            actualWidth=entry.width,
            actualHeight=entry.height,
        )
        ffList = [p for p in ffPreds.get(entry.filename, []) if p["conf"] >= confThreshold]
        shList = [p for p in sahiPreds.get(entry.filename, []) if p["conf"] >= confThreshold]

        for gt in parsed.boxes:
            ffHit = any(computeBoxIoU(BoundingBox(x1=p["bbox"][0], y1=p["bbox"][1], x2=p["bbox"][2], y2=p["bbox"][3]), gt) >= 0.5 for p in ffList)
            if ffHit:
                continue
            matchingSh = [
                p
                for p in shList
                if computeBoxIoU(BoundingBox(x1=p["bbox"][0], y1=p["bbox"][1], x2=p["bbox"][2], y2=p["bbox"][3]), gt) >= 0.5
            ]
            if not matchingSh:
                continue
            bestSh = max(matchingSh, key=lambda p: p["conf"])
            # Priorizar personas pequeñas (15-40 px) con alta confianza SAHI
            sizeBonus = 1.0 if 15.0 <= gt.scalePx <= 45.0 else 0.4
            rank = bestSh["conf"] * sizeBonus
            if rank > bestScore:
                bestScore = rank
                bestCase = (entry, gt, bestSh)

    if bestCase is None:
        print("[WARN] No exact FF-miss / SAHI-hit case found at this threshold.")
        return None

    entry, gt, shDet = bestCase
    imgPath = extractedDir / entry.relativePath
    imgRgb = cv2.cvtColor(cv2.imread(str(imgPath)), cv2.COLOR_BGR2RGB)
    h, w = imgRgb.shape[:2]

    # Ventana de contexto 960x720 centrada en la víctima real
    cx, cy = gt.center
    winW, winH = min(w, 960), min(h, 720)
    wx1 = int(max(0, min(w - winW, cx - winW / 2)))
    wy1 = int(max(0, min(h - winH, cy - winH / 2)))
    crop = imgRgb[wy1 : wy1 + winH, wx1 : wx1 + winW]

    # Simular degradación real 4000->1280 del baseline FT FF-1280
    small = cv2.resize(imgRgb, (1280, round(1280 * h / w)), interpolation=cv2.INTER_AREA)
    degradedFull = cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)
    cropDeg = degradedFull[wy1 : wy1 + winH, wx1 : wx1 + winW]

    fig, (axL, axR) = plt.subplots(1, 2, figsize=(9.90, 4.09), dpi=300)
    fig.patch.set_facecolor("white")

    axL.imshow(cropDeg)
    axL.set_title("Full-Frame 1280 Downsample (FT)", fontsize=14.2, fontweight="bold", color="#162A4C", pad=7)
    axL.text(
        0.04, 0.06, "MISSED (0 detections)",
        transform=axL.transAxes, color="white", fontsize=12.5, fontweight="bold",
        bbox={"facecolor": "#B91C1C", "edgecolor": "none", "boxstyle": "round,pad=0.35"},
    )
    axL.set_xticks([])
    axL.set_yticks([])

    axR.imshow(crop)
    axR.set_title("SAHI 640×640 Tiled Slicing", fontsize=15, fontweight="bold", color="#162A4C", pad=7)
    bx1, by1, bx2, by2 = shDet["bbox"]
    rect = Rectangle(
        (bx1 - wx1, by1 - wy1), bx2 - bx1, by2 - by1,
        linewidth=2.4, edgecolor="#D95D24", facecolor="none",
    )
    axR.add_patch(rect)
    axR.text(
        bx1 - wx1, max(18, by1 - wy1 - 10),
        f"Person {shDet['conf']:.2f}",
        color="white", fontsize=10.5, fontweight="bold",
        bbox={"facecolor": "#D95D24", "edgecolor": "none", "boxstyle": "round,pad=0.2"},
    )

    # Lupa real 4x en esquina inferior izquierda del panel derecho
    padL = 22
    lx1 = int(max(0, cx - padL))
    ly1 = int(max(0, cy - padL))
    lx2 = int(min(w, cx + padL))
    ly2 = int(min(h, cy + padL))
    loupe = imgRgb[ly1:ly2, lx1:lx2]
    inset = axR.inset_axes([0.03, 0.05, 0.30, 0.38])
    inset.imshow(loupe)
    inset.set_xticks([])
    inset.set_yticks([])
    for sp in inset.spines.values():
        sp.set_edgecolor("#D95D24")
        sp.set_linewidth(2.0)
    inset.text(
        0.5, 1.04, f"4× Zoom ({gt.scalePx:.0f} px)",
        transform=inset.transAxes, ha="center", va="bottom",
        fontsize=9.5, fontweight="bold", color="white",
        bbox={"facecolor": "#D95D24", "edgecolor": "none", "boxstyle": "round,pad=0.22"},
    )

    con = ConnectionPatch(
        xyA=(bx1 - wx1, by2 - wy1), coordsA=axR.transData,
        xyB=(1.0, 0.9), coordsB=inset.transAxes,
        color="#D95D24", linewidth=1.3, linestyle="--",
    )
    axR.add_artist(con)
    axR.set_xticks([])
    axR.set_yticks([])

    fig.text(
        0.5, 0.015,
        f"Real HERIDAL test image: {entry.filename} (Božić-Štulić et al., 2019, CC BY 3.0)",
        ha="center", va="bottom", fontsize=10.5, color="#475569", fontweight="bold",
    )
    plt.subplots_adjust(left=0.01, right=0.99, top=0.90, bottom=0.075, wspace=0.04)
    outPath.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(outPath, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"[OK] Real Figure 2 saved to {outPath} (source={entry.filename}, scale={gt.scalePx:.1f}px)")
    return outPath


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate real 300 DPI poster figures.")
    parser.add_argument("--runs", nargs="+", required=True, help="JSON run files with optional ':Label'.")
    parser.add_argument("--fig1-out", type=str, default=str(REPO_ROOT / "poster" / "assets" / "fig1_benchmark_real.png"))
    parser.add_argument("--ff-preds", type=str, default=None)
    parser.add_argument("--sahi-preds", type=str, default=None)
    parser.add_argument("--fig2-out", type=str, default=str(REPO_ROOT / "poster" / "assets" / "fig2_sahi_comparison_real.png"))
    parser.add_argument("--conf", type=float, default=0.25)
    args = parser.parse_args()

    loaded = []
    for item in args.runs:
        if ":" in item and not Path(item).exists():
            pStr, label = item.rsplit(":", 1)
        else:
            pStr, label = item, None
        rec = json.loads(Path(pStr).read_text(encoding="utf-8"))
        if label:
            rec["label"] = label
        loaded.append(rec)

    buildComparisonBarChart(loaded, Path(args.fig1_out))
    if args.ff_preds and args.sahi_preds:
        buildSideBySideRealCrop(Path(args.ff_preds), Path(args.sahi_preds), Path(args.fig2_out), confThreshold=args.conf)


if __name__ == "__main__":
    main()
