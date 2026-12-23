# PayNexus Gateway Python SDK

Simple Python SDK for PayNexus M-Pesa payments.


## Kenya, Uganda and Tanzania (v1.1)

```python
from paynexus_gateway import PayNexusClient, verify_webhook

client = PayNexusClient("sk_live_...")
client.initiate_payment(20000, "0772123456", country="UG", provider="mtn")   # Uganda, MTN MoMo
client.initiate_payment(2500, "0754123456", country="TZ")                    # Tanzania, Vodacom M-Pesa
client.list_countries()

# In your webhook view:
payload = verify_webhook(request.body, request.headers, "whsec_...")
```

Calls without `country`/`provider` keep using M-Pesa Kenya as before.

## Installation

```bash
pip install paynexus-gateway
```

Requires Python 3.9 or later.

## Usage

```python
from paynexus_gateway import PayNexusClient

client = PayNexusClient("sk_your_secret_key_here")

payment = client.initiate_payment(
    amount=100,
    phone="0746990866",
    description="Order #12345",
)

reference = payment["data"]["reference"]
status = client.get_payment_status(reference)
```

## Methods

### Initiate payment

```python
payment = client.initiate_payment(
    amount=100,
    phone="0746990866",
    description="Order #12345",
)
```

The API auto-normalizes the phone number and uses your default M-Pesa payment account.

### Validate phone

```python
result = client.validate_phone("0746990866")
```

### Get payment status by reference

```python
status = client.get_payment_status("PNXABC123")
```

### Get payment status by CheckoutRequestID

```python
status = client.get_payment_status_by_checkout_id("ws_CO_123456")
```

## Error handling

```python
from paynexus_gateway import PayNexusClient, PayNexusError

client = PayNexusClient("sk_your_secret_key_here")

try:
    client.initiate_payment(100, "0746990866", "Order #12345")
except PayNexusError as exc:
    print(exc.status, exc.code, exc.errors)
```

## License

MIT
