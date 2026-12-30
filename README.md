# SAR-VISION

**An Open-Source Computer Vision Framework for Small-Target Person Detection in Aerial Search and Rescue Operations**

> BSc (Hons) Computer Science Final Dissertation (`U19964`) — Canterbury Christ Church University (CCCU) / MSMK Madrid  
> **Author:** Santiago Castro Salt · **Supervisor:** Victor Deutsch · **Licence:** AGPL-3.0

---

## Overview

In wilderness aerial Search and Rescue (SAR) from 50–120 m altitude, missing persons often occupy only **15–60 px** inside a `4000×3000` drone image. Standard full-frame detectors downsample images to `640×640`, shrinking small targets to fewer than 10 pixels and causing severe miss rates.

**SAR-VISION** combines three complementary layers into a 100% offline, reproducible Python framework designed to run on a consumer field laptop (`NVIDIA RTX 4050`, 6 GB VRAM):

1. **Tiled High-Resolution Detection (`YOLOv11 + SAHI`):** Preserves native pixel detail across overlapping tiles with configurable box fusion (`GreedyNMM` / `WBF`).
2. **Non-Destructive Chromatic Weighting (`HSV` + shadow-invariant `CIE Lab`):** Prioritises candidates matching known clothing colours (without ever discarding non-matching human detections).
3. **Offline Geospatial Projection & Export:** Parses `EXIF / DJI .SRT` telemetry to project detections onto `WGS84` coordinates and export `GPX 1.1` and `GeoJSON` (RFC 7946) for field teams without internet connectivity.

---

## Verified Benchmark Results (`HERIDAL` Official Test Set)

All experiments are evaluated on the untouched official **HERIDAL test split** (`n = 101` native `4000×3000` aerial frames, `337` ground-truth persons, `DOI 10.5281/zenodo.5662351`) after removing 65 exact SHA-256 duplicate frames discovered between official `train` and `test`. Confidence thresholds are tuned strictly on `val`.

| Experiment | Model & Strategy | Precision | Recall (95% CI) | F1 | mAP@50 | Recall (`25–40 px`) | FPS (`RTX 4050`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `exp1a` | `YOLOv11s` COCO Full-Frame 640 | 75.0% | 5.3% `[1.8–9.3]` | 10.0% | 7.0% | 0.0% | 31.10 |
| `exp2a` | `YOLOv11s` COCO + SAHI 640 | 62.7% | 19.0% `[13.4–25.2]` | 29.2% | 24.6% | 13.9% | 1.39 |
| `exp1c` | `YOLOv11s` Fine-Tuned Full-Frame 1280 | 62.4% | 40.9% `[32.5–48.8]` | 49.5% | 34.4% | 8.3% | 23.62 |
| `exp2b` | **`YOLOv11s` Fine-Tuned + SAHI 640** | **76.7%** | **73.3% `[66.7–80.3]`** | **75.0%** | **73.5%** | **58.3%** | **2.50** |

*Active R&D in progress: nadir rotational equivariance training, `960×960` tiling with Weighted Boxes Fusion (`WBF`), `FP16 / TensorRT` acceleration, local Reed-Xiaoli (`RX`) anomaly scoring, and offline 3D DEM projection.*

---

## Repository Structure

```text
├── configs/                 # Frozen zero-leakage split manifests & dataset configs
├── plans/                   # Engineering, testing, poster, dissertation & R&D plans
├── poster/                  # ISO A1 academic poster generator, real figures & exports
├── results/                 # Reproducible JSON benchmark runs, audit tables & figures
├── scripts/                 # CLI pipelines (prepare, audit, train, benchmark, figures)
├── src/sar_vision/          # Core package (data, detection, chromatic, telemetry, evaluation)
└── tests/                   # Data integrity, unit, offline air-gap & GPU test suites
```

---

## Quickstart

```powershell
# 1. Run full test suite (36/36 passing)
pytest -v

# 2. Audit HERIDAL dataset integrity and scale distribution
python scripts/audit-dataset.py

# 3. Run benchmark on official HERIDAL test split
python scripts/run-benchmark.py --help
```

---

## Data & Reproducibility

Raw datasets (`HERIDAL`, `Zenodo 5662351`) and model weights (`.pt`, `.engine`) are excluded from version control via `.gitignore` and stored locally outside cloud sync folders. Every benchmark result in `results/runs/` records exact hyperparameters, random seed (`42`), split hashes, and bootstrap confidence intervals.
