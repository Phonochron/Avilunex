from fastapi import APIRouter, Request

from avilunex.api.errors import ApiError

router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"schema_version": "1.0", "status": "ok"}


@router.get("/ready")
def ready(request: Request) -> dict:
    if request.app.state.jobs is None:
        raise ApiError(503, "Inference runtime unavailable")
    return {"schema_version": "1.0", "status": "ready"}
