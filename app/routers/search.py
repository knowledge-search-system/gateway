from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.clients.search_engine import SearchEngineClient
from app.deps import get_search_engine
from app.schemas import SearchOut

router = APIRouter(prefix="/api/v1/search")


@router.get("")
async def search(
    client: Annotated[SearchEngineClient, Depends(get_search_engine)],
    q: str,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> SearchOut:
    return await client.search(q=q, page=page, page_size=page_size)
