"""Train a Phase 3 capacity candidate using the frozen baseline recipe."""

import argparse

from avilunex.training.baseline import run_training
from avilunex.training.config import ROOT


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    run_training(
        smoke=args.smoke,
        config_path=ROOT / "configs/experiments/yolo11s_640.yaml",
    )


if __name__ == "__main__":
    main()
