"""Verify an approved ONNX artifact and start a CPU inference session."""

import argparse
import json
from pathlib import Path

from avilunex.inference.backend import create_detector


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(create_detector("onnx", "cpu", args.model).metadata, indent=2))


if __name__ == "__main__":
    main()
