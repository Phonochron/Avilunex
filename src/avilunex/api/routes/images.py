from typing import Annotated

from fastapi import APIRouter, File, Form, Request, UploadFile

from avilunex.api.dependencies import JobService
from avilunex.api.schemas import ImageAnalysis
from avilunex.api.security.authorization import owner

router = APIRouter()


@router.post("/analyze/image", response_model=ImageAnalysis)
def image(
    request: Request,
    jobs: JobService,
    file: Annotated[UploadFile, File()],
    visualize: Annotated[bool, Form()] = False,
) -> dict:
    return jobs.image(file.file, visualize, owner(request))
