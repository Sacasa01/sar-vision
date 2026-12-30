"""Train YOLOv11 on real HERIDAL tiles (or full-frame) with RTX 4050 safe defaults."""

from __future__ import annotations

import argparse
from pathlib import Path

from sar_vision.common.config import REPO_ROOT, loadLocalPaths, setGlobalSeed


def main() -> None:
    parser = argparse.ArgumentParser(description="Train YOLOv11 on real HERIDAL dataset.")
    parser.add_argument("--data", type=str, default=str(REPO_ROOT / "configs" / "dataset-heridal-tiles-640.yaml"))
    parser.add_argument("--model", type=str, default="yolo11s.pt")
    parser.add_argument("--epochs", type=int, default=40)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--patience", type=int, default=12)
    parser.add_argument("--device", type=str, default="0")
    parser.add_argument("--name", type=str, default="yolo11s-heridal-tiles640")
    parser.add_argument("--project-dir", type=str, default=None)
    parser.add_argument("--preset", choices=("default", "nadir"), default="default")
    parser.add_argument("--flipud", type=float, default=None)
    parser.add_argument("--degrees", type=float, default=None)
    parser.add_argument("--copy-paste", type=float, default=None)
    parser.add_argument("--close-mosaic", type=int, default=10)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    setGlobalSeed(args.seed)
    paths = loadLocalPaths()
    projectDir = Path(args.project_dir) if args.project_dir else Path(paths["local_root"]) / "training-runs"
    projectDir.mkdir(parents=True, exist_ok=True)

    # Preset cenital (P1): activa equivariancia rotacional para fotografía UAV a -90 grados
    flipud = args.flipud if args.flipud is not None else (0.5 if args.preset == "nadir" else 0.0)
    degrees = args.degrees if args.degrees is not None else (180.0 if args.preset == "nadir" else 0.0)
    copyPaste = args.copy_paste if args.copy_paste is not None else (0.15 if args.preset == "nadir" else 0.0)

    from ultralytics import YOLO

    # Desactivar descargas/telemetría innecesaria después de obtener pesos base
    weightsDir = Path(paths["weights_dir"])
    weightsDir.mkdir(parents=True, exist_ok=True)
    modelInput = Path(args.model)
    if not modelInput.exists():
        cand = weightsDir / args.model
        modelInput = cand if cand.exists() else Path(args.model)

    model = YOLO(str(modelInput))
    results = model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        workers=args.workers,
        patience=args.patience,
        device=args.device,
        project=str(projectDir),
        name=args.name,
        seed=args.seed,
        amp=True,
        cos_lr=True,
        flipud=flipud,
        degrees=degrees,
        copy_paste=copyPaste,
        close_mosaic=args.close_mosaic,
        deterministic=True,
        exist_ok=True,
    )
    print(f"[OK] Training finished. Best weights: {projectDir / args.name / 'weights' / 'best.pt'}")
    print(results)


if __name__ == "__main__":
    main()
