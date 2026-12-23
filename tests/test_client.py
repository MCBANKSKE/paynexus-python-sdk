"""Tests for the PayNexus client."""

import json

import httpx
import pytest
import respx

from paynexus_gateway import PayNexus, PayNexusClient
from paynexus_gateway.errors import AuthenticationError, PayNexusError

BASE_URL = "https://paynexus.co.ke/api"


def test_requires_api_key() -> None:
    with pytest.raises(ValueError, match="api_key is required"):
        PayNexusClient("")


@respx.mock
def test_initiate_payment() -> None:
    route = respx.post(f"{BASE_URL}/mpesa/payment/initiate").respond(
        200,
        json={
            "success": True,
            "data": {
                "reference": "PNX123",
                "checkout_request_id": "ws_CO_123",
                "status": "pending",
            },
        },
    )

    client = PayNexusClient("sk_test", base_url=BASE_URL)
    result = client.initiate_payment(100, "0746990866", "Order #123")

    assert result["data"]["reference"] == "PNX123"
    assert route.called
    body = json.loads(route.calls[0].request.content)
    assert body == {"amount": 100, "phone": "0746990866", "description": "Order #123"}


@respx.mock
def test_validate_phone() -> None:
    route = respx.post(f"{BASE_URL}/mpesa/validate-phone").respond(
        200,
        json={"success": True, "data": {"phone": "254746990866", "valid": True}},
    )

    client = PayNexusClient("sk_test", base_url=BASE_URL)
    result = client.validate_phone("0746990866")

    assert result["data"]["phone"] == "254746990866"
    assert route.called
    assert json.loads(route.calls[0].request.content) == {"phone": "0746990866"}


@respx.mock
def test_get_payment_status() -> None:
    route = respx.get(f"{BASE_URL}/payments/PNX123").respond(
        200,
        json={"success": True, "data": {"reference": "PNX123", "status": "completed"}},
    )

    client = PayNexusClient("sk_test", base_url=BASE_URL)
    result = client.get_payment_status("PNX123")

    assert result["data"]["status"] == "completed"
    assert route.called


@respx.mock
def test_get_payment_status_by_checkout_id() -> None:
    route = respx.post(f"{BASE_URL}/payments/status-by-checkout-id").respond(
        200,
        json={"success": True, "data": {"status": "completed"}},
    )

    client = PayNexusClient("sk_test", base_url=BASE_URL)
    result = client.get_payment_status_by_checkout_id("ws_CO_123")

    assert result["data"]["status"] == "completed"
    assert route.called
    assert json.loads(route.calls[0].request.content) == {"checkout_request_id": "ws_CO_123"}


@respx.mock
def test_request_headers() -> None:
    route = respx.post(f"{BASE_URL}/mpesa/payment/initiate").respond(
        200,
        json={"success": True, "data": {"reference": "PNX123"}},
    )

    client = PayNexusClient("sk_test", base_url=BASE_URL)
    client.initiate_payment(100, "0746990866")

    req = route.calls[0].request
    assert req.headers["x-api-key"] == "sk_test"
    assert req.headers["accept"] == "application/json"
    assert req.headers["content-type"] == "application/json"


@respx.mock
def test_authentication_error() -> None:
    respx.post(f"{BASE_URL}/mpesa/payment/initiate").respond(
        401,
        json={"success": False, "message": "Invalid API key"},
    )

    client = PayNexusClient("sk_test", base_url=BASE_URL)

    with pytest.raises(AuthenticationError, match="Invalid API key"):
        client.initiate_payment(100, "0746990866")


@respx.mock
def test_network_error() -> None:
    respx.post(f"{BASE_URL}/mpesa/payment/initiate").mock(
        side_effect=httpx.ConnectError("ECONNREFUSED"),
    )

    client = PayNexusClient("sk_test", base_url=BASE_URL)

    with pytest.raises(PayNexusError, match="Request failed"):
        client.initiate_payment(100, "0746990866")


def test_context_manager_alias() -> None:
    assert PayNexus is PayNexusClient
    with PayNexus("sk_test", base_url=BASE_URL) as client:
        assert client.api_key == "sk_test"


@respx.mock
def test_initiate_payment_in_uganda_uses_multi_country_endpoint() -> None:
    route = respx.post(f"{BASE_URL}/payments/initiate").respond(
        200, json={"success": True, "data": {"reference": "PNX1", "country": "UG", "provider": "mtn"}}
    )

    client = PayNexusClient("sk_test", base_url=BASE_URL)
    result = client.initiate_payment(20000, "0772123456", country="ug", provider="mtn")

    assert result["data"]["provider"] == "mtn"
    body = json.loads(route.calls[0].request.content)
    assert body == {"amount": 20000, "phone": "0772123456", "country": "UG", "provider": "mtn"}


def test_initiate_payment_rejects_unknown_country() -> None:
    client = PayNexusClient("sk_test", base_url=BASE_URL)
    with pytest.raises(ValueError):
        client.initiate_payment(100, "0772123456", country="NG")
