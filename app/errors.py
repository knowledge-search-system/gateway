from enum import StrEnum

import grpc
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class ErrorCode(StrEnum):
    NOT_FOUND = "NOT_FOUND"
    VALIDATION = "VALIDATION"
    UPSTREAM_UNAVAILABLE = "UPSTREAM_UNAVAILABLE"
    INTERNAL = "INTERNAL"


class AppError(Exception):
    code = ErrorCode.INTERNAL


class NotFoundError(AppError):
    code = ErrorCode.NOT_FOUND


class ValidationError(AppError):
    code = ErrorCode.VALIDATION


class UpstreamUnavailableError(AppError):
    code = ErrorCode.UPSTREAM_UNAVAILABLE


class InternalError(AppError):
    code = ErrorCode.INTERNAL


HTTP_STATUS_BY_CODE = {
    ErrorCode.NOT_FOUND: 404,
    ErrorCode.VALIDATION: 400,
    ErrorCode.UPSTREAM_UNAVAILABLE: 503,
    ErrorCode.INTERNAL: 500,
}

APP_ERROR_BY_GRPC_CODE = {
    grpc.StatusCode.NOT_FOUND: NotFoundError,
    grpc.StatusCode.INVALID_ARGUMENT: ValidationError,
    grpc.StatusCode.UNAVAILABLE: UpstreamUnavailableError,
}


def from_grpc(error: grpc.RpcError) -> AppError:
    error_type = APP_ERROR_BY_GRPC_CODE.get(error.code(), InternalError)
    return error_type(error.details())


def _error_response(code: ErrorCode, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=HTTP_STATUS_BY_CODE[code],
        content={"error": {"code": code, "message": message}},
    )


def register_exception_handlers(app: FastAPI) -> None:
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        return _error_response(exc.code, str(exc))

    async def handle_unexpected(request: Request, exc: Exception) -> JSONResponse:
        return _error_response(ErrorCode.INTERNAL, "internal error")

    app.add_exception_handler(AppError, handle_app_error)
    app.add_exception_handler(Exception, handle_unexpected)
