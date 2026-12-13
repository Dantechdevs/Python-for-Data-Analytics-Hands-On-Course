import pandas as pd
from scipy import stats

df = pd.read_csv("data/sales_clean.csv", parse_dates=["date"])
df = df.merge(pd.read_csv("data/customers.csv"), on="customer_id", how="left")

# Correlation
print(df[["quantity", "unit_price", "discount_pct", "revenue"]].corr().round(2))

# Welch t-test: Corporate vs Retail order value
a = df.loc[df["segment"] == "Corporate", "revenue"]
b = df.loc[df["segment"] == "Retail", "revenue"]
t, p = stats.ttest_ind(a, b, equal_var=False)
print(f"\nCorporate mean {a.mean():,.0f} vs Retail mean {b.mean():,.0f} | t={t:.2f}, p={p:.4f}")
print("Significant difference" if p < 0.05 else "No significant difference (p >= 0.05)")

# Chi-square: is payment method related to branch?
ct = pd.crosstab(df["branch"], df["payment_method"])
chi2, p2, dof, _ = stats.chi2_contingency(ct)
print(f"\nChi-square p={p2:.4f} -> " + ("related" if p2 < 0.05 else "independent"))

# 95% confidence interval for mean order value
r = df["revenue"]
lo, hi = stats.t.interval(0.95, len(r) - 1, loc=r.mean(), scale=stats.sem(r))
print(f"\nMean order value: {r.mean():,.0f} (95% CI {lo:,.0f} to {hi:,.0f})")

# Note: this dataset is synthetic and random, so most "relationships" will be
# non-significant. On real data, p < 0.05 is where findings get interesting.
