import sys
from datetime import date
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

BASE = Path(__file__).resolve().parent.parent
name = " ".join(sys.argv[1:]) or "Dantech Developers"

checks = {
    "L3 Cleaning": BASE / "data" / "sales_clean.csv",
    "L6 Visualization": BASE / "outputs" / "01_monthly_revenue.png",
    "L8 Machine learning": BASE / "outputs" / "customer_clusters.csv",
    "L9 Capstone report": BASE / "outputs" / "sales_report.xlsx",
    "L10 Solutions": BASE / "outputs" / "07_avg_discount_branch.png",
    "L12 Weekly report": next((BASE / "outputs").glob("weekly_report_*.xlsx"), BASE / "missing"),
}
missing = [k for k, p in checks.items() if not p.exists()]
if missing:
    print("Not yet. Missing proof of work for:", ", ".join(missing))
    sys.exit(1)

fig = plt.figure(figsize=(11.69, 8.27))
ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
ax.add_patch(plt.Rectangle((0.03, 0.04), 0.94, 0.92, fill=False, lw=4, ec="#1f4e79"))
ax.text(.5, .78, "CERTIFICATE OF COMPLETION", ha="center", fontsize=34, weight="bold", color="#1f4e79")
ax.text(.5, .66, "This certifies that", ha="center", fontsize=16)
ax.text(.5, .56, name, ha="center", fontsize=32, style="italic")
ax.text(.5, .45, "has completed the self-study course", ha="center", fontsize=16)
ax.text(.5, .37, "Python for Data Analytics: Hands-On", ha="center", fontsize=24, weight="bold")
ax.text(.5, .28, "Cleaning, aggregation, time series, visualization, statistics, machine learning, reporting",
        ha="center", fontsize=12)
ax.text(.5, .16, f"Date: {date.today():%d %B %Y}", ha="center", fontsize=14)
ax.text(.5, .09, "Self-study certificate. Not accredited. Verified by project files in this repository.",
        ha="center", fontsize=10, color="gray")
with PdfPages(BASE / "outputs" / "certificate.pdf") as pdf:
    pdf.savefig(fig)
print("Saved outputs/certificate.pdf for", name)
