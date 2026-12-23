import hashlib
import hmac
import json
import time

import pytest

from paynexus_gateway import WebhookVerificationError, verify_webhook

SECRET = "whsec_test"
BODY = json.dumps({"event": "payment.completed", "data": {"country": "TZ"}})


def _sig(msg: str) -> str:
    return hmac.new(SECRET.encode(), msg.encode(), hashlib.sha256).hexdigest()


def test_v1_signature_and_sha256_prefix() -> None:
    ts = str(int(time.time()))
    assert verify_webhook(BODY, {"X-PayNexus-Signature": _sig(BODY), "X-PayNexus-Timestamp": ts}, SECRET)["data"]["country"] == "TZ"
    assert verify_webhook(BODY, {"x-paynexus-signature": "sha256=" + _sig(BODY), "x-paynexus-timestamp": ts}, SECRET)


def test_v2_signature_binds_timestamp() -> None:
    ts = str(int(time.time()))
    headers = {"X-PayNexus-Timestamp": ts, "X-PayNexus-Signature-V2": f"t={ts},v1={_sig(ts + '.' + BODY)}"}
    assert verify_webhook(BODY, headers, SECRET)["event"] == "payment.completed"

    replay = {"X-PayNexus-Timestamp": ts, "X-PayNexus-Signature-V2": f"t={int(ts) - 5},v1={_sig(str(int(ts) - 5) + '.' + BODY)}"}
    with pytest.raises(WebhookVerificationError):
        verify_webhook(BODY, replay, SECRET)


def test_rejects_bad_signature_and_old_timestamp() -> None:
    with pytest.raises(WebhookVerificationError):
        verify_webhook(BODY, {"X-PayNexus-Signature": "nope", "X-PayNexus-Timestamp": str(int(time.time()))}, SECRET)
    with pytest.raises(WebhookVerificationError):
        verify_webhook(BODY, {"X-PayNexus-Signature": _sig(BODY), "X-PayNexus-Timestamp": "1000"}, SECRET)
