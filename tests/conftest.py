"""Shared pytest fixtures for isolated SQLite-backed API tests.

The tests never connect to the configured MySQL database. Environment defaults
are set before app.database is imported, and FastAPI's get_db dependency is
overridden with a fresh in-memory SQLite database for each test.
"""

import os
from datetime import datetime

# app.database requires these settings while importing the application.
# They are dummy values used only to construct an unused MySQL engine.
os.environ.setdefault("DB_HOST", "127.0.0.1")
os.environ.setdefault("DB_PORT", "3306")
os.environ.setdefault("DB_USER", "pytest")
os.environ.setdefault("DB_PASSWORD", "pytest")
os.environ.setdefault("DB_NAME", "sales_analytics_test")
os.environ["DATABASE_URL"] = "sqlite://"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models  # Ensures all model tables are registered.
from app.database import Base, get_db
from app.main import app


@pytest.fixture
def test_engine():
    """Create a new in-memory SQLite database for one test."""

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def add_mysql_date_helpers(dbapi_connection, _connection_record):
        def date_component(value, component):
            if value is None:
                return None
            parsed = datetime.fromisoformat(str(value))
            return getattr(parsed, component)

        dbapi_connection.create_function(
            "year", 1, lambda value: date_component(value, "year")
        )
        dbapi_connection.create_function(
            "month", 1, lambda value: date_component(value, "month")
        )

    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def db_session(test_engine):
    """Provide a SQLAlchemy session connected to the test database."""

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
        expire_on_commit=False,
    )
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(test_engine):
    """Provide a TestClient whose database dependency uses SQLite."""

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
        expire_on_commit=False,
    )

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def sample_sales(db_session):
    """Create deterministic sales data for analytics/report tests."""

    salesperson = models.Salesperson(
        name="Alex Johnson",
        email="alex.johnson@example.test",
        phone="9000000001",
        target=5000,
        team="North Team",
        region="South",
        is_active=True,
    )
    db_session.add(salesperson)
    db_session.flush()

    sales = [
        models.Sale(
            product_name="Laptop",
            category="Electronics",
            quantity=2,
            price=1000.0,
            total_amount=2000.0,
            salesperson_id=salesperson.id,
            sale_date=datetime(2025, 1, 5, 10, 0),
            region="South",
            payment_method="UPI",
        ),
        models.Sale(
            product_name="Laptop",
            category="Electronics",
            quantity=1,
            price=1000.0,
            total_amount=1000.0,
            salesperson_id=salesperson.id,
            sale_date=datetime(2025, 1, 6, 11, 0),
            region="South",
            payment_method="Card",
        ),
        models.Sale(
            product_name="Office Chair",
            category="Furniture",
            quantity=1,
            price=500.0,
            total_amount=500.0,
            salesperson_id=salesperson.id,
            sale_date=datetime(2025, 2, 3, 12, 0),
            region="North",
            payment_method="Cash",
        ),
    ]

    db_session.add_all(sales)
    db_session.commit()

    for sale in sales:
        db_session.refresh(sale)

    return {"salesperson": salesperson, "sales": sales}
