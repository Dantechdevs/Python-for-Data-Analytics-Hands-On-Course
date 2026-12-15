import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

# ---- L1: % change between consecutive values ----
def pct_change(old, new):
    return round((new - old) / old * 100, 2)

sales = [1200, 3400, 2800, 5100, 4300]
print("L1 changes %:", [pct_change(a, b) for a, b in zip(sales, sales[1:])])

# ---- L2: Card orders for Laptops (raw data, duplicates included) ----
raw = pd.read_csv("data/sales_raw.csv")
n = ((raw["payment_method"] == "Card") & (raw["product"] == "Laptop")).sum()
print("L2 Card + Laptop orders:", n)

# ---- Load clean + customers ----
df = pd.read_csv("data/sales_clean.csv", parse_dates=["date"])
customers = pd.read_csv("data/customers.csv")
df = df.merge(customers, on="customer_id", how="left")

# ---- L4: county with highest average revenue per order ----
by_county = df.groupby("county")["revenue"].mean().sort_values(ascending=False)
print("L4 top county:", by_county.index[0], round(by_county.iloc[0]))

# ---- L5: best/worst month, weakest weekday ----
monthly = df.set_index("date")["revenue"].resample("MS").sum()
print("L5 best month:", monthly.idxmax().strftime("%b %Y"), round(monthly.max()))
print("L5 worst month:", monthly.idxmin().strftime("%b %Y"), round(monthly.min()))
wk = df.groupby(df["date"].dt.day_name())["revenue"].mean()
print("L5 weakest weekday:", wk.idxmin(), round(wk.min()))

# ---- L6: average discount % by branch ----
disc = df.groupby("branch", as_index=False)["discount_pct"].mean()
plt.figure(figsize=(7, 4))
sns.barplot(data=disc, x="branch", y="discount_pct")
plt.title("Average Discount % by Branch")
plt.tight_layout()
plt.savefig("outputs/07_avg_discount_branch.png", dpi=150)
plt.close()

# ---- L9 capstone: Top Customers sheet ----
top = (df.groupby("customer_id")["revenue"].sum().nlargest(20).round(0)
         .reset_index().merge(customers, on="customer_id"))
with pd.ExcelWriter("outputs/sales_report.xlsx", mode="a", engine="openpyxl",
                    if_sheet_exists="replace") as xw:
    top.to_excel(xw, sheet_name="Top Customers", index=False)
print("Added Top Customers sheet")

# ---- Data-driven recommendations ----
b = df.groupby("branch")["revenue"].sum()
p = df.groupby("product")["revenue"].sum()
mp = (df["payment_method"] == "M-Pesa").mean() * 100
print("\nRECOMMENDATIONS")
print(f"1. {b.idxmax()} drives {b.max()/b.sum()*100:.0f}% of revenue; protect stock levels there.")
print(f"2. {p.idxmax()} is the top revenue product; bundle accessories with it.")
print(f"3. M-Pesa is {mp:.0f}% of orders; push M-Pesa promos and fix failed-payment friction.")
print(f"4. Run promotions in {monthly.idxmin().strftime('%B')}, the weakest month, and on {wk.idxmin()}s.")
