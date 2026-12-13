import pandas as pd

df = pd.read_csv("data/sales_raw.csv")

print(df.head())
print(df.shape)
print(df.columns.tolist())
df.info()
print(df.describe())

print(df["branch"].value_counts())          # notice the messy branch names
print(df["quantity"].isna().sum(), "missing quantities")

# Filtering
print(df[df["unit_price"] > 20000].head())
print(df.loc[df["product"] == "Phone", ["order_id", "branch", "quantity"]].head())
print(df[(df["payment_method"] == "M-Pesa") & (df["discount_pct"] >= 10)].shape[0], "M-Pesa orders with 10%+ discount")

# Sorting
print(df.sort_values("unit_price", ascending=False).head())

# EXERCISE: how many orders were paid by Card for Laptops?
