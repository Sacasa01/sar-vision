"""Generate an honest, reproducible audit report and scale plot for HERIDAL."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sar_vision.common.config import REPO_ROOT, loadLocalPaths
from sar_vision.data.splits import checkSplitLeakage, loadManifest
from sar_vision.data.voc_parser import classifyScaleBucket, parseVocXml


def main() -> None:
    paths = loadLocalPaths()
    extractedDir = Path(paths["raw_heridal_dir"])
    manifestPath = REPO_ROOT / "configs" / "heridal-splits-manifest.json"
    manifest = loadManifest(manifestPath)
    collisions = checkSplitLeakage(manifest)

    rows: list[dict] = []
    splitStats: dict[str, Counter] = {s: Counter() for s in ("train", "val", "test")}
    resCounter: Counter[str] = Counter()

    for entry in manifest.entries:
        st = splitStats[entry.split]
        st["images"] += 1
        resCounter[f"{entry.width}x{entry.height}"] += 1
        if entry.numPersons == 0:
            st["empty_images"] += 1
        else:
            st["positive_images"] += 1

        if entry.annotationPath:
            parsed = parseVocXml(
                extractedDir / entry.annotationPath,
                actualWidth=entry.width,
                actualHeight=entry.height,
            )
            for box in parsed.boxes:
                scale = box.scalePx
                bucket = classifyScaleBucket(scale)
                st["boxes"] += 1
                st[f"bucket_{bucket}"] += 1
                rows.append(
                    {
                        "split": entry.split,
                        "filename": entry.filename,
                        "width": box.width,
                        "height": box.height,
                        "area_px2": box.area,
                        "scale_px": scale,
                        "bucket": bucket,
                        "rel_size_pct_of_frame": 100.0 * box.area / (entry.width * entry.height),
                    }
                )

    tablesDir = REPO_ROOT / "results" / "tables"
    figuresDir = REPO_ROOT / "results" / "figures"
    tablesDir.mkdir(parents=True, exist_ok=True)
    figuresDir.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(rows)
    csvPath = tablesDir / "heridal_box_scales.csv"
    df.to_csv(csvPath, index=False)

    # Generar gráfico limpio de distribución de escalas (300 DPI)
    buckets = ["<15px", "15-25px", "25-40px", ">40px"]
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.4), dpi=300)
    fig.patch.set_facecolor("white")

    # Panel izquierdo: histograma de tamaño característico sqrt(w*h)
    ax0 = axes[0]
    scales = df["scale_px"].to_numpy()
    p50, p90 = float(np.percentile(scales, 50)), float(np.percentile(scales, 90))
    ax0.hist(np.clip(scales, 0, 120), bins=30, color="#162A4C", edgecolor="white", alpha=0.92)
    ax0.axvline(40, color="#D95D24", linestyle="--", linewidth=1.8, label="40 px small-target boundary")
    ax0.axvline(p50, color="#0F766E", linestyle=":", linewidth=1.8, label=f"Median: {p50:.1f} px")
    ax0.set_title("Target scale distribution (clipped at 120 px)", fontsize=12, fontweight="bold", color="#162A4C")
    ax0.set_xlabel("Characteristic size sqrt(w × h) [pixels]", fontsize=10.5)
    ax0.set_ylabel("Number of annotated persons", fontsize=10.5)
    ax0.legend(frameon=False, fontsize=9)
    ax0.spines["top"].set_visible(False)
    ax0.spines["right"].set_visible(False)
    ax0.grid(axis="y", linestyle="--", alpha=0.35)

    # Panel derecho: porcentaje por bucket en train / val / test
    ax1 = axes[1]
    x = np.arange(len(buckets))
    barW = 0.25
    colors = {"train": "#162A4C", "val": "#0F766E", "test": "#D95D24"}
    for idx, split in enumerate(("train", "val", "test")):
        sub = df[df["split"] == split]
        pcts = [100.0 * (sub["bucket"] == b).sum() / max(1, len(sub)) for b in buckets]
        ax1.bar(x + (idx - 1) * barW, pcts, width=barW, label=split.capitalize(), color=colors[split])
    ax1.set_xticks(x)
    ax1.set_xticklabels(buckets, fontsize=10)
    ax1.set_title("Scale bucket share across frozen splits", fontsize=12, fontweight="bold", color="#162A4C")
    ax1.set_ylabel("Share of ground-truth boxes (%)", fontsize=10.5)
    ax1.legend(frameon=False, fontsize=9.5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)

    plt.tight_layout()
    figPath = figuresDir / "fig_00_heridal_scale_distribution.png"
    fig.savefig(figPath, dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Informe Markdown transparente
    anomaliesPath = tablesDir / "heridal_xml_anomalies.json"
    anomalies = json.loads(anomaliesPath.read_text(encoding="utf-8")) if anomaliesPath.exists() else []

    mdLines = [
        "# Auditoría real del dataset HERIDAL (`10.5281/zenodo.5662351`)",
        "",
        f"- **Total de imágenes verificadas:** `{len(manifest.entries)}`",
        f"- **Total de personas anotadas válidas:** `{len(df)}`",
        f"- **Fugas entre splits detectadas:** `{collisions or 'Ninguna (0)'}`",
        f"- **Anomalías XML / duplicados registrados:** `{len(anomalies)}`",
        f"- **Mediana de tamaño humano (`sqrt(w*h)`):** `{p50:.1f} px` (P90: `{p90:.1f} px`)",
        f"- **Porcentaje de objetivos `<= 40 px`:** `{100.0 * (df['scale_px'] <= 40.0).mean():.1f}%`",
        "",
        "## Resumen por partición congelada",
        "",
        "| Split | Imágenes | Con persona | Vacías (FPR real) | Cajas GT | `<15px` | `15-25px` | `25-40px` | `>40px` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for split in ("train", "val", "test"):
        st = splitStats[split]
        mdLines.append(
            f"| `{split}` | {st['images']} | {st['positive_images']} | {st['empty_images']} "
            f"| {st['boxes']} | {st['bucket_<15px']} | {st['bucket_15-25px']} "
            f"| {st['bucket_25-40px']} | {st['bucket_>40px']} |"
        )

    mdLines.extend(["", "## Resoluciones nativas encontradas (top 10)", ""])
    for res, count in resCounter.most_common(10):
        mdLines.append(f"- `{res}`: {count} imágenes")

    reportPath = tablesDir / "dataset_audit_report.md"
    reportPath.write_text("\n".join(mdLines), encoding="utf-8")
    print(f"[OK] Audit report written to {reportPath}")
    print(f"[OK] Scale figure written to {figPath}")


if __name__ == "__main__":
    main()
