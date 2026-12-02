from typing import Annotated

from fastapi import APIRouter, File, Form, Request, UploadFile

from avilunex.api.dependencies import JobService
from avilunex.api.schemas import Job
from avilunex.api.security.authorization import owner

router = APIRouter()


@router.post("/analyze/video", status_code=202, response_model=Job)
def video(
    request: Request,
    jobs: JobService,
    file: Annotated[UploadFile, File()],
    analysis_fps: Annotated[float, Form(ge=0.5, le=5)] = 2,
    export: Annotated[bool, Form()] = True,
    browser_export: Annotated[bool, Form()] = False,
) -> dict:
    return jobs.submit(file.file, analysis_fps, export, browser_export, owner(request))
