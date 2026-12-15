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
