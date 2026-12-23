"""Verify PayNexus webhooks."""

from __future__ import annotations

import hashlib
import hmac
import json
import time
from typing import Any, Mapping

from paynexus_gateway.errors import PayNexusError

DEFAULT_TOLERANCE_SECONDS = 300


class WebhookVerificationError(PayNexusError):
    """Raised when a webhook's signature or timestamp is not valid."""


def verify_webhook(
    raw_body: str | bytes,
    headers: Mapping[str, str],
    secret: str,
    tolerance: int = DEFAULT_TOLERANCE_SECONDS,
) -> dict[str, Any]:
    """Verify a webhook and return its parsed payload.

    ``headers`` is the request's header mapping (any case). PayNexus sends
    ``X-PayNexus-Signature`` (hex HMAC-SHA256 of the raw body),
    ``X-PayNexus-Timestamp`` and, from PaynexusSystem on,
    ``X-PayNexus-Signature-V2`` (``t=<ts>,v1=<HMAC(ts + "." + body)>``),
    which is checked in preference because it cannot be replayed.
    """
    body = raw_body.decode("utf-8") if isinstance(raw_body, bytes) else raw_body
    lower = {k.lower(): v for k, v in headers.items()}
    timestamp = lower.get("x-paynexus-timestamp", "")
    signature = lower.get("x-paynexus-signature", "")
    signature_v2 = lower.get("x-paynexus-signature-v2", "")

    if not secret:
        raise WebhookVerificationError("Missing webhook secret")
    if not timestamp.isdigit():
        raise WebhookVerificationError("Missing or invalid X-PayNexus-Timestamp header")
    if abs(time.time() - int(timestamp)) > tolerance:
        raise WebhookVerificationError("Webhook timestamp is too old")

    if signature_v2:
        parts = dict(p.split("=", 1) for p in signature_v2.split(",") if "=" in p)
        if parts.get("t") != timestamp:
            raise WebhookVerificationError("Signature timestamp does not match X-PayNexus-Timestamp")
        given = parts.get("v1", "")
        expected = hmac.new(secret.encode(), f"{timestamp}.{body}".encode(), hashlib.sha256).hexdigest()
    else:
        given = signature[7:] if signature.startswith("sha256=") else signature
        expected = hmac.new(secret.encode(), body.encode(), hashlib.sha256).hexdigest()

    if not given or not hmac.compare_digest(given, expected):
        raise WebhookVerificationError("Signature mismatch")

    return json.loads(body)
