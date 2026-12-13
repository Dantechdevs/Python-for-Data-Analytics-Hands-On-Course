import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
df = pd.read_csv("data/sales_clean.csv", parse_dates=["date"])

def save(name):
    plt.tight_layout()
    plt.savefig(f"outputs/{name}.png", dpi=150)
    plt.close()
    print("saved outputs/" + name + ".png")

# 1. Line: monthly revenue
monthly = df.set_index("date")["revenue"].resample("MS").sum()
plt.figure(figsize=(9, 4))
plt.plot(monthly.index, monthly.values, marker="o")
plt.title("Monthly Revenue (KES)")
plt.ylabel("KES")
save("01_monthly_revenue")

# 2. Bar: revenue by branch
plt.figure(figsize=(7, 4))
sns.barplot(data=df.groupby("branch", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False),
            x="branch", y="revenue")
plt.title("Revenue by Branch")
save("02_revenue_by_branch")

# 3. Heatmap: branch x category
pivot = df.pivot_table(index="branch", columns="category", values="revenue", aggfunc="sum", fill_value=0)
plt.figure(figsize=(8, 4))
sns.heatmap(pivot / 1e6, annot=True, fmt=".1f", cmap="YlGnBu")
plt.title("Revenue (KES millions)")
save("03_heatmap")

# 4. Histogram: order value distribution
plt.figure(figsize=(7, 4))
sns.histplot(df["revenue"], bins=40, log_scale=True)
plt.title("Order Value Distribution (log scale)")
save("04_order_distribution")

# 5. Boxplot: revenue by category
plt.figure(figsize=(8, 4))
sns.boxplot(data=df, x="category", y="revenue")
plt.yscale("log")
plt.title("Revenue Spread by Category")
save("05_boxplot_category")

# 6. Payment method share
plt.figure(figsize=(5, 5))
df["payment_method"].value_counts().plot.pie(autopct="%1.0f%%")
plt.ylabel("")
plt.title("Payment Methods")
save("06_payment_share")

# EXERCISE: chart average discount % by branch.
