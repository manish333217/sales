from datetime import date, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from sklearn.linear_model import LinearRegression
import numpy as np

from app.database import get_db
from app.models import Sale, SalesForecast

router = APIRouter(
    prefix="/api/forecast",
    tags=["Sales Forecasting"],
)


# HISTORICAL SALES DATA
@router.get("/history")
def historical_sales(
    db: Session = Depends(get_db),
):
    results = (
        db.query(
            func.date(Sale.sale_date).label("sale_date"),
            func.sum(Sale.total_amount).label("total_sales"),
        )
        .group_by(func.date(Sale.sale_date))
        .order_by(func.date(Sale.sale_date))
        .all()
    )

    return [
        {
            "date": str(row.sale_date),
            "total_sales": float(row.total_sales),
        }
        for row in results
    ]
# MACHINE LEARNING SALES FORECAST
@router.get("/predict")
def predict_sales(
    days: int = Query(30, ge=1, le=90),
    db: Session = Depends(get_db),
):
    results = (
        db.query(
            func.date(Sale.sale_date).label("sale_date"),
            func.sum(Sale.total_amount).label("total_sales"),
        )
        .group_by(func.date(Sale.sale_date))
        .order_by(func.date(Sale.sale_date))
        .all()
    )

    if len(results) < 2:
        raise HTTPException(
            status_code=400,
            detail="At least two days of historical sales are required.",
        )

    # SQL dialects may return DATE values as either date objects or strings.
    # Normalize them so forecasting works consistently with MySQL and SQLite.
    dates = [
        row.sale_date
        if isinstance(row.sale_date, date)
        else date.fromisoformat(str(row.sale_date))
        for row in results
    ]
    sales = np.array(
        [float(row.total_sales) for row in results]
    )

    # Train using actual calendar-day numbers
    X = np.array(
        [day.toordinal() for day in dates]
    ).reshape(-1, 1)

    model = LinearRegression()
    model.fit(X, sales)

    # Estimate prediction interval from historical residuals
    residuals = sales - model.predict(X)
    error_range = float(np.std(residuals))

    last_date = dates[-1]
    future_dates = [
        last_date + timedelta(days=i)
        for i in range(1, days + 1)
    ]

    future_X = np.array(
        [day.toordinal() for day in future_dates]
    ).reshape(-1, 1)

    predictions = np.maximum(model.predict(future_X), 0)

    return [
        {
            "forecast_date": forecast_date.isoformat(),
            "predicted_sales": round(float(prediction), 2),
            "confidence_lower": round(
                max(0, float(prediction) - 1.96 * error_range), 2
            ),
            "confidence_upper": round(
                float(prediction) + 1.96 * error_range, 2
            ),
            "model_used": "Linear Regression",
        }
        for forecast_date, prediction in zip(
            future_dates, predictions
        )
    ]
# SAVE MACHINE LEARNING FORECASTS
@router.post("/save")
def save_forecasts(
    days: int = Query(30, ge=1, le=90),
    db: Session = Depends(get_db),
):
    predictions = predict_sales(days=days, db=db)

    saved_count = 0

    try:
        for item in predictions:
            forecast_date = date.fromisoformat(
                item["forecast_date"]
            )

            existing = (
                db.query(SalesForecast)
                .filter(
                    SalesForecast.forecast_date == forecast_date,
                    SalesForecast.model_used == "Linear Regression",
                )
                .first()
            )

            if existing:
                existing.predicted_sales = item["predicted_sales"]
                existing.confidence_lower = item["confidence_lower"]
                existing.confidence_upper = item["confidence_upper"]
            else:
                forecast = SalesForecast(
                    forecast_date=forecast_date,
                    predicted_sales=item["predicted_sales"],
                    confidence_lower=item["confidence_lower"],
                    confidence_upper=item["confidence_upper"],
                    actual_sales=0,
                    model_used="Linear Regression",
                )
                db.add(forecast)

            saved_count += 1

        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "message": "Forecasts saved successfully",
        "saved_records": saved_count,
    }


# GET SAVED FORECASTS
@router.get("/saved")
def get_saved_forecasts(
    limit: int = Query(90, ge=1, le=365),
    db: Session = Depends(get_db),
):
    forecasts = (
        db.query(SalesForecast)
        .order_by(SalesForecast.forecast_date.desc())
        .limit(limit)
        .all()
    )

    return [
        {
            "id": item.id,
            "forecast_date": item.forecast_date.isoformat(),
            "predicted_sales": float(item.predicted_sales),
            "confidence_lower": item.confidence_lower,
            "confidence_upper": item.confidence_upper,
            "actual_sales": float(item.actual_sales or 0),
            "model_used": item.model_used,
        }
        for item in forecasts
    ]