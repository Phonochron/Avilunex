"""Start one local Avilunex API process."""

import argparse
import os
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", choices=("pytorch", "onnx"))
    parser.add_argument("--device", choices=("cpu", "cuda"))
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--storage", type=Path)
    parser.add_argument("--profile", choices=("local", "portfolio", "deployment"), default="local")
    parser.add_argument("--model", type=Path, help="Trusted local ONNX artifact")
    args = parser.parse_args()
    if args.profile == "deployment":
        parser.error(
            "Deployment is disabled until authentication and job ownership are configured."
        )
    demo = None
    if args.profile == "portfolio":
        origin = os.environ.get("AVILUNEX_DEMO_ORIGIN", "")
        code = os.environ.get("AVILUNEX_DEMO_CODE", "")
        if not origin or len(code) < 20:
            parser.error("Configure AVILUNEX_DEMO_ORIGIN and a random AVILUNEX_DEMO_CODE")
        if args.device == "cuda" or args.backend == "pytorch":
            parser.error("Portfolio mode uses the verified ONNX CPU profile")
        if args.model is None:
            parser.error("Portfolio mode requires --model pointing to the trusted ONNX artifact")
        demo = (origin, code)

    import uvicorn

    from avilunex.api.main import create_app
    from avilunex.api.settings import Settings, runtime_defaults
    from avilunex.inference.backend import create_detector

    settings = Settings.load(args.profile)
    if args.storage:
        settings = settings.model_copy(update={"storage": args.storage})
    chosen = runtime_defaults(args.device)
    backend = args.backend or chosen["backend"]
    app = create_app(
        settings, lambda: create_detector(backend, chosen["device"], args.model), demo=demo
    )
    uvicorn.run(app, host="127.0.0.1", port=args.port, workers=1, proxy_headers=False)


if __name__ == "__main__":
    main()
