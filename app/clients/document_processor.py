from datetime import UTC

from app.clients.base import wrap_grpc_errors
from app.grpc_gen.documentprocessor.v1 import document_processor_pb2 as pb2
from app.grpc_gen.documentprocessor.v1.document_processor_pb2_grpc import DocumentServiceStub
from app.schemas import DocumentListOut, DocumentOut, UploadOut


class DocumentProcessorClient:
    def __init__(self, stub: DocumentServiceStub):
        self._stub = stub

    async def list_documents(self, page: int, page_size: int) -> DocumentListOut:
        async with wrap_grpc_errors():
            response = await self._stub.ListDocuments(
                pb2.ListDocumentsRequest(page=page, page_size=page_size)
            )
        return DocumentListOut(
            documents=[self._to_document(item) for item in response.documents],
            total=response.total,
        )

    async def get_document(self, document_id: str) -> DocumentOut:
        async with wrap_grpc_errors():
            response = await self._stub.GetDocument(pb2.GetDocumentRequest(id=document_id))
        return self._to_document(response)

    async def upload_document(self, file_name: str, content: bytes) -> UploadOut:
        async with wrap_grpc_errors():
            response = await self._stub.UploadDocument(
                pb2.UploadDocumentRequest(file_name=file_name, content=content)
            )
        return UploadOut(id=response.id, status=response.status)

    def _to_document(self, document: pb2.Document) -> DocumentOut:
        return DocumentOut(
            id=document.id,
            file_name=document.file_name,
            status=document.status,
            uploaded_at=document.uploaded_at.ToDatetime(tzinfo=UTC),
            error_message=document.error_message,
        )
