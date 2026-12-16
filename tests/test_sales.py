def sale_payload(**overrides):
    payload = {
        "product_name": "Test Laptop",
        "category": "Electronics",
        "quantity": 2,
        "price": 1250.50,
        "region": "South",
        "payment_method": "UPI",
    }
    payload.update(overrides)
    return payload


def test_create_sale_calculates_total(client):
    response = client.post("/api/sales/", json=sale_payload())
    assert response.status_code == 201
    data = response.json()
    assert data["product_name"] == "Test Laptop"
    assert data["total_amount"] == 2501.0
    assert data["id"] > 0


def test_get_all_sales(client, sample_sales):
    response = client.get("/api/sales/")
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_get_sale_by_id(client, sample_sales):
    sale_id = sample_sales["sales"][0].id
    response = client.get(f"/api/sales/{sale_id}")
    assert response.status_code == 200
    assert response.json()["product_name"] == "Laptop"


def test_update_sale_recalculates_total(client, sample_sales):
    sale_id = sample_sales["sales"][0].id
    response = client.put(
        f"/api/sales/{sale_id}",
        json={"quantity": 4, "price": 1500},
    )
    assert response.status_code == 200
    assert response.json()["quantity"] == 4
    assert response.json()["total_amount"] == 6000.0


def test_delete_sale(client, sample_sales):
    sale_id = sample_sales["sales"][0].id
    response = client.delete(f"/api/sales/{sale_id}")
    assert response.status_code == 204
    assert client.get(f"/api/sales/{sale_id}").status_code == 404


def test_get_missing_sale_returns_404(client):
    response = client.get("/api/sales/999999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Sale not found."


def test_create_sale_rejects_invalid_quantity(client):
    response = client.post(
        "/api/sales/",
        json=sale_payload(quantity=0),
    )
    assert response.status_code == 422


def test_sales_pagination_validation(client):
    assert client.get("/api/sales/?skip=-1").status_code == 400
    assert client.get("/api/sales/?limit=501").status_code == 400


def test_sale_form_options_come_from_existing_records(client, sample_sales):
    response = client.get("/api/sales/options")
    assert response.status_code == 200
    options = response.json()
    assert "Laptop" in options["products"]
    assert "Electronics" in options["categories"]
    assert options["salespeople"][0]["name"] == "Alex Johnson"


def test_created_sale_is_returned_in_sales_list(client, sample_sales):
    payload = sale_payload(sale_date="2025-03-01T10:15:00")
    created = client.post("/api/sales/", json=payload)
    assert created.status_code == 201
    sale_id = created.json()["id"]
    rows = client.get("/api/sales/?skip=0&limit=500").json()
    assert any(row["id"] == sale_id for row in rows)
