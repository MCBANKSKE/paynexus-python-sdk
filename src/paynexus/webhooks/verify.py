"""Webhook signature verification matching the PayNexus backend."""

from __future__ import annotations

import hashlib
import hmac
import json
import math
import time
from typing import Any

from paynexus.errors import WebhookVerificationError

DEFAULT_TOLERANCE_SECONDS = 300  # 5 minutes


def verify_webhook_signature(
    raw_body: str,
    signature: str,
    timestamp: str,
    secret: str,
    *,
    tolerance: int | None = None,
) -> dict[str, Any]:
    """Verify and parse an incoming PayNexus webhook.

    The PayNexus backend sends:
      - ``X-PayNexus-Signature`` — HMAC-SHA256 hex digest of the raw JSON body
      - ``X-PayNexus-Timestamp`` — Unix epoch seconds when the webhook was sent

    Args:
        raw_body: The raw request body string (unparsed JSON).
        signature: Value of the ``X-PayNexus-Signature`` header.
        timestamp: Value of the ``X-PayNexus-Timestamp`` header.
        secret: The webhook secret (``whsec_...``).
        tolerance: Max allowed age of the timestamp in seconds. Default 300 (5 min).

    Returns:
        The parsed webhook payload dict.

    Raises:
        WebhookVerificationError: If verification fails.
    """
    if not raw_body:
        raise WebhookVerificationError("Missing webhook body")
    if not signature:
        raise WebhookVerificationError("Missing X-PayNexus-Signature header")
    if not timestamp:
        raise WebhookVerificationError("Missing X-PayNexus-Timestamp header")
    if not secret:
        raise WebhookVerificationError("Missing webhook secret")

    # Verify timestamp freshness
    tol = tolerance if tolerance is not None else DEFAULT_TOLERANCE_SECONDS
    try:
        ts = int(timestamp)
    except ValueError as exc:
        raise WebhookVerificationError("Invalid timestamp") from exc

    age = abs(time.time() - ts)
    if age > tol:
        raise WebhookVerificationError(
            f"Webhook timestamp too old (age: {math.floor(age)}s, tolerance: {tol}s)"
        )

    # Compute expected signature: HMAC-SHA256(body, secret)
    expected = hmac.new(
        secret.encode("utf-8"),
        raw_body.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    # Constant-time comparison
    if not hmac.compare_digest(signature, expected):
        raise WebhookVerificationError("Signature mismatch")

    try:
        return json.loads(raw_body)  # type: ignore[no-any-return]
    except json.JSONDecodeError as exc:
        raise WebhookVerificationError("Invalid JSON in webhook body") from exc
