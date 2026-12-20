from pathlib import Path
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

from clean.customers import clean_customers
from clean.orders import clean_orders
from customers import generate_customers
from orders import generate_orders


BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "clean"
CHARTS_DIR = BASE_DIR / "charts"
DB_PATH = BASE_DIR / "data" / "shop.db"
REPORT_PATH = BASE_DIR / "quality_report.txt"


def load_csv_checked(path: Path, name: str) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Missing {name} file at: {path}")
    if path.stat().st_size == 0:
        raise ValueError(f"{name} file is empty (0 bytes): {path}")
    try:
        return pd.read_csv(path)
    except pd.errors.EmptyDataError as exc:
        raise ValueError(f"{name} file has no parsable columns: {path}") from exc


def create_sample_data() -> None:
    """Populate empty raw CSVs with the bundled reproducible demo records."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    customers = generate_customers()
    customers.to_csv(RAW_DIR / "customers.csv", index=False)
    orders = generate_orders(customers["customer_id"].tolist())
    orders.to_csv(RAW_DIR / "orders.csv", index=False)
    print(f"Generated {len(customers)} customers and {len(orders)} raw orders.")


def build_charts(data: pd.DataFrame) -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    by_category = data.groupby("category")["total"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots()
    ax.bar(by_category.index.astype(str), by_category.values)
    ax.set_title("Sales by category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Sales")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "1_category.png")
    plt.close(fig)

    dated = data.dropna(subset=["order_date"]).copy()
    dated["month"] = dated["order_date"].dt.to_period("M").astype(str)
    by_month = dated.groupby("month")["total"].sum().sort_index()
    fig, ax = plt.subplots()
    ax.plot(by_month.index, by_month.values, marker="o")
    ax.set_ylim(bottom=0)
    ax.set_title("Sales by month")
    ax.set_xlabel("Month")
    ax.set_ylabel("Sales")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "2_month.png")
    plt.close(fig)

    rated = data.dropna(subset=["delivery_days", "rating"])
    fig, ax = plt.subplots()
    ax.scatter(rated["delivery_days"], rated["rating"], alpha=0.65)
    ax.set_title("Delivery time and customer rating")
    ax.set_xlabel("Delivery days")
    ax.set_ylabel("Rating")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "3_rating.png")
    plt.close(fig)


def run_pipeline() -> pd.DataFrame:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    raw_customer_path = RAW_DIR / "customers.csv"
    raw_order_path = RAW_DIR / "orders.csv"
    empty_paths = [
        path for path in (raw_customer_path, raw_order_path)
        if not path.exists() or path.stat().st_size == 0
    ]
    if len(empty_paths) == 2:
        create_sample_data()
    elif empty_paths:
        missing_names = ", ".join(path.name for path in empty_paths)
        raise ValueError(
            f"Missing or empty raw file(s): {missing_names}. "
            "Provide both customer and order CSV files to avoid replacing existing data."
        )

    raw_customers = load_csv_checked(raw_customer_path, "customers")
    raw_orders = load_csv_checked(raw_order_path, "orders")
    raw_count = len(raw_orders)

    duplicate_count = int(raw_orders.duplicated().sum())
    unique_orders = raw_orders.drop_duplicates().copy()
    customers = clean_customers(raw_customers)
    orders, rejected = clean_orders(unique_orders)

    customers.to_csv(CLEAN_DIR / "customers_clean.csv", index=False)
    orders_for_db = orders.copy()
    orders_for_db["total"] = orders_for_db["qty"] * orders_for_db["price"]
    orders_for_db["order_date"] = orders_for_db["order_date"].dt.strftime("%Y-%m-%d")

    with sqlite3.connect(DB_PATH) as connection:
        customers.to_sql("customers", connection, if_exists="replace", index=False)
        orders_for_db.to_sql("orders", connection, if_exists="replace", index=False)
        data = pd.read_sql_query(
            """
            SELECT
                o.order_id,
                o.customer_id,
                o.category,
                o.qty,
                o.price,
                o.total,
                o.rating,
                o.delivery_days,
                o.order_date,
                COALESCE(c.city, 'Unknown') AS city,
                COALESCE(c.country, 'Unknown') AS country
            FROM orders AS o
            LEFT JOIN customers AS c ON o.customer_id = c.customer_id
            """,
            connection,
        )

    data["order_date"] = pd.to_datetime(data["order_date"], errors="coerce")
    data.to_csv(CLEAN_DIR / "orders_clean.csv", index=False)
    rejected.to_csv(CLEAN_DIR / "rejected_orders.csv", index=False)
    build_charts(data)

    with REPORT_PATH.open("w", encoding="utf-8") as report:
        report.write(f"Raw orders: {raw_count}\n")
        report.write(f"Exact duplicate rows removed: {duplicate_count}\n")
        report.write(f"Rejected orders: {len(rejected)}\n")
        report.write(f"Clean orders: {len(orders)}\n")
        report.write(f"Clean customers: {len(customers)}\n")
        report.write(f"Countries represented: {customers['country'].nunique()}\n\n")
        if not rejected.empty:
            report.write(rejected[["order_id", "reason"]].to_string(index=False))

    if raw_count - duplicate_count - len(rejected) != len(orders):
        raise RuntimeError("Order quality totals do not reconcile.")

    print(f"Clean customers: {len(customers)}")
    print(f"Raw orders: {raw_count} | Duplicates: {duplicate_count}")
    print(f"Rejected orders: {len(rejected)} | Clean orders: {len(orders)}")
    print(f"Saved dashboard data to {CLEAN_DIR / 'orders_clean.csv'}")
    print(f"Saved quality report to {REPORT_PATH}")
    return data


if __name__ == "__main__":
    run_pipeline()
