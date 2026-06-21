"""Merchant resource."""

from __future__ import annotations

from typing import Any

from paynexus.http import HttpClient


class MerchantResource:
    """Interact with the PayNexus Merchant API."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def get(self, *, timeout: float | None = None) -> dict[str, Any]:
        """Get details about the currently authenticated merchant."""
        return self._http.get("/merchant", timeout=timeout)

    def businesses(self, *, timeout: float | None = None) -> dict[str, Any]:
        """List businesses belonging to the authenticated merchant."""
        return self._http.get("/merchant/businesses", timeout=timeout)

    def payment_accounts(self, *, timeout: float | None = None) -> dict[str, Any]:
        """List payment accounts (M-Pesa till/paybill numbers)."""
        return self._http.get("/merchant/payment-accounts", timeout=timeout)
