from datetime import datetime

from pydantic import BaseModel


class DocumentOut(BaseModel):
    id: str
    file_name: str
    status: str
    uploaded_at: datetime
    error_message: str


class DocumentListOut(BaseModel):
    documents: list[DocumentOut]
    total: int


class UploadOut(BaseModel):
    id: str
    status: str


class SearchResultOut(BaseModel):
    chunk_id: str
    file_name: str
    page: int
    text: str
    score: float


class SearchOut(BaseModel):
    results: list[SearchResultOut]
    total: int
    page: int
    page_size: int
