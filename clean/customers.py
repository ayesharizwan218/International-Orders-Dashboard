"""Normalization helpers for raw customer data."""

import pandas as pd


COUNTRY_NAMES = {
    "aus": "Australia",
    "australia": "Australia",
    "britain": "United Kingdom",
    "canada": "Canada",
    "de": "Germany",
    "germany": "Germany",
    "india": "India",
    "japan": "Japan",
    "pakistan": "Pakistan",
    "uk": "United Kingdom",
    "u.k.": "United Kingdom",
    "united kingdom": "United Kingdom",
    "united states": "United States",
    "united states of america": "United States",
    "us": "United States",
    "usa": "United States",
}


def clean_customers(customers: pd.DataFrame) -> pd.DataFrame:
    """Normalize customer fields and keep one record per customer ID."""
    if "customer_id" not in customers.columns:
        raise ValueError("Customer data must include a 'customer_id' column.")

    cleaned = customers.copy()
    for column in ("customer_name", "email", "city", "country"):
        if column not in cleaned.columns:
            cleaned[column] = "Unknown"

    cleaned["customer_id"] = cleaned["customer_id"].fillna("").astype(str).str.strip()
    cleaned["customer_name"] = (
        cleaned["customer_name"].fillna("Unknown").astype(str).str.strip().str.title()
    )
    cleaned["email"] = cleaned["email"].fillna("").astype(str).str.strip().str.lower()

    for column in ("city", "country"):
        cleaned[column] = (
            cleaned[column].fillna("").astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
        )
        cleaned.loc[cleaned[column].str.lower().isin(["", "nan", "none"]), column] = "Unknown"

    country_key = cleaned["country"].str.lower()
    cleaned["country"] = country_key.map(COUNTRY_NAMES).fillna(
        cleaned["country"].str.title()
    )
    cleaned = cleaned[cleaned["customer_id"] != ""].drop_duplicates(
        subset=["customer_id"], keep="first"
    )
    return cleaned.reset_index(drop=True)
