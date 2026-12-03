"""Package the reviewed Phase 9C export without rebuilding or uploading it."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from shutil import copyfile

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "frontend" / "out"
REVIEWED_SHA256 = "a18fc7f3f32112ff1c9ed29d3a82c57f97e9670b99375c7356986010c02e7f53"
ROUTES = ("image", "video", "spatial", "lab", "system")


def prepare(destination: Path) -> None:
    files = sorted((p for p in EXPORT.rglob("*") if p.is_file()), key=lambda p: p.as_posix())
    manifest = "".join(
        f"{sha256(path.read_bytes()).hexdigest()}  {path.relative_to(EXPORT).as_posix()}\n"
        for path in files
    )
    if sha256(manifest.encode()).hexdigest() != REVIEWED_SHA256:
        raise SystemExit("Showcase export differs from the reviewed publication inventory.")

    output = destination / ".vercel" / "output"
    output.mkdir(parents=True)
    for path in files:
        target = output / "static" / path.relative_to(EXPORT)
        target.parent.mkdir(parents=True, exist_ok=True)
        copyfile(path, target)
    routes = [
        {"src": "^/$", "dest": "/index.html"},
        {"src": "^/workspace/?$", "dest": "/workspace/index.html"},
        *(
            {"src": f"^/workspace/{route}/?$", "dest": f"/workspace/{route}/index.html"}
            for route in ROUTES
        ),
        {"handle": "filesystem"},
        {"src": "^/.*$", "dest": "/404.html", "status": 404},
    ]
    (output / "config.json").write_text(
        json.dumps({"version": 3, "routes": routes}, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Prepared {len(files)} static files. Manifest SHA-256: {REVIEWED_SHA256}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    prepare(parser.parse_args().destination)
