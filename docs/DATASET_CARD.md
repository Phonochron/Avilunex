# Dataset card ? PIO

| Item | Status |
| --- | --- |
| Source | PIO, Poultry Images for Object Detection, as named in the project brief. The local source note expands PIO as Poultry Image Observations. Canonical release metadata is pending. |
| DOI | 10.5281/zenodo.16686320. The record could not be retrieved during Phase 0. |
| Published figures supplied in the brief | 1,487 annotated images and 327,289 chicken instances. Pending confirmation against the release and local labels. |
| Expected source files | data.rar, Test 2025.rar, FilePrefixCode.xlsx and Readme.txt. |
| Local inventory | Extracted data/images and data/labels, Test 2025 JPGs, FilePrefixCode.xlsx and Readme.txt. Both expected archives and video footage were absent from the inspected folder. |
| Local configuration | data/dataset.yaml declares one class named Pollo and train/val paths under /app. Validate class IDs and path portability before use. |
| License | Pending authoritative source terms and review of redistribution rights for images, annotations, derivatives and weights. |

The local note describes broiler images from weeks 1?6 in commercial and prototype facilities and YOLO boxes for visible chickens. Earlier local inspection counted 1,035 train images and 452 validation images with matching label filenames. It found 57 unique exact image hashes shared across those splits and 73 JPGs without accompanying annotations in the Test 2025 directory. These are preliminary observations. Box quality, class semantics, release identity and test independence remain open.

Preserve the supplied tree and source files. Record release and file checksums, annotation conventions, session group IDs, exact and near-duplicate decisions, and split assignment in local manifests. Reserve a labeled independent test set before making benchmark claims. Review representativeness across camera views, growth stages and density. See the [DOI record](https://doi.org/10.5281/zenodo.16686320).
