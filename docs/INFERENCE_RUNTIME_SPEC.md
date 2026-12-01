# Inference runtime

The detector boundary accepts one BGR uint8 frame and produces Phase 4 detections in original image coordinates. Both runtimes verify the frozen Phase 3 checkpoint identity. ONNX also verifies the export hash and source identity from `selected.json` beside the model.

## Profiles

Use Python 3.11 and one Uvicorn process. Install CPU ONNX with `uv --no-cache sync --locked --group api --group onnx-cpu`. For export and reference measurements, add `--group training --group onnx-export --group benchmark`. API tests also use `--group api-test`. Use a separate uv environment with `--group onnx-cuda` for the GPU provider. The lockfile makes the two ONNX Runtime wheels mutually exclusive. An explicit backend or device that fails initialization leaves readiness unavailable.

The default CPU runtime is ONNX. The CUDA profile defaults to PyTorch. ONNX CUDA is available as an opt-in profile after installing compatible CUDA 12 and cuDNN 9 libraries. On this Windows system `AVILUNEX_ORT_DLL_DIR` pointed to the locally installed PyTorch CUDA libraries from the separate reference environment. CUDA execution was confirmed with an ONNX Runtime profile. ONNX CPU imports neither PyTorch nor Ultralytics for inference and analytics, but the original checkpoint must still be present for checksum verification.

```powershell
uv --no-cache run --locked --no-sync python scripts/export_onnx.py
uv --no-cache run --locked --no-sync python scripts/verify_runtime_parity.py
uv --no-cache run --locked --no-sync python scripts/benchmark_runtime.py onnx cpu --output artifacts/models/onnx/cpu-benchmark
```

Export creates a batch-one static FP32 graph at opset 17, without embedded NMS or simplification. The exported input is `images` with shape `[1,3,640,640]`. The checked `output0` shape is `[1,5,8400]`. The five channels are decoded XYWH and one class score. ONNX checks the graph and executes a real CPU session before provisioning the artifact. The exporter works on a temporary checkpoint copy.

## Preprocessing and evaluation

The reference explicitly sets `rect=False`. ONNX uses the same square letterbox, padding value 114, BGR-to-RGB channel conversion, and FP32 division by 255. Output confidence is already a score. Filtering uses strictly greater than 0.45 before one class-specific greedy NMS pass at IoU 0.50, with stable ordering on ties, then at most 150 detections. Restored boxes use the reference rounding strategy and original pixel coordinates.

The [parity protocol](../configs/inference/parity.yaml) is fixed before runtime comparison. A seed-42 sample checks tensor and raw-output differences before the full validation split. Box matching is greedy one-to-one in decreasing IoU with a 0.5 minimum. Operational metrics use original annotation counts. Standard AP uses a separate batch-one square validation protocol at confidence floor 0.001 and NMS IoU 0.70. As in Phase 3, the validator removes one identical bounding box from the validation annotations. Held-out data are excluded.

The benchmark uses 24 validation images (seed 42), two passes, eight warmups, four CPU threads, batch one and no visualizations for images. NESTLER video runs use the three verified derivatives, 2 FPS and sampled box export. Inference timestamps include transfer overhead where applicable. End-to-end timings include decoding and analytics, and video timing also includes writing and export verification. Model-only ONNX timing includes its host input/output transfers. CUDA measurements do not establish production throughput.

See the [runtime decision](../reports/optimization/runtime_selection.json). The local checkpoint and ONNX files are excluded from Git. Review the [selected model card](SELECTED_MODEL_CARD.md) and [ChickenDet license](DATASET_CARD.md) before redistributing any model artifact.

Exporter and provider references: [Ultralytics export](https://docs.ultralytics.com/modes/export/), [ONNX Runtime CUDA provider](https://onnxruntime.ai/docs/execution-providers/CUDA-ExecutionProvider.html).
