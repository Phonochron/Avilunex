import json

from fastapi import APIRouter, Request
from fastapi.responses import FileResponse

from avilunex.api.dependencies import JobService
from avilunex.api.errors import ApiError
from avilunex.api.schemas import Job
from avilunex.api.security.authorization import owner

router = APIRouter(prefix="/jobs")


def finalized(state: dict) -> None:
    if state["status"] in {"QUEUED", "RUNNING"}:
        raise ApiError(409, "Job is not finished")


@router.get("/{job_id}", response_model=Job)
def status(job_id: str, jobs: JobService, request: Request) -> dict:
    return jobs.get(job_id, owner(request))


@router.post("/{job_id}/cancel", response_model=Job)
def cancel(job_id: str, jobs: JobService, request: Request) -> dict:
    return jobs.cancel(job_id, owner(request))


@router.get("/{job_id}/result")
def result(job_id: str, jobs: JobService, request: Request) -> dict:
    state = jobs.get(job_id, owner(request))
    finalized(state)
    name = "analysis.json" if state["kind"] == "image" else "video_summary.json"
    result = json.loads(jobs.store.artifact(job_id, name).read_text(encoding="utf-8"))
    return result | {
        "job_id": job_id,
        "job_status": state["status"],
        "artifact_urls": {
            key: f"/api/v1/jobs/{job_id}/artifacts/{value}"
            for key, value in result["artifacts"].items()
        },
    }


@router.get("/{job_id}/artifacts/{name}")
def artifact(job_id: str, name: str, jobs: JobService, request: Request) -> FileResponse:
    state = jobs.get(job_id, owner(request))
    finalized(state)
    # A failed export is not published even when the writer left a file behind.
    if state["kind"] == "video" and name in {"annotated.mp4", "playback.webm"}:
        result_path = jobs.store.artifact(job_id, "video_summary.json")
        summary = json.loads(result_path.read_text(encoding="utf-8"))
        if name not in summary.get("artifacts", {}).values():
            raise ApiError(404, "Artifact not found")
    return FileResponse(jobs.store.artifact(job_id, name))
