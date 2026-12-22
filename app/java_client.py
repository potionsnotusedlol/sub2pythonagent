"""Async client for a Java service exposing a JSON collection."""
from typing import Any

import httpx


class JavaServiceError(Exception):
    """The service was unavailable or returned an unexpected response."""


class JavaClient:
    """The caller owns the HTTP session and supplies any authentication."""

    def __init__(self, client: httpx.AsyncClient, collection_url: str):
        url = httpx.URL(collection_url)
        if url.scheme not in ("http", "https") or not url.host or url.userinfo or url.fragment:
            raise ValueError("Expected an absolute HTTP(S) collection URL without credentials")
        self.client = client
        self.url = url

    async def _request(self, method: str, **kwargs) -> Any:
        try:
            response = await self.client.request(method, self.url, follow_redirects=False, **kwargs)
            response.raise_for_status()
        except httpx.HTTPStatusError as error:
            raise JavaServiceError(f"Java service returned HTTP {error.response.status_code}") from error
        except httpx.RequestError as error:
            raise JavaServiceError("Java service unavailable") from error
        if not response.content and method == "POST":
            return None
        try:
            return response.json()
        except ValueError as error:
            raise JavaServiceError("Invalid JSON response") from error

    async def list_objects(self, *, page: int | None = None,
                           limit: int | None = None) -> list[dict[str, Any]]:
        if (page is not None and page < 0) or (limit is not None and limit < 1):
            raise ValueError("Expected a non-negative page and a positive limit")
        params = dict(self.url.params)
        if page is not None:
            params["page"] = page
        if limit is not None:
            params["limit"] = limit
        data = await self._request("GET", params=params)
        if isinstance(data, dict):
            data = data.get("content")
        if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
            raise JavaServiceError("Expected a list of objects")
        return data

    async def add_object(self, obj: dict[str, Any]) -> dict[str, Any] | None:
        data = await self._request("POST", json=obj)
        if data is not None and not isinstance(data, dict):
            raise JavaServiceError("Expected a created object or empty response")
        return data
