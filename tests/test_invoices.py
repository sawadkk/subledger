import pytest


@pytest.fixture
def active_subscription(client):
    plan = client.post("/plans", json={"name": "Basic", "billing_cycle": "monthly", "price": "9.99", "currency": "USD"}).json()
    customer = client.post("/customers", json={"name": "Alice", "email": "alice@example.com"}).json()
    sub = client.post(
        "/subscriptions",
        json={"customer_id": customer["id"], "plan_id": plan["id"], "start_date": "2024-01-01"},
    ).json()
    return sub


def test_generate_invoice(client, active_subscription):
    res = client.post(
        "/invoices/generate",
        json={"subscription_id": active_subscription["id"], "due_date": "2024-01-31"},
    )
    assert res.status_code == 201
    data = res.json()
    assert data["amount_due"] == "9.99"
    assert data["status"] == "issued"
    assert data["currency"] == "USD"
    assert data["period_start"] == "2024-01-01"
    assert data["period_end"] == "2024-01-31"


def test_get_invoice(client, active_subscription):
    invoice = client.post(
        "/invoices/generate",
        json={"subscription_id": active_subscription["id"], "due_date": "2024-01-31"},
    ).json()
    res = client.get(f"/invoices/{invoice['id']}")
    assert res.status_code == 200
    assert res.json()["id"] == invoice["id"]


def test_invoice_for_cancelled_subscription_rejected(client, active_subscription):
    """BR-5 enforcement: active subscription required for invoice generation."""
    client.patch(f"/subscriptions/{active_subscription['id']}/cancel")
    res = client.post(
        "/invoices/generate",
        json={"subscription_id": active_subscription["id"], "due_date": "2024-01-31"},
    )
    assert res.status_code == 400


def test_invoice_creates_ledger_entry(client, active_subscription):
    """Generating an invoice creates an invoice_created ledger entry."""
    client.post("/invoices/generate", json={"subscription_id": active_subscription["id"], "due_date": "2024-01-31"})
    customer_id = active_subscription["customer_id"]
    ledger = client.get(f"/customers/{customer_id}/ledger").json()
    assert len(ledger) == 1
    assert ledger[0]["entry_type"] == "invoice_created"
    assert ledger[0]["amount"] == "9.99"
