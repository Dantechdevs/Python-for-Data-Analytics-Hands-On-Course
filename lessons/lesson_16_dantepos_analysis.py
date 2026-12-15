import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import inspect, text

from dantepos_db import get_engine

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)

engine = get_engine()
insp = inspect(engine)

# ---------- 1. Check the schema before querying ----------
NEED = {
    "transactions": ["id", "type", "status", "transaction_date", "final_total"],
    "transaction_sell_lines": ["transaction_id", "product_id", "quantity", "unit_price_inc_tax"],
    "transaction_payments": ["transaction_id", "amount", "method"],
    "products": ["id", "name"],
}
problems = []
have = {}
tables = set(insp.get_table_names())
for t, wanted in NEED.items():
    if t not in tables:
        problems.append(f"missing table: {t}")
        continue
    have[t] = {c["name"] for c in insp.get_columns(t)}
    problems += [f"missing column: {t}.{c}" for c in wanted if c not in have[t]]
if problems:
    print("Your schema differs from the standard layout:")
    print("\n".join(" -", *problems) if False else "\n".join(" - " + p for p in problems))
    print("\nSend me these lines and I'll adapt the queries.")
    sys.exit(1)


def run(sql):
    return pd.read_sql_query(text(sql), engine)


# Only real, completed sales (not purchases, drafts or quotations)
SELL = "t.type = 'sell' AND t.status = 'final'"

# ---------- 2. Sales header table ----------
extra = [c for c in ("created_by", "payment_status") if c in have["transactions"]]
sales = run(f"""
    SELECT t.id, t.transaction_date, t.final_total{''.join(', t.' + c for c in extra)}
    FROM transactions t WHERE {SELL}""")
if sales.empty:
    sys.exit("No completed sales found (type='sell', status='final').")

sales["transaction_date"] = pd.to_datetime(sales["transaction_date"])
sales["final_total"] = pd.to_numeric(sales["final_total"])

print("=== KPIs ===")
print(f"Sales: {len(sales):,} | Revenue: {sales['final_total'].sum():,.0f} | "
      f"Average sale: {sales['final_total'].mean():,.0f}")
print(f"Period: {sales['transaction_date'].min():%d %b %Y} to {sales['transaction_date'].max():%d %b %Y}")

# ---------- 3. Time patterns ----------
daily = sales.set_index("transaction_date")["final_total"].resample("D").sum()
print("\n=== Last 10 days ===")
print(daily.tail(10).round(0).to_string())

sales["weekday"] = sales["transaction_date"].dt.day_name()
sales["hour"] = sales["transaction_date"].dt.hour
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
by_weekday = sales.groupby("weekday")["final_total"].agg(["count", "sum"]).reindex(order).fillna(0).round(0)
by_hour = sales.groupby("hour")["final_total"].agg(["count", "sum"]).round(0)
print("\n=== By weekday ===")
print(by_weekday)
print("\n=== Busiest hours ===")
print(by_hour.sort_values("count", ascending=False).head(5))

# ---------- 4. Top products (from the line items) ----------
products = run(f"""
    SELECT p.name AS product,
           SUM(l.quantity) AS units,
           SUM(l.quantity * l.unit_price_inc_tax) AS revenue
    FROM transaction_sell_lines l
    JOIN transactions t ON t.id = l.transaction_id
    JOIN products p ON p.id = l.product_id
    WHERE {SELL}
    GROUP BY p.name
    ORDER BY revenue DESC
    LIMIT 10""")
products[["units", "revenue"]] = products[["units", "revenue"]].apply(pd.to_numeric).round(0)
print("\n=== Top products ===")
print(products.to_string(index=False))

# ---------- 5. Payment methods ----------
pay = run(f"""
    SELECT tp.method, COUNT(*) AS payments, SUM(tp.amount) AS amount
    FROM transaction_payments tp
    JOIN transactions t ON t.id = tp.transaction_id
    WHERE {SELL}
    GROUP BY tp.method
    ORDER BY amount DESC""")
pay["amount"] = pd.to_numeric(pay["amount"]).round(0)
pay["share_pct"] = (pay["amount"] / pay["amount"].sum() * 100).round(1)
print("\n=== Payment methods ===")
print(pay.to_string(index=False))

# ---------- 6. Cashier performance (user ids only, no names) ----------
cashier = None
if "created_by" in sales:
    cashier = (sales.groupby("created_by")["final_total"].agg(["count", "sum", "mean"])
                    .round(0).sort_values("sum", ascending=False))
    print("\n=== By cashier (user id) ===")
    print(cashier)

# ---------- 7. Reconciliation: two sources should roughly agree ----------
lines_total = pd.to_numeric(run(f"""
    SELECT SUM(l.quantity * l.unit_price_inc_tax) AS v
    FROM transaction_sell_lines l JOIN transactions t ON t.id = l.transaction_id
    WHERE {SELL}""")["v"]).iloc[0]
paid_total = pay["amount"].sum()
print("\n=== Reconciliation ===")
print(f"Sales totals (transactions):   {sales['final_total'].sum():>12,.0f}")
print(f"Sum of line items:             {lines_total:>12,.0f}")
print(f"Payments received:             {paid_total:>12,.0f}")
print("Differences usually mean discounts, returns, unpaid credit sales, or shipping charges.")

# ---------- 8. Save Excel + chart ----------
xlsx = OUT / "dantepos_report.xlsx"
with pd.ExcelWriter(xlsx) as xw:
    daily.round(0).to_frame("revenue").to_excel(xw, sheet_name="Daily")
    by_weekday.to_excel(xw, sheet_name="Weekday")
    by_hour.to_excel(xw, sheet_name="Hour")
    products.to_excel(xw, sheet_name="Top Products", index=False)
    pay.to_excel(xw, sheet_name="Payments", index=False)
    if cashier is not None:
        cashier.to_excel(xw, sheet_name="Cashiers")

fig, ax = plt.subplots(1, 2, figsize=(13, 4))
ax[0].plot(daily.index, daily.values, marker="o")
ax[0].set_title("Daily revenue (KES)")
ax[0].tick_params(axis="x", rotation=45)
ax[1].barh(products["product"][::-1], products["revenue"][::-1])
ax[1].set_title("Top products by revenue (KES)")
plt.tight_layout()
plt.savefig(OUT / "dantepos_overview.png", dpi=150)
print("\nSaved outputs/dantepos_report.xlsx and outputs/dantepos_overview.png")
