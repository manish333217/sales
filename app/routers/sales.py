from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Sale, Salesperson, Customer
from app.schemas import SaleCreate, SaleUpdate, SaleResponse
from app.routers.realtime import manager as realtime_manager


# ==========================================
# SALES API ROUTER
# ==========================================

router = APIRouter(
    prefix="/api/sales",
    tags=["Sales Management"],
)


# ==========================================
# CREATE SALE
# ==========================================

@router.post(
    "/",
    response_model=SaleResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_sale(
    sale: SaleCreate,
    db: Session = Depends(get_db),
):
    sale_data = sale.model_dump()

    # Automatically calculate total amount
    sale_data["total_amount"] = round(
        sale.quantity * sale.price, 2
    )

    new_sale = Sale(**sale_data)

    try:
        db.add(new_sale)
        db.commit()
        db.refresh(new_sale)

        # Push the committed sale to every connected real-time dashboard client.
        await realtime_manager.broadcast({
            "type": "sale_created",
            "message": "A new sale was recorded",
            "data": {
                "id": new_sale.id,
                "product_name": new_sale.product_name,
                "category": new_sale.category,
                "quantity": new_sale.quantity,
                "price": new_sale.price,
                "total_amount": new_sale.total_amount,
                "sale_date": new_sale.sale_date.isoformat() if new_sale.sale_date else None,
                "region": new_sale.region,
                "payment_method": new_sale.payment_method,
                "salesperson_id": new_sale.salesperson_id,
                "customer_id": new_sale.customer_id,
            },
        })

        return new_sale

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid salesperson or customer ID, or database constraint violation.",
        )


# ==========================================
# GET ALL SALES
# ==========================================

@router.get(
    "/",
    response_model=List[SaleResponse],
)
def get_all_sales(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    if skip < 0:
        raise HTTPException(
            status_code=400,
            detail="Skip cannot be negative.",
        )

    if limit < 1 or limit > 500:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 500.",
        )

    return (
        db.query(Sale)
        .order_by(Sale.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )



@router.get("/options")
def get_sale_form_options(db: Session = Depends(get_db)):
    """Return existing database values for Add/Edit Sale dropdowns."""
    products = [r[0] for r in db.query(Sale.product_name).distinct().order_by(Sale.product_name).all() if r[0]]
    categories = [r[0] for r in db.query(Sale.category).distinct().order_by(Sale.category).all() if r[0]]
    regions = [r[0] for r in db.query(Sale.region).distinct().order_by(Sale.region).all() if r[0]]
    payment_methods = [r[0] for r in db.query(Sale.payment_method).distinct().order_by(Sale.payment_method).all() if r[0]]
    salespeople = db.query(Salesperson).order_by(Salesperson.id).all()
    customers = db.query(Customer).order_by(Customer.id).all()
    return {"products": products, "categories": categories, "regions": regions, "payment_methods": payment_methods, "salespeople": [{"id": x.id, "name": x.name} for x in salespeople], "customers": [{"id": x.id, "name": x.name} for x in customers]}

# ==========================================
# GET SALE BY ID
# ==========================================

@router.get(
    "/{sale_id}",
    response_model=SaleResponse,
)
def get_sale(
    sale_id: int,
    db: Session = Depends(get_db),
):
    sale = db.query(Sale).filter(
        Sale.id == sale_id
    ).first()

    if sale is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sale not found.",
        )

    return sale


# ==========================================
# UPDATE SALE
# ==========================================

@router.put(
    "/{sale_id}",
    response_model=SaleResponse,
)
def update_sale(
    sale_id: int,
    sale_update: SaleUpdate,
    db: Session = Depends(get_db),
):
    existing_sale = db.query(Sale).filter(
        Sale.id == sale_id
    ).first()

    if existing_sale is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sale not found.",
        )

    update_data = sale_update.model_dump(
        exclude_unset=True
    )

    # Prevent null values for required database columns
    required_fields = {
        "product_name",
        "category",
        "quantity",
        "price",
    }

    for field in required_fields:
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null.",
            )

    # Update provided fields
    for field, value in update_data.items():
        setattr(existing_sale, field, value)

    # Recalculate amount using updated values
    existing_sale.total_amount = round(
        existing_sale.quantity * existing_sale.price,
        2,
    )

    try:
        db.commit()
        db.refresh(existing_sale)

        return existing_sale

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Database constraint violation while updating sale.",
        )


# ==========================================
# DELETE SALE
# ==========================================

@router.delete(
    "/{sale_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_sale(
    sale_id: int,
    db: Session = Depends(get_db),
):
    sale = db.query(Sale).filter(
        Sale.id == sale_id
    ).first()

    if sale is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sale not found.",
        )

    db.delete(sale)
    db.commit()

    return None