"""HTTP client for the PayNexus API."""

from __future__ import annotations

from typing import Any

import httpx

from paynexus.errors import (
    AuthenticationError,
    NotFoundError,
    PayNexusError,
    RateLimitError,
    ValidationError,
)

SDK_VERSION = "1.0.0"

_DEFAULT_TIMEOUT = 30.0
DEFAULT_BASE_URL = "https://paynexus.co.ke/api"


class HttpClient:
    """Low-level HTTP client that handles auth, serialisation, and error mapping."""

    def __init__(
        self,
        base_url: str,
        secret_key: str,
        timeout: float = _DEFAULT_TIMEOUT,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._client = httpx.Client(
            base_url=self._base_url,
            headers={
                "Accept": "application/json",
                "Content-Type": "application/json",
                "X-API-Key": secret_key,
                "User-Agent": f"PayNexus-Python/{SDK_VERSION}",
            },
            timeout=timeout,
        )

    # ── Public helpers ─────────────────────────────────────────────────

    def get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        return self._request("GET", path, params=params, timeout=timeout)

    def post(
        self,
        path: str,
        json: dict[str, Any] | None = None,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        return self._request("POST", path, json=json, timeout=timeout)

    def put(
        self,
        path: str,
        json: dict[str, Any] | None = None,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        return self._request("PUT", path, json=json, timeout=timeout)

    def delete(
        self,
        path: str,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        return self._request("DELETE", path, timeout=timeout)

    def close(self) -> None:
        """Close the underlying HTTP connection pool."""
        self._client.close()

    # ── Internals ──────────────────────────────────────────────────────

    def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        # Strip None values from params
        if params:
            params = {k: v for k, v in params.items() if v is not None}

        kwargs: dict[str, Any] = {"params": params}
        if json is not None:
            kwargs["json"] = json
        if timeout is not None:
            kwargs["timeout"] = timeout

        try:
            response = self._client.request(method, path, **kwargs)
        except httpx.TimeoutException as exc:
            raise PayNexusError(f"Request timed out: {exc}", code="timeout") from exc
        except httpx.HTTPError as exc:
            raise PayNexusError(f"Request failed: {exc}", code="network_error") from exc

        data: dict[str, Any] = response.json()

        if not response.is_success:
            self._raise_for_status(response.status_code, data)

        return data

    @staticmethod
    def _raise_for_status(status: int, data: dict[str, Any]) -> None:
        message: str = data.get("message") or data.get("error") or "Unknown API error"

        if status == 401:
            raise AuthenticationError(message)
        if status == 404:
            raise NotFoundError(message)
        if status == 422:
            raise ValidationError(message, errors=data.get("errors"))
        if status == 429:
            raise RateLimitError(message)
        raise PayNexusError(message, status=status)
