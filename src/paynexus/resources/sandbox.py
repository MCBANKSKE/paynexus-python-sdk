"""Sandbox resource."""

from __future__ import annotations

from typing import Any

from paynexus.http import HttpClient


class SandboxResource:
    """Interact with the PayNexus Sandbox API.

    Use sandbox API keys (prefix ``sb_``) for testing.
    """

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def get_merchant(self, *, timeout: float | None = None) -> dict[str, Any]:
        """Get sandbox merchant information.

        Returns:
            Sandbox merchant details.
        """
        return self._http.get("/sandbox/merchant", timeout=timeout)

    def initiate_payment(
        self,
        params: dict[str, Any],
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Initiate a sandbox payment.

        Args:
            params: Payment parameters (amount, phone, description, etc.).
            timeout: Request timeout in seconds.

        Returns:
            Sandbox payment initiation response.
        """
        return self._http.post("/sandbox/payments/initiate", json=params, timeout=timeout)

    def get_payment_status(
        self,
        reference: str,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Get sandbox payment status by reference.

        Args:
            reference: The payment reference.
            timeout: Request timeout in seconds.

        Returns:
            Sandbox payment status response.
        """
        return self._http.get(f"/sandbox/payments/{reference}", timeout=timeout)