# Model Benchmarking and Improvement

**Quality gate: PASS.** Experiments and closure checks use the existing artifacts. Release version 0.4.0.

## Evidence recorded

- Verified the Phase 2 checkpoint hash and data manifest against the recorded identities. The original run and inputs were preserved.
- Validation counting reproduced the Phase 2 MAE 2.1284, RMSE 2.8775 and signed bias +1.9916. Of 1,067 images, 774 were overcounted, 70 undercounted and 223 exact.
- At confidence 0.25, NMS IoU 0.70 and max_det 150, greedy one-to-one matching at IoU 0.50 gave 24,346 TP, 2,594 FP and 469 FN. Fixed-point precision, recall and F1 were 0.9037, 0.9811 and 0.9408. These metrics use a different protocol from Phase 2 AP and its precision-recall curve.
- The duplicate-overlap proxy flagged 409 unmatched predictions. It does not establish that all flags are duplicates. The low-density group had the largest count MAE at 4.608 from 250 validation images. The model was not used to edit annotations.
- MLflow stored the baseline audit locally in experiment 2, run `175fecd2ccbf4f1389d03b6391195c05`.
- MLflow stored the calibration summary in experiment 2, run `af0d007a165840618d7eb73d418f6275`.
- The validation sweep covered 14 unique settings. The provisional operating point is confidence 0.45, NMS IoU 0.50 and max_det 150. MAE fell from 2.1284 to 0.8004 and signed bias from +1.9916 to +0.0525. Fixed-point F1 rose from 0.9408 to 0.9688 while recall moved from 0.9811 to 0.9699. Dense subgroup MAE fell from 1.2445 to 0.5159. Framework-effective MAE was 0.7994. This sweep did not measure standard AP.
- YOLO11s official pretrained weights were downloaded and hashed. The candidate configuration records AdamW, LR 0.002, momentum 0.9 and bias warm-up LR 0.0 from the baseline optimizer implementation.
- The installed Ultralytics 8.3.235 package contains no YOLO26 model configuration. The locked baseline environment was preserved. No YOLO26 benchmark was run.


## Benchmark results

| model | map50_95 | mae | fixed_point_f1 | weighted_score |
| --- | --- | --- | --- | --- |
| original_baseline | 0.8997627377837933 | 2.128397375820056 | 0.9408173123369723 | 0.67529481009674 |
| calibrated_baseline | 0.8997627377837933 | 0.8003748828491096 | 0.9688443424707162 | 0.7581022017255594 |
| higher_resolution_baseline | 0.9134991475540952 | 1.1190253045923149 | 0.9619264043375992 | 0.7227044765976234 |
| yolo11s_validation | 0.9212711128293571 | 0.8200562324273665 | 0.9695971064000803 | 0.7287286242091332 |

The scoring weights were detection 30%, counting 25%, efficiency 20%, robustness 15%, and size 10%. All four finalists passed the eligibility checks. Paired validation MAE difference (selected minus original) had a percentile interval [-1.4320759137769445, -1.2164948453608246] from 2,000 image bootstrap replicates. Images may share acquisition conditions. The single-seed architecture comparison establishes an engineering preference and cannot establish statistical architectural superiority.

### Resolution screening at the original thresholds

| imgsz | map50_95 | mae | bias | small_object_recall | pipeline_p95_ms |
| --- | --- | --- | --- | --- | --- |
| 640 | 0.8997627377837933 | 2.128397375820056 | 1.9915651358950328 | 0.9660903699991648 | 47.865420000744045 |
| 800 | 0.9128801880381842 | 2.821930646672915 | 2.7656982193064668 | 0.9677607951223587 | 48.67766001843847 |
| 960 | 0.9134991475540952 | 2.878163074039363 | 2.8200562324273664 | 0.9682619226593168 | 51.24594000226351 |

The highest-AP larger resolution, 960, advanced to the calibrated comparison. Phase 3 standard AP was rerun at square input, batch one. Compare the Phase 3 AP rows to one another. The Phase 2 AP used its original validation settings. Fixed operating point calibration did not change the AP protocol.

### Robustness and efficiency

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

