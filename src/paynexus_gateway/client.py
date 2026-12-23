"""Simple PayNexus payment client."""

from __future__ import annotations

from typing import Any

import httpx

from paynexus_gateway.errors import (
    AuthenticationError,
    NotFoundError,
    PayNexusError,
    RateLimitError,
    ValidationError,
)

DEFAULT_BASE_URL = "https://paynexus.co.ke/api"
DEFAULT_TIMEOUT = 30.0


COUNTRIES = ("KE", "UG", "TZ")
PROVIDERS = ("mpesa", "airtel", "mtn", "vodacom")


class PayNexusClient:
    """PayNexus client for mobile-money payments in Kenya, Uganda and Tanzania."""

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        if not api_key:
            raise ValueError("api_key is required")

        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._client = httpx.Client(
            base_url=self.base_url,
            headers={
                "Accept": "application/json",
                "Content-Type": "application/json",
                "X-API-Key": self.api_key,
            },
            timeout=self.timeout,
        )

    def initiate_payment(
        self,
        amount: int | float,
        phone: str,
        description: str | None = None,
        *,
        country: str | None = None,
        provider: str | None = None,
        payment_account_id: int | None = None,
        account_reference: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Start a mobile-money payment.

        Without ``country``, ``provider`` or ``payment_account_id`` this keeps the
        original behaviour (M-Pesa Kenya STK push). With any of them it uses the
        multi-country endpoint, e.g. ``country="UG", provider="mtn"``.
        ``data["customer_message"]`` holds text to show the customer.
        """
        payload: dict[str, Any] = {
            "amount": amount,
            "phone": phone,
        }
        if description is not None:
            payload["description"] = description

        if country is None and provider is None and payment_account_id is None and account_reference is None and metadata is None:
            return self._request("POST", "/mpesa/payment/initiate", json=payload)

        if country is not None:
            country = country.upper()
            if country not in COUNTRIES:
                raise ValueError(f"country must be one of {', '.join(COUNTRIES)}")
            payload["country"] = country
        if provider is not None:
            if provider not in PROVIDERS:
                raise ValueError(f"provider must be one of {', '.join(PROVIDERS)}")
            payload["provider"] = provider
        if payment_account_id is not None:
            payload["payment_account_id"] = payment_account_id
        if account_reference is not None:
            payload["account_reference"] = account_reference
        if metadata is not None:
            payload["metadata"] = metadata

        return self._request("POST", "/payments/initiate", json=payload)

    def list_countries(self) -> dict[str, Any]:
        """Countries and providers PayNexus supports."""
        return self._request("GET", "/countries")

    def validate_phone(self, phone: str) -> dict[str, Any]:
        """Validate and normalize a phone number."""
        return self._request("POST", "/mpesa/validate-phone", json={"phone": phone})

    def get_payment_status(self, reference: str) -> dict[str, Any]:
        """Get payment status by PayNexus reference."""
        return self._request("GET", f"/payments/{reference}")

    def get_payment_status_by_checkout_id(self, checkout_request_id: str) -> dict[str, Any]:
        """Get payment status by M-Pesa CheckoutRequestID."""
        return self._request(
            "POST",
            "/payments/status-by-checkout-id",
            json={"checkout_request_id": checkout_request_id},
        )

    def _request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> dict[str, Any]:
        try:
            response = self._client.request(method, path, **kwargs)
        except httpx.TimeoutException as exc:
            raise PayNexusError("Request timed out", code="timeout") from exc
        except httpx.HTTPError as exc:
            raise PayNexusError("Request failed", code="network_error") from exc

        data = self._parse_response(response)

        if not response.is_success:
            self._raise_for_status(response.status_code, data)

        return data if isinstance(data, dict) else {"data": data}

    @staticmethod
    def _parse_response(response: httpx.Response) -> Any:
        try:
            return response.json()
        except ValueError:
            return {"raw": response.text}

    @staticmethod
    def _raise_for_status(status: int, data: Any) -> None:
        message = _error_message(data)
        errors = data.get("errors") if isinstance(data, dict) else None
        code = data.get("code") if isinstance(data, dict) else None

        if status == 401:
            raise AuthenticationError(message)
        if status == 404:
            raise NotFoundError(message)
        if status == 422:
            raise ValidationError(message, errors=errors)
        if status == 429:
            raise RateLimitError(message)
        raise PayNexusError(message, status=status, code=_optional_str(code))

    def close(self) -> None:
        """Close the underlying HTTP connection pool."""
        self._client.close()

    def __enter__(self) -> PayNexusClient:
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()


PayNexus = PayNexusClient


def _error_message(data: Any) -> str:
    if isinstance(data, dict):
        return str(data.get("message") or data.get("error") or "PayNexus API error")
    return "PayNexus API error"


def _optional_str(value: Any) -> str | None:
    return value if isinstance(value, str) else None
