from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
CLEAN_CSV = BASE_DIR / "data" / "clean" / "orders_clean.csv"
REPORT_TXT = BASE_DIR / "quality_report.txt"
ALL_COUNTRIES = "All countries"


st.set_page_config(page_title="My Shop Dashboard", layout="wide")
st.title("My Shop — International Orders Dashboard")
st.caption("Explore sales, order volume, ratings, and delivery by category and country.")

if not CLEAN_CSV.exists():
    st.error(f"Missing `{CLEAN_CSV}`. Run `python pipeline.py` to generate and clean the sample data.")
    st.stop()

data = pd.read_csv(CLEAN_CSV)
if data.empty:
    st.warning("The clean orders file has no records. Run `python pipeline.py` to rebuild it.")
    st.stop()

for column in ("total", "rating", "delivery_days", "qty"):
    if column in data.columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")
if "country" not in data.columns:
    data["country"] = "Unknown"
data["country"] = data["country"].fillna("Unknown").astype(str)
if "category" not in data.columns:
    data["category"] = "Unknown"
data["category"] = data["category"].fillna("Unknown").astype(str)
if "order_date" in data.columns:
    data["order_date"] = pd.to_datetime(data["order_date"], errors="coerce")

# Country buttons retain the selected country across Streamlit reruns.
countries = sorted(data["country"].unique().tolist())
country_options = [ALL_COUNTRIES] + countries
if st.session_state.get("dashboard_country") not in country_options:
    st.session_state["dashboard_country"] = ALL_COUNTRIES

st.subheader("Choose a country")
button_columns = st.columns(5)
for index, country in enumerate(country_options):
    is_selected = st.session_state["dashboard_country"] == country
    if button_columns[index % len(button_columns)].button(
        country,
        key=f"country_button_{index}",
        type="primary" if is_selected else "secondary",
        width="stretch",
    ):
        st.session_state["dashboard_country"] = country
        st.rerun()

selected_country = st.session_state["dashboard_country"]
filtered = data if selected_country == ALL_COUNTRIES else data[data["country"] == selected_country]
st.caption(f"Showing **{selected_country}** · {len(filtered):,} orders")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Orders", f"{len(filtered):,}")
col2.metric("Total sales", f"{filtered['total'].sum():,.2f}" if "total" in filtered else "N/A")
col3.metric(
    "Average order value",
    f"{filtered['total'].mean():,.2f}"
    if "total" in filtered and filtered["total"].notna().any()
    else "N/A",
)
col4.metric(
    "Average rating",
    f"{filtered['rating'].mean():.2f} / 5"
    if "rating" in filtered and filtered["rating"].notna().any()
    else "N/A",
)

if filtered.empty:
    st.info("There are no orders for this country.")
    st.stop()

left, right = st.columns(2)

with left:
    category_sales = (
        filtered.groupby("category")["total"].sum().sort_values(ascending=False)
    )
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(category_sales.index, category_sales.values, color="#3977c3")
    ax.set_title(f"Sales by category — {selected_country}")
    ax.set_ylabel("Sales")
    ax.tick_params(axis="x", rotation=25)
    fig.tight_layout()
    st.pyplot(fig, width="stretch")
    plt.close(fig)

with right:
    category_orders = filtered.groupby("category").size().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(category_orders.index, category_orders.values, color="#31a486")
    ax.set_title(f"Orders by category — {selected_country}")
    ax.set_ylabel("Number of orders")
    ax.tick_params(axis="x", rotation=25)
    fig.tight_layout()
    st.pyplot(fig, width="stretch")
    plt.close(fig)

left, right = st.columns(2)

with left:
    if "order_date" in filtered.columns:
        dated = filtered.dropna(subset=["order_date"]).copy()
        dated["month"] = dated["order_date"].dt.to_period("M").astype(str)
        monthly_sales = dated.groupby("month")["total"].sum().sort_index()
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(monthly_sales.index, monthly_sales.values, marker="o", color="#6e52a3")
        ax.set_title(f"Monthly sales — {selected_country}")
        ax.set_ylabel("Sales")
        ax.tick_params(axis="x", rotation=35)
        fig.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)

with right:
    if "rating" in filtered.columns:
        category_ratings = (
            filtered.dropna(subset=["rating"])
            .groupby("category")["rating"]
            .mean()
            .sort_values(ascending=False)
        )
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.bar(category_ratings.index, category_ratings.values, color="#e6a23c")
        ax.set_ylim(0, 5)
        ax.set_title(f"Average rating by category — {selected_country}")
        ax.set_ylabel("Rating (out of 5)")
        ax.tick_params(axis="x", rotation=25)
        fig.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)

st.subheader("Category sales across all countries")
country_category_sales = data.pivot_table(
    index="category", columns="country", values="total", aggfunc="sum", fill_value=0
)
if not country_category_sales.empty:
    fig, ax = plt.subplots(figsize=(max(9, len(country_category_sales.columns) * 1.2), 5))
    image = ax.imshow(country_category_sales.values, aspect="auto", cmap="Blues")
    ax.set_xticks(range(len(country_category_sales.columns)))
    ax.set_xticklabels(country_category_sales.columns, rotation=35, ha="right")
    ax.set_yticks(range(len(country_category_sales.index)))
    ax.set_yticklabels(country_category_sales.index)
    ax.set_title("Sales by category and country")
    ax.set_xlabel("Country")
    ax.set_ylabel("Category")
    fig.colorbar(image, ax=ax, label="Sales")
    fig.tight_layout()
    st.pyplot(fig, width="stretch")
    plt.close(fig)

if {"delivery_days", "rating"}.issubset(filtered.columns):
    rated = filtered.dropna(subset=["delivery_days", "rating"])
    if not rated.empty:
        fig, ax = plt.subplots(figsize=(9, 4))
        ax.scatter(rated["delivery_days"], rated["rating"], alpha=0.55, color="#d45d79")
        ax.set_title(f"Delivery days and ratings — {selected_country}")
        ax.set_xlabel("Delivery days")
        ax.set_ylabel("Rating")
        fig.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)

st.subheader("Order details")
st.dataframe(filtered.sort_values("order_date", ascending=False), width="stretch")

if REPORT_TXT.exists():
    with st.expander("Data quality report"):
        st.code(REPORT_TXT.read_text(encoding="utf-8"))
