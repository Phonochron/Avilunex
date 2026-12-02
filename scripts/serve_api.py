"""Start one local Avilunex API process."""

import argparse
from pathlib import Path

import uvicorn

from avilunex.api.main import create_app
from avilunex.api.settings import Settings, runtime_defaults
from avilunex.inference.backend import create_detector


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", choices=("pytorch", "onnx"))
    parser.add_argument("--device", choices=("cpu", "cuda"))
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--storage", type=Path)
    parser.add_argument("--profile", choices=("local", "deployment"), default="local")
    args = parser.parse_args()
    if args.profile == "deployment":
        parser.error(
            "Deployment is disabled until authentication and job ownership are configured."
        )
    settings = Settings.load()
    if args.storage:
        settings = settings.model_copy(update={"storage": args.storage})
    chosen = runtime_defaults(args.device)
    backend = args.backend or chosen["backend"]
    app = create_app(settings, lambda: create_detector(backend, chosen["device"]))
    uvicorn.run(app, host="127.0.0.1", port=args.port, workers=1)


if __name__ == "__main__":
    main()
