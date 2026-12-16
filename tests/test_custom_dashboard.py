def dashboard_payload(**overrides):
    payload = {
        "name": "Test Sales Dashboard",
        "user_key": "pytest-user",
        "layout": {
            "layout_type": "2-column",
            "widgets": ["revenue", "sales"],
            "description": "Automated test dashboard",
            "visibility": "private",
            "refresh_interval": 30,
        },
        "is_active": False,
    }
    payload.update(overrides)
    return payload


def test_create_and_list_custom_dashboard(client):
    create_response = client.post(
        "/api/custom-dashboards/",
        json=dashboard_payload(),
    )
    assert create_response.status_code == 201
    dashboard_id = create_response.json()["dashboard_id"]

    list_response = client.get(
        "/api/custom-dashboards/",
        params={"user_key": "pytest-user"},
    )
    assert list_response.status_code == 200
    dashboards = list_response.json()
    assert len(dashboards) == 1
    assert dashboards[0]["id"] == dashboard_id
    assert dashboards[0]["description"] == "Automated test dashboard"
    assert dashboards[0]["visibility"] == "private"
    assert dashboards[0]["refresh_interval"] == 30
    assert dashboards[0]["layout"]["widgets"] == ["revenue", "sales"]


def test_get_update_activate_and_delete_custom_dashboard(client):
    create_response = client.post(
        "/api/custom-dashboards/",
        json=dashboard_payload(),
    )
    dashboard_id = create_response.json()["dashboard_id"]

    get_response = client.get(f"/api/custom-dashboards/{dashboard_id}")
    assert get_response.status_code == 200
    assert get_response.json()["name"] == "Test Sales Dashboard"

    update_response = client.put(
        f"/api/custom-dashboards/{dashboard_id}",
        json={"name": "Updated Test Dashboard"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Updated Test Dashboard"

    activate_response = client.post(
        f"/api/custom-dashboards/{dashboard_id}/activate",
        json={},
    )
    assert activate_response.status_code == 200

    delete_response = client.delete(
        f"/api/custom-dashboards/{dashboard_id}"
    )
    assert delete_response.status_code == 200
    assert client.get(
        f"/api/custom-dashboards/{dashboard_id}"
    ).status_code == 404


def test_custom_dashboard_missing_id(client):
    response = client.get("/api/custom-dashboards/999999")
    assert response.status_code == 404


def test_active_dashboard_is_unique_per_user(client):
    first = client.post(
        "/api/custom-dashboards/",
        json=dashboard_payload(name="First", is_active=True),
    )
    second = client.post(
        "/api/custom-dashboards/",
        json=dashboard_payload(name="Second", is_active=True),
    )
    assert first.status_code == 201
    assert second.status_code == 201

    dashboards = client.get(
        "/api/custom-dashboards/",
        params={"user_key": "pytest-user"},
    ).json()
    assert sum(1 for item in dashboards if item["is_active"]) == 1
