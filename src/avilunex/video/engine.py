"""Stream decoded frames through the still image analytics engine."""

import json
from collections import Counter
from collections.abc import Callable
from dataclasses import asdict
from math import isfinite
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from PIL import Image

from avilunex.analytics.engine import LIMITATIONS, Engine
from avilunex.video.decoder import Decoder, Frame
from avilunex.video.exporter import Rows, VideoWriter
from avilunex.video.sampling import Sampler
from avilunex.video.schemas import VideoSettings
from avilunex.video.temporal import Temporal

OVERLAYS = {"boxes": "annotated.jpg", "grid": "grid_overlay.jpg", "density": "density_overlay.jpg"}


class VideoEngine:
    def __init__(self, analytics: Engine, settings: VideoSettings) -> None:
        self.analytics = analytics
        self.settings = settings

    def analyze(
        self,
        path: Path,
        output: Path,
        *,
        export: bool = False,
        max_frames: int | None = None,
        max_seconds: float | None = None,
        fallback_fps: float | None = None,
        progress: Callable[[int, float, float], None] | None = None,
        stop: Callable[[], str | None] | None = None,
        max_pixels: int | None = None,
        max_samples: int | None = None,
    ) -> dict:
        if max_frames is not None and (type(max_frames) is not int or max_frames < 1):
            raise ValueError("Frame limit must be a positive integer")
        if max_seconds is not None and (not isfinite(max_seconds) or max_seconds <= 0):
            raise ValueError("Duration limit must be finite and positive")
        if not path.is_file():
            raise FileNotFoundError("Input video does not exist")
        output.mkdir(parents=True, exist_ok=False)
        started = perf_counter()
        temporal = Temporal(self.settings.rolling_window)
        sampler = Sampler(self.settings.analysis_fps)
        decoder = Decoder(path, fallback_fps)
        timings = Counter()
        warnings = []
        source, exported, writer = {}, None, None
        first = last = None
        stop_reason = "end_of_stream"
        fault = None
        try:
            with Rows(output) as rows, decoder:
                if export:
                    fps = min(self.settings.analysis_fps or decoder.fps, decoder.fps)
                    writer = VideoWriter(output / "annotated.mp4", fps)
                for frame in decoder:
                    reason = stop() if stop else None
                    if reason:
                        stop_reason = reason
                        fault = reason
                        break
                    if (
                        max_pixels is not None
                        and frame.bgr.shape[0] * frame.bgr.shape[1] > max_pixels
                    ):
                        stop_reason = fault = "pixel_limit"
                        break
                    if first is None:
                        first = frame.timestamp
                    if max_seconds is not None and frame.timestamp - first >= max_seconds:
                        stop_reason = "duration_limit"
                        break
                    last = frame.timestamp
                    if sampler.select(frame.timestamp):
                        row, image = self._analyze_frame(frame, temporal, timings, export)
                        before = perf_counter()
                        rows.write(row)
                        timings["output_writing"] += perf_counter() - before
                        if writer and image:
                            writer.write(image, frame.timestamp, row["visible_count"])
                        if progress and (temporal.count.samples + temporal.failed) % 10 == 0:
                            progress(
                                temporal.count.samples,
                                frame.timestamp,
                                temporal.count.samples / (perf_counter() - started),
                            )
                        if (
                            max_samples is not None
                            and temporal.count.samples + temporal.failed >= max_samples
                        ):
                            stop_reason = "sample_limit"
                            break
                    if max_frames is not None and decoder.decoded >= max_frames:
                        stop_reason = "frame_limit"
                        break
                source = decoder.metadata()
        except (Exception, KeyboardInterrupt) as error:  # noqa: BLE001 - Keep the partial job.
            fault = type(error).__name__
            warnings.append(_failure("Processing stopped", error))
            stop_reason = "interrupted" if isinstance(error, KeyboardInterrupt) else "error"
        if decoder.status == "SHORT_READ":
            warnings.append("Decoder returned fewer frames than reported; input may be incomplete")
        if decoder.status == "EMPTY":
            warnings.append("No frames could be decoded")
        if temporal.failed:
            warnings.append(f"{temporal.failed} sampled frame analyses failed")
        if decoder.estimated:
            warnings.append("Some source timestamps were estimated using FPS")
        if writer:
            before = perf_counter()
            try:
                exported = writer.close()
            except (Exception, KeyboardInterrupt) as error:  # noqa: BLE001 - Report export failure.
                fault = type(error).__name__
                warnings.append(_failure("Export verification failed", error))
            timings["encoding"] = writer.seconds
            timings["export_finalize_and_verify"] = perf_counter() - before
        if not source and hasattr(decoder, "shape"):
            source = decoder.metadata()
        duration = None if last is None else last - first + 1 / decoder.fps
        elapsed = perf_counter() - started
        analyzed = temporal.count.samples
        status = "OK" if analyzed else "FAILED"
        if analyzed and (fault or temporal.failed or decoder.status == "SHORT_READ"):
            status = "PARTIAL"
        artifacts = {
            name.split(".")[0]: name
            for name in ("frame_analytics.jsonl", "timeseries.csv")
            if (output / name).is_file()
        }
        if exported:
            artifacts["annotated_video"] = "annotated.mp4"
        result = {
            "schema_version": "1.0",
            "analysis_id": uuid4().hex,
            "status": status,
            "stop_reason": stop_reason,
            "source": source,
            "model": self.analytics.detector.metadata,
            "analytics": asdict(self.analytics.settings),
            "sampling": {
                **asdict(self.settings),
                "max_frames": max_frames,
                "max_seconds": max_seconds,
                "effective_fps": analyzed / duration if duration else None,
            },
            "decoded_frames": decoder.decoded,
            "analyzed_frames": analyzed,
            "analyzed_video_duration_seconds": duration,
            **temporal.summary(),
            "performance": {
                **{
                    key: timings[key]
                    for key in (
                        "inference",
                        "analytics",
                        "rendering",
                        "encoding",
                        "output_writing",
                        "export_finalize_and_verify",
                    )
                },
                "decoding": decoder.decode_seconds,
                "total_seconds": elapsed,
                "analyzed_frames_per_second": analyzed / elapsed,
                "decoded_frames_per_second": decoder.decoded / elapsed,
                "real_time_factor": elapsed / duration if duration else None,
            },
            "export": exported,
            "warnings": warnings,
            "artifacts": artifacts,
            "limitations": LIMITATIONS
            + [
                "Counts are per sampled frame; repeated detections are not unique animals.",
                "Sparse sampling and rolling means can hide brief changes.",
                "TVD assumes a stable view and does not track individuals.",
                "OpenCV timestamps and frame counts are backend estimates, especially for VFR.",
            ],
        }
        with (output / "video_summary.json").open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2, allow_nan=False)
        return result

    def _analyze_frame(
        self, frame: Frame, temporal: Temporal, timings: Counter, export: bool
    ) -> tuple[dict, Image.Image | None]:
        record = {
            "frame_index": frame.index,
            "timestamp_seconds": frame.timestamp,
            "timestamp_provenance": frame.provenance,
        }
        try:
            result, _, visuals = self.analytics.analyze_frame(
                frame.bgr, visualize=export and self.settings.overlay != "none"
            )
        except Exception as error:  # noqa: BLE001 - Preserve failed samples as explicit rows.
            temporal.failed += 1
            return record | {
                "status": "FAILED",
                "error": type(error).__name__,
                "visible_count": None,
            }, None
        duration = result["durations_ms"]
        timings["inference"] += duration["inference"] / 1000
        timings["rendering"] += duration["visualization"] / 1000
        timings["analytics"] += (
            duration["total"] - duration["inference"] - duration["visualization"]
        ) / 1000
        grid, sci = result["grid"], result["concentration"]
        row = record | {
            "status": "OK",
            "device": self.analytics.detector.metadata["device"],
            **result["counting"],
            **temporal.add(result, frame.timestamp),
            "grid": grid,
            "concentration": sci,
            "density": result["density"],
            "concentration_index": sci["index"],
            "peak_zone_count": grid["peak_count"],
            "peak_zone_share": grid["peak_share"],
            "occupied_zone_ratio": grid["occupied_ratio"],
            "inference_ms": duration["inference"],
            "analysis_ms": duration["total"],
        }
        if self.settings.include_detections:
            row["detections"] = result["detections"]
        image = None
        if export:
            image = visuals.get(OVERLAYS.get(self.settings.overlay))
            if image is None:
                image = Image.fromarray(frame.bgr[:, :, ::-1])
        return row, image


def _failure(message: str, error: BaseException) -> str:
    # Exported summaries keep paths private; codec and exception type remain diagnostic.
    detail = str(error) if isinstance(error, (ValueError, RuntimeError)) else type(error).__name__
    return f"{message}: {detail}"
