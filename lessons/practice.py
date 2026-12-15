# %%
import pandas as pd
df = pd.read_csv("data/sales_raw.csv")

# %%
df.head()

# %%
df.info()

# %%
df["branch"].value_counts()

# %%
df = df.drop_duplicates()
len(df)

# %%
df["branch"] = df["branch"].str.strip().str.title()
df["branch"].value_counts()

# %%
# How many rows are left after cleaning branch names?
len(df)

# %%
# Which payment method is most common?
df["payment_method"].value_counts()

# %%
# Average unit price per product
df.groupby("product")["unit_price"].mean().round(0)
