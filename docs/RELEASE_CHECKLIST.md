# Release checklist

- Verify Python and frontend metadata, lockfiles, frozen checkpoint, and ONNX hashes.
- Reproduce clean installs and verify model provisioning.
- Review the [test matrix](../reports/system/test_matrix.json) and validate the local image and video browser flows with licensed fixtures.
- Assess resource limits, portability, recovery, and dependency advisories for the intended release profile.
- Inspect tracked files for weights, media, credentials, databases, and private artifacts.
- Keep scientific claims tied to the original split and protocol. Field video accuracy is unevaluated.
- Obtain approval for trained-weight distribution, public inference, and required notices.
- Verify portfolio authentication, cross-session ownership, Range behavior and quotas in a controlled browser test.
- Verify target-host TLS, gateway routing, cache bypass, decoder isolation and operator monitoring before enabling public access.
- Separate technical readiness from public inference rights. If those rights remain unresolved, prepare an attributed showcase with clearly labeled recorded results and documented local inference.
- Keep Phase 9A at 0.9.0 and decide the final release version in a separately authorized phase.
