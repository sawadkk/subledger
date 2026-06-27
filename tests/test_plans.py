def test_create_plan(client):
    res = client.post("/plans", json={"name": "Basic", "billing_cycle": "monthly", "price": "9.99", "currency": "USD"})
    assert res.status_code == 201
    data = res.json()
    assert data["name"] == "Basic"
    assert data["billing_cycle"] == "monthly"
    assert data["price"] == "9.99"
    assert data["status"] == "active"


def test_list_plans(client):
    client.post("/plans", json={"name": "Basic", "billing_cycle": "monthly", "price": "9.99", "currency": "USD"})
    client.post("/plans", json={"name": "Pro", "billing_cycle": "yearly", "price": "99.99", "currency": "USD"})
    res = client.get("/plans")
    assert res.status_code == 200
    assert len(res.json()) == 2


def test_update_plan(client):
    plan = client.post("/plans", json={"name": "Basic", "billing_cycle": "monthly", "price": "9.99", "currency": "USD"}).json()
    res = client.patch(f"/plans/{plan['id']}", json={"price": "12.99"})
    assert res.status_code == 200
    assert res.json()["price"] == "12.99"


def test_deactivate_plan(client):
    plan = client.post("/plans", json={"name": "Basic", "billing_cycle": "monthly", "price": "9.99", "currency": "USD"}).json()
    res = client.patch(f"/plans/{plan['id']}", json={"status": "inactive"})
    assert res.status_code == 200
    assert res.json()["status"] == "inactive"


def test_br1_plan_price_gt_zero(client):
    """BR-1: Plan price must be greater than 0."""
    res = client.post("/plans", json={"name": "Free", "billing_cycle": "monthly", "price": "0", "currency": "USD"})
    assert res.status_code == 422
