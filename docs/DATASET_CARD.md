# ChickenDet v1 dataset card

ChickenDet is the object detection and instance segmentation subset of ChickenVerse. Cite Ahmad Amirivojdan, Amin Nasiri, Chetan Badgujar, Shawn Hawkins, Yang Zhao and Hao Gan, *ChickenVerse: Dataset for Chicken Detection, Segmentation, and Behavior Recognition*, v1. See the [Zenodo release](https://doi.org/10.5281/zenodo.20672799), [publisher repository](https://github.com/amirivojdan/ChickenVerse) and [research preprint](https://doi.org/10.2139/ssrn.7232911).

The local `ChickenDet.zip` matched the release MD5 `362a97f36a2b592e495d8175447e91e6`. The release is under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Avilunex uses it for non-commercial education and research. Preserve attribution and the license notice, indicate modifications, and apply share-alike when sharing covered adaptations. Review permissions before distributing images, adapted data or trained weights, or using them commercially.

## Preparation

Download **ChickenDet.zip** from the Zenodo record only if no verified local copy is available. From the repository root:

```powershell
uv sync --locked --no-cache
uv --no-cache run --locked --no-sync python scripts/prepare_dataset.py "<path to ChickenDet.zip>"
```

The script checks the archive digest, member paths and free space before extraction. It checks extracted content against archive CRCs and decodes each image separately. Use the same volume for `data/raw/chickendet` and `data/processed/chickendet-v1` so the converter can hardlink images. Treat linked images as read-only, since editing a hardlink changes the original. Labels and manifests are separate files. Pass the absolute path of the generated `dataset.yaml` to the future loader so its split entries resolve relative to that configuration.

Use the [validation notebook](../notebooks/01_dataset_validation.ipynb) and [EDA notebook](../notebooks/02_dataset_eda.ipynb) after preparation. In a local notebook session, set `AVILUNEX_SHOW_IMAGES=1` to display the contact sheets. Keep those outputs local.

## Splits and conversion policy

The pipeline uses the publisher's train, validation and test membership. The publisher identifies F04 as the held-out commercial farm. The COCO image records lack farm IDs, so exact image checks and source documentation have different evidentiary limits. Test is reserved for integrity checks and future frozen evaluation. Model-oriented EDA covers train and validation only. The polygon issue reported by the publisher is a segmentation observation. The release stores masks as RLE, and the detection gate evaluates bounding boxes independently.

Valid COCO boxes are converted from pixel xywh to normalized YOLO center xywh using the decoded image dimensions. Category IDs are mapped by sorted source ID. The image and label trees preserve splits, and the manifest keeps portable paths, hashes and counts. The converter verifies the serialized labels and round-trip error before publishing the local output. It stops on integrity failures and never silently drops or modifies annotations.

See the [Phase 1 report](../reports/phase_01_completion.md) for observed counts, findings, conversion outcome and storage use.

## Observed release

| Split | Readable images | Detection annotations |
| --- | ---: | ---: |
| Train | 5,222 | 116,329 |
| Validation | 1,067 | 24,815 |
| Test | 250 | 12,620 |
| Total | 6,539 | 153,764 |

All counts reconcile with the publisher. The audit found no exact file or decoded RGB duplicates, three zero-box training images and no invalid detection boxes. Validation image 5737 has two annotations (7281 and 7289) with the same box and different masks. Both source rows are retained. Visual review confirmed visible chickens in all three zero-box training images (1629, 1700, 2625). The derived dataset excludes those images, retains all 153,764 boxes, and preserves every other official assignment. The raw release is retained intact. Exact hashing cannot establish independence of visually similar frames or verify farm identities that are absent from image metadata.
