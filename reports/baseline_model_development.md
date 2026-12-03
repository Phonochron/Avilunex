# Baseline Model Development

**Quality gate: PASS.** The full baseline and official validation completed.

The experiment is `baseline_yolo11n_640_s42`, with 640-pixel input, batch 4, CUDA device 0, 30 epochs, patience 10 and seed 42. The held-out test split stays outside the training and evaluation data views. The training view uses 5,219 training and 1,067 validation images. The manifest identity is `049bb5c70414ad36cd8e3affcb24b7371e23c48f0f8b5342cf3a400cf52e31c9`. The official initial YOLO11n checkpoint SHA-256 is `0ebbc80d4a7680d14987a577cd21342b65ecfd94632bd9a8da63ae6417644ee1`.

The Windows host reported NVIDIA driver 591.66 and a GeForce RTX 4060 Laptop GPU with 8188 MiB VRAM. Free disk space before installation was 25.74 GiB. The training dependency group uses PyTorch 2.9.1 and TorchVision 0.24.1 from the official CUDA 12.8 index.

The validation dataset retains two identical detection rows on image 5737, corresponding to two source masks. Original annotation counts remain the primary counting ground truth. The smoke and full training paths record the actual loader label count for this image to establish any framework discrepancy. The evaluation emits sensitivity metrics against the loader's ground truth.

See the [model card](../docs/BASELINE_MODEL_CARD.md) for commands, protocol and licensing. The completed baseline corresponds to version 0.3.0.

## Verified results

- The locked training environment installed PyTorch 2.9.1+cu128, TorchVision 0.24.1+cu128, Ultralytics 8.3.235 and MLflow 3.18.0. CUDA runtime 12.8 exposed the RTX 4060, and the GPU forward and backward check produced loss 13 and gradient [4, 6]. Free disk space after setup was about 20.87 GiB.
- The GPU smoke test completed one epoch in 23.68 seconds of epoch time and 70.25 seconds for the training call, including setup and final validation. AMP checks passed. AdamW started at learning rate 0.002. The training losses for box, class and distribution focal loss were 1.2035, 2.9765 and 1.2595. Peak PyTorch allocated memory was 750,060,544 bytes (about 715 MiB).
- The smoke loader saw 32 train images and 695 labels, plus 16 validation images and 417 labels after deduplication. It reported zero corrupt images. For image 5737 the manifest has 22 boxes and the framework loader returned 21.
- Smoke checkpoints are under `artifacts/experiments/baseline_yolo11n_640_s42_smoke_20261130_131853_53fa42/fit/weights`. The best and last hashes respectively are `b365db1027cb168c31bfa2aab39df7e9bc7d75cc39c5fc91544a984c18be12bc` and `e5cb9a36e6194fd5698b46bc42081c76457e5a7ceab6df7784fe57bcaa017016`. These checkpoints and the subset metrics are smoke artifacts.
- Package import, offline lockfile consistency, pytest (18 passed), Ruff lint and Ruff formatting were verified.

## Full run

The background full run is `baseline_yolo11n_640_s42_full_20261130_132032_ba627b`. The full data view staged all 5,219 train and 1,067 validation images, and model initialization transferred 448 pretrained tensors. Validation evaluation is chained after successful training. Its PID and log names are in `artifacts/experiments/phase2_active.json`. Check the run's `fit/results.csv`, `training_summary.json`, `evaluation/` and `mlflow_status.json` for completion evidence. An interrupted run can resume from its original checkpoint using the model card command. Avoid starting another full run while the current one is active.

## Final results

Training completed 30 epochs in 165.9 minutes of epoch time. The optimizer was AdamW at initial learning rate 0.002.

Validation across 1,067 images recorded mAP50 0.9894, mAP50?95 0.9062, precision 0.9696, recall 0.9656, and F1 0.9676. Count MAE was 2.128, RMSE 2.878, and signed bias 1.992. Using deduplicated labels gave count MAE 2.129.

Batch-one latency averaged 19.93 ms for the model and 42.59 ms for the full prediction pipeline. Peak PyTorch allocation was 1156.2 MiB. The selected checkpoint has 2,582,347 parameters and is 5,450,842 bytes.

Local MLflow run ID: 4eb6e5c2d1a84bab98acbecc6ac586d1.

- `best.pt` SHA-256: `73ede7bc2c4aca8aa333985737db81072524564637a038d6677826546cfc4359`
- `last.pt` SHA-256: `64031f19c017bd3d54359b94bfe46f33bc08563e8a7c39d1a28de01a14db2b1f`

The import, offline lockfile, pytest, Ruff lint, and Ruff format checks passed.
