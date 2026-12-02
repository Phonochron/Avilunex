"""Verify the release metadata and the two local frozen model artifacts."""

import json
import tomllib

from avilunex import __version__
from avilunex.inference.detector import load_selected
from avilunex.training.config import ROOT, sha256


def read(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def main() -> None:
    package = read("frontend/package.json")
    frontend_lock = read("frontend/package-lock.json")
    python = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    versions = {
        __version__,
        python["project"]["version"],
        package["version"],
        frontend_lock["version"],
        frontend_lock["packages"][""]["version"],
        next(item["version"] for item in lock["package"] if item["name"] == "avilunex"),
    }
    if len(versions) != 1:
        raise ValueError("Release metadata versions disagree")
    frozen, checkpoint = load_selected()
    selected = frozen["selected"]
    contract = (
        selected["architecture"],
        selected["imgsz"],
        selected["confidence"],
        selected["nms_iou"],
        selected["max_det"],
        frozen["class_names"],
        frozen["inference_metadata"]["precision"],
    )
    if contract != ("YOLO11n", 640, 0.45, 0.5, 150, {"0": "Chicken"}, "FP32"):
        raise ValueError("Frozen inference configuration changed")
    checkpoint_hash = sha256(checkpoint)
    model = ROOT / read("configs/inference/runtime.yaml")["onnx"]
    manifest = read(str(model.with_suffix(".json").relative_to(ROOT)))
    historical = read("reports/optimization/runtime_selection.json")["export"]
    onnx_hash = sha256(model)
    if checkpoint_hash != "73ede7bc2c4aca8aa333985737db81072524564637a038d6677826546cfc4359":
        raise ValueError("Frozen checkpoint identity changed")
    if onnx_hash != manifest["onnx_sha256"] or onnx_hash != historical["onnx_sha256"]:
        raise ValueError("ONNX identity changed")
    if manifest["source_sha256"] != checkpoint_hash:
        raise ValueError("ONNX source identity changed")
    print(
        json.dumps(
            {
                "version": __version__,
                "checkpoint_sha256": checkpoint_hash,
                "onnx_sha256": onnx_hash,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
