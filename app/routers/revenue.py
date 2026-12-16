from datetime import date, datetime, time, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Sale

router = APIRouter(prefix="/api/revenue", tags=["Revenue Dashboard"])


def apply_date_range(query, start_date: Optional[date], end_date: Optional[date]):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(status_code=422, detail="start_date must be on or before end_date.")
    if start_date:
        query = query.filter(Sale.sale_date >= datetime.combine(start_date, time.min))
    if end_date:
        query = query.filter(Sale.sale_date < datetime.combine(end_date + timedelta(days=1), time.min))
    return query


@router.get("/summary")
def revenue_summary(start_date: Optional[date] = None, end_date: Optional[date] = None, db: Session = Depends(get_db)):
    query = db.query(
        func.coalesce(func.sum(Sale.total_amount), 0).label("total_revenue"),
        func.count(Sale.id).label("total_orders"),
        func.coalesce(func.avg(Sale.total_amount), 0).label("average_order_value"),
    )
    result = apply_date_range(query, start_date, end_date).first()
    return {"total_revenue": float(result.total_revenue or 0), "total_orders": int(result.total_orders), "average_order_value": round(float(result.average_order_value or 0), 2)}


@router.get("/daily")
def daily_revenue(start_date: Optional[date] = None, end_date: Optional[date] = None, db: Session = Depends(get_db)):
    query = db.query(
        func.date(Sale.sale_date).label("date"),
        func.sum(Sale.total_amount).label("revenue"),
        func.count(Sale.id).label("orders"),
    )
    rows = apply_date_range(query, start_date, end_date).group_by(func.date(Sale.sale_date)).order_by(func.date(Sale.sale_date)).all()
    return [{"date": str(row.date), "revenue": float(row.revenue or 0), "orders": int(row.orders)} for row in rows]


@router.get("/monthly")
def monthly_revenue(year: Optional[int] = None, start_date: Optional[date] = None, end_date: Optional[date] = None, db: Session = Depends(get_db)):
    query = db.query(
        func.year(Sale.sale_date).label("year"),
        func.month(Sale.sale_date).label("month"),
        func.sum(Sale.total_amount).label("revenue"),
        func.count(Sale.id).label("orders"),
    )
    if year is not None:
        query = query.filter(func.year(Sale.sale_date) == year)
    rows = apply_date_range(query, start_date, end_date).group_by(func.year(Sale.sale_date), func.month(Sale.sale_date)).order_by(func.year(Sale.sale_date), func.month(Sale.sale_date)).all()
    return [{"year": int(row.year), "month": int(row.month), "revenue": float(row.revenue or 0), "orders": int(row.orders)} for row in rows]


@router.get("/yearly")
def yearly_revenue(start_date: Optional[date] = None, end_date: Optional[date] = None, db: Session = Depends(get_db)):
    query = db.query(
        func.year(Sale.sale_date).label("year"),
        func.sum(Sale.total_amount).label("revenue"),
        func.count(Sale.id).label("orders"),
    )
    rows = apply_date_range(query, start_date, end_date).group_by(func.year(Sale.sale_date)).order_by(func.year(Sale.sale_date)).all()
    return [{"year": int(row.year), "revenue": float(row.revenue or 0), "orders": int(row.orders)} for row in rows]
