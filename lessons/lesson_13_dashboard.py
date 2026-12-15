from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

BASE = Path(__file__).resolve().parent.parent
st.set_page_config(page_title="Sales Dashboard", layout="wide")


@st.cache_data                      # load once, reuse on every filter change
def load():
    df = pd.read_csv(BASE / "data" / "sales_clean.csv", parse_dates=["date"])
    cust = pd.read_csv(BASE / "data" / "customers.csv")
    return df.merge(cust, on="customer_id", how="left")


df = load()
st.title("Sales Dashboard")

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
d_min, d_max = df["date"].min().date(), df["date"].max().date()
dates = st.sidebar.date_input("Date range", (d_min, d_max), min_value=d_min, max_value=d_max)
if len(dates) != 2:
    st.info("Pick an end date.")
    st.stop()

branches = st.sidebar.multiselect("Branch", sorted(df["branch"].unique()), default=sorted(df["branch"].unique()))
cats = st.sidebar.multiselect("Category", sorted(df["category"].unique()), default=sorted(df["category"].unique()))
pays = st.sidebar.multiselect("Payment", sorted(df["payment_method"].unique()), default=sorted(df["payment_method"].unique()))

f = df[
    (df["date"].dt.date >= dates[0]) & (df["date"].dt.date <= dates[1])
    & df["branch"].isin(branches) & df["category"].isin(cats) & df["payment_method"].isin(pays)
]
if f.empty:
    st.warning("No data for these filters.")
    st.stop()

# ---------- KPI cards ----------
k1, k2, k3, k4 = st.columns(4)
k1.metric("Revenue (KES)", f"{f['revenue'].sum():,.0f}")
k2.metric("Orders", f"{len(f):,}")
k3.metric("Average order (KES)", f"{f['revenue'].mean():,.0f}")
k4.metric("Top product", f.groupby("product")["revenue"].sum().idxmax())

# ---------- Charts ----------
monthly = f.set_index("date")["revenue"].resample("MS").sum().reset_index()
st.plotly_chart(px.line(monthly, x="date", y="revenue", markers=True, title="Monthly revenue (KES)"),
                width="stretch")

c1, c2 = st.columns(2)
by_branch = f.groupby("branch", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
c1.plotly_chart(px.bar(by_branch, x="branch", y="revenue", title="Revenue by branch"), width="stretch")

by_product = f.groupby("product", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
c2.plotly_chart(px.bar(by_product, x="product", y="revenue", title="Revenue by product"), width="stretch")

c3, c4 = st.columns(2)
pivot = f.pivot_table(index="branch", columns="category", values="revenue", aggfunc="sum", fill_value=0)
c3.plotly_chart(px.imshow(pivot / 1e6, text_auto=".1f", aspect="auto", title="Branch x category (KES millions)"),
                width="stretch")
pay = f["payment_method"].value_counts().reset_index()
c4.plotly_chart(px.pie(pay, names="payment_method", values="count", title="Payment methods"),
                width="stretch")

# ---------- Table + download ----------
st.subheader("Top 10 customers")
top = (f.groupby(["customer_id", "segment", "county"])["revenue"].sum()
         .nlargest(10).round(0).reset_index())
st.dataframe(top, width="stretch")

st.download_button("Download filtered data (CSV)", f.to_csv(index=False),
                   file_name="filtered_sales.csv", mime="text/csv")
