import pandas as pd

df = pd.read_csv("data/sales_clean.csv", parse_dates=["date"])
customers = pd.read_csv("data/customers.csv")
df = df.merge(customers, on="customer_id", how="left")

# groupby + named aggregations
by_branch = (df.groupby("branch")
               .agg(orders=("order_id", "count"),
                    revenue=("revenue", "sum"),
                    avg_order=("revenue", "mean"))
               .sort_values("revenue", ascending=False))
by_branch["share_pct"] = (by_branch["revenue"] / by_branch["revenue"].sum() * 100).round(1)
print(by_branch.round(0))

# Pivot: branch x category
pivot = df.pivot_table(index="branch", columns="category", values="revenue",
                       aggfunc="sum", fill_value=0).round(0)
print(pivot)

# Crosstab: counts
print(pd.crosstab(df["branch"], df["payment_method"], normalize="index").round(2))

# Top 10 customers
top = df.groupby("customer_id")["revenue"].sum().nlargest(10)
print(top.round(0))

# Segment performance
print(df.groupby("segment")["revenue"].agg(["count", "sum", "mean"]).round(0))

# EXERCISE: which county generates the highest average revenue per order?
