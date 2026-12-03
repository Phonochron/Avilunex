# YOLO11n baseline model card

The baseline fine-tunes the official Ultralytics YOLO11n detection checkpoint on ChickenDet v1. Its single class represents visible chickens. Intended use is local, non-commercial research on similar images. Count estimates depend on visibility and annotation coverage.

## Reproduce

Run from the repository root after preparing ChickenDet v1.

```powershell
uv sync --locked --no-cache --group training
uv --no-cache run --locked --no-sync python scripts/verify_gpu.py
uv --no-cache run --locked --no-sync python scripts/train_baseline.py --smoke
uv --no-cache run --locked --no-sync python scripts/train_baseline.py --evaluate
```

Download the initial checkpoint if needed using the URL and SHA-256 in [the model config](../configs/models/yolo11n.yaml). Store it at `artifacts/models/yolo11n.pt`. To resume an interrupted full run, pass `--resume <run>/fit/weights/last.pt --evaluate`. Each new run creates a separate directory under `artifacts/experiments`. Evaluation alone accepts the run path in `scripts/evaluate_baseline.py`.

## Protocol

The [experiment config](../configs/experiments/baseline_yolo11n_640.yaml) uses 640-pixel input, batch 4, 30 epochs, patience 10, seed 42, AMP, two workers, no image cache, CUDA device 0 and Ultralytics default augmentation. The largest train/validation annotation count is 106, so the detection cap is 150. The run saves resolved framework settings and the optimizer chosen by `auto`. Ultralytics selects `best.pt` by validation fitness, which is mAP50?95 in the pinned version.

Detection AP uses confidence-ranked predictions above 0.001 and IoU thresholds from 0.50 to 0.95 in increments of 0.05. Reported precision, recall and F1 use the framework's operating point that maximizes the smoothed F1 curve at comparison IoU 0.50. Counting uses confidence 0.25, NMS IoU 0.70 and a cap of 150. Both runs use NMS IoU 0.70. The main counting result uses Phase 1 annotation counts, with a sensitivity result using the framework's actual label counts. Test images and labels are reserved for a later phase.

Pipeline latency includes image loading, preprocessing, inference and postprocessing with CUDA synchronization at batch 1. Model-only timing uses a resident square input and excludes preprocessing and NMS. Peak allocated memory is a PyTorch measurement. Phase status and measured results are maintained in the [completion report](../reports/baseline_model_development.md).

## License

ChickenDet is distributed under CC BY-NC-SA 4.0. Attribute the dataset authors, indicate changes and comply with the noncommercial and share-alike terms where applicable. Ultralytics offers AGPL-3.0 and Enterprise licensing. Review the applicable terms for the code, pretrained weights, trained weights and any proposed redistribution or commercial integration. This project keeps checkpoints and imagery local.

- [ChickenDet release](https://zenodo.org/records/20672799)
- [Ultralytics license](https://www.ultralytics.com/license)
- [Official YOLO11 weights](https://github.com/ultralytics/assets/releases/tag/v8.3.0)

## Measured validation results

Training completed 30 epochs in 165.9 minutes of epoch time. The optimizer was AdamW at initial learning rate 0.002.

Validation across 1,067 images recorded mAP50 0.9894, mAP50?95 0.9062, precision 0.9696, recall 0.9656, and F1 0.9676. Count MAE was 2.128, RMSE 2.878, and signed bias 1.992. Using deduplicated labels gave count MAE 2.129.

Batch-one latency averaged 19.93 ms for the model and 42.59 ms for the full prediction pipeline. Peak PyTorch allocation was 1156.2 MiB. The selected checkpoint has 2,582,347 parameters and is 5,450,842 bytes.

Local MLflow run ID: 4eb6e5c2d1a84bab98acbecc6ac586d1.
