import sys
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

LARAVEL_ENV = Path(r"C:\xampp\htdocs\dantepos\.env")


def get_engine():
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
    return create_engine(url)
