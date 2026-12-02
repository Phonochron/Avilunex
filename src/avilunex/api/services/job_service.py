"""Bounded, single process job execution with cooperative cancellation."""

import logging
from pathlib import Path
from queue import Empty, Queue
from threading import Event, Lock, Thread
from time import monotonic, time
from typing import BinaryIO
from uuid import uuid4

from avilunex.analytics.engine import Engine
from avilunex.api.errors import ApiError
from avilunex.api.security.authorization import authorize_job
from avilunex.api.services.image_service import analyze_image
from avilunex.api.services.video_service import browser_playback, validate_video, video_engine
from avilunex.api.settings import Settings
from avilunex.api.storage.artifact_store import ArtifactStore
from avilunex.api.storage.job_repository import JobRepository

LOG = logging.getLogger(__name__)


class Jobs:
    def __init__(self, analytics: Engine, settings: Settings) -> None:
        self.analytics, self.settings = analytics, settings
        self.store = ArtifactStore(settings.storage, settings.quota_bytes)
        self.repo = JobRepository(self.store.root / "jobs.db")
        self._recover()
        self.queue: Queue[tuple[str, Path, float, bool, bool]] = Queue(settings.queue_capacity)
        self.closed = Event()
        self.guard = Lock()
        self.cancelled: dict[str, Event] = {}
        self.image_slot = Lock()
        self.worker = Thread(target=self._work, name="avilunex-video", daemon=True)
        self.worker.start()

    def close(self) -> None:
        self.closed.set()
        self.worker.join()
        self._recover()

    def _recover(self) -> None:
        for job, kind in self.repo.recover():
            try:
                folder = self.store.folder(job)
            except ApiError:
                LOG.warning("Skipped upload cleanup for invalid job storage")
                continue
            name = "upload.image" if kind == "image" else "upload.mp4"
            self._remove_upload(folder / name)

    def _cleanup(self) -> None:
        for job in self.repo.expired(time() - self.settings.retention_seconds):
            if job not in self.cancelled and self.store.delete(job):
                self.repo.delete(job)

    def get(self, job: str, owner: str | None = None) -> dict:
        result = self.repo.get(job)
        authorize_job(result, owner)
        self.store.folder(job)
        result.pop("owner", None)
        url = f"/api/v1/jobs/{job}"
        return result | {"status_url": url, "result_url": f"{url}/result"}

    def image(self, stream: BinaryIO, visualize: bool, owner: str | None = None) -> dict:
        if not self.image_slot.acquire(blocking=False):
            raise ApiError(503, "Image analysis is busy")
        job = uuid4().hex
        try:
            with self.guard:
                self._cleanup()
                path = self.store.upload(job, stream, "upload.image", self.settings.max_image_bytes)
                self.repo.create(job, "image", "RUNNING", owner)
            result = analyze_image(
                self.analytics, path, path.parent / "output", self.settings.max_pixels, visualize
            )
            if self.store.available() < 0:
                raise ApiError(507, "Local storage quota reached")
            self.repo.transition(job, "RUNNING", "SUCCEEDED")
            return result | {
                "job_id": job,
                "artifact_urls": {
                    name: f"/api/v1/jobs/{job}/artifacts/{name}" for name in result["artifacts"]
                },
            }
        except BaseException:
            self.repo.transition(job, "RUNNING", "FAILED", "image_analysis_failed")
            self.store.delete(job)
            raise
        finally:
            try:
                self._remove_upload(self.store.folder(job) / "upload.image")
            finally:
                self.image_slot.release()

    def submit(
        self,
        stream: BinaryIO,
        fps: float,
        export: bool,
        browser_export: bool = False,
        owner: str | None = None,
    ) -> dict:
        if fps > self.settings.max_video_fps:
            raise ApiError(422, "Sampling rate exceeds the service limit")
        with self.guard:
            self._cleanup()
            if owner is not None and self.repo.has_active_video(owner):
                raise ApiError(
                    429, "Finish the active video job first", headers={"Retry-After": "5"}
                )
            if self.queue.full() or self.closed.is_set():
                raise ApiError(503, "Video queue is full")
            job = uuid4().hex
            try:
                path = self.store.upload(job, stream, "upload.mp4", self.settings.max_video_bytes)
                validate_video(path, self.settings)
                self.repo.create(job, "video", "QUEUED", owner)
                self.cancelled[job] = Event()
                self.queue.put_nowait((job, path, fps, export, browser_export))
            except Exception:
                self.repo.transition(job, "QUEUED", "FAILED", "submission_failed")
                self.cancelled.pop(job, None)
                self.store.delete(job)
                raise
            return self.get(job, owner)

    def cancel(self, job: str, owner: str | None = None) -> dict:
        with self.guard:
            state = self.get(job, owner)
            event = self.cancelled.get(job)
            if event is not None and state["status"] in {"QUEUED", "RUNNING"}:
                event.set()
                self.repo.transition(job, "QUEUED", "CANCELLED", "cancelled")
            return self.get(job, owner)

    def _work(self) -> None:
        interval = self.settings.cleanup_interval_seconds
        next_cleanup = monotonic()
        while not self.closed.is_set():
            if interval and monotonic() >= next_cleanup:
                try:
                    with self.guard:
                        self._cleanup()
                except (ApiError, OSError):
                    LOG.warning("Periodic job retention cleanup could not complete")
                next_cleanup = monotonic() + interval
            try:
                job, path, fps, export, browser_export = self.queue.get(timeout=0.2)
            except Empty:
                continue
            try:
                if self.repo.transition(job, "QUEUED", "RUNNING"):
                    self._run_video(job, path, fps, export, browser_export)
            except Exception:
                LOG.exception("Video job failed")
                self.repo.transition(job, "RUNNING", "FAILED", "processing_error")
            finally:
                self._remove_upload(path)
                with self.guard:
                    self.cancelled.pop(job, None)
                self.queue.task_done()

    @staticmethod
    def _remove_upload(path: Path) -> None:
        try:
            path.unlink(missing_ok=True)
        except OSError:
            LOG.warning("Could not remove job upload; retention will retry")

    def _run_video(
        self, job: str, path: Path, fps: float, export: bool, browser_export: bool
    ) -> None:
        started = monotonic()
        event = self.cancelled[job]
        next_quota = started

        def stop() -> str | None:
            nonlocal next_quota
            now = monotonic()
            if event.is_set() or self.closed.is_set():
                return "cancelled"
            if now - started > self.settings.max_job_seconds:
                return "time_limit"
            if now >= next_quota:
                next_quota = now + 0.5
                if self.store.available() <= 0:
                    return "storage_limit"
            return None

        result = video_engine(self.analytics, fps).analyze(
            path,
            path.parent / "output",
            export=export,
            stop=stop,
            max_seconds=self.settings.max_video_seconds,
            max_frames=self.settings.max_frames,
            max_pixels=self.settings.max_pixels,
            max_samples=self.settings.max_samples,
            progress=lambda count, *_: self.repo.update_progress(job, count, None),
        )
        status = {"OK": "SUCCEEDED", "PARTIAL": "PARTIAL", "FAILED": "FAILED"}[result["status"]]
        reason = result["stop_reason"]
        if self.store.available() < 0 and result.get("export"):
            (path.parent / "output" / "annotated.mp4").unlink()
            result["artifacts"].pop("annotated_video", None)
            result["export"] = None
            if reason != "cancelled":
                reason = result["stop_reason"] = "storage_limit"
                status = result["status"] = "PARTIAL"
        if reason == "cancelled":
            status = "CANCELLED"
        elif reason != "end_of_stream" and status == "SUCCEEDED":
            status = "PARTIAL"
        result["warnings"] = (
            ["Analysis did not cover the full source or produced an incomplete artifact"]
            if status != "SUCCEEDED"
            else []
        )
        if browser_export and result["export"] and status in {"SUCCEEDED", "PARTIAL"}:
            output = path.parent / "output"
            if (
                browser_playback(
                    output,
                    result["export"]["decoded_frames"],
                    result["export"]["timing_fps"],
                    min(90, self.settings.max_job_seconds - (monotonic() - started)),
                )
                and self.store.available() >= 0
            ):
                result["artifacts"]["browser_video"] = "playback.webm"
                result["browser_playback"] = {
                    "codec": "vp9",
                    "derived_from": "annotated.mp4",
                    "timing_fps": result["export"]["timing_fps"],
                    "decoded_frames": result["export"]["decoded_frames"],
                }
            else:
                (output / "playback.webm").unlink(missing_ok=True)
                result["warnings"].append(
                    "Browser companion unavailable; the original export is downloadable"
                )
            if event.is_set():
                reason = result["stop_reason"] = "cancelled"
                status = "CANCELLED"
        summary = path.parent / "output" / "video_summary.json"
        temporary = summary.with_suffix(".tmp")
        from avilunex.api.storage.artifact_store import write_json

        write_json(temporary, result)
        temporary.replace(summary)
        self.repo.update_progress(
            job, result["analyzed_frames"], 1.0 if status == "SUCCEEDED" else None
        )
        self.repo.transition(job, "RUNNING", status, reason)
