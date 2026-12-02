"""Central ownership check before job files are resolved."""

from fastapi import Request

from avilunex.api.errors import ApiError


def owner(request: Request) -> str | None:
    return getattr(request.state, "owner", None)


def authorize_job(record: dict | None, identity: str | None) -> None:
    if record is None or record["owner"] != identity:
        raise ApiError(404, "Job not found")
