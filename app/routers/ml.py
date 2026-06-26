from typing import Annotated, Any

from fastapi import APIRouter, Body, Depends, UploadFile
from fastapi.responses import JSONResponse

from app.clients.ml_service import MlServiceClient, ProxyResponse
from app.deps import get_ml_service

router = APIRouter(prefix="/api/v1/ml")

Client = Annotated[MlServiceClient, Depends(get_ml_service)]


def _to_response(proxied: ProxyResponse) -> JSONResponse:
    return JSONResponse(status_code=proxied.status_code, content=proxied.body)


@router.post("/documents")
async def upload_document(client: Client, file: UploadFile) -> JSONResponse:
    content = await file.read()
    proxied = await client.upload_document(
        file.filename or "unnamed", content, file.content_type or "application/octet-stream"
    )
    return _to_response(proxied)


@router.post("/ask")
async def ask(client: Client, payload: Annotated[dict[str, Any], Body()]) -> JSONResponse:
    return _to_response(await client.ask(payload))
