# Architecture

Use a modular monolith for application logic, with offline training as a separate workflow. Phase 0 provides only a Python package marker, configuration and diagnostics.

| Boundary | Planned responsibility |
| --- | --- |
| Offline experiments | Use notebooks for exploration and Python modules for data preparation, evaluation and reusable experiments. Emit a versioned checkpoint and approved benchmark summary. |
| FastAPI backend | Validate and decode image uploads, load a chosen checkpoint, run inference and apply confidence filtering. Derive counts and grid cells from the accepted boxes. |
| React frontend | Upload images, render boxes and the heatmap, adjust confidence and display benchmark summaries. |
| Artifact interface | Record model ID, digest, input size, class mapping, preprocessing and output settings. The backend consumes this manifest and its approved checkpoint. |

The proposed response contains original dimensions, model version, operating threshold, scored boxes in original-image coordinates, visible count and grid counts. Define a fixed grid boundary convention so a center on an edge is assigned once. The backend owns counting and grid calculations. Keep the model output cap and candidate score floor explicit so threshold changes have a documented valid range.

Use local files for development and manifests. The application owns inference and offline tooling owns training. The MVP needs one backend process and a frontend client. Deployment topology and retention policy can be decided after benchmark and upload constraints are known.
