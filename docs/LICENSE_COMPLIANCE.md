# License and provenance review

| Material | Evidence and release treatment |
| --- | --- |
| ChickenDet | The project records CC BY-NC-SA 4.0 for the release. Keep attribution and review the scope of non-commercial and share-alike terms before distributing data derivatives or deploying a service. [Dataset card](DATASET_CARD.md) · [Zenodo](https://zenodo.org/records/20672799) |
| NESTLER recordings | The project records CC BY 4.0 for the official release. Credit the source, link the license, and identify changes if derivatives are distributed. Verify a local copy against the official lineage before relying on this license. [Provenance](NESTLER_VIDEO_PROVENANCE.md) · [Zenodo](https://zenodo.org/records/15063494) |
| Ultralytics and YOLO11n | Ultralytics provides AGPL-3.0 and commercial licensing options. Confirm the terms applicable to the selected checkpoint, network use, and associated source before distribution or a public demo. The ONNX derivative retains the source lineage. [Ultralytics licensing](https://www.ultralytics.com/license) · [Selected model card](SELECTED_MODEL_CARD.md) |
| FFmpeg | The local Gyan 9.0.2 essentials executable reports `--enable-gpl --enable-version3` and `libvpx`. Verify the executable's distribution notices and source obligations before bundling it. [FFmpeg legal guidance](https://www.ffmpeg.org/legal.html) |
| Frontend typography and illustration | Inter is bundled via Fontsource under OFL 1.1. Georgia is a system font fallback. The henhouse image is recorded as a generated project illustration. Preserve the font notice and retain the image's provenance. [Design system](DESIGN_SYSTEM.md) |
| Python and npm dependencies | Use the lockfiles and installed package metadata to assemble a distribution notice inventory. A full notice inventory and approval for a binary distribution remain open. |

Installed Python metadata identifies FastAPI 0.165.0 and ONNX Runtime 1.23.2 as MIT, Uvicorn 0.55.0 as BSD-3-Clause, and OpenCV Python 5.1.0.95, python-multipart 0.0.34, and ONNX 1.20.1 as Apache 2.0. It lists Ultralytics 8.3.235 as AGPL and torch 2.9.1+cu128 as BSD-3-Clause. This inventory covers package declarations. Verify notices for third-party components in the actual wheels and the installed CUDA build separately.

The npm lockfile includes MIT, Apache-2.0, ISC, OFL-1.1, LGPL and MPL declarations, along with other license expressions. It covers multiple platforms and optional packages. Build the notice inventory from the packages actually shipped, including bundled client assets and fonts.

**Public distribution and public inference remain blocked.** No approval to redistribute the checkpoint or ONNX export was established in this review. The local runtime requires separately provisioned checksum-matched artifacts. Dataset terms and model terms must be resolved independently.

The tracked repository has no top-level license file. Confirm the intended project source license and add the associated notices before packaging a public release. The tracked media inventory contains the frontend illustration and brand mark, with datasets, model files, and job artifacts kept in local storage.
