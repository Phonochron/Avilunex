"""Export the published benchmark payload with reproducible source provenance."""

import argparse
import json
import subprocess
from pathlib import Path

from avilunex.api.routes.models import benchmarks
from avilunex.repository import ROOT

SOURCE = "c5b3ec69a34819483af615c7b026c2b27dfefad1"
TARGET = ROOT / "frontend/src/lib/evidence/snapshot.json"


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    paths = [
        path
        for path in git("ls-tree", "-r", "--name-only", SOURCE, "reports").splitlines()
        if Path(path).suffix in {".csv", ".json"}
        and path.startswith(
            (
                "reports/baseline/",
                "reports/benchmarking/",
                "reports/optimization/",
                "reports/frontend/generalization.json",
                "reports/release/production_readiness.json",
            )
        )
    ]
    reports = {}
    for path in paths:
        if git("rev-parse", f"{SOURCE}:{path}") != git("hash-object", "--path", path, path):
            raise ValueError(f"Historical source differs from {SOURCE}: {path}")
        data = subprocess.check_output(["git", "show", f"{SOURCE}:{path}"], cwd=ROOT)
        from hashlib import sha256 as digest

        reports[path] = digest(data).hexdigest()
    payload = {
        "schema_version": "1.0",
        "source_commit": SOURCE,
        "generated_on": "2026-12-02",
        "source_checksum_basis": "Git blob bytes",
        "sources": reports,
        "benchmarks": benchmarks(),
        "phase9a": json.loads(
            (ROOT / "reports/release/production_readiness.json").read_text(encoding="utf-8")
        )["parity"]["fixtures"],
    }
    output = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if TARGET.read_text(encoding="utf-8") != output:
            raise SystemExit("Showcase evidence differs from the verified export")
    else:
        TARGET.parent.mkdir(parents=True, exist_ok=True)
        TARGET.write_text(output, encoding="utf-8")


if __name__ == "__main__":
    main()
