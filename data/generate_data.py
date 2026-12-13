import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 2000

prices = {"Phone": 15000, "Laptop": 55000, "Router": 3500,
          "Charger": 800, "Earbuds": 2500, "Smartwatch": 7000}
cats = {"Phone": "Mobile", "Laptop": "Computing", "Router": "Networking",
        "Charger": "Accessories", "Earbuds": "Accessories", "Smartwatch": "Wearables"}

product = rng.choice(list(prices), n, p=[.2, .1, .1, .25, .2, .15])

df = pd.DataFrame({
    "order_id": np.arange(1, n + 1),
    "date": (pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, n), unit="D")).strftime("%Y-%m-%d"),
    "customer_id": rng.integers(1, 301, n),
    "branch": rng.choice(["Nairobi", "Mombasa", "Kisumu", "Nakuru", "Eldoret"], n, p=[.4, .2, .15, .15, .1]),
    "product": product,
    "category": [cats[p] for p in product],
    "quantity": rng.integers(1, 6, n).astype(float),
    "unit_price": (np.array([prices[p] for p in product]) * rng.uniform(.9, 1.1, n)).round(2),
    "discount_pct": rng.choice([0, 5, 10, 15], n, p=[.5, .25, .15, .1]),
    "payment_method": rng.choice(["M-Pesa", "Cash", "Card", "Bank"], n, p=[.55, .2, .15, .1]),
})

# --- inject real-world mess ---
df.loc[rng.choice(n, 60, replace=False), "quantity"] = np.nan
idx = rng.choice(n, 150, replace=False)
df.loc[idx[:75], "branch"] = df.loc[idx[:75], "branch"].str.upper()
df.loc[idx[75:], "branch"] = " " + df.loc[idx[75:], "branch"].str.lower() + " "
df.loc[rng.choice(n, 4, replace=False), "unit_price"] *= 40
df = pd.concat([df, df.sample(25, random_state=1)]).sample(frac=1, random_state=2).reset_index(drop=True)
df.to_csv("data/sales_raw.csv", index=False)

customers = pd.DataFrame({
    "customer_id": np.arange(1, 301),
    "segment": rng.choice(["Retail", "Corporate", "Student"], 300, p=[.6, .2, .2]),
    "county": rng.choice(["Nairobi", "Mombasa", "Kisumu", "Nakuru", "Uasin Gishu", "Machakos", "Kiambu"], 300),
})
customers.to_csv("data/customers.csv", index=False)
print("Created data/sales_raw.csv and data/customers.csv")
