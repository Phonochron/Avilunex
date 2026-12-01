"""Export and validate the frozen Phase 3 checkpoint."""

import json
import os
import shutil
from tempfile import TemporaryDirectory
from time import perf_counter

from avilunex.inference.backend import RUNTIME
from avilunex.inference.detector import load_selected
from avilunex.inference.onnx_backend import OnnxBackend
from avilunex.training.config import ROOT, sha256


def main() -> None:
    os.environ["YOLO_AUTOINSTALL"] = "false"
    import onnx
    import onnxruntime
    import torch
    import ultralytics

    frozen, source = load_selected()
    config = json.loads(RUNTIME.read_text(encoding="utf-8"))
    target = ROOT / config["onnx"]
    if target.exists() or target.with_suffix(".json").exists():
        raise FileExistsError("ONNX export already exists")
    target.parent.mkdir(parents=True, exist_ok=True)
    args = {
        "format": "onnx",
        "imgsz": frozen["selected"]["imgsz"],
        "batch": 1,
        "half": False,
        "dynamic": False,
        "nms": False,
        "simplify": False,
        "opset": 17,
        "device": "cpu",
    }
    started = perf_counter()
    torch.set_num_threads(config["cpu_threads"])
    with TemporaryDirectory(dir=target.parent) as directory:
        from pathlib import Path

        copy = Path(directory) / "selected.pt"
        shutil.copyfile(source, copy)
        model = ultralytics.YOLO(str(copy))
        result = Path(model.export(**args))
        graph = onnx.load(result)
        onnx.checker.check_model(graph, full_check=True)

        def describe(value):
            tensor = value.type.tensor_type
            return {
                "name": value.name,
                "shape": [d.dim_value for d in tensor.shape.dim],
                "dtype": onnx.TensorProto.DataType.Name(tensor.elem_type),
            }

        manifest = {
            "source_sha256": frozen["selected"]["checkpoint_sha256"],
            "onnx_sha256": sha256(result),
            "bytes": result.stat().st_size,
            "opset": graph.opset_import[0].version,
            "arguments": args,
            "inputs": [describe(v) for v in graph.graph.input],
            "outputs": [describe(v) for v in graph.graph.output],
            "class_names": frozen["class_names"],
            "export_seconds": perf_counter() - started,
            "versions": {
                "onnx": onnx.__version__,
                "onnxruntime": onnxruntime.__version__,
                "ultralytics": ultralytics.__version__,
                "torch": torch.__version__,
            },
        }
        result.with_suffix(".json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        OnnxBackend(result, "cpu", config["cpu_threads"])
        result.replace(target)
        result.with_suffix(".json").replace(target.with_suffix(".json"))
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
