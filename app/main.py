from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import grpc
import httpx
from fastapi import FastAPI

from app.clients.document_processor import DocumentProcessorClient
from app.clients.ml_service import MlServiceClient
from app.clients.search_engine import SearchEngineClient
from app.config import Settings
from app.errors import register_exception_handlers
from app.grpc_gen.documentprocessor.v1.document_processor_pb2_grpc import DocumentServiceStub
from app.grpc_gen.searchengine.v1.search_engine_pb2_grpc import SearchServiceStub
from app.routers import documents, health, ml, search


def _grpc_channel(addr: str, settings: Settings) -> grpc.aio.Channel:
    options = [
        ("grpc.max_send_message_length", settings.grpc_max_message_bytes),
        ("grpc.max_receive_message_length", settings.grpc_max_message_bytes),
    ]
    return grpc.aio.insecure_channel(addr, options=options)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = Settings()
    document_channel = _grpc_channel(settings.document_processor_grpc_addr, settings)
    search_channel = _grpc_channel(settings.search_engine_grpc_addr, settings)
    http_client = httpx.AsyncClient(
        base_url=settings.ml_service_base_url,
        timeout=settings.upstream_timeout_seconds,
    )
    app.state.settings = settings
    app.state.document_processor = DocumentProcessorClient(DocumentServiceStub(document_channel))
    app.state.search_engine = SearchEngineClient(SearchServiceStub(search_channel))
    app.state.ml_service = MlServiceClient(http_client)
    try:
        yield
    finally:
        await http_client.aclose()
        await document_channel.close()
        await search_channel.close()


def create_app() -> FastAPI:
    app = FastAPI(title="gateway", lifespan=lifespan)
    register_exception_handlers(app)
    app.include_router(health.router)
    app.include_router(documents.router)
    app.include_router(search.router)
    app.include_router(ml.router)
    return app


app = create_app()
