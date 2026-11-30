"""Export completed Phase 3 tables and register measured results locally."""

import csv
import json

from avilunex.training.baseline import RUNS, save_json
from avilunex.training.config import ROOT


def main() -> None:
    import mlflow

    reports = ROOT / "reports/benchmarking"
    selection = json.loads((reports / "selection_report.json").read_text())
    heldout = json.loads((reports / "final_test_metrics.json").read_text())
    if heldout["freeze"] != selection["freeze"]:
        raise ValueError("Held-out results do not match the selection freeze")
    comparisons, robustness, efficiency = [], [], []
    for name, finalist in selection["finalists"].items():
        report = json.loads((reports / f"{name}.json").read_text())
        comparisons.append(
            {
                "model": name,
                "eligible": finalist["eligible"],
                **finalist["metrics"],
                "weighted_score": finalist["scores"]["total"],
            }
        )
        efficiency.append(
            {
                "model": name,
                "imgsz": report["imgsz"],
                "training_seconds": report["training_seconds"],
                "checkpoint_bytes": report["checkpoint_bytes"],
                **report["efficiency"],
            }
        )
        clean = report["evaluations"]["clean"]["counting"]
        for kind, evaluation in report["evaluations"].items():
            counts = evaluation["counting"]
            robustness.append(
                {
                    "model": name,
                    "perturbation": kind,
                    **counts,
                    "mae_delta": counts["mae"] - clean["mae"],
                    "fixed_point_f1": evaluation["fixed_point_detection"]["f1"],
                }
            )
    for name, rows in (
        ("model_comparison", comparisons),
        ("robustness_results", robustness),
        ("efficiency_results", efficiency),
    ):
        with (reports / f"{name}.csv").open("x", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    mlflow.set_tracking_uri(f"sqlite:///{(RUNS / 'mlflow.db').as_posix()}")
    mlflow.set_experiment("Avilunex-Phase3")
    tracked = {}
    for name in selection["finalists"]:
        report = json.loads((reports / f"{name}.json").read_text())
        with mlflow.start_run(run_name=name) as run:
            clean = report["evaluations"]["clean"]
            mlflow.log_params(
                {
                    key: clean[key]
                    for key in (
                        "checkpoint_sha256",
                        "manifest_sha256",
                        "confidence",
                        "nms_iou",
                        "max_det",
                        "torch",
                        "ultralytics",
                        "gpu",
                        "split",
                    )
                }
            )
            mlflow.log_param("imgsz", report["imgsz"])
            mlflow.log_metrics(selection["finalists"][name]["metrics"])
            mlflow.log_artifact(str(reports / f"{name}.json"))
            tracked[name] = run.info.run_id
    for name in ("resolution_results.csv", "final_test_metrics.json"):
        with mlflow.start_run(run_name=name) as run:
            mlflow.log_artifact(str(reports / name))
            mlflow.log_dict(selection["freeze"], "freeze.json")
            tracked[name] = run.info.run_id
    save_json(reports / "mlflow_runs.json", tracked)


if __name__ == "__main__":
    main()
