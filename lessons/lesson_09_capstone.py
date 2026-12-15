import pandas as pd

df = pd.read_csv("data/sales_clean.csv", parse_dates=["date"])
df = df.merge(pd.read_csv("data/customers.csv"), on="customer_id", how="left")

summary = pd.DataFrame({
    "Metric": ["Total revenue (KES)", "Orders", "Average order (KES)", "Top branch", "Top product (revenue)", "M-Pesa share %"],
    "Value": [round(df["revenue"].sum()), len(df), round(df["revenue"].mean()),
              df.groupby("branch")["revenue"].sum().idxmax(),
              df.groupby("product")["revenue"].sum().idxmax(),
              round((df["payment_method"] == "M-Pesa").mean() * 100, 1)],
})

by_branch = df.groupby("branch")["revenue"].agg(["count", "sum", "mean"]).round(0).sort_values("sum", ascending=False)
by_product = df.groupby("product")["revenue"].agg(["count", "sum", "mean"]).round(0).sort_values("sum", ascending=False)
monthly = df.set_index("date")["revenue"].resample("MS").sum().round(0).to_frame("revenue")
monthly["growth_pct"] = monthly["revenue"].pct_change().mul(100).round(1)
pivot = df.pivot_table(index="branch", columns="category", values="revenue", aggfunc="sum", fill_value=0).round(0)

with pd.ExcelWriter("outputs/sales_report.xlsx") as xw:
    summary.to_excel(xw, sheet_name="Summary", index=False)
    by_branch.to_excel(xw, sheet_name="By Branch")
    by_product.to_excel(xw, sheet_name="By Product")
    monthly.to_excel(xw, sheet_name="Monthly")
    pivot.to_excel(xw, sheet_name="Branch x Category")

print(summary.to_string(index=False))
print("\nSaved outputs/sales_report.xlsx")

# CAPSTONE TASK: add a sheet "Top Customers" (top 20 by revenue with segment and county),
# then write 3 business recommendations based on your findings.
