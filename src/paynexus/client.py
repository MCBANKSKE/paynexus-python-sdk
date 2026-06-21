"""PayNexus client."""

from __future__ import annotations

from typing import Any

from paynexus.http import DEFAULT_BASE_URL, HttpClient
from paynexus.resources.api_keys import ApiKeysResource
from paynexus.resources.checkout import CheckoutResource
from paynexus.resources.health import HealthResource
from paynexus.resources.invoices import InvoicesResource
from paynexus.resources.merchant import MerchantResource
from paynexus.resources.mpesa import MpesaResource
from paynexus.resources.payments import PaymentsResource
from paynexus.resources.sandbox import SandboxResource
from paynexus.resources.webhooks import WebhooksResource
from paynexus.webhooks.verify import verify_webhook_signature

DEFAULT_TIMEOUT = 30.0


class PayNexus:
    """PayNexus API client.

    Args:
        secret_key: Your secret API key (``sk_...``).
        webhook_secret: Webhook secret (``whsec_...``) for signature verification.
        base_url: Base URL of the PayNexus API.
        timeout: Default request timeout in seconds.
    """

    def __init__(
        self,
        secret_key: str,
        *,
        webhook_secret: str | None = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        if not secret_key:
            raise ValueError("PayNexus: secret_key is required")

        self._webhook_secret = webhook_secret
        self._http = HttpClient(
            base_url=base_url,
            secret_key=secret_key,
            timeout=timeout,
        )

        self.payments = PaymentsResource(self._http)
        self.webhooks = WebhooksResource(self._http)
        self.merchant = MerchantResource(self._http)
        self.api_keys = ApiKeysResource(self._http)
        self.mpesa = MpesaResource(self._http)
        self.invoices = InvoicesResource(self._http)
        self.checkout = CheckoutResource(self._http)
        self.health = HealthResource(self._http)
        self.sandbox = SandboxResource(self._http)

    def verify_webhook(
        self,
        raw_body: str,
        signature: str,
        timestamp: str,
        *,
        tolerance: int | None = None,
    ) -> dict[str, Any]:
        """Verify and parse an incoming webhook.

        Args:
            raw_body: Raw request body string.
            signature: Value of the ``X-PayNexus-Signature`` header.
            timestamp: Value of the ``X-PayNexus-Timestamp`` header.
            tolerance: Max allowed age in seconds. Default 300 (5 min).

        Returns:
            Parsed webhook payload dict.
        """
        if not self._webhook_secret:
            raise ValueError("PayNexus: webhook_secret is required to verify webhooks")
        return verify_webhook_signature(
            raw_body, signature, timestamp, self._webhook_secret, tolerance=tolerance
        )

    def close(self) -> None:
        """Close the underlying HTTP connection pool."""
        self._http.close()

    def __enter__(self) -> PayNexus:
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()
