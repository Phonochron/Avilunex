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

## Phase 9A rights decision

The publisher's [ChickenVerse release](https://zenodo.org/records/20672799) lists ChickenDet and ChickenAct under CC BY-NC-SA 4.0. ChickenDet is the training subset used here. Noncommercial purpose is assessed from the use and its purpose. A zero-price or login-protected service can still raise a commercial-advantage question. Redistributed covered adaptations require attribution, an indication of changes and ShareAlike terms. The license text alone does not establish whether a particular trained weight file is an adaptation. [CC deed](https://creativecommons.org/licenses/by-nc-sa/4.0/) · [Legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.en)

The versioned Ultralytics source license is AGPL-3.0. The vendor's current policy also claims AGPL by default for pretrained and fine-tuned models and offers Enterprise terms. For a hosted version, confirm the original YOLO11n terms and the applicable corresponding-source obligations under AGPL §13 for covered modifications and the combined work. ONNX conversion preserves lineage. Compatibility between applicable copyleft terms, any dataset-derived obligations and the project's future source license requires separate review. [Ultralytics v8.3.235 license](https://github.com/ultralytics/ultralytics/blob/v8.3.235/LICENSE) · [Ultralytics licensing](https://www.ultralytics.com/license)

| Use | Classification | Conditions or open question |
| --- | --- | --- |
| Local research | PERMITTED WITH CONDITIONS | Use authorized copies for noncommercial research and retain provenance and notices. |
| Local inference | PERMITTED WITH CONDITIONS | Use the trusted artifact privately in the reviewed noncommercial workflow. Retain provenance and observe applicable model terms. |
| Public source publication | UNRESOLVED | Confirm project ownership, source license, third-party notices and any applicable corresponding-source scope. Existing repository visibility grants no new license. |
| Dataset redistribution | PERMITTED WITH CONDITIONS | ChickenVerse requires noncommercial use, attribution, change notices and ShareAlike for covered adaptations. NESTLER requires attribution, license link and change notices under CC BY 4.0. |
| Fine-tuned checkpoint redistribution | UNRESOLVED | Confirm artifact-specific rights and obligations for pretrained weights, fine-tuning and training lineage. |
| ONNX redistribution | UNRESOLVED | Confirm the same lineage and obligations for the exported artifact before offering downloads. |
| Hosted noncommercial inference | UNRESOLVED | Confirm dataset scope, model rights, project license and any network-use disclosure. |
| Hosted commercial inference | UNRESOLVED | Additional rights may be necessary. Commercial use of licensed ChickenVerse material outside its CC grant requires separate permission. |
| Annotated images and demo recordings | PERMITTED WITH CONDITIONS | Publish only media cleared item by item. Preserve the underlying footage/image terms, credit, label modifications, and respect permission and privacy boundaries. |

**Public inference authorization is UNRESOLVED.** Candidate B may be prepared separately using authorized text, verified historical metrics and individually cleared media. Label recorded results and explain that inference runs locally. Phase 9A does not authorize publication of a new showcase or any model files. [Machine-readable decision](../reports/release/licensing_decision.json)

### Unsent clarification for rights holders

We are evaluating an access-controlled, free-to-use Avilunex portfolio demo. Visitors would upload their own poultry images or short videos for inference with an ONNX export of a YOLO11n checkpoint fine-tuned on ChickenDet. We would keep the weights private. Could you confirm whether your terms permit that use and identify any source disclosure, attribution, dataset, or model conditions that apply? Please address external distribution of the ONNX export separately if it is permitted.
