def test_sales_trends(client, sample_sales):
    response = client.get("/api/analytics/trends")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert data[0]["date"] == "2025-01-05"


def test_top_products(client, sample_sales):
    response = client.get("/api/analytics/top-products?limit=5")
    assert response.status_code == 200
    data = response.json()
    assert data[0]["product_name"] == "Laptop"
    assert data[0]["total_quantity"] == 3
    assert data[0]["total_revenue"] == 3000.0


def test_top_categories(client, sample_sales):
    response = client.get("/api/analytics/top-categories")
    assert response.status_code == 200
    data = response.json()
    assert data[0]["category"] == "Electronics"
    assert data[0]["total_revenue"] == 3000.0


def test_regional_sales(client, sample_sales):
    response = client.get("/api/analytics/regional")
    assert response.status_code == 200
    data = response.json()
    assert data[0]["region"] == "South"
    assert data[0]["total_revenue"] == 3000.0


def test_analytics_product_filter_uses_selected_dates(client, sample_sales):
    response = client.get("/api/analytics/top-products?start_date=2025-01-01&end_date=2025-01-31")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["product_name"] == "Laptop"
    assert data[0]["total_quantity"] == 3
