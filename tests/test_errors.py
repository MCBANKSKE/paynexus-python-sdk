"""Tests for PayNexus error hierarchy."""

from paynexus.errors import (
    AuthenticationError,
    NotFoundError,
    PayNexusError,
    RateLimitError,
    ValidationError,
    WebhookVerificationError,
)


def test_paynexus_error() -> None:
    err = PayNexusError("boom", status=500, code="internal")
    assert str(err) == "boom"
    assert err.status == 500
    assert err.code == "internal"
    assert isinstance(err, Exception)


def test_authentication_error() -> None:
    err = AuthenticationError()
    assert err.status == 401
    assert err.code == "authentication_error"
    assert isinstance(err, PayNexusError)


def test_validation_error_with_fields() -> None:
    errors = {"phone": ["Invalid phone number"]}
    err = ValidationError("Validation failed", errors=errors)
    assert err.status == 422
    assert err.errors == errors
    assert isinstance(err, PayNexusError)


def test_not_found_error() -> None:
    err = NotFoundError()
    assert err.status == 404
    assert isinstance(err, PayNexusError)


def test_rate_limit_error() -> None:
    err = RateLimitError()
    assert err.status == 429
    assert isinstance(err, PayNexusError)


def test_webhook_verification_error() -> None:
    err = WebhookVerificationError()
    assert err.status == 400
    assert err.code == "webhook_verification_error"
    assert isinstance(err, PayNexusError)
