from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from app.clients.ml_service import ProxyResponse
from app.deps import get_document_processor, get_ml_service, get_search_engine
from app.errors import NotFoundError, UpstreamUnavailableError
from app.main import create_app
from app.schemas import DocumentListOut, DocumentOut, SearchOut, SearchResultOut, UploadOut


class FakeDocumentProcessorClient:
    def __init__(self):
        self.document = DocumentOut(
            id="doc-1",
            file_name="a.pdf",
            status="ready",
            uploaded_at=datetime(2026, 7, 1, 12, 0, tzinfo=UTC),
            error_message="",
        )
        self.upload_calls = []

    async def list_documents(self, page, page_size):
        return DocumentListOut(documents=[self.document], total=1)

    async def get_document(self, document_id):
        if document_id == "missing":
            raise NotFoundError("document not found")
        return self.document

    async def upload_document(self, file_name, content):
        self.upload_calls.append((file_name, content))
        return UploadOut(id="doc-2", status="uploading")


class FakeSearchEngineClient:
    async def search(self, q, page, page_size):
        result = SearchResultOut(chunk_id="c1", file_name="a.pdf", page=2, text="hello", score=0.9)
        return SearchOut(results=[result], total=1, page=page, page_size=page_size)


class FakeMlServiceClient:
    def __init__(self):
        self.response = ProxyResponse(status_code=200, body={"answer": "42", "sources": []})
        self.unavailable = False

    async def upload_document(self, file_name, content, content_type):
        return self._respond()

    async def ask(self, payload):
        return self._respond()

    def _respond(self):
        if self.unavailable:
            raise UpstreamUnavailableError("ml-service is unavailable")
        return self.response


@pytest.fixture
def fake_document_processor():
    return FakeDocumentProcessorClient()


@pytest.fixture
def fake_ml_service():
    return FakeMlServiceClient()


@pytest.fixture
def client(fake_document_processor, fake_ml_service):
    app = create_app()
    app.dependency_overrides[get_document_processor] = lambda: fake_document_processor
    app.dependency_overrides[get_search_engine] = FakeSearchEngineClient
    app.dependency_overrides[get_ml_service] = lambda: fake_ml_service
    with TestClient(app) as test_client:
        yield test_client
