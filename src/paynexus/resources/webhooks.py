"""Webhooks resource."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from paynexus.http import HttpClient
from paynexus.types import RegisterWebhookParams, UpdateWebhookParams


class WebhooksResource:
    """Interact with the PayNexus Webhooks API."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def register(
        self,
        params: RegisterWebhookParams,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Register a new webhook endpoint.

        The response includes the webhook ``secret`` — store it securely,
        it is only shown once.
        """
        body = {k: v for k, v in asdict(params).items() if v is not None}
        return self._http.post("/webhooks/register", json=body, timeout=timeout)

    def update(
        self,
        webhook_id: int,
        params: UpdateWebhookParams,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Update an existing webhook."""
        body = {k: v for k, v in asdict(params).items() if v is not None}
        return self._http.put(f"/webhooks/{webhook_id}", json=body, timeout=timeout)

    def delete(
        self,
        webhook_id: int,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Delete a webhook by its ID."""
        return self._http.delete(f"/webhooks/{webhook_id}", timeout=timeout)

    def list(self, *, timeout: float | None = None) -> dict[str, Any]:
        """List all webhooks for the authenticated merchant."""
        return self._http.get("/webhooks", timeout=timeout)
