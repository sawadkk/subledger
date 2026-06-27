import pytest


@pytest.fixture
def active_plan(client):
    return client.post("/plans", json={"name": "Basic", "billing_cycle": "monthly", "price": "9.99", "currency": "USD"}).json()


@pytest.fixture
def customer(client):
    return client.post("/customers", json={"name": "Alice", "email": "alice@example.com"}).json()


def test_create_subscription(client, customer, active_plan):
    res = client.post(
        "/subscriptions",
        json={"customer_id": customer["id"], "plan_id": active_plan["id"], "start_date": "2024-01-01"},
    )
    assert res.status_code == 201
    data = res.json()
    assert data["status"] == "active"
    assert data["current_period_end"] == "2024-01-31"


def test_list_subscriptions(client, customer, active_plan):
    client.post("/subscriptions", json={"customer_id": customer["id"], "plan_id": active_plan["id"], "start_date": "2024-01-01"})
    res = client.get("/subscriptions")
    assert res.status_code == 200
    assert len(res.json()) == 1


def test_cancel_subscription(client, customer, active_plan):
    sub = client.post(
        "/subscriptions",
        json={"customer_id": customer["id"], "plan_id": active_plan["id"], "start_date": "2024-01-01"},
    ).json()
    res = client.patch(f"/subscriptions/{sub['id']}/cancel")
    assert res.status_code == 200
    assert res.json()["status"] == "cancelled"


def test_br3_inactive_plan_cannot_be_subscribed(client, customer, active_plan):
    """BR-3: Cannot create a subscription for an inactive plan."""
    client.patch(f"/plans/{active_plan['id']}", json={"status": "inactive"})
    res = client.post(
        "/subscriptions",
        json={"customer_id": customer["id"], "plan_id": active_plan["id"], "start_date": "2024-01-01"},
    )
    assert res.status_code == 400


def test_br4_duplicate_active_subscription(client, customer, active_plan):
    """BR-4: Cannot have two active subscriptions to the same plan."""
    client.post("/subscriptions", json={"customer_id": customer["id"], "plan_id": active_plan["id"], "start_date": "2024-01-01"})
    res = client.post("/subscriptions", json={"customer_id": customer["id"], "plan_id": active_plan["id"], "start_date": "2024-02-01"})
    assert res.status_code == 409
