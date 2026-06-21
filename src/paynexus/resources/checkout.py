"""Checkout / Payment Links resource."""

from __future__ import annotations

from typing import Any

from paynexus.http import HttpClient


class CheckoutResource:
    """Interact with the PayNexus Checkout / Payment Links API."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def create_session(
        self,
        params: dict[str, Any],
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Create a payment link session (checkout session).

        Args:
            params: Session parameters (amount, description, reference, return_url, cancel_url, etc.).
            timeout: Request timeout in seconds.

        Returns:
            Session response with session_id and checkout_url.
        """
        return self._http.post("/checkout/sessions", json=params, timeout=timeout)