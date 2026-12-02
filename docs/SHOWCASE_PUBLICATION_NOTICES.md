# Avilunex 0.9.0 Candidate B publication notices

**Candidate B static export.** Publish the contents of `frontend/out` together with `out/notices`. The directory contains historical evidence attribution, Inter OFL, inferred browser package notices, and matching Next.js compiled notices. Node.js, Sharp and libvips binaries are absent from the static artifact. The standalone review below is historical.

## Public-facing copy

Avilunex is a poultry-vision project. Results shown here are recorded benchmarks from local research. This showcase presents historical results. Inference runs locally.

Inter is distributed under the SIL Open Font License 1.1 through Fontsource. See the bundled Inter copyright and license text.

## Notice assembly for the publication artifact

| Material | Required evidence before publication |
| --- | --- |
| Avilunex source and copy | Record ownership and the owner's permission for the hosted showcase. Decide any public source grant separately. |
| Historical metrics | Approve the specific excerpts, keep their study context and label them as recorded results. |
| Inter | Include the copyright and unmodified OFL 1.1 text accompanying the exact Fontsource release used in the bundle. |
| Server and browser dependencies | Collect the upstream copyright and license texts for actual shipped packages, including applicable Apache NOTICE files and bundled code. Use the assessment's observed dependency list as the starting inventory. |
| Sharp and native dependencies | Confirm actual platform packages, bundled libraries and their license terms. Supply the notices and satisfy any applicable source and relinking obligations for components shipped under LGPL. |
| Media | The current showcase scope excludes farm images, the brand mark, and dataset imagery or footage. The owner previously approved the henhouse illustration, which remains outside the current image-free design. |

Build `cL-5AA_UpzqdVl85ytV53` excludes the farm images and brand mark. Recorded numerical evidence is attributed to the versioned Phase 9A snapshot and its source reports. Fourteen upstream license files, including Inter OFL, were copied from installed packages into the standalone artifact's `THIRD_PARTY_LICENSES` directory. Verify direct notices for `@next/env` and `client-only`, bundled browser dependencies, and Sharp/libvips distribution obligations before publishing. The backend container security gate remains **FAIL**, and public inference remains **BLOCKED**.

The same directory now includes 131 upstream notice files from the matching Next.js 16.4.6 compiled distribution. This set covers the notices shipped with that directory. Mapping the other browser bundle dependencies to their notices remains pending.

Sharp 0.35.6 declares Apache-2.0. The Windows x64 package declares Apache-2.0 and LGPL-3.0-or-later. The retained build includes its native addon and package metadata. It omits the two libvips DLLs and cannot load Sharp in place. If a publication bundle includes the DLLs, match their versions to their upstream notices and document the corresponding source and library replacement arrangements before distribution. See the [Sharp build notices](https://github.com/lovell/sharp-libvips/blob/main/THIRD-PARTY-NOTICES.md) and [Windows packaging description](https://github.com/lovell/sharp-libvips#readme).
