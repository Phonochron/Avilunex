# Phase 1 completion report

## Readiness

**Quality gate: PASS.** ChickenDet is ready for Phase 2 baseline work under the documented split, license and evaluation constraints.

The official ChickenDet v1 archive was verified against publisher MD5 `362a97f36a2b592e495d8175447e91e6` and required no download. The release is licensed CC BY-NC-SA 4.0. See the [dataset card](../docs/DATASET_CARD.md) for citation and use conditions.

| Official split | Readable images | Detection boxes |
| --- | ---: | ---: |
| Train | 5,222 | 116,329 |
| Validation | 1,067 | 24,815 |
| Test | 250 | 12,620 |
| Total | 6,539 | 153,764 |

Exact file SHA-256 and decoded RGB SHA-256 found no duplicates. No cross-split image ID overlap was observed. F04 test provenance is publisher-reported, with no independent farm IDs in the archived COCO records. Exact hashes do not measure near-duplicate similarity.

All bounding boxes passed coordinate checks. Validation image 5737 has two annotations with an identical detection box and different masks (7281 and 7289). Both are retained. The publisher's segmentation issue does not determine detection-box validity. All three zero-box training images (1629, 1700, 2625) had visible chickens on manual review. The documented conversion policy omits those training images, preserves the two evaluation splits, and keeps every detection box. The verified derived count is 6,536 images and 153,764 boxes. The first conversion and EDA exploratory run identified the missing labels during visual QA. An initial EDA percentile error on boolean indicators was fixed and covered by a regression test.

## Conversion and storage

`data/processed/chickendet-v1/dataset.yaml` points to this release's derived splits. Every image has one label file. The only class is Chicken (COCO 1 maps to YOLO 0). The converter read back all serialized label rows and observed a maximum round-trip error of 2.274e-13 pixels. No annotation was modified or discarded. The local manifest SHA-256 is `049bb5c70414ad36cd8e3affcb24b7371e23c48f0f8b5342cf3a400cf52e31c9`.

The source ZIP is 3,974,629,604 bytes and the original extracted files total 3,973,408,932 bytes (about 3.70 GiB each). The derived labels total 12,240,254 bytes and images use hardlinks on the same volume. Free space after the final preparation run was about 25.66 GiB. Archive, raw and derived dataset files, and source-image previews are local only.

## EDA and next-phase prerequisites

Train and validation medians were 20 and 27 boxes per image, with 95th percentiles of 53 and 34. Median image sizes were 1280?720 and 1400?900. The fraction of boxes under 32? native pixels was 1.05% on train and 0.17% on validation. The native-area threshold is a descriptive statistic. Resizing changes the fraction of small boxes. Center heatmaps describe where annotations occur in the image rather than measuring flock density. Both notebooks ran, and 24 development examples were reviewed with source boxes overlaid.

In Phase 2, compare a modest starting resolution such as 640 with a larger candidate on validation. Start with a small batch and measure peak VRAM in the actual training environment. Track count MAE, recall for small objects and errors in crowded frames. Check validation image 5737 when interpreting count errors. Keep the 250-image test split frozen for final evaluation. Verify CUDA in the training environment and review dataset and model terms before any external distribution.

## Checks

| Command or check | Exit | Outcome |
| --- | ---: | --- |
| `uv --no-cache run --locked --no-sync python -u scripts/prepare_dataset.py <ChickenDet.zip>` | 0 | Real archive validated, conversion verified and EDA generated |
| Notebook execution using `nbclient` | 0 | Both notebooks executed against final reports |
| `uv --no-cache lock --check --offline` | 0 | Lockfile matches the project |
| `uv --no-cache run --locked --no-sync python -c "import avilunex; print(avilunex.__version__)"` | 0 | Package version 0.2.0 |
| `uv --no-cache run --locked --no-sync pytest -q` | 0 | 10 passed |
| `uv --no-cache run --locked --no-sync ruff check .` | 0 | Passed |
| `uv --no-cache run --locked --no-sync ruff format --check .` | 0 | Passed |

Phase 1 contains dataset engineering only. View the repository history for the commit containing this report.