Brightness scaled pixels by 0.65; blur was Gaussian 7x7 with sigma 1.5. Latency used 32 validation images (seed 42), batch one, FP32, ten warmups and two passes, four CPU threads, and synchronized GPU timing. See the full CSVs for model-only timing, throughput and allocated/reserved memory. YOLO11s completed 30 epochs in 14297.1668317 seconds (invocation) and used zero loader workers after the smoke allocation failure. The verified candidate checkpoint SHA-256 is `09430fcbb9b1cb531e9ae463fccd0b05c2c5cd384dfa9ab3948925645141bff7`. YOLO26n was incompatible with the locked framework. Optional RT-DETR and tiling were omitted to stay within the comparison budget.

## Frozen selection and held-out evaluation

The selection report recorded the freeze at `2026-11-30T15:51:45.531454+00:00`. Its payload matched the on-disk configuration before adding downstream metadata, the held-out start marker, and the held-out result. Local file timestamps place selection before held-out start and result. This is local provenance, without independent timestamp attestation. The added inference metadata describes the existing preprocessing and is outside the historical freeze. Hashes of both checkpoints, the rubric and the manifest were checked. The held-out result contains 250 distinct IDs for each configuration.

| Split / configuration | map50 | map50_95 | precision | recall | f1 | mae | rmse | bias | exact_accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Validation original | 0.9883377119069241 | 0.8997627377837933 | 0.9037119524870082 | 0.9811001410437236 | 0.9408173123369723 | 2.128397375820056 | 2.8775379979610114 | 1.9915651358950328 | 0.20899718837863168 |
| Validation selected | 0.9883377119069241 | 0.8997627377837933 | 0.9677536086204817 | 0.9699375377795688 | 0.9688443424707162 | 0.8003748828491096 | 1.2013737840789456 | 0.05248359887535145 | 0.44329896907216493 |
| Test original | 0.9663356387852794 | 0.8014084629395072 | 0.8081166009226449 | 0.9577654516640254 | 0.8766000652717845 | 9.348 | 10.547985589675406 | 9.348 | 0.0 |
| Test selected | 0.9663356387852794 | 0.8014084629395072 | 0.9109239802224969 | 0.934310618066561 | 0.9224690971678923 | 2.992 | 3.7862910611837544 | 1.296 | 0.108 |

Selected test MAE increased by 2.1916251171508905 over validation; mAP50?95 dropped by 0.09835427484428616. Calibration reduced held-out overcounting and false positives, with some loss in recall. The F04 farm attribution comes from the publisher and cannot be independently assigned per image from local COCO metadata. The original counts and framework-effective validation counts remain separate.

## Local experiment records

All eight records below were verified as FINISHED in experiment 2.

- Baseline audit: `175fecd2ccbf4f1389d03b6391195c05`
- Calibration: `af0d007a165840618d7eb73d418f6275`
- original_baseline: `91a003c2f8524e83a425a4b8d563e763`
- calibrated_baseline: `8ea7324eeed94ceb86106452871ead57`
- higher_resolution_baseline: `98025d66d814488ea7fd96f409db1014`
- yolo11s_validation: `30ddc4b7863c4879bc6f5ebf0c4c223a`
- resolution_results.csv: `4190e50f4a6c4304b6f17647f0f0014b`
- final_test_metrics.json: `57bdc59434764c87bffcdd3dab58c73f`

## Reproduction and handoff

Final checks exited 0. The project-local Python imported Avilunex 0.4.0, `uv --no-cache lock --check --offline` verified 158 packages, `python -m pytest -q` reported 24 passed, and `python -m ruff check .` and `python -m ruff format --check .` passed (48 formatted files). The selected configuration, both runs' best and last checkpoint hashes, manifest and held-out IDs passed direct checks. Offline lock regeneration lacked cached PyTorch metadata, so only the root package version was updated in the existing lockfile and then verified.

The validation entry points are `scripts/audit_baseline_errors.py`, `scripts/calibrate_baseline.py`, `scripts/benchmark_models.py` and `scripts/evaluate_robustness.py`. These use the local Python environment and frozen checkpoint. Output files are exclusive-create. Preserve the existing experiment outputs. Use `scripts/select_model.py` and `scripts/evaluate_final_model.py` only for a separate controlled workflow with the required validation evidence and a freeze before test access.

Phase 4 can consume the [selected configuration](../configs/experiments/selected_model.yaml) and [model card](../docs/SELECTED_MODEL_CARD.md) using a local checkpoint with the verified checksum. Analytics and deployment require separate work. Raw per-image validation reports and model weights remain local.
