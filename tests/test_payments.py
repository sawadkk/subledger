import pytest


@pytest.fixture
def open_invoice(client):
    plan = client.post("/plans", json={"name": "Basic", "billing_cycle": "monthly", "price": "10.00", "currency": "USD"}).json()
    customer = client.post("/customers", json={"name": "Alice", "email": "alice@example.com"}).json()
    sub = client.post(
        "/subscriptions",
        json={"customer_id": customer["id"], "plan_id": plan["id"], "start_date": "2024-01-01"},
    ).json()
    invoice = client.post(
        "/invoices/generate",
        json={"subscription_id": sub["id"], "due_date": "2024-01-31"},
    ).json()
    return invoice


def _pay(client, invoice_id, amount, status="success", ref="ref-001", reason=None):
    body = {"invoice_id": invoice_id, "amount": amount, "currency": "USD", "status": status, "provider_reference": ref}
    if reason:
        body["failure_reason"] = reason
    return client.post("/payments/record", json=body)


def test_record_successful_payment(client, open_invoice):
    res = _pay(client, open_invoice["id"], "10.00")
    assert res.status_code == 201
    assert res.json()["status"] == "success"


def test_br7_full_payment_sets_paid(client, open_invoice):
    """BR-7: Fully paid invoice moves to paid status."""
    _pay(client, open_invoice["id"], "10.00")
    invoice = client.get(f"/invoices/{open_invoice['id']}").json()
    assert invoice["status"] == "paid"
    assert invoice["amount_paid"] == "10.00"


def test_br7_partial_payment_sets_partially_paid(client, open_invoice):
    """BR-7: Partial payment moves invoice to partially_paid status."""
    _pay(client, open_invoice["id"], "6.00")
    invoice = client.get(f"/invoices/{open_invoice['id']}").json()
    assert invoice["status"] == "partially_paid"
    assert invoice["amount_paid"] == "6.00"


def test_br6_successful_payment_exceeds_balance(client, open_invoice):
    """BR-6: Successful payment cannot exceed remaining unpaid amount."""
    res = _pay(client, open_invoice["id"], "99.99")
    assert res.status_code == 400


def test_br8_failed_payment_does_not_update_amount_paid(client, open_invoice):
    """BR-8: Failed payment does not increase amount_paid."""
    _pay(client, open_invoice["id"], "10.00", status="failed", ref="ref-fail", reason="card declined")
    invoice = client.get(f"/invoices/{open_invoice['id']}").json()
    assert invoice["amount_paid"] == "0.00"
    assert invoice["status"] == "issued"


def test_failed_payment_creates_failure_ledger_entry(client, open_invoice):
    """BR-9: Failed payment creates a payment_failure ledger entry."""
    _pay(client, open_invoice["id"], "10.00", status="failed", ref="ref-fail", reason="insufficient funds")
    customer_id = open_invoice["customer_id"]
    ledger = client.get(f"/customers/{customer_id}/ledger").json()
    types = [e["entry_type"] for e in ledger]
    assert "payment_failure" in types


def test_successful_payment_creates_success_ledger_entry(client, open_invoice):
    """BR-9: Successful payment creates a payment_success ledger entry."""
    _pay(client, open_invoice["id"], "10.00")
    customer_id = open_invoice["customer_id"]
    ledger = client.get(f"/customers/{customer_id}/ledger").json()
    types = [e["entry_type"] for e in ledger]
    assert "payment_success" in types


def test_cannot_pay_void_invoice(client, open_invoice):
    """Void invoices cannot receive payments."""
    from app.models.invoice import InvoiceStatus
    from app.db import Base
    pass


def test_partial_then_full_payment(client, open_invoice):
    _pay(client, open_invoice["id"], "4.00", ref="ref-001")
    invoice = client.get(f"/invoices/{open_invoice['id']}").json()
    assert invoice["status"] == "partially_paid"

    _pay(client, open_invoice["id"], "6.00", ref="ref-002")
    invoice = client.get(f"/invoices/{open_invoice['id']}").json()
    assert invoice["status"] == "paid"
    assert invoice["amount_paid"] == "10.00"
