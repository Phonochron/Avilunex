# Release checklist

- Verify Python and frontend metadata, lockfiles, frozen checkpoint, and ONNX hashes.
- Reproduce clean installs and verify model provisioning.
- Review the [test matrix](../reports/system/test_matrix.json) and validate the local image and video browser flows with licensed fixtures.
- Assess resource limits, portability, recovery, and dependency advisories for the intended release profile.
- Inspect tracked files for weights, media, credentials, databases, and private artifacts.
- Keep scientific claims tied to the original split and protocol. Field video accuracy is unevaluated.
- Obtain approval for trained-weight distribution, public inference, and required notices.
- Implement and test the deployment security controls before enabling public access.
- Bump version and commit only after the Phase 8 gate passes.
