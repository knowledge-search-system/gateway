from typing import Annotated

from fastapi import APIRouter, Depends, Query, UploadFile

from app.clients.document_processor import DocumentProcessorClient
from app.deps import get_document_processor
from app.schemas import DocumentListOut, DocumentOut, UploadOut

router = APIRouter(prefix="/api/v1/documents")

Client = Annotated[DocumentProcessorClient, Depends(get_document_processor)]


@router.get("")
async def list_documents(
    client: Client,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> DocumentListOut:
    return await client.list_documents(page=page, page_size=page_size)


@router.get("/{document_id}")
async def get_document(client: Client, document_id: str) -> DocumentOut:
    return await client.get_document(document_id)


@router.post("")
async def upload_document(client: Client, file: UploadFile) -> UploadOut:
    content = await file.read()
    return await client.upload_document(file.filename or "unnamed", content)
