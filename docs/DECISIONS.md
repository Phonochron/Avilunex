# Decisions and open questions

| Topic | Decision or pending action |
| --- | --- |
| Product scope | Use one still image per analysis, with visible count and image-grid distribution. Validate target image sizes and tolerable counting error after baseline measurement. |
| Application boundary | Use a modular monolith. Transfer a versioned checkpoint and manifest from offline training to application inference. |
| Data layout | Keep the supplied tree in place. Reserve data/raw for future inputs and data/metadata for local manifests. Ignore local media and labels. |
| Split integrity | Treat the supplied train/val split as preliminary because exact duplicates cross the boundary. Rebuild split assignments using acquisition groups where available. |
| Dataset licensing | Verify canonical DOI metadata, version, local correspondence and terms for training, redistribution, annotations and derivatives. |
| Software licensing | Review Avilunex's intended license, dependency obligations, and Ultralytics source and checkpoint terms before choosing a release license or distributing weights. |
| Runtime | Target Python 3.11. Resolve model runtime and accelerator dependencies after dataset readiness. |
| Git | Initialize an isolated local repository on main because the previous Git root was above the project. Publication requires user authorization. |

## Phase 0 environment observation

The Windows host reports build 26300 and Conda 25.11.0. The default `python` resolves to 3.10.11. The existing `deep-learning` Conda environment uses Python 3.11.17 and PyTorch 2.11.0+cu128, which reported CUDA available on an NVIDIA GeForce RTX 4060 Laptop GPU. NVIDIA tooling reported 8,188 MiB of VRAM and driver 591.66. The separate Python launcher provides Python 3.11.9 and was used for Ruff. The dedicated `avilunex` Conda environment has not been provisioned.
