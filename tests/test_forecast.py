def test_forecast_history(client, sample_sales):
    response = client.get("/api/forecast/history")
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_forecast_prediction(client, sample_sales):
    response = client.get("/api/forecast/predict?days=5")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 5
    assert all(item["predicted_sales"] >= 0 for item in data)
    assert data[0]["model_used"] == "Linear Regression"


def test_save_and_read_forecasts(client, sample_sales):
    save_response = client.post("/api/forecast/save?days=3")
    assert save_response.status_code == 200
    assert save_response.json()["saved_records"] == 3

    saved_response = client.get("/api/forecast/saved?limit=10")
    assert saved_response.status_code == 200
    assert len(saved_response.json()) == 3


def test_forecast_rejects_days_above_limit(client):
    response = client.get("/api/forecast/predict?days=91")
    assert response.status_code == 422
