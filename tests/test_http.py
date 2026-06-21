"""Tests for the HTTP client."""

import httpx
import pytest
import respx

from paynexus.errors import (
    AuthenticationError,
    NotFoundError,
    PayNexusError,
    RateLimitError,
    ValidationError,
)
from paynexus.http import HttpClient

BASE_URL = "https://api.paynexus.co.ke/api"


@respx.mock
def test_get_with_correct_headers() -> None:
    route = respx.get(f"{BASE_URL}/merchant").respond(
        200, json={"success": True, "data": {"id": 1}}
    )
    client = HttpClient(BASE_URL, "sk_test_abc123")
    result = client.get("/merchant")

    assert result["success"] is True
    assert route.called
    req = route.calls[0].request
    assert req.headers["x-api-key"] == "sk_test_abc123"
    assert req.headers["accept"] == "application/json"
    assert req.headers["content-type"] == "application/json"


@respx.mock
def test_get_with_query_params() -> None:
    route = respx.get(f"{BASE_URL}/payments").respond(
        200, json={"success": True, "data": []}
    )
    client = HttpClient(BASE_URL, "sk_test")
    client.get("/payments", params={"status": "completed", "per_page": 10})

    assert route.called
    req = route.calls[0].request
    assert "status=completed" in str(req.url)
    assert "per_page=10" in str(req.url)


@respx.mock
def test_post_with_json_body() -> None:
    route = respx.post(f"{BASE_URL}/payments/initiate").respond(
        200, json={"success": True, "data": {"payment_id": 42}}
    )
    client = HttpClient(BASE_URL, "sk_test")
    result = client.post("/payments/initiate", json={"amount": 100, "phone": "254712345678"})

    assert result["data"]["payment_id"] == 42
    assert route.called


@respx.mock
def test_put_with_json_body() -> None:
    route = respx.put(f"{BASE_URL}/webhooks/1").respond(
        200, json={"success": True}
    )
    client = HttpClient(BASE_URL, "sk_test")
    client.put("/webhooks/1", json={"name": "updated"})

    assert route.called


@respx.mock
def test_delete() -> None:
    route = respx.delete(f"{BASE_URL}/webhooks/1").respond(
        200, json={"success": True}
    )
    client = HttpClient(BASE_URL, "sk_test")
    client.delete("/webhooks/1")

    assert route.called


@respx.mock
def test_authentication_error_on_401() -> None:
    respx.get(f"{BASE_URL}/merchant").respond(
        401, json={"success": False, "message": "Invalid API key"}
    )
    client = HttpClient(BASE_URL, "sk_test")
    with pytest.raises(AuthenticationError, match="Invalid API key"):
        client.get("/merchant")


@respx.mock
def test_not_found_error_on_404() -> None:
    respx.get(f"{BASE_URL}/payments/none").respond(
        404, json={"success": False, "message": "Not found"}
    )
    client = HttpClient(BASE_URL, "sk_test")
    with pytest.raises(NotFoundError):
        client.get("/payments/none")


@respx.mock
def test_validation_error_on_422() -> None:
    respx.post(f"{BASE_URL}/payments/initiate").respond(
        422,
        json={
            "success": False,
            "message": "amount is required",
            "errors": {"amount": ["The amount field is required"]},
        },
    )
    client = HttpClient(BASE_URL, "sk_test")
    with pytest.raises(ValidationError) as exc_info:
        client.post("/payments/initiate", json={})
    assert exc_info.value.errors == {"amount": ["The amount field is required"]}


@respx.mock
def test_rate_limit_error_on_429() -> None:
    respx.get(f"{BASE_URL}/merchant").respond(
        429, json={"message": "Too many requests"}
    )
    client = HttpClient(BASE_URL, "sk_test")
    with pytest.raises(RateLimitError):
        client.get("/merchant")


@respx.mock
def test_generic_error_on_500() -> None:
    respx.get(f"{BASE_URL}/merchant").respond(
        500, json={"message": "Internal error"}
    )
    client = HttpClient(BASE_URL, "sk_test")
    with pytest.raises(PayNexusError) as exc_info:
        client.get("/merchant")
    assert exc_info.value.status == 500


@respx.mock
def test_network_error() -> None:
    respx.get(f"{BASE_URL}/merchant").mock(side_effect=httpx.ConnectError("ECONNREFUSED"))
    client = HttpClient(BASE_URL, "sk_test")
    with pytest.raises(PayNexusError, match="Request failed"):
        client.get("/merchant")


@respx.mock
def test_strips_none_from_params() -> None:
    route = respx.get(f"{BASE_URL}/payments").respond(
        200, json={"success": True, "data": []}
    )
    client = HttpClient(BASE_URL, "sk_test")
    client.get("/payments", params={"status": None, "per_page": 20})

    req = route.calls[0].request
    assert "status" not in str(req.url)
    assert "per_page=20" in str(req.url)
