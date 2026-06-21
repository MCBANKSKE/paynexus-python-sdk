"""API Keys resource."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from paynexus.http import HttpClient
from paynexus.types import CreateApiKeyParams, UpdateApiKeyParams


class ApiKeysResource:
    """Interact with the PayNexus API Keys API."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def create(
        self,
        params: CreateApiKeyParams,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Create a new API key.

        The response includes the plain-text key — store it securely,
        it is only shown once.
        """
        body = {k: v for k, v in asdict(params).items() if v is not None}
        return self._http.post("/api-keys", json=body, timeout=timeout)

    def list(self, *, timeout: float | None = None) -> dict[str, Any]:
        """List all API keys for the authenticated merchant."""
        return self._http.get("/api-keys", timeout=timeout)

    def update(
        self,
        key_id: int,
        params: UpdateApiKeyParams,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Update an API key's name, permissions, IP/domain restrictions, status, or expiry."""
        body = {k: v for k, v in asdict(params).items() if v is not None}
        return self._http.put(f"/api-keys/{key_id}", json=body, timeout=timeout)

    def delete(
        self,
        key_id: int,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Permanently delete an API key."""
        return self._http.delete(f"/api-keys/{key_id}", timeout=timeout)
