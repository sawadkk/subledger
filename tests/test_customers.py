def test_create_customer(client):
    res = client.post("/customers", json={"name": "Alice", "email": "alice@example.com", "company_name": "Acme"})
    assert res.status_code == 201
    data = res.json()
    assert data["email"] == "alice@example.com"
    assert data["company_name"] == "Acme"
    assert data["status"] == "active"


def test_list_customers(client):
    client.post("/customers", json={"name": "Alice", "email": "alice@example.com"})
    client.post("/customers", json={"name": "Bob", "email": "bob@example.com"})
    res = client.get("/customers")
    assert res.status_code == 200
    assert len(res.json()) == 2


def test_get_customer(client):
    created = client.post("/customers", json={"name": "Alice", "email": "alice@example.com"}).json()
    res = client.get(f"/customers/{created['id']}")
    assert res.status_code == 200
    assert res.json()["id"] == created["id"]


def test_get_customer_not_found(client):
    res = client.get("/customers/999")
    assert res.status_code == 404


def test_br2_duplicate_email(client):
    """BR-2: Customer email must be unique."""
    client.post("/customers", json={"name": "Alice", "email": "alice@example.com"})
    res = client.post("/customers", json={"name": "Alice2", "email": "alice@example.com"})
    assert res.status_code == 409
