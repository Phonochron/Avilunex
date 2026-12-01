from typing import Annotated

from fastapi import APIRouter, File, Form, UploadFile

from avilunex.api.dependencies import JobService
from avilunex.api.schemas import ImageAnalysis

router = APIRouter()


@router.post("/analyze/image", response_model=ImageAnalysis)
def image(
    jobs: JobService,
    file: Annotated[UploadFile, File()],
    visualize: Annotated[bool, Form()] = False,
) -> dict:
    return jobs.image(file.file, visualize)
