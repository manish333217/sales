from app.models import SalesTarget


def test_individual_performance(client, sample_sales):
    response = client.get("/api/performance/individual")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Alex Johnson"
    assert data[0]["total_sales"] == 3500.0
    assert data[0]["total_orders"] == 3


def test_team_performance(client, sample_sales):
    response = client.get("/api/performance/teams")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["team"] == "North Team"
    assert data[0]["total_sales"] == 3500.0


def test_target_achievement(client, db_session, sample_sales):
    salesperson = sample_sales["salesperson"]
    db_session.add(
        SalesTarget(
            salesperson_id=salesperson.id,
            month=1,
            year=2025,
            target_amount=4000,
            achieved_amount=3000,
        )
    )
    db_session.commit()

    response = client.get("/api/performance/targets")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["achievement_percentage"] == 75.0
    assert data[0]["remaining_amount"] == 1000.0


def test_performance_filter_uses_selected_month_and_year(client, db_session, sample_sales):
    db_session.add(SalesTarget(
        salesperson_id=sample_sales["salesperson"].id,
        month=1,
        year=2025,
        target_amount=4000,
        achieved_amount=0,
    ))
    db_session.commit()
    response = client.get("/api/performance/individual?month=1&year=2025")
    assert response.status_code == 200
    data = response.json()
    assert data[0]["total_sales"] == 3000.0
    assert data[0]["target"] == 4000.0
    assert data[0]["target_achievement"] == 75.0


def test_target_achievement_uses_actual_sales_for_target_month(client, db_session, sample_sales):
    db_session.add(SalesTarget(
        salesperson_id=sample_sales["salesperson"].id,
        month=1,
        year=2025,
        target_amount=4000,
        achieved_amount=0,
    ))
    db_session.commit()
    response = client.get("/api/performance/targets?month=1&year=2025")
    assert response.status_code == 200
    assert response.json()[0]["achieved_amount"] == 3000.0
