"""Prepare ChickenDet and save the audit evidence."""

import argparse
import hashlib
import json
import shutil
from pathlib import Path

from avilunex.data.acquisition import acquire
from avilunex.data.analysis import summarize
from avilunex.data.conversion import convert
from avilunex.data.validation import audit, select_for_detection

ROOT = Path(__file__).resolve().parents[1]


def write_report(directory: Path, name: str, payload: dict) -> None:
    (directory / name).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    config = json.loads((ROOT / "configs/data/chickendet.yaml").read_text(encoding="utf-8"))
    raw = ROOT / "data/raw/chickendet"
    output = ROOT / "data/processed/chickendet-v1"
    reports = ROOT / "reports/dataset"
    reports.mkdir(exist_ok=True)
    before = shutil.disk_usage(ROOT).free
    try:
        acquired = acquire(args.archive, raw, config["md5"])
        records, categories, validation, splits = audit(raw, config, acquired.pop("files"))
        records = select_for_detection(records, config["train_exclusions"], validation)
        source = {key: config[key] for key in ("version", "doi", "archive")} | acquired
        validation.update(source=source, categories=categories)
        write_report(reports, "validation_report.json", validation)
        write_report(reports, "split_audit.json", splits)
        if validation["errors"]:
            result = {"status": "blocked", "reasons": validation["errors"]}
        else:
            result = convert(
                raw,
                output,
                records,
                categories,
                source | {"excluded_images": validation["excluded_images"]},
            )
            result["excluded_images"] = validation["excluded_images"]
            result["manifest_sha256"] = hashlib.sha256(
                (output / "manifest.json").read_bytes()
            ).hexdigest()
        summarize(raw, records, reports)
    except (OSError, ValueError, KeyError) as error:
        write_report(reports, "conversion_report.json", {"status": "failed", "reason": str(error)})
        print(f"Preparation stopped: {error}")
        return 1
    result.update(free_bytes_before=before, free_bytes_after=shutil.disk_usage(ROOT).free)
    write_report(reports, "conversion_report.json", result)
    print(
        json.dumps(
            {
                "counts": validation["counts"],
                "errors": len(validation["errors"]),
                "warnings": len(validation["warnings"]),
                "conversion": result["status"],
            }
        )
    )
    return int(bool(validation["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())
