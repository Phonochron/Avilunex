"""Measure bounded HTTP workloads against a loopback Avilunex instance."""

import argparse
import csv
import json
import shutil
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from math import ceil
from pathlib import Path
from statistics import mean, median
from time import monotonic, perf_counter, sleep

import httpx
import psutil

from avilunex.training.config import ROOT


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--pid", type=int)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--soak", action="store_true", help="Run the configured sustained workload")
    args = parser.parse_args()
    protocol = json.loads((ROOT / "configs/testing/system_test.yaml").read_text(encoding="utf-8"))
    image = args.image.read_bytes()
    process = psutil.Process(args.pid) if args.pid else None
    results = []
    stopped_for_resources = False

    with httpx.Client(
        base_url=f"http://127.0.0.1:{args.port}", timeout=30, trust_env=False
    ) as client:
        client.get("/ready").raise_for_status()

        def request(kind: str) -> tuple[int, float, int]:
            started = perf_counter()
            response = (
                client.get("/health")
                if kind == "health"
                else client.post("/api/v1/analyze/image", files={"file": ("fixture.jpg", image)})
            )
            if kind == "image" and response.is_success:
                data = response.json()
                assert data["grid"]["total"] == data["counting"]["visible_count"]
            elapsed = (perf_counter() - started) * 1000
            return response.status_code, elapsed, process.memory_info().rss if process else 0

        def record(name: str, samples: list[tuple[int, float, int]], seconds: float) -> None:
            statuses = Counter(code for code, _, _ in samples)
            timings = sorted(ms for code, ms, _ in samples if 200 <= code < 300)
            results.append(
                {
                    "workload": name,
                    "requests": len(samples),
                    "successes": len(timings),
                    "expected_rejections": statuses.get(503, 0)
                    if name.startswith("concurrent")
                    else 0,
                    "unexpected_failures": len(samples)
                    - len(timings)
                    - (statuses.get(503, 0) if name.startswith("concurrent") else 0),
                    "statuses": json.dumps(dict(statuses), sort_keys=True),
                    "mean_ms": round(mean(timings), 3) if timings else "",
                    "median_ms": round(median(timings), 3) if timings else "",
                    "p95_ms": round(timings[ceil(0.95 * len(timings)) - 1], 3) if timings else "",
                    "successes_per_second": round(len(timings) / seconds, 3),
                    "peak_sampled_rss_mib": round(max(rss for _, _, rss in samples) / 2**20, 3)
                    if process
                    else "",
                }
            )

        for name, kind, count, clients in [
            ("idle_health", "health", protocol["health_requests"], 1),
            ("single_image", "image", 1, 1),
            ("sequential_image", "image", protocol["sequential_image_requests"], 1),
            *(
                (f"concurrent_{n}", "image", n * protocol["requests_per_client"], n)
                for n in protocol["concurrent_clients"]
            ),
        ]:
            started = perf_counter()
            with ThreadPoolExecutor(max_workers=clients) as pool:
                samples = list(pool.map(request, [kind] * count))
            record(name, samples, perf_counter() - started)

        if args.video:
            started = perf_counter()
            with args.video.open("rb") as stream:
                upload = client.post(
                    "/api/v1/analyze/video", files={"file": ("fixture.mp4", stream)}
                )
            upload.raise_for_status()
            job = upload.json()
            deadline = monotonic() + 120
            rss = 0
            while monotonic() < deadline:
                state = client.get(job["status_url"]).json()
                rss = max(rss, process.memory_info().rss) if process else 0
                if state["status"] not in {"QUEUED", "RUNNING"}:
                    break
                sleep(0.2)
            elapsed = perf_counter() - started
            if state["status"] != "SUCCEEDED":
                raise RuntimeError(f"Video did not succeed: {state['status']}")
            result = client.get(job["result_url"]).json()
            response = client.get(
                result["artifact_urls"]["annotated_video"], headers={"Range": "bytes=0-255"}
            )
            assert response.status_code == 206 and len(response.content) == 256
            record("short_video_job", [(upload.status_code, elapsed * 1000, rss)], elapsed)

        if args.soak:
            started = monotonic()
            samples = []
            deadline = started + protocol["soak_seconds"]
            while monotonic() < deadline:
                if (
                    psutil.virtual_memory().available
                    < protocol["minimum_available_ram_mib"] * 2**20
                    or shutil.disk_usage(args.output.parent).free
                    < protocol["minimum_free_disk_mib"] * 2**20
                ):
                    print("Soak stopped at the configured resource threshold", flush=True)
                    stopped_for_resources = True
                    break
                samples.append(request("image"))
                sleep(min(protocol["soak_interval_seconds"], max(0, deadline - monotonic())))
            if samples:
                name = "soak_interrupted" if stopped_for_resources else "soak"
                record(name, samples, monotonic() - started)

    with args.output.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    return int(stopped_for_resources or any(row["unexpected_failures"] for row in results))


if __name__ == "__main__":
    raise SystemExit(main())
