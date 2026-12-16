import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from db_util import get_engine

BASE = Path(__file__).resolve().parent.parent
engine = get_engine(sys.argv[1] if len(sys.argv) > 1 else r"C:\xampp\htdocs\sautimetrics\.env")


def run(sql):
    return pd.read_sql_query(text(sql), engine)


# 1. Per option: does cached = baseline + actual?
o = run("""
    SELECT o.id AS option_id, o.poll_id, o.label,
           o.votes_count AS cached, COALESCE(o.baseline_votes_count, 0) AS baseline,
           COUNT(v.id) AS actual_all,
           SUM(CASE WHEN COALESCE(v.is_flagged, 0) = 0 THEN 1 ELSE 0 END) AS actual_unflagged
    FROM poll_options o
    LEFT JOIN votes v ON v.poll_option_id = o.id
    GROUP BY o.id, o.poll_id, o.label, o.votes_count, o.baseline_votes_count""")
for c in ["cached", "baseline", "actual_all", "actual_unflagged"]:
    o[c] = pd.to_numeric(o[c]).fillna(0).astype(int)
o["cached_minus_actual"] = o["cached"] - o["actual_all"]
o["fits_baseline_plus_actual"] = o["cached"] == o["baseline"] + o["actual_all"]
o["fits_baseline_plus_unflagged"] = o["cached"] == o["baseline"] + o["actual_unflagged"]

print("=== Does cached votes_count = baseline + actual vote rows? ===")
print(f"Options: {len(o)}")
print(f"  match baseline + all votes:       {o['fits_baseline_plus_actual'].sum()}")
print(f"  match baseline + unflagged votes: {o['fits_baseline_plus_unflagged'].sum()}")
print(f"  match actual votes only:          {(o['cached_minus_actual'] == 0).sum()}")
unexplained = o[~(o["fits_baseline_plus_actual"] | o["fits_baseline_plus_unflagged"])]
print(f"  unexplained by either formula:    {len(unexplained)}")
if len(unexplained):
    print(unexplained[["option_id", "poll_id", "label", "cached", "baseline", "actual_all",
                       "actual_unflagged"]].to_string(index=False))

# 2. Votes whose poll or option no longer exists
orph = run("""
    SELECT COUNT(*) AS n FROM votes v
    LEFT JOIN poll_options o ON o.id = v.poll_option_id
    LEFT JOIN polls p ON p.id = v.poll_id
    WHERE o.id IS NULL OR p.id IS NULL OR p.deleted_at IS NOT NULL""")
print("\nVotes pointing at a missing option, missing poll or deleted poll:", int(orph["n"].iloc[0]))

# 3. Vote quality per poll (counts only)
q = run("""
    SELECT v.poll_id, COUNT(*) AS votes,
           SUM(COALESCE(v.is_flagged, 0)) AS flagged,
           SUM(COALESCE(v.otp_verified, 0)) AS otp_verified,
           COUNT(DISTINCT v.device_hash) AS distinct_devices,
           COUNT(DISTINCT v.ip_hash) AS distinct_ips
    FROM votes v GROUP BY v.poll_id ORDER BY votes DESC""")
q["flagged_pct"] = (q["flagged"] / q["votes"] * 100).round(1)
for c in ["votes", "flagged", "otp_verified", "distinct_devices", "distinct_ips"]:
    q[c] = pd.to_numeric(q[c])
q["flagged_pct"] = (q["flagged"] / q["votes"] * 100).round(1)
q["votes_per_device"] = (q["votes"] / q["distinct_devices"].where(q["distinct_devices"] > 0)).round(2)
print("\n=== Vote quality by poll ===")
print(q.to_string(index=False))

# 4. Polls' own total_votes column vs rows
t = run("""
    SELECT p.id AS poll_id, p.total_votes AS poll_total,
           (SELECT COUNT(*) FROM votes v WHERE v.poll_id = p.id) AS vote_rows,
           (SELECT COALESCE(SUM(o.votes_count), 0) FROM poll_options o WHERE o.poll_id = p.id) AS option_sum
    FROM polls p WHERE p.deleted_at IS NULL ORDER BY p.id""")
print("\n=== polls.total_votes vs vote rows vs sum of option counts ===")
print(t.to_string(index=False))

o.to_csv(BASE / "outputs" / "vote_audit_options.csv", index=False)
print("\nSaved outputs/vote_audit_options.csv")
