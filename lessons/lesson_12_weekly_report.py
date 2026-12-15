import os
import smtplib
import ssl
from email.message import EmailMessage
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)


def load_data():
    return pd.read_csv(BASE / "data" / "sales_clean.csv", parse_dates=["date"])


def split_weeks(df):
    end = df["date"].max()
    start = end - pd.Timedelta(days=6)
    prev_start = start - pd.Timedelta(days=7)
    this_w = df[(df["date"] >= start) & (df["date"] <= end)]
    last_w = df[(df["date"] >= prev_start) & (df["date"] < start)]
    return this_w, last_w, start, end


def pct(new, old):
    return 0.0 if old == 0 else (new - old) / old * 100


def build_chart(df, end):
    daily = df.set_index("date")["revenue"].resample("D").sum()
    daily = daily[daily.index > end - pd.Timedelta(days=28)]
    plt.figure(figsize=(9, 4))
    plt.plot(daily.index, daily.values, marker="o")
    plt.title("Daily revenue, last 28 days (KES)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    path = OUT / "weekly_chart.png"
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def build_excel(this_w, last_w, start, end):
    path = OUT / f"weekly_report_{end:%Y-%m-%d}.xlsx"
    summary = pd.DataFrame({
        "Metric": ["Revenue (KES)", "Orders", "Average order (KES)"],
        "This week": [this_w["revenue"].sum(), len(this_w), this_w["revenue"].mean()],
        "Last week": [last_w["revenue"].sum(), len(last_w), last_w["revenue"].mean()],
    }).round(0)
    summary["Change %"] = [pct(a, b) for a, b in zip(summary["This week"], summary["Last week"])]
    summary["Change %"] = summary["Change %"].round(1)

    with pd.ExcelWriter(path) as xw:
        summary.to_excel(xw, sheet_name="Summary", index=False)
        (this_w.groupby("branch")["revenue"].agg(["count", "sum"]).round(0)
               .sort_values("sum", ascending=False).to_excel(xw, sheet_name="By Branch"))
        (this_w.groupby("product")["revenue"].agg(["count", "sum"]).round(0)
               .sort_values("sum", ascending=False).to_excel(xw, sheet_name="By Product"))
    return path, summary


def send_email(summary, excel_path, chart_path, start, end):
    user, pwd, to = os.getenv("EMAIL_USER"), os.getenv("EMAIL_PASS"), os.getenv("EMAIL_TO")
    if not all([user, pwd, to]) or "your-16-char" in pwd:
        print("Email not configured in .env, skipping send (report files are in outputs/)")
        return

    msg = EmailMessage()
    msg["Subject"] = f"Weekly sales report {start:%d %b} to {end:%d %b %Y}"
    msg["From"], msg["To"] = user, to
    msg.set_content("Weekly sales summary\n\n" + summary.to_string(index=False)
                    + "\n\nFull report and chart attached.")
    for p, mime in [(excel_path, ("application", "vnd.openxmlformats-officedocument.spreadsheetml.sheet")),
                    (chart_path, ("image", "png"))]:
        msg.add_attachment(p.read_bytes(), maintype=mime[0], subtype=mime[1], filename=p.name)

    ctx = ssl.create_default_context()
    with smtplib.SMTP_SSL(os.getenv("SMTP_HOST", "smtp.gmail.com"),
                          int(os.getenv("SMTP_PORT", 465)), context=ctx) as s:
        s.login(user, pwd)
        s.send_message(msg)
    print("Email sent to", to)


def main():
    df = load_data()
    this_w, last_w, start, end = split_weeks(df)
    chart = build_chart(df, end)
    excel, summary = build_excel(this_w, last_w, start, end)
    print(summary.to_string(index=False))
    print("Saved", excel.name, "and", chart.name)
    send_email(summary, excel, chart, start, end)


if __name__ == "__main__":
    main()
