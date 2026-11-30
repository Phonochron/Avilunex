"""Write the frozen baseline audit to the Phase 3 report directory."""

import json
from argparse import ArgumentParser
from pathlib import Path

from avilunex.evaluation.error_analysis import audit
from avilunex.training.config import ROOT


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    target = ROOT / "reports/benchmarking/baseline_error_analysis.json"
    if target.exists():
        parser.error(f"Audit already exists: {target}")
    report = audit(args.run.resolve())
    with target.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(report, indent=2) + "\n")
    print(target)


if __name__ == "__main__":
    main()
