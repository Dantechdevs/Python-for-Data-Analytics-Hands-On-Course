# Case study: auditing a live polling platform

**Context.** SautiMetrics is a Laravel polling platform I built for Kenyan opinion polls. Before publishing any result, I audited the vote data in a local copy of the database using Python, pandas and SQL.

## Questions
1. Do the stored vote counters match the raw vote records?
2. Can the votes be trusted as one-voter-one-vote?

## Findings
- **Counters are consistent.** Poll and option totals match the vote rows once flagged votes (31) are excluded, and no votes point at missing polls or options.
- **Verification is uneven.** 6 of 12 polls have one device per vote and an OTP on (almost) every vote. Those polls hold 462 of 1,418 votes (33%). The other 6 polls hold 956 votes (67%) with missing or heavily repeated device identifiers and no OTP.
- 7 of the 12 polls are labelled demo polls.

## Decision
Results are reported only from polls that pass the verification check. The rest are treated as unverified, and a poll's leader is not named when the gap between the top two options is under 7 percentage points.

## Limitations
- Voters choose to take part, so results describe SautiMetrics voters and not the Kenyan public.
- Unverified does not mean fraudulent. It means one-voter-one-vote cannot be demonstrated from the data.
- Counts only. No voter identifiers are stored in this repository.

## Method
SQL aggregation with SQLAlchemy and pandas, reconciliation of three counters against raw rows, and a rule-based verification check. Code: `lessons/lesson_18*.py`, `lessons/lesson_19_case_study.py`.
