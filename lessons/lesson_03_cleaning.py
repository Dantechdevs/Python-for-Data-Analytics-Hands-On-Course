import pandas as pd

df = pd.read_csv("data/sales_raw.csv")
print("Rows before:", len(df))

# 1. Duplicates
df = df.drop_duplicates()
print("After dedupe:", len(df))

# 2. Inconsistent text
df["branch"] = df["branch"].str.strip().str.title()
print(df["branch"].value_counts())

# 3. Dates
df["date"] = pd.to_datetime(df["date"])

# 4. Missing values: fill with the median quantity of the same product
print("Missing before:\n", df.isna().sum())
df["quantity"] = df["quantity"].fillna(df.groupby("product")["quantity"].transform("median")).astype(int)

# 5. Outliers: drop prices above 3x the product median
med = df.groupby("product")["unit_price"].transform("median")
outliers = df[df["unit_price"] > med * 3]
print("Outliers removed:", len(outliers))
df = df[df["unit_price"] <= med * 3]

# 6. New column
df["revenue"] = df["quantity"] * df["unit_price"] * (1 - df["discount_pct"] / 100)

df.to_csv("data/sales_clean.csv", index=False)
print("Saved data/sales_clean.csv |", len(df), "rows")
print(df.describe())
