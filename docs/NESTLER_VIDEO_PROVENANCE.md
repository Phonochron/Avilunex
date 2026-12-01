# NESTLER poultry footage

NESTLER Horizon Project (Distributor). (2025, March 21). *NESTLER Poultry Video Dataset* (v1). Zenodo. [DOI 10.5281/zenodo.15063494](https://zenodo.org/records/15063494). Zenodo identifies the license as [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The project describes fixed RGB cameras above poultry in a hen house (EU grant 101060762). Credit the source and license and disclose modifications when sharing derivatives.

The Zenodo record API lists `poultry_videos.zip` at 82,014,289 bytes with MD5 `edde39ceed6c6eb07afc27e17d50b79f`. The current user-supplied ZIP was 79,123,483 bytes with MD5 `808adf980ea2f034805e223b669d00c1`. The earlier local ZIP had MD5 `c692b0c98ca263455c171e3a4b3793bc` and contained eight clips that match the corresponding clips in the current user copy by SHA-256.

The official ZIP index listed 21 videos. The 20 entries in the current user copy matched by filename, uncompressed size, CRC and compressed size. It omitted `20250319_20250319150313_20250319150331_150313.mp4`. To verify release identity, the official missing member bytes and ZIP index were retrieved as byte ranges. Reusing the other member bytes from the local ZIP produced an 82,014,289 byte archive with the exact published MD5. The earlier eight-clip subset and its results were retained. This identifies the inventory and packaging differences; who repacked the local copies is unknown.

CRC checks passed for all 21 official members. Extraction required unique MP4 paths under the declared archive directory, rejected symlinks, limited the total size and created new local files. The verified archive and originals reside in `artifacts/video/nestler_official_15063494/`. The selected originals and remuxed derivatives are identified by SHA-256 in the [verification report](../reports/video/real_video_verification.md).

This release was used for software verification on farm footage. Field counting accuracy is **NOT EVALUATED** because independently verified annotations were unavailable. The license for this footage does not change the separate terms for the model or its training data.
