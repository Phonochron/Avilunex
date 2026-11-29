# Machine learning protocol

## Experiment design

Use YOLOv10n as the research baseline, YOLO11n as the lightweight alternative and YOLO11s as an optional future candidate. Start with seed 42 and 640-pixel input, then compare 960 under the same split and evaluation settings. Record checkpoint provenance, pretrained initialization, library versions and determinism settings. A fixed seed alone cannot guarantee identical GPU runs.

Select batch size, workers, precision, epochs and training device after a memory and runtime check. Record effective batch size, optimizer, scheduler, augmentation, early stopping, device and any gradient accumulation. Use the same comparison budget or document differences. Pin resolved versions for executed runs.

## Split and selection

1. Inventory image and label pairs, check class mapping, coordinate ranges, annotation policy and file provenance.
2. Group by recording or acquisition session when metadata permits. Keep whole groups together and report coverage by site, week and crowding where possible.
3. Identify exact duplicates by content hash and review near-duplicates using perceptual similarity and recording metadata. Keep related samples in a single split or document exclusions. Freeze checksummed manifests and disclose unresolved grouping limitations.
4. Select models, confidence and applicable post-processing settings on validation only. Choose the operating point by validation counting MAE, with recall and latency reviewed as trade-offs. Freeze settings before test evaluation.
5. Reserve a labeled, source-independent test set and keep it out of exploratory tuning. Treat Test 2025 as a candidate until provenance and annotations are verified. Run the frozen evaluation when the test set is ready.

## Metrics

| Metric | Definition |
| --- | --- |
| mAP@50 and mAP@50?95 | Average precision at IoU 0.50 and averaged over IoU 0.50 to 0.95 in 0.05 steps. |
| Precision and recall | Report at the selected operating confidence and a stated matching IoU, using one-to-one matches. |
| Counting MAE | Mean absolute difference between predicted and annotated visible counts per image. |
| WAPE | Sum of absolute count errors divided by total annotated count. Report undefined if the denominator is zero. |
| Counting bias | Mean predicted count minus annotated count per image. Positive values indicate overcounting. |
| P50 and P95 latency | Report percentiles from warmed, batch-one runs. Synchronize GPU timing and report preprocessing, inference and postprocessing scope, sample count, device and precision. Report upload and UI timing separately if measured. |

Evaluate crowded scenes explicitly. Record max_det, evaluator caps and any architecture or export limit on the number of output candidates. Verify effective output limits for each architecture and runtime, including end-to-end heads and NMS settings where applicable. Raising max_det can leave upstream caps in place. Report cap hits and high-density errors alongside aggregate results.

## Records

Use YAML for resolved configuration, CSV for per-image metrics and JSON for aggregate results and artifact metadata. Record run ID, code revision, data and split digests, checkpoint digest, seed, package versions, hardware, timing protocol and split role. Report failure cases for occlusion, crowding, lighting, small objects and false positives where observed. Keep raw data, images and weights local and track approved summaries after licensing review. No experiment results exist in Phase 0.

References for later runtime verification are the [YOLOv10 documentation](https://docs.ultralytics.com/models/yolov10/) and [YOLO11 documentation](https://docs.ultralytics.com/models/yolo11/).
