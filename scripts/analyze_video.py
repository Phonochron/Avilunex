"""Analyze a local video with the frozen poultry detector."""

import argparse
from dataclasses import replace
from pathlib import Path

from avilunex.analytics.engine import Engine
from avilunex.analytics.schemas import Settings
from avilunex.inference.detector import Detector
from avilunex.training.config import ROOT
from avilunex.video.engine import VideoEngine
from avilunex.video.schemas import PRESETS, VideoSettings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    sampling = parser.add_mutually_exclusive_group()
    sampling.add_argument("--analysis-fps", type=float)
    sampling.add_argument("--preset", choices=PRESETS)
    parser.add_argument("--export", choices=("none", "sampled"), default="none")
    parser.add_argument("--overlay", choices=("none", "boxes", "grid", "density"))
    parser.add_argument("--max-frames", type=int)
    parser.add_argument("--max-seconds", type=float)
    parser.add_argument("--fallback-fps", type=float)
    parser.add_argument("--config", type=Path, default=ROOT / "configs/video/default.yaml")
    parser.add_argument(
        "--analytics-config", type=Path, default=ROOT / "configs/analytics/default.yaml"
    )
    args = parser.parse_args()
    try:
        if not args.video.is_file():
            raise FileNotFoundError("Input video does not exist")
        if args.output_dir.exists():
            raise FileExistsError("Output directory already exists")
        if args.overlay and args.export == "none":
            raise ValueError("--overlay requires --export sampled")
        config = VideoSettings.load(args.config)
        if args.preset:
            config = replace(config, analysis_fps=PRESETS[args.preset])
        if args.analysis_fps is not None:
            config = replace(config, analysis_fps=args.analysis_fps)
        if args.overlay:
            config = replace(config, overlay=args.overlay)
        engine = VideoEngine(
            Engine(Detector(args.device), Settings.load(args.analytics_config)), config
        )
        report = engine.analyze(
            args.video,
            args.output_dir,
            export=args.export == "sampled",
            max_frames=args.max_frames,
            max_seconds=args.max_seconds,
            fallback_fps=args.fallback_fps,
            progress=lambda count, timestamp, rate: print(
                f"{timestamp:.2f}s source | {count} analyzed | {rate:.2f} analyzed/s", flush=True
            ),
        )
    except (Exception, KeyboardInterrupt) as error:  # noqa: BLE001 - CLI boundary.
        parser.exit(1, f"Video analysis failed: {error}\n")
    print(
        f"{report['status']}: {report['analyzed_frames']} analyzed / {report['decoded_frames']} decoded"
    )
    if report["status"] != "OK":
        parser.exit(1, "\n".join(report["warnings"]) + "\n")


if __name__ == "__main__":
    main()
