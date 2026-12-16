from typing import Optional

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import DashboardLayout

router = APIRouter(
    prefix="/api/custom-dashboards",
    tags=["Custom Dashboards"],
)


# DASHBOARD CREATE SCHEMA
class DashboardCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    user_key: str = Field(default="default", max_length=100)
    layout: dict
    is_active: bool = False


# DASHBOARD UPDATE SCHEMA
class DashboardUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    layout: Optional[dict] = None
    is_active: Optional[bool] = None


def serialize_dashboard(dashboard: DashboardLayout) -> dict:
    """Return dashboard data plus builder settings stored in its JSON layout."""
    saved_layout = dashboard.layout if isinstance(dashboard.layout, dict) else {}

    return {
        "id": dashboard.id,
        "name": dashboard.name,
        "user_key": dashboard.user_key,
        "layout": dashboard.layout,
        "is_active": dashboard.is_active,
        "description": saved_layout.get("description", ""),
        "visibility": saved_layout.get("visibility", "private"),
        "refresh_interval": saved_layout.get("refresh_interval", 0),
        "created_at": dashboard.created_at,
    }


# CREATE CUSTOM DASHBOARD
@router.post("/", status_code=status.HTTP_201_CREATED)
def create_dashboard(
    dashboard: DashboardCreate,
    db: Session = Depends(get_db),
):
    if dashboard.is_active:
        db.query(DashboardLayout).filter(
            DashboardLayout.user_key == dashboard.user_key
        ).update(
            {"is_active": False},
            synchronize_session=False,
        )

    new_dashboard = DashboardLayout(
        name=dashboard.name,
        user_key=dashboard.user_key,
        layout=dashboard.layout,
        is_active=dashboard.is_active,
    )

    db.add(new_dashboard)
    db.commit()
    db.refresh(new_dashboard)

    return {
        "message": "Dashboard created successfully",
        "dashboard_id": new_dashboard.id,
        "name": new_dashboard.name,
        "user_key": new_dashboard.user_key,
    }
# GET ALL CUSTOM DASHBOARDS
@router.get("/")
def get_dashboards(
    user_key: str = "default",
    db: Session = Depends(get_db),
):
    dashboards = (
        db.query(DashboardLayout)
        .filter(DashboardLayout.user_key == user_key)
        .order_by(DashboardLayout.created_at.desc())
        .all()
    )

    return [serialize_dashboard(item) for item in dashboards]


# GET CUSTOM DASHBOARD BY ID
@router.get("/{dashboard_id}")
def get_dashboard(
    dashboard_id: int,
    db: Session = Depends(get_db),
):
    dashboard = (
        db.query(DashboardLayout)
        .filter(DashboardLayout.id == dashboard_id)
        .first()
    )

    if not dashboard:
        raise HTTPException(
            status_code=404,
            detail="Dashboard not found",
        )

    return serialize_dashboard(dashboard)
# UPDATE CUSTOM DASHBOARD
@router.put("/{dashboard_id}")
def update_dashboard(
    dashboard_id: int,
    dashboard_data: DashboardUpdate,
    db: Session = Depends(get_db),
):
    dashboard = (
        db.query(DashboardLayout)
        .filter(DashboardLayout.id == dashboard_id)
        .first()
    )

    if not dashboard:
        raise HTTPException(
            status_code=404,
            detail="Dashboard not found",
        )

    update_data = dashboard_data.model_dump(exclude_unset=True)

    if update_data.get("is_active") is True:
        db.query(DashboardLayout).filter(
            DashboardLayout.user_key == dashboard.user_key,
            DashboardLayout.id != dashboard_id,
        ).update(
            {"is_active": False},
            synchronize_session=False,
        )

    for key, value in update_data.items():
        setattr(dashboard, key, value)

    db.commit()
    db.refresh(dashboard)

    return {
        "message": "Dashboard updated successfully",
        "dashboard_id": dashboard.id,
        "name": dashboard.name,
        "is_active": dashboard.is_active,
    }


# ACTIVATE CUSTOM DASHBOARD
@router.post("/{dashboard_id}/activate")
def activate_dashboard(
    dashboard_id: int,
    db: Session = Depends(get_db),
):
    dashboard = (
        db.query(DashboardLayout)
        .filter(DashboardLayout.id == dashboard_id)
        .first()
    )

    if not dashboard:
        raise HTTPException(
            status_code=404,
            detail="Dashboard not found",
        )

    db.query(DashboardLayout).filter(
        DashboardLayout.user_key == dashboard.user_key
    ).update(
        {"is_active": False},
        synchronize_session=False,
    )

    dashboard.is_active = True

    db.commit()

    return {
        "message": "Dashboard activated successfully",
        "dashboard_id": dashboard.id,
        "name": dashboard.name,
    }


# DELETE CUSTOM DASHBOARD
@router.delete("/{dashboard_id}")
def delete_dashboard(
    dashboard_id: int,
    db: Session = Depends(get_db),
):
    dashboard = (
        db.query(DashboardLayout)
        .filter(DashboardLayout.id == dashboard_id)
        .first()
    )

    if not dashboard:
        raise HTTPException(
            status_code=404,
            detail="Dashboard not found",
        )

    db.delete(dashboard)
    db.commit()

    return {
        "message": "Dashboard deleted successfully",
        "dashboard_id": dashboard_id,
    }