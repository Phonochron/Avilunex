"""Train the GPU baseline or run its one-epoch smoke test."""

import argparse
from pathlib import Path

from avilunex.training.baseline import run_training


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--resume", type=Path)
    parser.add_argument("--evaluate", action="store_true")
    args = parser.parse_args()
    if args.smoke and args.evaluate:
        parser.error("--evaluate requires a full baseline")
    run = run_training(args.smoke, args.resume)
    if args.evaluate:
        from avilunex.evaluation.baseline import evaluate

        evaluate(run)


if __name__ == "__main__":
    main()
