# Poultry intelligence engine

Run the still image CLI from the repository root. The training dependency group supplies the locked PyTorch, Ultralytics and OpenCV runtime.

```powershell
uv sync --locked --no-cache --group training
uv --no-cache run --locked --no-sync python scripts/analyze_image.py --image PATH --output-dir artifacts/analytics/sample_analysis --device cpu --visualize --raw-density
```

Use an empty output directory and supply the local checkpoint referenced by [selected_model.yaml](../configs/experiments/selected_model.yaml). Its SHA-256 is checked before model loading. Use `--device cuda` for GPU 0. The analytics config controls only grid and presentation settings. The detector takes one decoded BGR image, delegates square letterbox and RGB conversion to Ultralytics, and consumes its original image XYXY coordinates after NMS. Bounds within 0.001 pixel are clipped. Nonfinite values, larger excursions and nonpositive boxes on retained classes fail explicitly. Unsupported, unreadable, multiframe and oversized inputs fail, with a 24 megapixel limit on decoded images.

## Result schema 1.0

`analysis.json` includes model and checkpoint identity, actual device and inference settings, original dimensions, detection boxes and centers, visible count and confidence summary, spatial grid, density metadata, SCI, milliseconds by stage, warnings, limitations and relative artifact references. Successful empty images have zero count and null confidence statistics. Missing input or inference failure produces a nonzero exit and an explicit error. Reaching the model cap flags possible truncation. Confidence statistics describe detection scores.

## Grid and concentration

Each center maps to one cell by flooring normalized coordinates times the grid dimensions and clamping the right and bottom edges. Rows increase downward and columns increase rightward, starting at zero. All tied peak cells are listed in row order. With no detections the grid is zero and peak cells are empty.

For N detections and K cells, SCI is `(sum((cell_count / N)^2) - 1/K) / (1 - 1/K)`. At least two cells are required. The score is bounded to [0, 1] to absorb roundoff. Empty input yields null. Fewer than 10 detections yields `INSUFFICIENT_DATA` by default. The minimum is an engineering heuristic. Camera perspective, field of view, grid size and count affect interpretation.

## Density and overlays

The map preserves aspect ratio to the nearest pixel and defaults to a maximum dimension of 256. Detection centers increment bins, including coincident centers. A Gaussian with sigma 4% of the shorter map dimension smooths the bins with reflected boundaries. Rescaling preserves discrete mass to floating-point tolerance. Visualization divides by the per-image maximum and keeps empty maps zero. The overlay blends at most 45% opacity, weighted by relative intensity. Annotated, grid, heatmap and blended images are optional. `density.npy` optionally stores the raw float64 array.

## Interpretation and reproduction

Visible detections cover the camera view. Detection errors propagate to all metrics, and historical errors do not guarantee individual-image accuracy. The Phase 3 validation-to-test gap remains applicable. Relative heatmaps have no physical units, and separately normalized maps cannot be compared as absolute density. SCI is descriptive and cannot establish welfare, stress, safety or stocking density. Camera calibration and physical area measurements would be needed for chickens per square meter.

Run [the integration notebook](../notebooks/06_poultry_intelligence.ipynb) from the repository root with the project Python kernel, local ChickenDet validation view and existing Phase 3 calibrated validation report. It writes local visual artifacts and checks against archived predictions. JPEG overlays are excluded from Git. See [dataset rights](DATASET_CARD.md) and [Ultralytics terms](BASELINE_MODEL_CARD.md#license).
