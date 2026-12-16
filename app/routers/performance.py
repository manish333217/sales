from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import and_, func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Sale, Salesperson, SalesTarget

router = APIRouter(prefix="/api/performance", tags=["Team Performance"])


def validate_period(month: Optional[int], year: Optional[int]):
    if month is not None and not 1 <= month <= 12:
        raise HTTPException(status_code=422, detail="month must be between 1 and 12.")
    if year is not None and not 2000 <= year <= 2100:
        raise HTTPException(status_code=422, detail="year must be between 2000 and 2100.")


def sale_date_join_filters(month: Optional[int], year: Optional[int]):
    filters = []
    if month is not None:
        filters.append(func.month(Sale.sale_date) == month)
    if year is not None:
        filters.append(func.year(Sale.sale_date) == year)
    return filters


@router.get("/individual")
def individual_performance(month: Optional[int] = None, year: Optional[int] = None, db: Session = Depends(get_db)):
    validate_period(month, year)
    join_condition = [Salesperson.id == Sale.salesperson_id, *sale_date_join_filters(month, year)]
    rows = (
        db.query(
            Salesperson.id, Salesperson.name, Salesperson.team, Salesperson.region, Salesperson.target,
            func.coalesce(func.sum(Sale.total_amount), 0).label("total_sales"),
            func.count(Sale.id).label("total_orders"),
        )
        .outerjoin(Sale, and_(*join_condition))
        .filter(Salesperson.is_active.is_(True))
        .group_by(Salesperson.id, Salesperson.name, Salesperson.team, Salesperson.region, Salesperson.target)
        .order_by(func.sum(Sale.total_amount).desc())
        .all()
    )
    output = []
    for row in rows:
        target_query = db.query(func.coalesce(func.sum(SalesTarget.target_amount), 0)).filter(SalesTarget.salesperson_id == row.id)
        if month is not None:
            target_query = target_query.filter(SalesTarget.month == month)
        if year is not None:
            target_query = target_query.filter(SalesTarget.year == year)
        target_total = float(target_query.scalar() or 0)
        # Older databases may have no monthly target rows; use the salesperson's configured target.
        if target_total <= 0:
            target_total = float(row.target or 0)
        sales_total = float(row.total_sales or 0)
        output.append({
            "salesperson_id": row.id, "name": row.name, "team": row.team, "region": row.region,
            "target": target_total, "total_sales": sales_total, "total_orders": int(row.total_orders),
            "target_achievement": round((sales_total / target_total * 100) if target_total > 0 else 0, 2),
        })
    return output


@router.get("/teams")
def team_performance(month: Optional[int] = None, year: Optional[int] = None, db: Session = Depends(get_db)):
    validate_period(month, year)
    people = individual_performance(month=month, year=year, db=db)
    teams = {}
    for person in people:
        key = person["team"] or "Unassigned"
        team = teams.setdefault(key, {"team": person["team"], "team_members": 0, "total_sales": 0.0, "total_orders": 0, "total_target": 0.0})
        team["team_members"] += 1
        team["total_sales"] += person["total_sales"]
        team["total_orders"] += person["total_orders"]
        team["total_target"] += person["target"]
    result = list(teams.values())
    for team in result:
        team["target_achievement"] = round((team["total_sales"] / team["total_target"] * 100) if team["total_target"] > 0 else 0, 2)
    return sorted(result, key=lambda item: item["total_sales"], reverse=True)


@router.get("/targets")
def target_achievement(month: Optional[int] = None, year: Optional[int] = None, db: Session = Depends(get_db)):
    validate_period(month, year)
    query = db.query(
        SalesTarget.id, SalesTarget.salesperson_id, Salesperson.name, Salesperson.team,
        SalesTarget.month, SalesTarget.year, SalesTarget.target_amount,
    ).join(Salesperson, SalesTarget.salesperson_id == Salesperson.id)
    if month is not None:
        query = query.filter(SalesTarget.month == month)
    if year is not None:
        query = query.filter(SalesTarget.year == year)
    rows = query.order_by(SalesTarget.year.desc(), SalesTarget.month.desc()).all()
    output = []
    for row in rows:
        achieved = float(db.query(func.coalesce(func.sum(Sale.total_amount), 0)).filter(
            Sale.salesperson_id == row.salesperson_id,
            func.month(Sale.sale_date) == row.month,
            func.year(Sale.sale_date) == row.year,
        ).scalar() or 0)
        target = float(row.target_amount or 0)
        output.append({
            "target_id": row.id, "salesperson": row.name, "team": row.team,
            "month": row.month, "year": row.year, "target_amount": target,
            "achieved_amount": achieved,
            "achievement_percentage": round((achieved / target * 100) if target > 0 else 0, 2),
            "remaining_amount": max(0, target - achieved),
        })
    return output
