from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import grpc

from app.errors import from_grpc


@asynccontextmanager
async def wrap_grpc_errors() -> AsyncIterator[None]:
    try:
        yield
    except grpc.RpcError as error:
        raise from_grpc(error) from error
