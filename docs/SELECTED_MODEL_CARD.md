# Selected model card

**Model:** chickendet-yolo11n-640-calibrated (Ultralytics YOLO11n).

- Checkpoint: `artifacts/experiments/baseline_yolo11n_640_s42_full_20261130_132032_ba627b/fit/weights/best.pt`
- SHA-256: `73ede7bc2c4aca8aa333985737db81072524564637a038d6677826546cfc4359`
- ChickenDet v1, CC BY-NC-SA 4.0, 5,219 training and 1,067 validation images. Manifest SHA-256: `049bb5c70414ad36cd8e3affcb24b7371e23c48f0f8b5342cf3a400cf52e31c9`.
- Training: resolution 640, 30 epochs, batch 4, seed 42, patience 10, AMP, AdamW (resolved automatically), initial LR 0.002. See [baseline training details](BASELINE_MODEL_CARD.md).
- Inference: FP32, square 640 letterbox with rectangular batching disabled, input BGR decoded by Ultralytics 8.3.235 then normalized RGB, confidence 0.45, conventional NMS IoU 0.50, max_det 150, class 0 Chicken. See [configuration](../configs/experiments/selected_model.yaml).

## Accuracy

| Split / configuration | map50 | map50_95 | precision | recall | f1 | mae | rmse | bias | exact_accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Validation original | 0.9883377119069241 | 0.8997627377837933 | 0.9037119524870082 | 0.9811001410437236 | 0.9408173123369723 | 2.128397375820056 | 2.8775379979610114 | 1.9915651358950328 | 0.20899718837863168 |
| Validation selected | 0.9883377119069241 | 0.8997627377837933 | 0.9677536086204817 | 0.9699375377795688 | 0.9688443424707162 | 0.8003748828491096 | 1.2013737840789456 | 0.05248359887535145 | 0.44329896907216493 |
| Test original | 0.9663356387852794 | 0.8014084629395072 | 0.8081166009226449 | 0.9577654516640254 | 0.8766000652717845 | 9.348 | 10.547985589675406 | 9.348 | 0.0 |
| Test selected | 0.9663356387852794 | 0.8014084629395072 | 0.9109239802224969 | 0.934310618066561 | 0.9224690971678923 | 2.992 | 3.7862910611837544 | 1.296 | 0.108 |

AP uses the separate common protocol at confidence floor 0.001 and NMS IoU 0.70. Fixed precision, recall and F1 use greedy one-to-one matching at IoU 0.50. Counts use original annotations, including the repeated validation box that the framework deduplicates for AP.

| model | map50_95 | mae | fixed_point_f1 | weighted_score |
| --- | --- | --- | --- | --- |
| original_baseline | 0.8997627377837933 | 2.128397375820056 | 0.9408173123369723 | 0.67529481009674 |
| calibrated_baseline | 0.8997627377837933 | 0.8003748828491096 | 0.9688443424707162 | 0.7581022017255594 |
| higher_resolution_baseline | 0.9134991475540952 | 1.1190253045923149 | 0.9619264043375992 | 0.7227044765976234 |
| yolo11s_validation | 0.9212711128293571 | 0.8200562324273665 | 0.9695971064000803 | 0.7287286242091332 |

YOLO11s achieved higher validation AP, with a larger checkpoint and slower CPU inference. The selected model scored highest under the predeclared rubric, led by lower counting error and bias, lower CPU latency and smaller checkpoint size.

## Robustness and efficiency

| model | perturbation | mae | mae_delta | fixed_point_f1 |
| --- | --- | --- | --- | --- |
| original_baseline | clean | 2.128397375820056 | 0.0 | 0.9408173123369723 |
| original_baseline | brightness | 1.8059981255857545 | -0.3223992502343016 | 0.9457949746005178 |
| original_baseline | blur | 2.3983130271790065 | 0.26991565135895046 | 0.9364453252775585 |
| calibrated_baseline | clean | 0.8003748828491096 | 0.0 | 0.9688443424707162 |
| calibrated_baseline | brightness | 0.880037488284911 | 0.07966260543580139 | 0.9676432095036747 |
| calibrated_baseline | blur | 0.9128397375820057 | 0.11246485473289602 | 0.9674764103593655 |
| higher_resolution_baseline | clean | 1.1190253045923149 | 0.0 | 0.9619264043375992 |
| higher_resolution_baseline | brightness | 1.14058106841612 | 0.021555763823805085 | 0.9623427625939438 |
| higher_resolution_baseline | blur | 1.3261480787253983 | 0.20712277413308344 | 0.9587839580894171 |
| yolo11s_validation | clean | 0.8200562324273665 | 0.0 | 0.9695971064000803 |
| yolo11s_validation | brightness | 0.8125585754451734 | -0.007497656982193068 | 0.9695346636328857 |
| yolo11s_validation | blur | 0.8331771321462043 | 0.013120899718837786 | 0.9704430544175543 |

| model | cpu_pipeline_p50_ms | cpu_pipeline_p95_ms | gpu_pipeline_p50_ms | gpu_pipeline_p95_ms | checkpoint_bytes |
| --- | --- | --- | --- | --- | --- |
| original_baseline | 146.33865000359947 | 159.6455649989366 | 61.85939999704715 | 73.71616499876835 | 5450842 |
| calibrated_baseline | 145.9226500010118 | 159.35850000823848 | 61.298400003579445 | 75.0111149973236 | 5450842 |
| higher_resolution_baseline | 272.73560000321595 | 295.8814750076271 | 61.79230000998359 | 74.39662499527913 | 5450842 |
| yolo11s_validation | 285.5860499985283 | 308.2907100018929 | 62.81144999957178 | 75.02376500924584 | 19156058 |

Latency measures batch one on the Ryzen 7 7435HS and RTX 4060 Laptop in FP32. GPU timing is synchronized. Model-only timings, throughput, memory and the sampling protocol are recorded in the [efficiency table](../reports/benchmarking/efficiency_results.csv) and [completion report](../reports/model_benchmarking_and_improvement.md).

## Intended use and limits

Use for research and education on visible chickens in images. An obscured or out-of-frame bird cannot be counted. Do not use visible detections as a total flock population estimate or as a validated measure of welfare, density or crowding. False positives and missed small or overlapping birds remain possible. Selected test MAE was higher than validation MAE by 2.1916251171508905, and test mAP50?95 was lower by 0.09835427484428616. The publisher names F04 as the held-out farm, but local COCO metadata cannot independently establish farm identity for each image. The architectural comparison used one training seed.

Review [ChickenDet attribution and distribution terms](DATASET_CARD.md) and the [Ultralytics license](BASELINE_MODEL_CARD.md#license) before redistribution or commercial work. The local checkpoint is excluded from Git.

## Reproduction

Use Python 3.11 and the locked training group (`uv sync --locked --no-cache --group training`). Follow the [baseline model card](BASELINE_MODEL_CARD.md) to obtain the checkpoint, and verify the SHA-256 before using it. Run the validation commands in the [Phase 3 report](../reports/model_benchmarking_and_improvement.md) against separate output paths for independent reproductions. The original held-out run is archived. Preserve the freeze and avoid changing thresholds based on test results.
