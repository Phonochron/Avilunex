# Phase 5 real-video verification

Three fixed-camera poultry recordings from the [checksum-verified NESTLER release](../../docs/NESTLER_VIDEO_PROVENANCE.md) were selected for lighting, scale and occlusion differences. Each is byte-identical to its counterpart in the original eight-video local subset. The Phase 5 pipeline used YOLO11n at 640 pixels, FP32, confidence 0.45, NMS IoU 0.50, max_det 150 and class 0 Chicken. The checkpoint SHA-256 was `73ede7bc2c4aca8aa333985737db81072524564637a038d6677826546cfc4359`.

## Independent decoding audit

FFmpeg 9.0.2 identified the originals as MPEG program streams containing H.264, despite their MP4 suffix. OpenCV's reported count exceeded the number of decoded frames for all three. FFmpeg strict decoding exited 0, recorded no decode errors, and counted exactly as many output frames as OpenCV. The discrepancy arose from unreliable count metadata or estimates, with no evidence of OpenCV dropping frames or detected bitstream corruption. The standalone FFprobe executable was unavailable. Frame counts and timestamps below come from FFmpeg's `showinfo`, and stream estimates come from the FFmpeg input metadata.

| Clip | Size | OpenCV FPS / FFmpeg nominal tbr | Approx. average decoded FPS | FFmpeg reported duration | Relative FFmpeg timestamp range | OpenCV reported / decoded | FFmpeg strict decoded |
| --- | --- | --- | ---: | ---: | --- | --- | ---: |
| 1 | 640 × 360 | 20 / 25 | 19.97 | 69.58 s | 0–69.503 s | 1,392 / 1,389 | 1,389 |
| 2 | 1920 × 1080 | 25 / 25 | 19.91 | 30.28 s | 0–30.233 s | 757 / 603 | 603 |
| 3 | 1280 × 720 | 30 / 30 | 20.00 | 40.20 s | 0–40.126 s | 1,206 / 804 | 804 |

Average decoded FPS estimates use frame count divided by reported stream duration. Twenty local clips passed the independent strict decode with the same counts as OpenCV. The twenty-first clip, supplied by the verified release, separately passed strict FFmpeg decoding with 375 frames.

| Clip | Original filename | Original SHA-256 | MP4 derivative SHA-256 |
| --- | --- | --- | --- |
| 1 | `10.2.39.192_01_20250314074931602.mp4` | `227b9852aa99fe87cc9f5afcbca29e91b911fc4a755192e6d826e63da664b507` | `8c1351efd1f208f8f9fd8193bd5938b263b81bd58a0d600298a210b26e54c349` |
| 2 | `20250318_20250318175939_20250318180009_175940.mp4` | `585384ad34c0777a2f97f98fb494b4b3e43021d940b7b6e1686efcc7b1006c23` | `ff365264b28127fa7d67620ee25dcfb95860b0c66c5cd7fb10a1f8c54d82c2c5` |
| 3 | `20250320_20250320125521_20250320125601_125521.mp4` | `7099ddb61216e15de89407e2cb2eaeb7b3dbd5a10a67ae7ef8dac0fe96e2795a` | `4964ed2e450e2724bad6e3a74c169096ab067e3cddbd5ed963a434d8b2a9899b` |

The correction was a video-only stream copy to new MP4 files. It did not re-encode or trim frames. Each derivative matched the source on the SHA-256 of the full decoded BGR sequence and on every OpenCV timestamp. Strict FFmpeg decoded each derivative with the same count and timestamp endpoints as the source, and OpenCV reported and decoded exactly that count and ended with `EOF`. The conservative `SHORT_READ` policy remains in place for arbitrary unverified inputs. Existing partial job records remain intact.

```powershell
ffmpeg -nostdin -v error -xerror -i ORIGINAL -map 0:v:0 -c:v copy -an -n DERIVATIVE.mp4
ffmpeg -hide_banner -nostdin -xerror -err_detect explode -i DERIVATIVE.mp4 -map 0:v:0 -an -vf showinfo -fps_mode passthrough -f null -
.venv/Scripts/python.exe scripts/analyze_video.py --video DERIVATIVE.mp4 --output-dir NEW_OUTPUT --device cpu --export sampled --overlay boxes
```

Use `--device cuda` for the CUDA run. The CLI uses the default rate of 2 FPS. The benchmark used one reused engine per device with four PyTorch CPU threads and three warmup inferences.

## CPU and CUDA integration

All six jobs finished `OK` at end-of-stream. Across 282 samples per device, source indices and timestamps matched the 2 FPS sampler and were strictly increasing. JSONL and CSV agreed on indices, timestamps and counts. Counts equaled grid sums and detection totals, density mass matched within 1e-9, and SCI/TVD met their bounds and availability rules. Per-frame predictions and spatial outputs matched the previous run on each device. CPU and CUDA counts agreed for 280 of 282 corresponding timestamps. All six exports independently reopened, decoded every sampled frame, and matched their original dimensions and 2 FPS.

| Clip | Samples per device | CPU seconds / RTF / peak RSS MiB | CUDA seconds / RTF / peak RSS MiB |
| --- | ---: | --- | --- |
| 1 | 140 | 13.463 / 0.194 / 670.8 | 6.318 / 0.091 / 1,287.0 |
| 2 | 61 | 13.050 / 0.431 / 911.8 | 15.220 / 0.503 / 1,508.3 |
| 3 | 81 | 10.803 / 0.269 / 781.3 | 12.315 / 0.307 / 1,324.7 |

RTF divides total job time by the observed source duration. Time includes rendering, encoding and reopening the export. RSS is a process-wide peak sampled every 50 ms and includes loaded runtimes. PyTorch CUDA peak allocated and reserved memory were 69,124,096 and 92,274,688 bytes on each clip. The output artifacts and exact stage timings are stored locally in `artifacts/video/nestler_official_15063494/`, with aggregates in `successful_runs.json`.

The full suite passed (65 tests), Ruff lint and formatting passed (83 files), and the offline lock check resolved 158 packages. The package import and checkpoint checksum verification passed at version 0.6.0. Existing tests exercise valid EOF, decoder errors, missing FPS metadata, short reads and partial output preservation. The remux and byte-level parity checks exercised the metadata mismatch on genuine videos without changing production decoder behavior.

## Prediction review and limitations

Three timestamps per clip were inspected. Bright regions and pen structures in clip 1 produced false positives. Small birds in the wide view of clip 2 were missed, and equipment appeared in some boxes. In clip 3, drinkers were sometimes detected and birds near the railing or other birds were missed. The remuxed inputs reproduce the previously inspected predictions on the same device. Field counting accuracy is **NOT EVALUATED**. No independently verified frame annotations were supplied, and the model was frozen throughout.
