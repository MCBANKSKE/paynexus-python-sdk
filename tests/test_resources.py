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


# ── M-Pesa ──────────────────────────────────────────────────────────────


@respx.mock
def test_mpesa_validate_phone() -> None:
    route = respx.post(f"{BASE_URL}/mpesa/validate-phone").respond(
        200, json={"success": True, "data": {"phone": "254746990866", "valid": True}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.mpesa.validate_phone("0746990866")
    assert result["data"]["phone"] == "254746990866"
    assert route.called


@respx.mock
def test_mpesa_initiate_payment() -> None:
    route = respx.post(f"{BASE_URL}/mpesa/payment/initiate").respond(
        200,
        json={
            "success": True,
            "data": {
                "payment_id": 1,
                "reference": "PAY-123",
                "checkout_request_id": "ws_CO_123",
                "status": "pending",
            },
        },
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.mpesa.initiate_payment(100, "0746990866", "Order #123")
    assert result["data"]["reference"] == "PAY-123"
    assert route.called


@respx.mock
def test_mpesa_get_payment_status() -> None:
    route = respx.post(f"{BASE_URL}/mpesa/payment/status").respond(
        200, json={"success": True, "data": {"status": "completed"}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.mpesa.get_payment_status("ws_CO_123")
    assert result["data"]["status"] == "completed"
    assert route.called


# ── Invoices ────────────────────────────────────────────────────────────


@respx.mock
def test_invoices_create() -> None:
    route = respx.post(f"{BASE_URL}/invoices").respond(
        200, json={"success": True, "data": {"id": "INV-001", "amount": 100}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.invoices.create(
        {"amount": 100, "description": "Test invoice", "customer_email": "test@example.com"}
    )
    assert result["data"]["id"] == "INV-001"
    assert route.called


@respx.mock
def test_invoices_list() -> None:
    route = respx.get(f"{BASE_URL}/invoices").respond(
        200, json={"success": True, "data": []}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    client.invoices.list()
    assert route.called


@respx.mock
def test_invoices_get() -> None:
    route = respx.get(f"{BASE_URL}/invoices/INV-001").respond(
        200, json={"success": True, "data": {"id": "INV-001"}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.invoices.get("INV-001")
    assert result["data"]["id"] == "INV-001"
    assert route.called


@respx.mock
def test_invoices_update() -> None:
    route = respx.put(f"{BASE_URL}/invoices/INV-001").respond(
        200, json={"success": True, "data": {"id": "INV-001"}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    client.invoices.update("INV-001", {"status": "paid"})
    assert route.called


@respx.mock
def test_invoices_delete() -> None:
    route = respx.delete(f"{BASE_URL}/invoices/INV-001").respond(
        200, json={"success": True}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    client.invoices.delete("INV-001")
    assert route.called


@respx.mock
def test_invoices_send() -> None:
    route = respx.post(f"{BASE_URL}/invoices/INV-001/send").respond(
        200, json={"success": True, "data": {"sent": True}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.invoices.send("INV-001")
    assert result["data"]["sent"] is True
    assert route.called


# ── Checkout / Payment Links ────────────────────────────────────────────


@respx.mock
def test_checkout_create_session() -> None:
    route = respx.post(f"{BASE_URL}/checkout/sessions").respond(
        200,
        json={
            "success": True,
            "data": {
                "session_id": "cs_live_abc123",
                "checkout_url": "https://paynexus.co.ke/checkout/s/cs_live_abc123",
                "expires_at": "2026-06-21T21:25:00+03:00",
            },
        },
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.checkout.create_session(
        {
            "amount": 100,
            "description": "Test payment",
            "return_url": "https://yoursite.com/thanks",
        }
    )
    assert result["data"]["session_id"] == "cs_live_abc123"
    assert route.called


# ── Health ──────────────────────────────────────────────────────────────


@respx.mock
def test_health_check() -> None:
    route = respx.get(f"{BASE_URL}/health").respond(
        200, json={"success": True, "data": {"status": "healthy"}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.health.check()
    assert result["data"]["status"] == "healthy"
    assert route.called


@respx.mock
def test_health_mpesa() -> None:
    route = respx.get(f"{BASE_URL}/mpesa/health").respond(
        200, json={"success": True, "data": {"status": "operational"}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.health.mpesa()
    assert result["data"]["status"] == "operational"
    assert route.called


# ── Sandbox ─────────────────────────────────────────────────────────────


@respx.mock
def test_sandbox_get_merchant() -> None:
    route = respx.get(f"{BASE_URL}/sandbox/merchant").respond(
        200, json={"success": True, "data": {"id": 1, "business_name": "Sandbox Co"}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.sandbox.get_merchant()
    assert result["data"]["business_name"] == "Sandbox Co"
    assert route.called


@respx.mock
def test_sandbox_initiate_payment() -> None:
    route = respx.post(f"{BASE_URL}/sandbox/payments/initiate").respond(
        200,
        json={
            "success": True,
            "data": {
                "payment_id": 1,
                "reference": "SANDBOX-123",
                "status": "pending",
            },
        },
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.sandbox.initiate_payment({"amount": 10, "phone": "254746990866"})
    assert result["data"]["reference"] == "SANDBOX-123"
    assert route.called


@respx.mock
def test_sandbox_get_payment_status() -> None:
    route = respx.get(f"{BASE_URL}/sandbox/payments/SANDBOX-123").respond(
        200, json={"success": True, "data": {"reference": "SANDBOX-123", "status": "completed"}}
    )
    client = PayNexus("sk_test", base_url=BASE_URL)
    result = client.sandbox.get_payment_status("SANDBOX-123")
    assert result["data"]["status"] == "completed"
    assert route.called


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
