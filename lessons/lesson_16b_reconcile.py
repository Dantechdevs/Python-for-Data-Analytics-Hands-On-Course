import pandas as pd
from sqlalchemy import text

from dantepos_db import get_engine

engine = get_engine()
SELL = "t.type = 'sell' AND t.status = 'final'"


def run(sql):
    return pd.read_sql_query(text(sql), engine)


print("=== What is in transactions (type, status) ===")
print(run("SELECT type, status, COUNT(*) AS n FROM transactions GROUP BY type, status").to_string(index=False))

print("\n=== Payments by flag (completed sales only) ===")
print(run(f"""
    SELECT tp.is_return, tp.is_advance, tp.payment_type, tp.method,
           COUNT(*) AS n, SUM(tp.amount) AS amount
    FROM transaction_payments tp
    JOIN transactions t ON t.id = tp.transaction_id
    WHERE {SELL}
    GROUP BY tp.is_return, tp.is_advance, tp.payment_type, tp.method""").to_string(index=False))

print("\n=== Sales where payments differ from the sale total ===")
s = run(f"""
    SELECT t.id, DATE(t.transaction_date) AS day, t.payment_status, t.final_total,
           COALESCE(SUM(CASE WHEN tp.is_return = 1 THEN -tp.amount ELSE tp.amount END), 0) AS net_paid,
           COUNT(tp.id) AS n_payments
    FROM transactions t
    LEFT JOIN transaction_payments tp ON tp.transaction_id = t.id
    WHERE {SELL}
    GROUP BY t.id, DATE(t.transaction_date), t.payment_status, t.final_total""")
s[["final_total", "net_paid"]] = s[["final_total", "net_paid"]].apply(pd.to_numeric)
s["diff"] = (s["net_paid"] - s["final_total"]).round(0)
print(s[s["diff"].abs() > 0.5].to_string(index=False) or "none")
print("\nTotal difference:", s["diff"].sum().round(0))

print("\n=== Five largest sales ===")
print(run(f"""
    SELECT t.id, DATE(t.transaction_date) AS day, t.final_total,
           SUM(l.quantity) AS units, COUNT(l.id) AS line_items
    FROM transactions t
    JOIN transaction_sell_lines l ON l.transaction_id = t.id
    WHERE {SELL}
    GROUP BY t.id, DATE(t.transaction_date), t.final_total
    ORDER BY t.final_total DESC LIMIT 5""").to_string(index=False))
