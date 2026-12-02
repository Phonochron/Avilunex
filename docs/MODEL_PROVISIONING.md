# Frozen model provisioning

The technical verification uses an operator-provided, trusted ONNX export and its adjacent JSON manifest. A passing checksum confirms identity. The rights decision for hosting or distributing that artifact is recorded separately in [License compliance](LICENSE_COMPLIANCE.md).

| Artifact | SHA-256 |
| --- | --- |
| Source YOLO11n checkpoint | `73ede7bc2c4aca8aa333985737db81072524564637a038d6677826546cfc4359` |
| Verified ONNX export | `b1634d812acd9a4a179b24373b39845658726d6e312633171bc64da8f9cc071e` |

1. Obtain the approved artifact through an authorized channel. The repository contains verification metadata and no model bytes.
2. Copy both files into a private directory readable by the runtime. Give the manifest the same basename with a `.json` suffix. Keep the model directory separate from uploads and mount it read-only when possible.
3. Run `python scripts/verify_model_provisioning.py --model PATH` with the locked production environment. It checks against committed export evidence, opens the CPU provider and runs a warm-up inference. A missing or mismatched file fails verification.
4. Start the portfolio profile with the same explicit model path. Verify `/ready` before allowing traffic. Neither PyTorch nor its checkpoint is needed for this startup path.

The frozen contract is YOLO11n at 640 pixels, FP32, confidence 0.45, NMS IoU 0.50, max 150 detections and one class, `0 → Chicken`. The source checkpoint can be used by authorized operators to reproduce the export in the separated local toolchain. Re-exporting does not establish the same artifact identity or distribution rights by itself.

Local provisioning was exercised with the already available trusted bytes. An authorized artifact distribution channel for new operators and host provisioning remain open.
