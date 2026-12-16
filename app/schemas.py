from datetime import date, datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


# ==========================================
# COMMON ORM RESPONSE CONFIGURATION
# ==========================================

class ORMBaseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ==========================================
# SALES SCHEMAS
# ==========================================

class SaleBase(BaseModel):
    product_name: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=100)

    quantity: int = Field(gt=0)
    price: float = Field(ge=0)

    salesperson_id: Optional[int] = Field(default=None, gt=0)
    customer_id: Optional[int] = Field(default=None, gt=0)

    sale_date: Optional[datetime] = None
    region: Optional[str] = Field(default=None, max_length=50)
    payment_method: Optional[str] = Field(default=None, max_length=50)


class SaleCreate(SaleBase):
    pass


class SaleUpdate(BaseModel):
    product_name: Optional[str] = Field(
        default=None, min_length=1, max_length=200
    )
    category: Optional[str] = Field(
        default=None, min_length=1, max_length=100
    )

    quantity: Optional[int] = Field(default=None, gt=0)
    price: Optional[float] = Field(default=None, ge=0)

    salesperson_id: Optional[int] = Field(default=None, gt=0)
    customer_id: Optional[int] = Field(default=None, gt=0)

    sale_date: Optional[datetime] = None
    region: Optional[str] = Field(default=None, max_length=50)
    payment_method: Optional[str] = Field(default=None, max_length=50)


class SaleResponse(ORMBaseModel):
    id: int

    product_name: str
    category: str

    quantity: int
    price: float
    total_amount: float

    salesperson_id: Optional[int] = None
    customer_id: Optional[int] = None

    sale_date: Optional[datetime] = None
    region: Optional[str] = None
    payment_method: Optional[str] = None

    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


# ==========================================
# SALESPERSON SCHEMAS
# ==========================================

class SalespersonBase(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=120)

    phone: Optional[str] = Field(default=None, max_length=20)
    hire_date: Optional[date] = None

    target: float = Field(default=0, ge=0)

    team: Optional[str] = Field(default=None, max_length=50)
    region: Optional[str] = Field(default=None, max_length=50)

    is_active: bool = True


class SalespersonCreate(SalespersonBase):
    pass


class SalespersonUpdate(BaseModel):
    name: Optional[str] = Field(
        default=None, min_length=2, max_length=100
    )
    email: Optional[str] = Field(
        default=None, min_length=5, max_length=120
    )

    phone: Optional[str] = Field(default=None, max_length=20)
    hire_date: Optional[date] = None

    target: Optional[float] = Field(default=None, ge=0)

    team: Optional[str] = Field(default=None, max_length=50)
    region: Optional[str] = Field(default=None, max_length=50)

    is_active: Optional[bool] = None


class SalespersonResponse(ORMBaseModel):
    id: int

    name: str
    email: str

    phone: Optional[str] = None
    hire_date: Optional[date] = None

    target: float

    team: Optional[str] = None
    region: Optional[str] = None

    is_active: bool
    created_at: Optional[datetime] = None


# ==========================================
# CUSTOMER SCHEMAS
# ==========================================

class CustomerBase(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=120)

    phone: Optional[str] = Field(default=None, max_length=20)

    company: Optional[str] = Field(default=None, max_length=200)
    industry: Optional[str] = Field(default=None, max_length=100)

    city: Optional[str] = Field(default=None, max_length=50)
    state: Optional[str] = Field(default=None, max_length=50)
    country: Optional[str] = Field(default=None, max_length=50)


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    name: Optional[str] = Field(
        default=None, min_length=2, max_length=100
    )
    email: Optional[str] = Field(
        default=None, min_length=5, max_length=120
    )

    phone: Optional[str] = Field(default=None, max_length=20)

    company: Optional[str] = Field(default=None, max_length=200)
    industry: Optional[str] = Field(default=None, max_length=100)

    city: Optional[str] = Field(default=None, max_length=50)
    state: Optional[str] = Field(default=None, max_length=50)
    country: Optional[str] = Field(default=None, max_length=50)


