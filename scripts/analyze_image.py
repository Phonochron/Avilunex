"""Analyze a still image using the frozen Phase 3 detector."""

import argparse
import json
from pathlib import Path

import numpy as np

from avilunex.analytics.engine import Engine
from avilunex.analytics.schemas import Settings
from avilunex.inference.detector import Detector
from avilunex.training.config import ROOT


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument(
        "--config",
        type=Path,
        default=ROOT / "configs/analytics/default.yaml",
        help="Analytics settings only; model settings come from the frozen selection.",
    )
    parser.add_argument("--visualize", action="store_true")
    parser.add_argument("--raw-density", action="store_true")
    args = parser.parse_args()
    try:
        if not args.image.is_file():
            raise FileNotFoundError(f"Input image does not exist: {args.image}")
        if args.output_dir.exists() and any(args.output_dir.iterdir()):
            raise ValueError("Output directory must be empty")
        engine = Engine(Detector(args.device), Settings.load(args.config))
        result, raw, visuals = engine.analyze(args.image, args.visualize)
        args.output_dir.mkdir(parents=True, exist_ok=True)
        for filename, image in visuals.items():
            with (args.output_dir / filename).open("xb") as file:
                image.save(file, format="JPEG", quality=92)
            result["artifacts"][filename.removesuffix(".jpg")] = filename
        if args.raw_density:
            with (args.output_dir / "density.npy").open("xb") as file:
                np.save(file, raw, allow_pickle=False)
            result["artifacts"]["raw_density"] = "density.npy"
        with (args.output_dir / "analysis.json").open("x", encoding="utf-8") as file:
            file.write(json.dumps(result, indent=2, allow_nan=False) + "\n")
        print(f"Visible chicken count: {result['counting']['visible_count']}")
    except Exception as error:  # noqa: BLE001 - CLI boundary reports explicit input/runtime errors.
        parser.exit(1, f"Analysis failed: {error}\n")


if __name__ == "__main__":
    main()
