from app.clients.base import wrap_grpc_errors
from app.grpc_gen.searchengine.v1 import search_engine_pb2 as pb2
from app.grpc_gen.searchengine.v1.search_engine_pb2_grpc import SearchServiceStub
from app.schemas import SearchOut, SearchResultOut


class SearchEngineClient:
    def __init__(self, stub: SearchServiceStub):
        self._stub = stub

    async def search(self, q: str, page: int, page_size: int) -> SearchOut:
        async with wrap_grpc_errors():
            response = await self._stub.Search(
                pb2.SearchRequest(q=q, page=page, page_size=page_size)
            )
        return SearchOut(
            results=[
                SearchResultOut(
                    chunk_id=result.chunk_id,
                    file_name=result.file_name,
                    page=result.page,
                    text=result.text,
                    score=result.score,
                )
                for result in response.results
            ],
            total=response.total,
            page=response.page,
            page_size=response.page_size,
        )
