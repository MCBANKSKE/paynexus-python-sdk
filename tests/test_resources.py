"""Tests for all resource classes."""

import respx

from paynexus import PayNexus
from paynexus.types import (
    CreateApiKeyParams,
    InitiatePaymentParams,
    ListPaymentsParams,
    RegisterWebhookParams,
    UpdateApiKeyParams,
    UpdateWebhookParams,
)

BASE_URL = "https://api.paynexus.co.ke/api"


# ── Payments ───────────────────────────────────────────────────────────


@respx.mock
def test_payments_initiate() -> None:
    route = respx.post(f"{BASE_URL}/payments/initiate").respond(
        200,
        json={
            "success": True,
            "data": {
                "payment_id": 1,
                "reference": "PAY-123",
                "checkout_request_id": "ws_CO_123",
                "merchant_request_id": "mr_123",
                "amount": 100,
                "currency": "KES",
                "phone": "254712345678",
                "status": "pending",
                "response_code": "0",
                "response_description": "Success",
                "customer_message": "Enter PIN",
            },
            "message": "Payment initiated",
        },
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.payments.initiate(
        InitiatePaymentParams(payment_account_id=1, amount=100, phone="254712345678")
    )

    assert result["success"] is True
    assert result["data"]["payment_id"] == 1
    assert route.called


@respx.mock
def test_payments_get_by_reference() -> None:
    route = respx.get(f"{BASE_URL}/payments/PAY-123").respond(
        200, json={"success": True, "data": {"reference": "PAY-123"}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.payments.get_by_reference("PAY-123")
    assert result["data"]["reference"] == "PAY-123"
    assert route.called


@respx.mock
def test_payments_get_by_id() -> None:
    route = respx.get(f"{BASE_URL}/payments/42/status-by-id").respond(
        200, json={"success": True, "data": {"id": 42}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.payments.get_by_id(42)
    assert result["data"]["id"] == 42
    assert route.called


@respx.mock
def test_payments_get_by_checkout_id() -> None:
    route = respx.post(f"{BASE_URL}/payments/status-by-checkout-id").respond(
        200, json={"success": True, "data": {"id": 1, "status": "completed"}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.payments.get_by_checkout_id("ws_CO_123")
    assert result["data"]["status"] == "completed"
    assert route.called


@respx.mock
def test_payments_list_with_filters() -> None:
    route = respx.get(f"{BASE_URL}/payments").respond(
        200, json={"success": True, "data": []}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    client.payments.list(ListPaymentsParams(status="completed", per_page=10))

    assert route.called
    req = route.calls[0].request
    assert "status=completed" in str(req.url)
    assert "per_page=10" in str(req.url)


# ── Webhooks ───────────────────────────────────────────────────────────


@respx.mock
def test_webhooks_register() -> None:
    route = respx.post(f"{BASE_URL}/webhooks/register").respond(
        200,
        json={
            "success": True,
            "data": {
                "id": 1,
                "name": "My Webhook",
                "url": "https://example.com/hook",
                "secret": "whsec_abc",
                "events": ["payment.completed"],
            },
        },
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.webhooks.register(
        RegisterWebhookParams(name="My Webhook", url="https://example.com/hook", events=["payment.completed"])
    )
    assert result["data"]["secret"] == "whsec_abc"
    assert route.called


@respx.mock
def test_webhooks_update() -> None:
    route = respx.put(f"{BASE_URL}/webhooks/1").respond(
        200, json={"success": True, "data": {"id": 1}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    client.webhooks.update(1, UpdateWebhookParams(name="Updated"))
    assert route.called


@respx.mock
def test_webhooks_delete() -> None:
    route = respx.delete(f"{BASE_URL}/webhooks/1").respond(
        200, json={"success": True}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    client.webhooks.delete(1)
    assert route.called


@respx.mock
def test_webhooks_list() -> None:
    route = respx.get(f"{BASE_URL}/webhooks").respond(
        200, json={"success": True, "data": []}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    client.webhooks.list()
    assert route.called


# ── Merchant ───────────────────────────────────────────────────────────


@respx.mock
def test_merchant_get() -> None:
    route = respx.get(f"{BASE_URL}/merchant").respond(
        200, json={"success": True, "data": {"id": 1, "business_name": "Test Co"}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.merchant.get()
    assert result["data"]["business_name"] == "Test Co"
    assert route.called


@respx.mock
def test_merchant_businesses() -> None:
    route = respx.get(f"{BASE_URL}/merchant/businesses").respond(
        200, json={"success": True, "data": []}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    client.merchant.businesses()
    assert route.called


@respx.mock
def test_merchant_payment_accounts() -> None:
    route = respx.get(f"{BASE_URL}/merchant/payment-accounts").respond(
        200, json={"success": True, "data": []}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    client.merchant.payment_accounts()
    assert route.called


# ── API Keys ──────────────────────────────────────────────────────────


@respx.mock
def test_api_keys_create() -> None:
    route = respx.post(f"{BASE_URL}/api-keys").respond(
        200, json={"success": True, "data": {"id": 1, "api_key": "sk_new_123"}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.api_keys.create(
        CreateApiKeyParams(name="New Key", payment_account_id=1, permissions=["payments.create"])
    )
    assert result["data"]["api_key"] == "sk_new_123"
    assert route.called


@respx.mock
def test_api_keys_list() -> None:
    route = respx.get(f"{BASE_URL}/api-keys").respond(
        200, json={"success": True, "data": []}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    client.api_keys.list()
    assert route.called


@respx.mock
def test_api_keys_update() -> None:
    route = respx.put(f"{BASE_URL}/api-keys/1").respond(
        200, json={"success": True, "data": {"id": 1}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    client.api_keys.update(1, UpdateApiKeyParams(name="Renamed", status="inactive"))
    assert route.called


@respx.mock
def test_api_keys_delete() -> None:
    route = respx.delete(f"{BASE_URL}/api-keys/1").respond(
        200, json={"success": True}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    client.api_keys.delete(1)
    assert route.called
