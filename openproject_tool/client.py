"""HTTP client for OpenProject API v3."""

from __future__ import annotations

import json
from typing import Any

import httpx

from .config import Config

_TIMEOUT = httpx.Timeout(30.0)
_MAX_PAGE_SIZE = 100


class APIError(RuntimeError):
    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code

    def as_dict(self) -> dict[str, Any]:
        return {"error": True, "message": str(self), "status_code": self.status_code}


class OpenProjectClient:
    def __init__(self, config: Config) -> None:
        self._config = config
        self._http = httpx.Client(
            base_url=config.api_root,
            auth=("apikey", config.api_key),
            headers={"Content-Type": "application/json", "Accept": "application/json"},
            timeout=_TIMEOUT,
            follow_redirects=True,
        )

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> "OpenProjectClient":
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()

    # ------------------------------------------------------------------ #
    # Low-level helpers
    # ------------------------------------------------------------------ #

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        try:
            resp = self._http.request(method, path, **kwargs)
        except httpx.TransportError as exc:
            raise APIError(f"Network error: {exc}") from exc

        if resp.status_code == 404:
            raise APIError(f"Not found: {path}", status_code=404)
        if resp.status_code == 403:
            raise APIError("Permission denied — check your API key and project permissions.", status_code=403)
        if resp.status_code == 401:
            raise APIError("Unauthorized — invalid API key.", status_code=401)
        if not resp.is_success:
            try:
                body = resp.json()
                msg = body.get("message") or body.get("errorMessages") or resp.text
            except Exception:
                msg = resp.text
            raise APIError(f"HTTP {resp.status_code}: {msg}", status_code=resp.status_code)

        if resp.status_code == 204 or not resp.content:
            return {}
        return resp.json()

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        return self._request("GET", path, params=params)

    def post(self, path: str, body: dict[str, Any]) -> Any:
        return self._request("POST", path, content=json.dumps(body))

    def patch(self, path: str, body: dict[str, Any]) -> Any:
        return self._request("PATCH", path, content=json.dumps(body))

    def delete(self, path: str) -> Any:
        return self._request("DELETE", path)

    def get_paginated(self, path: str, params: dict[str, Any] | None = None) -> list[Any]:
        """Fetch all pages for a collection endpoint."""
        params = dict(params or {})
        params.setdefault("pageSize", _MAX_PAGE_SIZE)
        params["offset"] = 1

        results: list[Any] = []
        while True:
            data = self.get(path, params=params)
            elements = data.get("_embedded", {}).get("elements", [])
            results.extend(elements)
            total = data.get("total", 0)
            if len(results) >= total or not elements:
                break
            params["offset"] += len(elements)

        return results
