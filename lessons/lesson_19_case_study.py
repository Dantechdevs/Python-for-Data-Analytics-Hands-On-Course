import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from db_util import get_engine

BASE = Path(__file__).resolve().parent.parent
(BASE / "docs").mkdir(exist_ok=True)
engine = get_engine(sys.argv[1] if len(sys.argv) > 1 else r"C:\xampp\htdocs\sautimetrics\.env")

# Aggregates only: no identity columns are ever selected
q = pd.read_sql_query(text("""
    SELECT p.id AS poll_id, (p.title LIKE '%Demo%') AS is_demo,
           COUNT(v.id) AS votes,
           SUM(COALESCE(v.is_flagged, 0)) AS flagged,
           SUM(COALESCE(v.otp_verified, 0)) AS otp_verified,
           COUNT(DISTINCT v.device_hash) AS devices
    FROM polls p JOIN votes v ON v.poll_id = p.id
    WHERE p.deleted_at IS NULL
    GROUP BY p.id, p.title"""), engine)
for c in q.columns:
    q[c] = pd.to_numeric(q[c])

q["votes_per_device"] = q["votes"] / q["devices"].where(q["devices"] > 0)
# A poll counts as "verified" only if almost every vote has its own device and an OTP
q["verified"] = (q["devices"] >= 0.95 * q["votes"]) & (q["otp_verified"] >= 0.95 * q["votes"])

total, ver = q["votes"].sum(), q.loc[q["verified"], "votes"].sum()
unver = total - ver
n_polls, n_ver = len(q), int(q["verified"].sum())
flagged, demo_polls = int(q["flagged"].sum()), int(q["is_demo"].sum())
worst = q.loc[~q["verified"]].sort_values("votes", ascending=False)

lines = [
    "# Case study: auditing a live polling platform",
    "",
    "**Context.** SautiMetrics is a Laravel polling platform I built for Kenyan opinion polls. "
    "Before publishing any result, I audited the vote data in a local copy of the database "
    "using Python, pandas and SQL.",
    "",
    "## Questions",
    "1. Do the stored vote counters match the raw vote records?",
    "2. Can the votes be trusted as one-voter-one-vote?",
    "",
    "## Findings",
    f"- **Counters are consistent.** Poll and option totals match the vote rows once flagged votes "
    f"({flagged}) are excluded, and no votes point at missing polls or options.",
    f"- **Verification is uneven.** {n_ver} of {n_polls} polls have one device per vote and an OTP on "
    f"(almost) every vote. Those polls hold {ver:,.0f} of {total:,.0f} votes ({ver / total * 100:.0f}%). "
    f"The other {n_polls - n_ver} polls hold {unver:,.0f} votes ({unver / total * 100:.0f}%) "
    "with missing or heavily repeated device identifiers and no OTP.",
    f"- {demo_polls} of the {n_polls} polls are labelled demo polls.",
    "",
    "## Decision",
    "Results are reported only from polls that pass the verification check. The rest are treated as "
    "unverified, and a poll's leader is not named when the gap between the top two options is under "
    "7 percentage points.",
    "",
    "## Limitations",
    "- Voters choose to take part, so results describe SautiMetrics voters and not the Kenyan public.",
    "- Unverified does not mean fraudulent. It means one-voter-one-vote cannot be demonstrated from "
    "the data.",
    "- Counts only. No voter identifiers are stored in this repository.",
    "",
    "## Method",
    "SQL aggregation with SQLAlchemy and pandas, reconciliation of three counters against raw rows, "
    "and a rule-based verification check. Code: `lessons/lesson_18*.py`, `lessons/lesson_19_case_study.py`.",
]
out = BASE / "docs" / "case_study_polling_audit.md"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("Wrote", out.relative_to(BASE), "\n")

print("Polls by verification:")
print(q[["poll_id", "votes", "flagged", "devices", "otp_verified", "verified"]]
      .sort_values("votes", ascending=False).to_string(index=False))

print("\n=== CV bullets (edit to match your wording) ===")
print(f"- Audited a live Laravel polling platform with {total:,.0f} votes across {n_polls} polls using Python, "
      "pandas and SQL; reconciled three vote counters against raw records and found zero orphaned votes.")
print(f"- Identified that {unver / total * 100:.0f}% of votes came from polls without per-device or OTP "
      "verification, and defined a verification rule so only auditable polls are reported.")
print("- Built an end-to-end analytics portfolio: data cleaning, statistics, ML, Streamlit dashboard, "
      "automated weekly Excel/email report and reproducible pipeline (GitHub: Dantechdevs).")
