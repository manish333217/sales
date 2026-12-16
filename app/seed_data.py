import random
from datetime import date, datetime, timedelta
from collections import defaultdict, Counter

from app.database import SessionLocal
from app.models import (
    Sale,
    Salesperson,
    Customer,
    SalesTarget,
    DailySalesSummary,
    SalesForecast,
)

random.seed(42)

PRODUCTS = {
    "Electronics": ["Laptop", "Smartphone", "Tablet", "Headphones"],
    "Furniture": ["Office Chair", "Desk", "Bookshelf", "Sofa"],
    "Clothing": ["Shirt", "Jeans", "Jacket", "Shoes"],
    "Accessories": ["Keyboard", "Mouse", "Smart Watch", "Bag"],
}

REGIONS = ["South", "North", "East", "West"]
PAYMENT_METHODS = ["Cash", "Credit Card", "Debit Card", "UPI"]

FIRST_NAMES = [
    "Rahul", "Priya", "Arjun", "Sneha", "Kiran",
    "Anjali", "Vikram", "Divya", "Ravi", "Meera",
]

LAST_NAMES = [
    "Kumar", "Sharma", "Reddy", "Patel", "Verma",
    "Rao", "Singh", "Gupta", "Iyer", "Nair",
]


def generate_sample_data():
    db = SessionLocal()

    try:
        if db.query(Sale).first():
            print("Sample sales data already exists. Skipping.")
            return

        # 1. Create 10 salespersons
        salespersons = []

        for i in range(10):
            person = Salesperson(
                name=f"{FIRST_NAMES[i]} {LAST_NAMES[i]}",
                email=f"salesperson{i + 1}@example.com",
                phone=f"90000000{i:02d}",
                hire_date=date.today() - timedelta(days=365 + i * 30),
                target=500000,
                team=f"Team {(i % 3) + 1}",
                region=REGIONS[i % 4],
                is_active=True,
            )
            salespersons.append(person)

        db.add_all(salespersons)
        db.flush()

        # 2. Create 50 customers
        customers = []

        for i in range(50):
            customer = Customer(
                name=f"{FIRST_NAMES[i % 10]} {LAST_NAMES[(i // 10) % 10]}",
                email=f"customer{i + 1}@example.com",
                phone=f"80000000{i:02d}",
                company=f"Company {i + 1}",
                industry=["IT", "Finance", "Retail", "Healthcare"][
                    i % 4
                ],
                city=["Hyderabad", "Chennai", "Bengaluru", "Mumbai"][
                    i % 4
                ],
                state=["Telangana", "Tamil Nadu", "Karnataka", "Maharashtra"][
                    i % 4
                ],
                country="India",
            )
            customers.append(customer)

        db.add_all(customers)
        db.flush()

        # 3. Create 1000 sales records
        start_date = date.today() - timedelta(days=364)
        sales_records = []

        for _ in range(1000):
            category = random.choice(list(PRODUCTS.keys()))
            product = random.choice(PRODUCTS[category])

            quantity = random.randint(1, 10)
            price = round(random.uniform(500, 50000), 2)
            total_amount = round(quantity * price, 2)

            sale_date = datetime.combine(
                start_date + timedelta(days=random.randint(0, 364)),
                datetime.min.time(),
            ) + timedelta(
                hours=random.randint(8, 20),
                minutes=random.randint(0, 59),
            )

            sale = Sale(
                product_name=product,
                category=category,
                quantity=quantity,
                price=price,
                total_amount=total_amount,
                salesperson_id=random.choice(salespersons).id,
                customer_id=random.choice(customers).id,
                sale_date=sale_date,
                region=random.choice(REGIONS),
                payment_method=random.choice(PAYMENT_METHODS),
            )

            sales_records.append(sale)

        db.add_all(sales_records)
        db.flush()

        # 4. Create monthly sales targets
        targets = []

        for person in salespersons:
            for month in range(1, 13):
                targets.append(
                    SalesTarget(
                        salesperson_id=person.id,
                        month=month,
                        year=date.today().year,
                        target_amount=500000,
                        achieved_amount=0,
                    )
                )

        db.add_all(targets)

        # 5. Create daily sales summaries
        daily_data = defaultdict(list)

        for sale in sales_records:
            daily_data[sale.sale_date.date()].append(sale)

        summaries = []

        for sale_day, day_sales in daily_data.items():
            product_counts = Counter(
                sale.product_name for sale in day_sales
            )
            category_counts = Counter(
                sale.category for sale in day_sales
            )

            total = sum(s.total_amount for s in day_sales)

            summaries.append(
                DailySalesSummary(
                    date=sale_day,
                    total_sales=round(total, 2),
                    total_orders=len(day_sales),
                    average_order_value=round(total / len(day_sales), 2),
                    top_product=product_counts.most_common(1)[0][0],
                    top_category=category_counts.most_common(1)[0][0],
                )
            )

        db.add_all(summaries)

        # 6. Create 30 sample forecast records
        average_daily_sales = (
            sum(s.total_amount for s in sales_records) / 365
        )

        forecasts = []

        for i in range(1, 31):
            predicted = round(
                average_daily_sales * random.uniform(0.9, 1.1), 2
            )

            forecasts.append(
                SalesForecast(
                    forecast_date=date.today() + timedelta(days=i),
                    predicted_sales=predicted,
                    confidence_lower=round(predicted * 0.90, 2),
                    confidence_upper=round(predicted * 1.10, 2),
                    actual_sales=0,
                    model_used="sample_baseline",
                )
            )

        db.add_all(forecasts)

        db.commit()

        print("================================")
        print("SAMPLE DATA CREATED SUCCESSFULLY")
        print("================================")
        print("Salespersons:", len(salespersons))
        print("Customers:", len(customers))
        print("Sales Records:", len(sales_records))
        print("Sales Targets:", len(targets))
        print("Daily Summaries:", len(summaries))
        print("Forecast Records:", len(forecasts))
        print("================================")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    generate_sample_data()