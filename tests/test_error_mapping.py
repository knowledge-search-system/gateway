import grpc
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.errors import (
    AppError,
    ErrorCode,
    InternalError,
    NotFoundError,
    UpstreamUnavailableError,
    ValidationError,
    from_grpc,
    register_exception_handlers,
)


class FakeRpcError(grpc.RpcError):
    def __init__(self, code: grpc.StatusCode, details: str):
        self._code = code
        self._details = details

    def code(self) -> grpc.StatusCode:
        return self._code

    def details(self) -> str:
        return self._details


@pytest.mark.parametrize(
    ("grpc_code", "expected_type"),
    [
        (grpc.StatusCode.NOT_FOUND, NotFoundError),
        (grpc.StatusCode.INVALID_ARGUMENT, ValidationError),
        (grpc.StatusCode.UNAVAILABLE, UpstreamUnavailableError),
        (grpc.StatusCode.INTERNAL, InternalError),
        (grpc.StatusCode.UNKNOWN, InternalError),
    ],
)
def test_from_grpc_maps_status_codes(grpc_code, expected_type):
    error = from_grpc(FakeRpcError(grpc_code, "boom"))
    assert isinstance(error, expected_type)
    assert str(error) == "boom"


def _app_raising(error: AppError) -> FastAPI:
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/boom")
    async def boom():
        raise error

    return app


@pytest.mark.parametrize(
    ("error", "expected_status"),
    [
        (NotFoundError("nope"), 404),
        (ValidationError("bad"), 400),
        (UpstreamUnavailableError("down"), 503),
        (InternalError("oops"), 500),
    ],
)
def test_handler_maps_app_errors_to_http(error, expected_status):
    client = TestClient(_app_raising(error))
    response = client.get("/boom")
    assert response.status_code == expected_status
    assert response.json() == {"error": {"code": error.code, "message": str(error)}}


def test_handler_hides_unexpected_exceptions():
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/boom")
    async def boom():
        raise RuntimeError("secret details")

    client = TestClient(app, raise_server_exceptions=False)
    response = client.get("/boom")
    assert response.status_code == 500
    assert response.json() == {"error": {"code": ErrorCode.INTERNAL, "message": "internal error"}}
