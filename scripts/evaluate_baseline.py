"""Evaluate a completed YOLO11n validation run."""

import argparse
from pathlib import Path

from avilunex.evaluation.baseline import evaluate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    evaluate(parser.parse_args().run)


if __name__ == "__main__":
    main()
