"""M-Pesa resource."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from paynexus.http import HttpClient
from paynexus.types import ValidatePhoneParams


class MpesaResource:
    """Interact with the PayNexus M-Pesa API."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def validate_phone(
        self,
        phone: str,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Validate and normalize a Kenyan phone number.

        Returns the normalized phone number in international format (254...).
        """
        return self._http.post(
            "/mpesa/validate-phone",
            json={"phone": phone},
            timeout=timeout,
        )

    def initiate_payment(
        self,
        amount: float,
        phone: str,
        description: str | None = None,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Initiate an M-Pesa STK Push payment.

        This is a convenience endpoint that auto-normalizes the phone number
        and uses the merchant's default payment account.

        Args:
            amount: Payment amount in KES.
            phone: Customer phone number (will be auto-normalized).
            description: Optional payment description.
            timeout: Request timeout in seconds.

        Returns:
            Payment initiation response with reference and checkout_request_id.
        """
        body: dict[str, Any] = {
            "amount": amount,
            "phone": phone,
        }
        if description is not None:
            body["description"] = description
        return self._http.post("/mpesa/payment/initiate", json=body, timeout=timeout)

    def get_payment_status(
        self,
        checkout_request_id: str,
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Check M-Pesa transaction status by CheckoutRequestID.

        Args:
            checkout_request_id: The M-Pesa CheckoutRequestID from the STK push.
            timeout: Request timeout in seconds.

        Returns:
            Transaction status response.
        """
        return self._http.post(
            "/mpesa/payment/status",
            json={"checkout_request_id": checkout_request_id},
            timeout=timeout,
        )