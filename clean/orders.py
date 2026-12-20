"""Normalization and validation helpers for raw order data."""

import pandas as pd


CATEGORY_NAMES = {
    "book": "Books",
    "books": "Books",
    "clothes": "Clothing",
    "clothing": "Clothing",
    "electronic": "Electronics",
    "electronics": "Electronics",
    "home & kitchen": "Home & Kitchen",
    "sports": "Sports",
}


def clean_orders(orders: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return valid normalized orders and rejected rows with all validation reasons."""
    required = {"order_id", "customer_id", "category", "qty", "price", "order_date"}
    missing = sorted(required.difference(orders.columns))
    if missing:
        raise ValueError(f"Order data is missing required columns: {', '.join(missing)}")

    cleaned = orders.copy()
    for column in ("order_id", "customer_id"):
        cleaned[column] = cleaned[column].fillna("").astype(str).str.strip()

    category_key = (
        cleaned["category"].fillna("").astype(str).str.strip().str.lower()
    )
    cleaned["category"] = category_key.map(CATEGORY_NAMES).fillna(
        category_key.str.title().replace({"": "Unknown", "Nan": "Unknown"})
    )

    price_text = (
        cleaned["price"]
        .fillna("")
        .astype(str)
        .str.replace(
            r"(?i)\b(?:PKR|USD|CAD|AUD|GBP|EUR|INR|JPY)\b|\bRS\.?(?=\s)|[$]",
            "",
            regex=True,
        )
        .str.replace(",", "", regex=False)
        .str.strip()
    )
    cleaned["price"] = pd.to_numeric(price_text, errors="coerce")
    cleaned["qty"] = pd.to_numeric(cleaned["qty"], errors="coerce")
    cleaned["order_date"] = cleaned["order_date"].apply(
        lambda value: pd.to_datetime(value, errors="coerce")
    )

    if "rating" not in cleaned.columns:
        cleaned["rating"] = pd.NA
    cleaned["rating"] = pd.to_numeric(cleaned["rating"], errors="coerce")
    cleaned.loc[~cleaned["rating"].between(1, 5), "rating"] = pd.NA

    if "delivery_days" not in cleaned.columns:
        cleaned["delivery_days"] = pd.NA
    cleaned["delivery_days"] = pd.to_numeric(cleaned["delivery_days"], errors="coerce")

    reasons = []
    for order_id, customer_id, qty, price, order_date in zip(
        cleaned["order_id"],
        cleaned["customer_id"],
        cleaned["qty"],
        cleaned["price"],
        cleaned["order_date"],
    ):
        row_reasons = []
        if not order_id:
            row_reasons.append("order ID is missing")
        if not customer_id:
            row_reasons.append("customer ID is missing")
        if pd.isna(qty):
            row_reasons.append("qty is missing/invalid")
        elif qty < 1:
            row_reasons.append("qty is below 1")
        if pd.isna(price):
            row_reasons.append("price is missing/invalid")
        elif price <= 0 or price > 100000:
            row_reasons.append("price is outside the allowed range")
        if pd.isna(order_date):
            row_reasons.append("date does not exist")
        reasons.append("; ".join(row_reasons))

    cleaned["reason"] = reasons
    rejected = cleaned[cleaned["reason"] != ""].copy()
    valid = cleaned[cleaned["reason"] == ""].drop(columns="reason").copy()
    valid["order_date"] = pd.to_datetime(valid["order_date"])
    return valid.reset_index(drop=True), rejected.reset_index(drop=True)
