from typing import Annotated

from fastapi import APIRouter, File, Form, UploadFile

from avilunex.api.dependencies import JobService
from avilunex.api.schemas import Job

router = APIRouter()


@router.post("/analyze/video", status_code=202, response_model=Job)
def video(
    jobs: JobService,
    file: Annotated[UploadFile, File()],
    analysis_fps: Annotated[float, Form(ge=0.5, le=5)] = 2,
    export: Annotated[bool, Form()] = True,
    browser_export: Annotated[bool, Form()] = False,
) -> dict:
    return jobs.submit(file.file, analysis_fps, export, browser_export)
