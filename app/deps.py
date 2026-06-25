from fastapi import Request

from app.clients.document_processor import DocumentProcessorClient
from app.clients.ml_service import MlServiceClient
from app.clients.search_engine import SearchEngineClient


def get_document_processor(request: Request) -> DocumentProcessorClient:
    return request.app.state.document_processor


def get_search_engine(request: Request) -> SearchEngineClient:
    return request.app.state.search_engine


def get_ml_service(request: Request) -> MlServiceClient:
    return request.app.state.ml_service