class CustomerResponse(ORMBaseModel):
    id: int

    name: str
    email: str

    phone: Optional[str] = None

    company: Optional[str] = None
    industry: Optional[str] = None

    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None

    created_at: Optional[datetime] = None


# ==========================================
# SALES TARGET SCHEMAS
# ==========================================

class SalesTargetBase(BaseModel):
    salesperson_id: int = Field(gt=0)

    month: int = Field(ge=1, le=12)
    year: int = Field(ge=2000, le=2100)

    target_amount: float = Field(ge=0)
    achieved_amount: float = Field(default=0, ge=0)


class SalesTargetCreate(SalesTargetBase):
    pass


class SalesTargetUpdate(BaseModel):
    salesperson_id: Optional[int] = Field(default=None, gt=0)

    month: Optional[int] = Field(default=None, ge=1, le=12)
    year: Optional[int] = Field(default=None, ge=2000, le=2100)

    target_amount: Optional[float] = Field(default=None, ge=0)
    achieved_amount: Optional[float] = Field(default=None, ge=0)


class SalesTargetResponse(ORMBaseModel):
    id: int

    salesperson_id: Optional[int] = None

    month: Optional[int] = None
    year: Optional[int] = None

    target_amount: float
    achieved_amount: float

    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


# ==========================================
# DAILY SALES SUMMARY SCHEMAS
# ==========================================

class DailySalesSummaryResponse(ORMBaseModel):
    id: int

    date: date

    total_sales: float
    total_orders: int

    average_order_value: float

    top_product: Optional[str] = None
    top_category: Optional[str] = None

    created_at: Optional[datetime] = None


# ==========================================
# SALES FORECAST SCHEMAS
# ==========================================

class SalesForecastCreate(BaseModel):
    forecast_date: date

    predicted_sales: float = Field(ge=0)

    confidence_lower: Optional[float] = None
    confidence_upper: Optional[float] = None

    actual_sales: float = Field(default=0, ge=0)

    model_used: Optional[str] = Field(
        default=None, max_length=100
    )


class SalesForecastResponse(ORMBaseModel):
    id: int

    forecast_date: date

    predicted_sales: float

    confidence_lower: Optional[float] = None
    confidence_upper: Optional[float] = None

    actual_sales: float

    model_used: Optional[str] = None

    created_at: Optional[datetime] = None


# ==========================================
# CUSTOM DASHBOARD SCHEMAS
# ==========================================

class DashboardLayoutBase(BaseModel):
    user_key: str = Field(default="default", max_length=100)

    name: str = Field(min_length=2, max_length=150)

    description: Optional[str] = None

    layout: Dict[str, Any] = Field(default_factory=dict)

    visibility: str = Field(default="private", max_length=30)

    refresh_interval: int = Field(default=30, ge=5, le=3600)


class DashboardLayoutCreate(DashboardLayoutBase):
    pass


class DashboardLayoutUpdate(BaseModel):
    name: Optional[str] = Field(
        default=None, min_length=2, max_length=150
    )

    description: Optional[str] = None

    layout: Optional[Dict[str, Any]] = None

    visibility: Optional[str] = Field(
        default=None, max_length=30
    )

    refresh_interval: Optional[int] = Field(
        default=None, ge=5, le=3600
    )


class DashboardLayoutResponse(ORMBaseModel):
    id: int

    user_key: str

    name: str
    description: Optional[str] = None

    layout: Dict[str, Any]

    visibility: str
    refresh_interval: int

    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


# ==========================================
# CUSTOM DASHBOARD COMPATIBILITY ALIASES
# ==========================================

CustomDashboardCreate = DashboardLayoutCreate
CustomDashboardUpdate = DashboardLayoutUpdate
CustomDashboardResponse = DashboardLayoutResponse


# ==========================================
# PAGINATION SCHEMA
# ==========================================

class PaginationResponse(BaseModel):
    total: int
    page: int = 1
    limit: int = 50
    pages: int = 0


# ==========================================
# API MESSAGE RESPONSE
# ==========================================

class MessageResponse(BaseModel):
    message: str
    status: str = "success"