from datetime import date, datetime, time, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Sale

router = APIRouter(prefix="/api/analytics", tags=["Sales Analytics"])


def filtered_sales_query(db: Session, start_date: Optional[date], end_date: Optional[date]):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(status_code=422, detail="start_date must be on or before end_date.")
    query = db.query(Sale)
    if start_date:
        query = query.filter(Sale.sale_date >= datetime.combine(start_date, time.min))
    if end_date:
        query = query.filter(Sale.sale_date < datetime.combine(end_date + timedelta(days=1), time.min))
    return query


@router.get("/trends")
def sales_trends(start_date: Optional[date] = None, end_date: Optional[date] = None, db: Session = Depends(get_db)):
    query = db.query(
        func.date(Sale.sale_date).label("date"),
        func.sum(Sale.total_amount).label("revenue"),
        func.count(Sale.id).label("total_orders"),
    )
    if start_date and end_date and start_date > end_date:
        raise HTTPException(status_code=422, detail="start_date must be on or before end_date.")
    if start_date:
        query = query.filter(Sale.sale_date >= datetime.combine(start_date, time.min))
    if end_date:
        query = query.filter(Sale.sale_date < datetime.combine(end_date + timedelta(days=1), time.min))
    rows = query.group_by(func.date(Sale.sale_date)).order_by(func.date(Sale.sale_date)).all()
    return [{"date": str(row.date), "revenue": float(row.revenue or 0), "total_orders": int(row.total_orders)} for row in rows]


@router.get("/top-products")
def top_products(limit: int = 10, start_date: Optional[date] = None, end_date: Optional[date] = None, db: Session = Depends(get_db)):
    if limit < 1 or limit > 100:
        raise HTTPException(status_code=422, detail="limit must be between 1 and 100.")
    query = filtered_sales_query(db, start_date, end_date)
    rows = query.with_entities(
        Sale.product_name,
        func.sum(Sale.quantity).label("total_quantity"),
        func.sum(Sale.total_amount).label("total_revenue"),
        func.count(Sale.id).label("total_orders"),
    ).group_by(Sale.product_name).order_by(func.sum(Sale.quantity).desc()).limit(limit).all()
    return [{"product_name": row.product_name, "total_quantity": int(row.total_quantity or 0), "total_revenue": float(row.total_revenue or 0), "total_orders": int(row.total_orders)} for row in rows]


@router.get("/top-categories")
def top_categories(limit: int = 10, start_date: Optional[date] = None, end_date: Optional[date] = None, db: Session = Depends(get_db)):
    if limit < 1 or limit > 100:
        raise HTTPException(status_code=422, detail="limit must be between 1 and 100.")
    query = filtered_sales_query(db, start_date, end_date)
    rows = query.with_entities(
        Sale.category,
        func.sum(Sale.quantity).label("total_quantity"),
        func.sum(Sale.total_amount).label("total_revenue"),
        func.count(Sale.id).label("total_orders"),
    ).group_by(Sale.category).order_by(func.sum(Sale.total_amount).desc()).limit(limit).all()
    return [{"category": row.category, "total_quantity": int(row.total_quantity or 0), "total_revenue": float(row.total_revenue or 0), "total_orders": int(row.total_orders)} for row in rows]


@router.get("/regional")
def regional_sales(start_date: Optional[date] = None, end_date: Optional[date] = None, db: Session = Depends(get_db)):
    query = filtered_sales_query(db, start_date, end_date)
    rows = query.with_entities(
        Sale.region,
        func.sum(Sale.total_amount).label("total_revenue"),
        func.sum(Sale.quantity).label("total_quantity"),
        func.count(Sale.id).label("total_orders"),
    ).group_by(Sale.region).order_by(func.sum(Sale.total_amount).desc()).all()
    return [{"region": row.region, "total_revenue": float(row.total_revenue or 0), "total_quantity": int(row.total_quantity or 0), "total_orders": int(row.total_orders)} for row in rows]
