def test_revenue_summary(client, sample_sales):
    response = client.get("/api/revenue/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["total_revenue"] == 3500.0
    assert data["total_orders"] == 3
    assert data["average_order_value"] == round(3500 / 3, 2)


def test_daily_revenue_date_filter(client, sample_sales):
    response = client.get(
        "/api/revenue/daily",
        params={"start_date": "2025-01-01", "end_date": "2025-01-31"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert sum(row["revenue"] for row in data) == 3000.0


def test_monthly_revenue(client, sample_sales):
    response = client.get("/api/revenue/monthly", params={"year": 2025})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert [row["month"] for row in data] == [1, 2]


def test_yearly_revenue(client, sample_sales):
    response = client.get("/api/revenue/yearly")
    assert response.status_code == 200
    assert response.json() == [
        {"year": 2025, "revenue": 3500.0, "orders": 3}
    ]


def test_revenue_summary_respects_date_filter(client, sample_sales):
    response = client.get("/api/revenue/summary?start_date=2025-01-01&end_date=2025-01-31")
    assert response.status_code == 200
    data = response.json()
    assert data["total_revenue"] == 3000.0
    assert data["total_orders"] == 2


def test_revenue_summary_rejects_reversed_date_range(client, sample_sales):
    response = client.get("/api/revenue/summary?start_date=2025-02-01&end_date=2025-01-01")
    assert response.status_code == 422
