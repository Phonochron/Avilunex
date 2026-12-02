"""Public API errors never include exception details."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException


class ApiError(HTTPException):
    pass


def error_response(status: int, message: str) -> JSONResponse:
    return JSONResponse(
        {"schema_version": "1.0", "error": {"status": status, "message": message}},
        status_code=status,
    )


def register_errors(app: FastAPI) -> None:
    @app.exception_handler(HTTPException)
    async def http_error(_: Request, error: HTTPException) -> JSONResponse:
        detail = error.detail if isinstance(error, ApiError) else "Request could not be processed"
        if error.status_code == 400 and str(error.detail) == "Upload too large":
            return error_response(413, "Upload too large")
        response = error_response(error.status_code, detail)
        if error.headers:
            response.headers.update(error.headers)
        return response

    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, __: RequestValidationError) -> JSONResponse:
        return error_response(422, "Invalid request parameters or multipart form")

    @app.exception_handler(Exception)
    async def server_error(_: Request, error: Exception) -> JSONResponse:
        logging.getLogger(__name__).error("Request failed", exc_info=error)
        return error_response(500, "Analysis service error")
