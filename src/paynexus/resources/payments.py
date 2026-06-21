"""Payments resource."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from paynexus.http import HttpClient
from paynexus.types import InitiatePaymentParams, ListPaymentsParams


class PaymentsResource:
    """Interact with the PayNexus Payments API."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def initiate(
        self,
        params: InitiatePaymentParams,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Initiate an M-Pesa STK Push payment.

        The customer will receive a prompt on their phone to enter their M-Pesa PIN.
        """
        body = {k: v for k, v in asdict(params).items() if v is not None}
        return self._http.post("/payments/initiate", json=body, timeout=timeout)

    def get_by_reference(
        self,
        reference: str,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Get payment status by its PayNexus reference string."""
        return self._http.get(f"/payments/{reference}", timeout=timeout)

    def get_by_id(
        self,
        payment_id: int,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Get payment status by its numeric ID."""
        return self._http.get(f"/payments/{payment_id}/status-by-id", timeout=timeout)

    def get_by_checkout_id(
        self,
        checkout_request_id: str,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Get payment status by M-Pesa CheckoutRequestID."""
        return self._http.post(
            "/payments/status-by-checkout-id",
            json={"checkout_request_id": checkout_request_id},
            timeout=timeout,
        )

    def list(
        self,
        params: ListPaymentsParams | None = None,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """List payments for the authenticated merchant."""
        query = {}
        if params:
            query = {k: v for k, v in asdict(params).items() if v is not None}
        return self._http.get("/payments", params=query or None, timeout=timeout)
