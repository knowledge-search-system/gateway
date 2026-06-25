from dataclasses import dataclass
from typing import Any

import httpx

from app.errors import UpstreamUnavailableError


@dataclass
class ProxyResponse:
    status_code: int
    body: Any


class MlServiceClient:
    def __init__(self, http: httpx.AsyncClient):
        self._http = http

    async def upload_document(
        self, file_name: str, content: bytes, content_type: str
    ) -> ProxyResponse:
        return await self._request(
            "POST",
            "/api/v1/documents",
            files={"file": (file_name, content, content_type)},
        )

    async def ask(self, payload: dict[str, Any]) -> ProxyResponse:
        return await self._request("POST", "/api/v1/ask", json=payload)

    async def _request(self, method: str, path: str, **kwargs: Any) -> ProxyResponse:
        try:
            response = await self._http.request(method, path, **kwargs)
        except (httpx.ConnectError, httpx.TimeoutException) as error:
            raise UpstreamUnavailableError("ml-service is unavailable") from error
        return ProxyResponse(status_code=response.status_code, body=response.json())
