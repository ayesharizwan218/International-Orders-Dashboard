"""Generate a reproducible, intentionally messy sample orders dataset."""

import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from customers import RAW_DIR, generate_customers


ORDER_COUNT = 1800
CATEGORIES = ["Electronics", "Clothing", "Home & Kitchen", "Books", "Sports"]


def _messy_category(category: str, number: int) -> str:
    if number % 13 == 0 and category == "Electronics":
        return " electronic "
    if number % 17 == 0 and category == "Clothing":
        return "CLOTHES"
    if number % 10 == 0:
        return f" {category.upper()} "
    return category


def generate_orders(
    customer_ids=None, count: int = ORDER_COUNT, seed: int = 20261221
) -> pd.DataFrame:
    """Return sample orders with inconsistent formats and some invalid records."""
    rng = random.Random(seed)
    if customer_ids is None:
        customer_ids = generate_customers()["customer_id"].tolist()
    customer_ids = [str(customer_id).strip() for customer_id in customer_ids]
    if not customer_ids:
        raise ValueError("At least one customer ID is required to generate orders.")

    start_date = date(2025, 1, 1)
    rows = []
    for number in range(1, count + 1):
        category = rng.choice(CATEGORIES)
        quantity = rng.randint(1, 5)
        unit_price = round(rng.uniform(8, 950), 2)
        price = f"{unit_price:.2f}"
        if number % 4 == 0:
            price = f"Rs. {unit_price:,.2f}"
        elif number % 9 == 0:
            price = f"PKR {unit_price:,.2f}"
        elif number % 13 == 0:
            price = f"${unit_price:,.2f}"

        qty_value = str(quantity) if number % 5 else f" {quantity} "
        if number % 97 == 0:
            qty_value = "two"
        elif number % 131 == 0:
            qty_value = "0"
        elif number % 173 == 0:
            qty_value = "-1"

        if number % 149 == 0:
            price = "not available"
        elif number % 211 == 0:
            price = "PKR 150,001"

        order_day = start_date + timedelta(days=rng.randrange(365))
        order_date = order_day.isoformat()
        if number % 6 == 0:
            order_date = order_day.strftime("%m/%d/%Y")
        elif number % 157 == 0:
            order_date = "not-a-date"
        elif number % 223 == 0:
            order_date = ""

        rating = str(rng.randint(1, 5))
        if number % 14 == 0:
            rating = ""
        elif number % 25 == 0:
            rating = f" {rating} "

        delivery_days = str(rng.randint(1, 9))
        if number % 31 == 0:
            delivery_days = "N/A"

        rows.append(
            {
                "order_id": f"O{number:05d}",
                "customer_id": (
                    f" {rng.choice(customer_ids)} "
                    if number % 7 == 0
                    else rng.choice(customer_ids)
                ),
                "category": _messy_category(category, number),
                "qty": qty_value,
                "price": price,
                "rating": rating,
                "delivery_days": delivery_days,
                "order_date": order_date,
            }
        )

    # Include a few exact duplicates so the pipeline can report their removal.
    rows.extend(dict(row) for row in rows[::113])
    return pd.DataFrame(rows)


def write_orders(customer_ids=None, path: Path = RAW_DIR / "orders.csv") -> pd.DataFrame:
    """Write the generated raw rows to CSV and return them."""
    if customer_ids is None:
        customers_path = RAW_DIR / "customers.csv"
        if customers_path.exists() and customers_path.stat().st_size:
            customers = pd.read_csv(customers_path, dtype=str)
            customer_ids = customers["customer_id"].dropna().tolist()
        else:
            customer_ids = generate_customers()["customer_id"].tolist()
    path.parent.mkdir(parents=True, exist_ok=True)
    orders = generate_orders(customer_ids)
    orders.to_csv(path, index=False)
    return orders


if __name__ == "__main__":
    print(f"Wrote {len(write_orders())} messy order rows to {RAW_DIR / 'orders.csv'}")
