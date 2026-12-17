import sys

import pandas as pd
from sqlalchemy import text

from db_util import get_engine

engine = get_engine(sys.argv[1] if len(sys.argv) > 1 else r"C:\xampp\htdocs\sautimetrics\.env")


def run(sql):
    return pd.read_sql_query(text(sql), engine)


print("=== Poll settings ===")
print(run("""
    SELECT id AS poll_id, status, require_otp, one_vote_per_phone, one_vote_per_device,
           one_vote_per_ip, allow_anonymous, DATE(created_at) AS created
    FROM polls WHERE deleted_at IS NULL ORDER BY id""").to_string(index=False))

print("\n=== Vote timing and which identity fields are filled (counts only) ===")
print(run("""
    SELECT poll_id, COUNT(*) AS votes,
           MIN(created_at) AS first_vote, MAX(created_at) AS last_vote,
           COUNT(DISTINCT DATE(created_at)) AS active_days,
           SUM(user_id IS NOT NULL) AS with_user, COUNT(DISTINCT user_id) AS distinct_users,
           SUM(phone_hash IS NOT NULL) AS with_phone, COUNT(DISTINCT phone_hash) AS distinct_phones,
           SUM(gender IS NOT NULL) AS with_gender, SUM(age_group IS NOT NULL) AS with_age,
           SUM(county_id IS NOT NULL) AS with_county
    FROM votes GROUP BY poll_id ORDER BY votes DESC""").to_string(index=False))

print("\n=== Busiest days for polls 13 to 16 ===")
print(run("""
    SELECT poll_id, DATE(created_at) AS day, COUNT(*) AS votes
    FROM votes WHERE poll_id IN (13, 14, 15, 16)
    GROUP BY poll_id, DATE(created_at) ORDER BY votes DESC LIMIT 6""").to_string(index=False))

print("\n=== Flag reasons ===")
print(run("""
    SELECT flag_reason, COUNT(*) AS n FROM votes
    WHERE is_flagged = 1 GROUP BY flag_reason ORDER BY n DESC""").to_string(index=False))
