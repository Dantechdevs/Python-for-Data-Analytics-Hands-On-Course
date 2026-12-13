import pandas as pd

df = pd.read_csv("data/sales_clean.csv", parse_dates=["date"])

monthly = df.set_index("date")["revenue"].resample("MS").sum()
growth = monthly.pct_change().mul(100).round(1)
rolling = monthly.rolling(3).mean().round(0)

out = pd.DataFrame({"revenue": monthly.round(0), "growth_pct": growth, "rolling_3m": rolling})
print(out)

# Day-of-week pattern
df["weekday"] = df["date"].dt.day_name()
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
print(df.groupby("weekday")["revenue"].mean().reindex(order).round(0))

# Quarterly by branch
df["quarter"] = df["date"].dt.to_period("Q")
print(df.pivot_table(index="quarter", columns="branch", values="revenue", aggfunc="sum").round(0))

# EXERCISE: find the best and worst month, and the weekday with the lowest average sales.
