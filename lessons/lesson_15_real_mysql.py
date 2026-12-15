import sys
from pathlib import Path

import pandas as pd
from dotenv import dotenv_values
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import URL

BASE = Path(__file__).resolve().parent.parent
LARAVEL_ENV = Path(r"C:\xampp\htdocs\dantepos\.env")   # credentials live here, not in our code

cfg = dotenv_values(LARAVEL_ENV)
if not cfg.get("DB_DATABASE"):
    sys.exit(f"Could not read DB_DATABASE from {LARAVEL_ENV}")

url = URL.create(
    "mysql+pymysql",
    username=cfg.get("DB_USERNAME") or "root",
    password=cfg.get("DB_PASSWORD") or None,
    host=cfg.get("DB_HOST") or "127.0.0.1",
    port=int(cfg.get("DB_PORT") or 3306),
    database=cfg["DB_DATABASE"],
)
engine = create_engine(url)
insp = inspect(engine)

args = [a for a in sys.argv[1:] if not a.startswith("--")]
show_rows = "--rows" in sys.argv

if not args:
    # ---- Mode 1: list every table with its row count ----
    print("Database:", cfg["DB_DATABASE"], "\n")
    rows = []
    with engine.connect() as c:
        for t in sorted(insp.get_table_names()):
            try:
                n = c.execute(text(f"SELECT COUNT(*) FROM `{t}`")).scalar()
            except Exception:
                n = None
            rows.append((t, n))
    print(pd.DataFrame(rows, columns=["table", "rows"]).to_string(index=False))
    print("\nNext: python lessons/lesson_15_real_mysql.py <table>   (add --rows to preview 5 rows)")
else:
    # ---- Mode 2: inspect one table and export it to CSV ----
    table = args[0]
    if table not in insp.get_table_names():
        sys.exit(f"No table named '{table}'. Run without arguments to list tables.")

    cols = pd.DataFrame([{"column": c["name"], "type": str(c["type"]), "nullable": c["nullable"]}
                         for c in insp.get_columns(table)])
    print(f"Columns in `{table}`:\n")
    print(cols.to_string(index=False))

    fks = insp.get_foreign_keys(table)
    if fks:
        print("\nLinks to other tables:")
        for fk in fks:
            print(" ", fk["constrained_columns"], "->", fk["referred_table"], fk["referred_columns"])

    df = pd.read_sql(text(f"SELECT * FROM `{table}`"), engine)
    out = BASE / "data" / "real" / f"{table}.csv"
    df.to_csv(out, index=False)
    print(f"\nExported {len(df):,} rows to {out.relative_to(BASE)} (git-ignored)")
    if show_rows:
        print("\nFirst 5 rows:\n", df.head().to_string(index=False))
