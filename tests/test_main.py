import pytest


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


@pytest.mark.parametrize(
    "url",
    [
        "/dashboard",
        "/sales-page",
        "/revenue-page",
        "/analytics-page",
        "/performance-page",
        "/forecast-page",
        "/reports-page",
        "/custom-dashboard-page",
        "/realtime-page",
    ],
)
def test_frontend_pages(client, url):
    response = client.get(url)
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "application": "Sales Analytics Dashboard",
    }


def test_application_info(client):
    response = client.get("/api/info")
    assert response.status_code == 200
    data = response.json()
    assert data["framework"] == "FastAPI"
    assert data["database"] == "MySQL"
    assert "Sales Management" in data["features"]


def test_docs_endpoint(client):
    response = client.get("/docs")
    assert response.status_code == 200


def test_openapi_endpoint(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    assert response.json()["info"]["title"] == "Sales Analytics Dashboard"
