import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import (
    HTTPException as StarletteHTTPException
)


logger = logging.getLogger(__name__)


ERROR_CODES = {
    400: "bad_request",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    405: "method_not_allowed",
    409: "conflict",
    422: "validation_error",
    429: "too_many_requests",
    500: "internal_server_error",
    503: "service_unavailable"
}


def register_exception_handlers(app: FastAPI):

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(
        request: Request,
        exc: StarletteHTTPException
    ):

        detail = exc.detail

        if exc.status_code >= 500:
            detail = "Server could not complete the request"

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "code": ERROR_CODES.get(
                    exc.status_code,
                    "http_error"
                ),
                "detail": detail
            },
            headers=exc.headers
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError
    ):

        errors = []

        for error in exc.errors():

            errors.append({
                "field": ".".join(
                    str(item) for item in error["loc"]
                ),
                "message": error["msg"],
                "type": error["type"]
            })

        return JSONResponse(
            status_code=422,
            content={
                "code": "validation_error",
                "detail": "Request validation failed",
                "errors": errors
            }
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(
        request: Request,
        exc: Exception
    ):

        logger.error(
            "Unhandled exception: %s | Method: %s",
            type(exc).__name__,
            request.method
        )

        return JSONResponse(
            status_code=500,
            content={
                "code": "internal_server_error",
                "detail": "An unexpected error occurred"
            }
        )