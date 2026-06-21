"""Health check resource."""

from __future__ import annotations

from typing import Any

from paynexus.http import HttpClient


class HealthResource:
    """Interact with the PayNexus Health API."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def check(self, *, timeout: float | None = None) -> dict[str, Any]:
        """Check basic API health status.

        Returns:
            Health status response.
        """
        return self._http.get("/health", timeout=timeout)

    def mpesa(self, *, timeout: float | None = None) -> dict[str, Any]:
        """Check M-Pesa service status.

        Returns:
            M-Pesa service health response.
        """
        return self._http.get("/mpesa/health", timeout=timeout)