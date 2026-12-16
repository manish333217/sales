from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    Date,
    ForeignKey,
    JSON,
)
from sqlalchemy.orm import relationship

from app.database import Base


# 1. Sales Model
class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String(200), nullable=False)
    category = Column(String(100), nullable=False)
    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    total_amount = Column(Float, nullable=False)

    salesperson_id = Column(Integer, ForeignKey("salespersons.id"))
    customer_id = Column(Integer, ForeignKey("customers.id"))

    sale_date = Column(DateTime, default=datetime.utcnow)
    region = Column(String(50))
    payment_method = Column(String(50))

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    salesperson = relationship("Salesperson", back_populates="sales")
    customer = relationship("Customer", back_populates="sales")


# 2. Salesperson Model
class Salesperson(Base):
    __tablename__ = "salespersons"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    phone = Column(String(20))
    hire_date = Column(Date)
    target = Column(Float, default=0)
    team = Column(String(50))
    region = Column(String(50))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    sales = relationship("Sale", back_populates="salesperson")
    targets = relationship("SalesTarget", back_populates="salesperson")


# 3. Customer Model
class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    phone = Column(String(20))
    company = Column(String(200))
    industry = Column(String(100))
    city = Column(String(50))
    state = Column(String(50))
    country = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

    sales = relationship("Sale", back_populates="customer")


# 4. Sales Target Model
class SalesTarget(Base):
    __tablename__ = "sales_targets"

    id = Column(Integer, primary_key=True, index=True)
    salesperson_id = Column(Integer, ForeignKey("salespersons.id"))

    month = Column(Integer)
    year = Column(Integer)

    target_amount = Column(Float, nullable=False)
    achieved_amount = Column(Float, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    salesperson = relationship("Salesperson", back_populates="targets")


# 5. Daily Sales Summary Model
class DailySalesSummary(Base):
    __tablename__ = "daily_sales_summary"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, unique=True, nullable=False)

    total_sales = Column(Float, default=0)
    total_orders = Column(Integer, default=0)
    average_order_value = Column(Float, default=0)

    top_product = Column(String(200))
    top_category = Column(String(100))

    created_at = Column(DateTime, default=datetime.utcnow)


# 6. Sales Forecast Model
class SalesForecast(Base):
    __tablename__ = "sales_forecasts"

    id = Column(Integer, primary_key=True, index=True)
    forecast_date = Column(Date, nullable=False)

    predicted_sales = Column(Float, nullable=False)
    confidence_lower = Column(Float)
    confidence_upper = Column(Float)
    actual_sales = Column(Float, default=0)

    model_used = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)

# 7. Custom Dashboard Layout Model
class DashboardLayout(Base):
    __tablename__ = "dashboard_layouts"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)

    user_key = Column(
        String(100),
        nullable=False,
        default="default",
        index=True,
    )

    layout = Column(JSON, nullable=False)

    is_active = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )