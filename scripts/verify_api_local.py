"""Run a bounded real HTTP smoke test with the selected local media and ONNX CPU."""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from statistics import median
from time import monotonic, perf_counter, sleep

import httpx

from avilunex.analytics.engine import Engine
from avilunex.analytics.schemas import Settings
from avilunex.inference.backend import create_detector
from avilunex.inference.detector import load_selected
from avilunex.training.config import ROOT, frozen_rows, load_config
from avilunex.video.decoder import Decoder


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8076)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    _, checkpoint = load_selected()
    _, rows = frozen_rows(load_config())
    row = next(entry for entry in rows if entry["split"] == "val")
    image = checkpoint.parents[2] / "dataset" / row["image"]
    source = ROOT / "artifacts/video/nestler_official_15063494/remux/clip_2.mp4"
    payload = image.read_bytes()
    logs = args.output / "uvicorn.log"
    with logs.open("w", encoding="utf-8") as log:
        server = subprocess.Popen(
            [
                sys.executable,
                str(ROOT / "scripts/serve_api.py"),
                "--backend",
                "onnx",
                "--device",
                "cpu",
                "--port",
                str(args.port),
                "--storage",
                str(args.output / "jobs"),
            ],
            stdout=log,
            stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        try:
            with httpx.Client(
                base_url=f"http://127.0.0.1:{args.port}", timeout=30, trust_env=False
            ) as client:
                until = monotonic() + 30
                while monotonic() < until and server.poll() is None:
                    try:
                        if client.get("/ready").is_success:
                            break
                    except httpx.ConnectError:
                        pass
                    sleep(0.3)
                else:
                    raise RuntimeError("API did not become ready")
                assert client.get("/health").json()["status"] == "ok"
                name = "/api/v1/analyze/image"
                first = client.post(
                    name, files={"file": ("sample.jpg", payload)}, data={"visualize": "true"}
                )
                first.raise_for_status()
                value = first.json()
                assert value["counting"]["visible_count"] == value["grid"]["total"]
                assert client.get(value["artifact_urls"]["annotated.jpg"]).is_success
                http_ms = []
                for _ in range(5):
                    started = perf_counter()
                    response = client.post(name, files={"file": ("sample.jpg", payload)})
                    response.raise_for_status()
                    http_ms.append((perf_counter() - started) * 1000)
                direct_engine = Engine(create_detector("onnx", "cpu"), Settings())
                direct_engine.analyze(image)
                direct_ms = [
                    direct_engine.analyze(image)[0]["durations_ms"]["total"] for _ in range(5)
                ]
                started = perf_counter()
                with source.open("rb") as stream:
                    submission = client.post(
                        "/api/v1/analyze/video", files={"file": ("clip.mp4", stream)}
                    )
                assert submission.status_code == 202, submission.text
                job = submission.json()
                end = monotonic() + 120
                while monotonic() < end:
                    state = client.get(job["status_url"]).json()
                    if state["status"] not in {"QUEUED", "RUNNING"}:
                        break
                    sleep(0.2)
                assert state["status"] == "SUCCEEDED", state
                elapsed = perf_counter() - started
                result = client.get(job["result_url"]).json()
                video = client.get(result["artifact_urls"]["annotated_video"])
                video.raise_for_status()
                path = args.output / "reopened.mp4"
                path.write_bytes(video.content)
                with Decoder(path) as decoded:
                    assert sum(1 for _ in decoded) == state["analyzed_frames"] == 61
                    assert decoded.status == "EOF"
                schema = client.get("/openapi.json").json()
                (ROOT / "docs/openapi.json").write_text(
                    json.dumps(schema, indent=2) + "\n", encoding="utf-8"
                )
                report = {
                    "transport": "loopback HTTP (Uvicorn)",
                    "model": client.get("/api/v1/model").json(),
                    "validation_image_id": row["image_id"],
                    "visible_count": value["counting"]["visible_count"],
                    "image_grid_total": value["grid"]["total"],
                    "http_image_median_ms": median(http_ms),
                    "direct_image_median_ms": median(direct_ms),
                    "http_minus_direct_ms": median(http_ms) - median(direct_ms),
                    "image_trials": len(http_ms),
                    "video_status": state["status"],
                    "video_samples": state["analyzed_frames"],
                    "video_http_elapsed_seconds": elapsed,
                    "source_decoded_frames": result["decoded_frames"],
                    "reopened_output": True,
                }
                output = ROOT / "reports/optimization/api_integration.json"
                output.write_text(
                    json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8"
                )
                print(json.dumps(report, indent=2))
        finally:
            server.terminate()
            try:
                server.wait(timeout=15)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()


if __name__ == "__main__":
    main()
