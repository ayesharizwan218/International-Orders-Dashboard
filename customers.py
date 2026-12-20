"""Generate a reproducible, intentionally messy sample customer dataset."""

import random
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
CUSTOMER_COUNT = 180

COUNTRY_DATA = {
    "Canada": (["Toronto", "Vancouver", "Montreal"], ["Canada", " canada ", "CANADA"]),
    "United States": (
        ["New York", "Austin", "Seattle"],
        ["United States", "USA", " us ", "United States of America"],
    ),
    "United Kingdom": (
        ["London", "Manchester", "Bristol"],
        ["United Kingdom", "UK", "U.K.", " britain "],
    ),
    "Australia": (["Sydney", "Melbourne", "Perth"], ["Australia", " australia "]),
    "India": (["Mumbai", "Delhi", "Bengaluru"], ["India", " india ", "INDIA"]),
    "Pakistan": (["Karachi", "Lahore", "Islamabad"], ["Pakistan", " pakistan "]),
    "Germany": (["Berlin", "Hamburg", "Munich"], ["Germany", " germany "]),
    "Japan": (["Tokyo", "Osaka", "Kyoto"], ["Japan", " japan "]),
}


def generate_customers(
    count: int = CUSTOMER_COUNT, seed: int = 20261220
) -> pd.DataFrame:
    """Return sample rows with deliberate casing, spacing, and missing-value issues."""
    rng = random.Random(seed)
    countries = list(COUNTRY_DATA)
    first_names = [
        "Avery", "Jordan", "Morgan", "Riley", "Casey", "Taylor", "Sam",
        "Jamie", "Alex", "Cameron", "Robin", "Drew",
    ]
    last_names = [
        "Parker", "Reed", "Patel", "Khan", "Chen", "Singh", "Brown",
        "Wilson", "Garcia", "Miller", "Ali", "Taylor",
    ]
    rows = []

    for number in range(1, count + 1):
        country = rng.choice(countries)
        canonical_cities, country_spellings = COUNTRY_DATA[country]
        first = rng.choice(first_names)
        last = rng.choice(last_names)
        name = f"{first} {last}"
        if number % 9 == 0:
            name = f" {name.upper()} "
        elif number % 7 == 0:
            name = name.lower()

        email = f"{first}.{last}{number}@example.com"
        if number % 11 == 0:
            email = email.upper()
        elif number % 19 == 0:
            email = ""

        city = rng.choice(canonical_cities)
        if number % 8 == 0:
            city = f" {city.upper()} "
        elif number % 23 == 0:
            city = ""

        rows.append(
            {
                "customer_id": f" C{1000 + number} " if number % 6 == 0 else f"C{1000 + number}",
                "customer_name": name,
                "email": email,
                "city": city,
                "country": rng.choice(country_spellings),
            }
        )

    return pd.DataFrame(rows)


def write_customers(path: Path = RAW_DIR / "customers.csv") -> pd.DataFrame:
    """Write the generated raw rows to CSV and return them."""
    path.parent.mkdir(parents=True, exist_ok=True)
    customers = generate_customers()
    customers.to_csv(path, index=False)
    return customers


if __name__ == "__main__":
    print(f"Wrote {len(write_customers())} messy customer rows to {RAW_DIR / 'customers.csv'}")
