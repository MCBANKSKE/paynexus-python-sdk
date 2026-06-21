"""PayNexus type definitions."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Generic, Literal, TypeVar

T = TypeVar("T")

# ── Payment status / webhook events ────────────────────────────────────

PaymentStatus = Literal["pending", "completed", "failed", "cancelled", "expired"]

WebhookEvent = Literal[
    "payment.completed",
    "payment.failed",
    "payment.initiated",
    "invoice.created",
    "invoice.paid",
    "invoice.overdue",
    "account.created",
    "account.updated",
    "subscription.created",
    "subscription.canceled",
]

# ── Generic API envelope ───────────────────────────────────────────────


@dataclass
class Pagination:
    current_page: int
    per_page: int
    total: int
    last_page: int
    from_: int | None = None
    to: int | None = None


@dataclass
class ApiResponse(Generic[T]):
    success: bool
    data: T | None = None
    message: str | None = None
    error: str | None = None
    pagination: Pagination | None = None


# ── Request params ─────────────────────────────────────────────────────


@dataclass
class InitiatePaymentParams:
    payment_account_id: int
    amount: float
    phone: str
    description: str | None = None


@dataclass
class ListPaymentsParams:
    status: PaymentStatus | None = None
    payment_method: str | None = None
    from_date: str | None = None
    to_date: str | None = None
    per_page: int | None = None
    page: int | None = None


@dataclass
class RegisterWebhookParams:
    name: str
    url: str
    events: list[WebhookEvent] | None = None


@dataclass
class UpdateWebhookParams:
    name: str | None = None
    url: str | None = None
    events: list[WebhookEvent] | None = None
    active: bool | None = None


@dataclass
class CreateApiKeyParams:
    name: str
    payment_account_id: int
    permissions: list[str] | None = None
    allowed_ips: list[str] | None = None
    allowed_domains: list[str] | None = None
    expires_at: str | None = None


@dataclass
class UpdateApiKeyParams:
    name: str | None = None
    permissions: list[str] | None = None
    allowed_ips: list[str] | None = None
    allowed_domains: list[str] | None = None
    status: Literal["active", "inactive", "revoked"] | None = None
    expires_at: str | None = None


# ── M-Pesa request params ────────────────────────────────────────────────


@dataclass
class ValidatePhoneParams:
    phone: str


@dataclass
class MpesaInitiatePaymentParams:
    amount: float
    phone: str
    description: str | None = None


@dataclass
class MpesaPaymentStatusParams:
    checkout_request_id: str


# ── Invoice request params ────────────────────────────────────────────────


@dataclass
class CreateInvoiceParams:
    amount: float
    description: str
    due_date: str | None = None
    customer_name: str | None = None
    customer_email: str | None = None
    customer_phone: str | None = None
    reference: str | None = None


@dataclass
class UpdateInvoiceParams:
    description: str | None = None
    due_date: str | None = None
    status: str | None = None
    customer_name: str | None = None
    customer_email: str | None = None
    customer_phone: str | None = None


# ── Checkout / Payment Link params ────────────────────────────────────────


@dataclass
class CreateCheckoutSessionParams:
    amount: float
    description: str | None = None
    reference: str | None = None
    return_url: str | None = None
    cancel_url: str | None = None
    account_id: str | None = None
    currency: str = "KES"


# ── Response models ────────────────────────────────────────────────────


@dataclass
class PaymentData:
    payment_id: int
    reference: str
    checkout_request_id: str
    merchant_request_id: str
    amount: float
    currency: str
    phone: str
    status: str
    response_code: str
    response_description: str
    customer_message: str | None = None


@dataclass
class PaymentAccountSummary:
    id: int
    provider: str
    account_name: str
    type: str


@dataclass
class Payment:
    id: int
    reference: str
    status: str
    amount: str
    currency: str
    phone: str
    payment_method: str
    created_at: str
    updated_at: str
    provider_request_id: str | None = None
    provider_reference: str | None = None
    provider_transaction_id: str | None = None
    description: str | None = None
    payer_name: str | None = None
    failure_reason: str | None = None
    payment_account: PaymentAccountSummary | None = None
    completed_at: str | None = None
    failed_at: str | None = None


@dataclass
class Webhook:
    id: int
    name: str
    url: str
    events: list[str] = field(default_factory=list)
    status: str = ""
    active: bool = True
    secret: str | None = None
    last_triggered_at: str | None = None
    last_success_at: str | None = None
    failure_count: int | None = None
    created_at: str | None = None


@dataclass
class WebhookPayload:
    event: str
    timestamp: str
    data: dict[str, Any]


@dataclass
class Merchant:
    id: int
    status: str
    subscription_status: str
    business_name: str | None = None
    subscription_plan: str | None = None
    created_at: str | None = None


@dataclass
class Business:
    id: int
    business_name: str
    status: str
    created_at: str
    business_description: str | None = None
    business_email: str | None = None
    business_phone: str | None = None
    business_website: str | None = None
    slug: str | None = None


@dataclass
class PaymentAccount:
    id: int
    provider: str
    type: str
    account_name: str
    currency: str
    environment: str
    status: str
    created_at: str
    account_number: str | None = None
    till_number: str | None = None
    business_number: str | None = None


@dataclass
class ApiKey:
    id: int
    name: str
    created_at: str
    expires_at: str | None = None
    api_key: str | None = None
    permissions: list[str] | None = None
    allowed_ips: list[str] | None = None
    allowed_domains: list[str] | None = None
    status: str | None = None
    payment_account: dict[str, Any] | None = None
    last_used_at: str | None = None
    updated_at: str | None = None
