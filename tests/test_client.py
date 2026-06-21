"""Tests for the PayNexus client."""

import pytest

from paynexus import PayNexus


def test_requires_secret_key() -> None:
    with pytest.raises(ValueError, match="secret_key is required"):
        PayNexus("")


def test_exposes_resources() -> None:
    client = PayNexus("sk_test_abc")
    assert hasattr(client, "payments")
    assert hasattr(client, "webhooks")
    assert hasattr(client, "merchant")
    assert hasattr(client, "api_keys")


def test_verify_webhook_requires_secret() -> None:
    client = PayNexus("sk_test_abc")
    with pytest.raises(ValueError, match="webhook_secret is required"):
        client.verify_webhook("{}", "sig", "12345")


def test_context_manager() -> None:
    with PayNexus("sk_test_abc") as client:
        assert client.payments is not None
