"""Retail Sales Dashboard - Streamlit version.

Reads the SQL-prepared data in data/prepared/ and shows an interactive dashboard.
Run locally:  streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "prepared" / "sales_flat_for_tableau.csv"
SQL_DIR = ROOT / "sql"

st.set_page_config(page_title="Retail Sales Dashboard", page_icon="📊", layout="wide")


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA, parse_dates=["order_date", "ship_date"])
    df["discount_band"] = pd.cut(
        df["discount"], bins=[-0.01, 0, 0.10, 0.20, 1],
        labels=["0%", "1-10%", "11-20%", "21%+"],
    )
    return df


def money(x: float) -> str:
    return f"${x/1e6:,.2f}M" if abs(x) >= 1e6 else f"${x/1e3:,.1f}K"


df = load_data()

# ---------------- Sidebar filters ----------------
st.sidebar.header("Filters")
years = sorted(df["year"].unique())
sel_year = st.sidebar.selectbox("Year", years, index=len(years) - 1)
regions = st.sidebar.multiselect("Region", sorted(df["region"].unique()), default=sorted(df["region"].unique()))
segments = st.sidebar.multiselect("Segment", sorted(df["segment"].unique()), default=sorted(df["segment"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["category"].unique()), default=sorted(df["category"].unique()))
st.sidebar.caption("Data is synthetic, generated for this portfolio project.")

mask = df["region"].isin(regions) & df["segment"].isin(segments) & df["category"].isin(categories)
base = df[mask]
cy = base[base["year"] == sel_year]
py = base[base["year"] == sel_year - 1]

# ---------------- Header & KPIs ----------------
st.title("📊 Retail Sales Dashboard")
st.caption("Data cleaned and modelled with SQL · Also built in Power BI and Tableau Public")

if cy.empty:
    st.warning("No data for the selected filters.")
    st.stop()


def delta(cur: float, prev: float):
    return None if prev == 0 else f"{(cur - prev) / prev:+.1%} vs {sel_year - 1}"


sales, profit = cy["net_sales"].sum(), cy["profit"].sum()
orders = cy["order_id"].nunique()
p_sales, p_profit, p_orders = py["net_sales"].sum(), py["profit"].sum(), py["order_id"].nunique()
margin = profit / sales
p_margin = p_profit / p_sales if p_sales else 0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Sales", money(sales), delta(sales, p_sales))
k2.metric("Total Profit", money(profit), delta(profit, p_profit))
k3.metric("Profit Margin", f"{margin:.1%}", None if not p_sales else f"{(margin - p_margin) * 100:+.1f} pts")
k4.metric("Orders", f"{orders:,}", delta(orders, p_orders))
k5.metric("Avg Order Value", f"${sales / orders:,.0f}",
          delta(sales / orders, p_sales / p_orders) if p_orders else None)

tab1, tab2, tab3 = st.tabs(["Sales Overview", "Profitability & Customers", "SQL Pipeline & Data"])

# ---------------- Tab 1 ----------------
with tab1:
    trend = (base[base["year"].isin([sel_year, sel_year - 1])]
             .groupby(["year", "month_no", "month_name"], as_index=False)["net_sales"].sum()
             .sort_values("month_no"))
    trend["year"] = trend["year"].astype(str)
    fig = px.line(trend, x="month_name", y="net_sales", color="year", markers=True,
                  title=f"Monthly Sales: {sel_year} vs {sel_year - 1}",
                  labels={"net_sales": "Sales ($)", "month_name": ""})
    st.plotly_chart(fig, width="stretch")

    c1, c2 = st.columns(2)
    cat = cy.groupby("category", as_index=False)[["net_sales", "profit"]].sum()
    cat["margin_pct"] = cat["profit"] / cat["net_sales"] * 100
    c1.plotly_chart(
        px.bar(cat.sort_values("net_sales"), x="net_sales", y="category", orientation="h",
               color="margin_pct", color_continuous_scale="RdYlGn",
               title="Sales by Category (colour = margin %)",
               labels={"net_sales": "Sales ($)", "category": "", "margin_pct": "Margin %"}),
        width="stretch")

    state = cy.groupby("state", as_index=False)["net_sales"].sum()
    abbr = {"New York": "NY", "Massachusetts": "MA", "Pennsylvania": "PA", "Texas": "TX", "Georgia": "GA",
            "Florida": "FL", "North Carolina": "NC", "Maryland": "MD", "Virginia": "VA", "New Jersey": "NJ",
            "California": "CA", "Washington": "WA", "Colorado": "CO"}
    state["code"] = state["state"].map(abbr)
    c2.plotly_chart(
        px.choropleth(state, locations="code", locationmode="USA-states", color="net_sales", scope="usa",
                      hover_name="state", color_continuous_scale="Blues", title="Sales by State",
                      labels={"net_sales": "Sales ($)"}),
        width="stretch")

    c3, c4 = st.columns(2)
    top = cy.groupby("product_name", as_index=False)["net_sales"].sum().nlargest(10, "net_sales")
    c3.plotly_chart(
        px.bar(top.sort_values("net_sales"), x="net_sales", y="product_name", orientation="h",
               title="Top 10 Products", labels={"net_sales": "Sales ($)", "product_name": ""}),
        width="stretch")
    reg = cy.groupby("region", as_index=False)["net_sales"].sum()
    c4.plotly_chart(px.pie(reg, names="region", values="net_sales", hole=0.5, title="Sales Share by Region"),
                    width="stretch")

# ---------------- Tab 2 ----------------
with tab2:
    c1, c2 = st.columns(2)
    disc = cy.groupby("discount_band", as_index=False, observed=True)[["net_sales", "profit"]].sum()
    disc["margin_pct"] = disc["profit"] / disc["net_sales"] * 100
    disc["status"] = disc["margin_pct"].apply(lambda m: "Profitable" if m >= 0 else "Loss")
    c1.plotly_chart(
        px.bar(disc, x="discount_band", y="margin_pct", color="status",
               color_discrete_map={"Profitable": "#2e7d32", "Loss": "#c62828"},
               title="Profit Margin by Discount Band",
               labels={"discount_band": "Discount", "margin_pct": "Margin %"}),
        width="stretch")
    ch = cy.groupby("sales_channel", as_index=False)["net_sales"].sum()
    c2.plotly_chart(px.pie(ch, names="sales_channel", values="net_sales", hole=0.5, title="Online vs In-Store"),
                    width="stretch")

    seg = cy.groupby("segment", as_index=False)[["net_sales", "profit"]].sum()
    st.plotly_chart(
        px.bar(seg, x="segment", y=["net_sales", "profit"], barmode="group", title="Sales and Profit by Segment",
               labels={"value": "$", "segment": "", "variable": ""}),
        width="stretch")

    st.subheader("Category × Sub-category")
    mat = cy.groupby(["category", "sub_category"], as_index=False)[["net_sales", "profit"]].sum()
    mat["margin_pct"] = (mat["profit"] / mat["net_sales"] * 100).round(1)
    st.dataframe(mat.sort_values("net_sales", ascending=False), width="stretch", hide_index=True,
                 column_config={"net_sales": st.column_config.NumberColumn("Sales", format="$%.0f"),
                                "profit": st.column_config.NumberColumn("Profit", format="$%.0f"),
                                "margin_pct": st.column_config.ProgressColumn("Margin %", min_value=0, max_value=60,
                                                                              format="%.1f%%")})

    st.subheader("Top 10 Customers")
    cust = (cy.groupby(["customer_name", "segment", "region"], as_index=False)
              .agg(sales=("net_sales", "sum"), orders=("order_id", "nunique"))
              .nlargest(10, "sales"))
    st.dataframe(cust, width="stretch", hide_index=True,
                 column_config={"sales": st.column_config.NumberColumn("Sales", format="$%.0f")})

# ---------------- Tab 3 ----------------
with tab3:
    st.markdown(
        "Raw CSV (16.8K rows with duplicates, mixed date formats, bad labels, missing values) "
        "→ **SQL cleaning** → **star schema** → prepared tables used by this app, Power BI and Tableau.")
    for f in sorted(SQL_DIR.glob("*.sql")):
        with st.expander(f.name):
            st.code(f.read_text(), language="sql")
    st.subheader("Filtered data")
    st.dataframe(cy.head(500), width="stretch", hide_index=True)
    st.download_button("Download filtered data (CSV)", cy.to_csv(index=False).encode(),
                       file_name=f"retail_sales_{sel_year}.csv", mime="text/csv")
