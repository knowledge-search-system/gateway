from datetime import UTC, datetime

import grpc
import httpx
import pytest

from app.clients.document_processor import DocumentProcessorClient
from app.clients.ml_service import MlServiceClient
from app.clients.search_engine import SearchEngineClient
from app.errors import NotFoundError, UpstreamUnavailableError
from app.grpc_gen.documentprocessor.v1 import document_processor_pb2 as dp_pb2
from app.grpc_gen.searchengine.v1 import search_engine_pb2 as se_pb2
from tests.test_error_mapping import FakeRpcError


def _document(document_id: str = "doc-1") -> dp_pb2.Document:
    document = dp_pb2.Document(id=document_id, file_name="a.pdf", status="ready", error_message="")
    document.uploaded_at.FromDatetime(datetime(2026, 7, 1, 12, 0, tzinfo=UTC))
    return document


class FakeDocumentStub:
    async def ListDocuments(self, request):
        return dp_pb2.ListDocumentsResponse(documents=[_document()], total=1)

    async def GetDocument(self, request):
        if request.id == "missing":
            raise FakeRpcError(grpc.StatusCode.NOT_FOUND, "document not found")
        return _document(request.id)

    async def UploadDocument(self, request):
        return dp_pb2.UploadDocumentResponse(id="doc-2", status="uploading")


class FakeSearchStub:
    async def Search(self, request):
        result = se_pb2.SearchResult(
            chunk_id="c1", file_name="a.pdf", page=2, text="hello", score=0.9
        )
        return se_pb2.SearchResponse(
            results=[result], total=1, page=request.page, page_size=request.page_size
        )


async def test_list_documents_converts_response():
    client = DocumentProcessorClient(FakeDocumentStub())
    result = await client.list_documents(page=1, page_size=10)
    assert result.total == 1
    assert result.documents[0].id == "doc-1"
    assert result.documents[0].uploaded_at == datetime(2026, 7, 1, 12, 0, tzinfo=UTC)


async def test_get_document_wraps_grpc_errors():
    client = DocumentProcessorClient(FakeDocumentStub())
    with pytest.raises(NotFoundError):
        await client.get_document("missing")


async def test_upload_document_returns_id_and_status():
    client = DocumentProcessorClient(FakeDocumentStub())
    result = await client.upload_document("b.pdf", b"%PDF-content")
    assert result.id == "doc-2"
    assert result.status == "uploading"


async def test_search_converts_response():
    client = SearchEngineClient(FakeSearchStub())
    result = await client.search(q="hello", page=1, page_size=10)
    assert result.total == 1
    assert result.results[0].chunk_id == "c1"
    assert result.results[0].score == 0.9


def _ml_client(handler) -> MlServiceClient:
    transport = httpx.MockTransport(handler)
    return MlServiceClient(httpx.AsyncClient(base_url="http://ml", transport=transport))


async def test_ml_ask_passes_through_response():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/v1/ask"
        return httpx.Response(200, json={"answer": "42", "sources": []})

    response = await _ml_client(handler).ask({"question": "?"})
    assert response.status_code == 200
    assert response.body == {"answer": "42", "sources": []}


async def test_ml_upload_passes_through_error_body():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(415, json={"error": {"code": "UNSUPPORTED_FORMAT", "message": "bad"}})

    response = await _ml_client(handler).upload_document("a.exe", b"MZ", "application/x-msdownload")
    assert response.status_code == 415
    assert response.body == {"error": {"code": "UNSUPPORTED_FORMAT", "message": "bad"}}


async def test_ml_connection_error_maps_to_unavailable():
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused")

    with pytest.raises(UpstreamUnavailableError):
        await _ml_client(handler).ask({"question": "?"})
