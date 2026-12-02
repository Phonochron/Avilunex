"""Measure bounded HTTP workloads against a loopback Avilunex instance."""

import argparse
import csv
import json
import os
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


def benchmark_release(
    args: argparse.Namespace, image: bytes, process: psutil.Process | None
) -> int:
    """Use the same bounded workload for trusted local and protected portfolio profiles."""
    origin = f"http://127.0.0.1:{args.port}"
    portfolio = args.release_profile == "portfolio"
    headers = {"Origin": origin, "X-Avilunex-CSRF": "1"} if portfolio else {}
    with httpx.Client(base_url=origin, timeout=30, trust_env=False) as client:
        client.get("/ready").raise_for_status()
        samples: dict[str, list[float]] = {}
        peak = 0

        def measure(label: str, expected: int, method: str, path: str, **kwargs):
            nonlocal peak
            started = perf_counter()
            response = client.request(method, path, **kwargs)
            elapsed = (perf_counter() - started) * 1000
            if process is not None:
                peak = max(peak, process.memory_info().rss)
            if response.status_code != expected:
                raise RuntimeError(f"{label}: expected {expected}, got {response.status_code}")
            samples.setdefault(label, []).append(elapsed)
            return response

        if portfolio:
            code = os.environ["AVILUNEX_DEMO_CODE"]
            measure("login", 200, "POST", "/api/v1/demo", headers=headers, json={"code": code})
            for _ in range(15):
                measure("session_status", 200, "GET", "/api/v1/demo")
        for _ in range(10):
            result = measure(
                "image",
                200,
                "POST",
                "/api/v1/analyze/image",
                headers=headers,
                files={"file": ("fixture.jpg", image)},
            ).json()
            assert result["grid"]["total"] == result["counting"]["visible_count"]
        endpoint = f"/api/v1/jobs/{result['job_id']}"
        for _ in range(15):
            measure("job_status", 200, "GET", endpoint)
        quota = None
        if portfolio:
            limited = measure("image_quota", 429, "POST", "/api/v1/analyze/image", headers=headers)
            quota = int(limited.headers["retry-after"])
        with args.video.open("rb") as stream:
            job = measure(
                "video_submission",
                202,
                "POST",
                "/api/v1/analyze/video",
                headers=headers,
                files={"file": ("fixture.mp4", stream)},
            ).json()
        deadline = monotonic() + 120
        while monotonic() < deadline:
            state = measure("video_poll", 200, "GET", job["status_url"]).json()
            if state["status"] not in {"QUEUED", "RUNNING"}:
                break
            sleep(0.2)
        if state["status"] != "SUCCEEDED":
            raise RuntimeError(f"Video did not succeed: {state['status']}")
        result = measure("video_result", 200, "GET", job["result_url"]).json()
        for _ in range(15):
            result_range = measure(
                "artifact_range",
                206,
                "GET",
                result["artifact_urls"]["annotated_video"],
                headers={"Range": "bytes=0-255"},
            )
            assert len(result_range.content) == 256
    evidence = {
        "profile": args.release_profile,
        "peak_sampled_rss_mib": peak / 2**20 if process else None,
        "retry_after_seconds": quota,
        "metrics": {
            label: {
                "count": len(values),
                "median_ms": median(values),
                "p95_ms": sorted(values)[ceil(0.95 * len(values)) - 1],
            }
            for label, values in samples.items()
        },
    }
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(evidence, stream, indent=2)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--pid", type=int)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--soak", action="store_true", help="Run the configured sustained workload")
    parser.add_argument("--release-profile", choices=("local", "portfolio"))
    args = parser.parse_args()
    protocol = json.loads((ROOT / "configs/testing/system_test.yaml").read_text(encoding="utf-8"))
    image = args.image.read_bytes()
    process = psutil.Process(args.pid) if args.pid else None
    if args.release_profile:
        if args.video is None:
            parser.error("--release-profile requires --video")
        return benchmark_release(args, image, process)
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
