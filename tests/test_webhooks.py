"""Tests for webhook signature verification."""

import hashlib
import hmac
import json
import time

import pytest

from paynexus.errors import WebhookVerificationError
from paynexus.webhooks.verify import verify_webhook_signature

SECRET = "whsec_test_secret_1234567890abcdef"


def _sign(body: str, secret: str = SECRET) -> str:
    return hmac.new(secret.encode(), body.encode(), hashlib.sha256).hexdigest()


def _now_epoch() -> str:
    return str(int(time.time()))


PAYLOAD = json.dumps({
    "event": "payment.completed",
    "timestamp": "2025-01-01T00:00:00Z",
    "data": {"payment_id": 1, "amount": 500},
})


def test_valid_signature() -> None:
    result = verify_webhook_signature(PAYLOAD, _sign(PAYLOAD), _now_epoch(), SECRET)
    assert result["event"] == "payment.completed"
    assert result["data"]["payment_id"] == 1


def test_wrong_signature() -> None:
    with pytest.raises(WebhookVerificationError, match="Signature mismatch"):
        verify_webhook_signature(PAYLOAD, "badsig", _now_epoch(), SECRET)


def test_wrong_secret() -> None:
    sig = _sign(PAYLOAD, "wrong_secret")
    with pytest.raises(WebhookVerificationError, match="Signature mismatch"):
        verify_webhook_signature(PAYLOAD, sig, _now_epoch(), SECRET)


def test_tampered_body() -> None:
    sig = _sign(PAYLOAD)
    tampered = PAYLOAD.replace("500", "999")
    with pytest.raises(WebhookVerificationError, match="Signature mismatch"):
        verify_webhook_signature(tampered, sig, _now_epoch(), SECRET)


def test_expired_timestamp() -> None:
    sig = _sign(PAYLOAD)
    old_ts = str(int(time.time()) - 600)  # 10 min ago
    with pytest.raises(WebhookVerificationError, match="too old"):
        verify_webhook_signature(PAYLOAD, sig, old_ts, SECRET)


def test_custom_tolerance() -> None:
    sig = _sign(PAYLOAD)
    ts = str(int(time.time()) - 400)  # 6m40s ago
    # Default 5min should reject
    with pytest.raises(WebhookVerificationError, match="too old"):
        verify_webhook_signature(PAYLOAD, sig, ts, SECRET)
    # 10min tolerance should accept
    result = verify_webhook_signature(PAYLOAD, sig, ts, SECRET, tolerance=600)
    assert result["event"] == "payment.completed"


def test_invalid_timestamp() -> None:
    sig = _sign(PAYLOAD)
    with pytest.raises(WebhookVerificationError, match="Invalid timestamp"):
        verify_webhook_signature(PAYLOAD, sig, "notanumber", SECRET)


def test_missing_body() -> None:
    with pytest.raises(WebhookVerificationError, match="Missing webhook body"):
        verify_webhook_signature("", "sig", _now_epoch(), SECRET)


def test_missing_signature() -> None:
    with pytest.raises(WebhookVerificationError, match="Missing X-PayNexus-Signature"):
        verify_webhook_signature(PAYLOAD, "", _now_epoch(), SECRET)


def test_missing_timestamp() -> None:
    sig = _sign(PAYLOAD)
    with pytest.raises(WebhookVerificationError, match="Missing X-PayNexus-Timestamp"):
        verify_webhook_signature(PAYLOAD, sig, "", SECRET)


def test_missing_secret() -> None:
    sig = _sign(PAYLOAD)
    with pytest.raises(WebhookVerificationError, match="Missing webhook secret"):
        verify_webhook_signature(PAYLOAD, sig, _now_epoch(), "")


def test_invalid_json_body() -> None:
    bad = "not json"
    sig = _sign(bad)
    with pytest.raises(WebhookVerificationError, match="Invalid JSON"):
        verify_webhook_signature(bad, sig, _now_epoch(), SECRET)
