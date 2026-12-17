import hashlib
import sys
from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import qrcode
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, Polygon, Rectangle

BASE = Path(__file__).resolve().parent.parent
name = " ".join(sys.argv[1:]) or "Daniel Muema Ngwasi"
REPO = "https://github.com/Dantechdevs/Python-for-Data-Analytics-Hands-On-Course"

# ---------- proof-of-work gate: the certificate is only issued if the project outputs exist ----------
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

today = date.today()
cert_id = "DT-PDA-" + hashlib.sha1(f"{name}|{today}|{REPO}".encode()).hexdigest()[:8].upper()

NAVY, GOLD, LIGHT = "#12305c", "#c9a227", "#e9eef6"
W, H = 1169, 827
fig = plt.figure(figsize=(11.69, 8.27))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

# ---------- frame and corner swooshes ----------
ax.add_patch(Rectangle((0, 0), W, H, fc="white", ec="none"))
ax.add_patch(Polygon([(0, H), (330, H), (0, H - 300)], fc=NAVY, ec="none"))
ax.add_patch(Polygon([(0, H), (400, H), (0, H - 360)], fc=GOLD, ec="none", alpha=.85, zorder=0))
ax.add_patch(Polygon([(0, H), (330, H), (0, H - 300)], fc=NAVY, ec="none", zorder=1))
ax.add_patch(Polygon([(W, 0), (W - 300, 0), (W, 240)], fc=NAVY, ec="none"))
ax.add_patch(Polygon([(W, 0), (W - 360, 0), (W, 290)], fc=GOLD, ec="none", alpha=.85, zorder=0))
ax.add_patch(Polygon([(W, 0), (W - 300, 0), (W, 240)], fc=NAVY, ec="none", zorder=1))
ax.add_patch(Rectangle((28, 28), W - 56, H - 56, fill=False, ec=GOLD, lw=3, zorder=3))
ax.add_patch(Rectangle((40, 40), W - 80, H - 80, fill=False, ec=NAVY, lw=1.2, zorder=3))

# ---------- badge (top left) ----------
bx, by = 150, H - 175
for dx in (-1, 1):                                   # ribbon tails
    ax.add_patch(Polygon([(bx + dx * 12, by - 55), (bx + dx * 62, by - 55),
                          (bx + dx * 80, by - 150), (bx + dx * 37, by - 122), (bx + dx * -6, by - 150)],
                         fc=GOLD if dx < 0 else NAVY, ec="white", lw=1.2, zorder=5))
t = np.linspace(0, 2 * np.pi, 49)[:-1]               # scalloped gold edge
r = np.where(np.arange(48) % 2 == 0, 96, 88)
ax.add_patch(Polygon(np.c_[bx + r * np.cos(t), by + r * np.sin(t)], fc=GOLD, ec="#8c6d0f", lw=1.5, zorder=6))
ax.add_patch(Circle((bx, by), 78, fc="white", ec=GOLD, lw=3, zorder=7))
ax.add_patch(Circle((bx, by), 68, fc=NAVY, ec="none", zorder=8))
for k in range(3):                                   # three stars
    ax.text(bx + (k - 1) * 26, by + 44, "\u2605", color=GOLD, ha="center", va="center", fontsize=13, zorder=9)
ax.text(bx, by + 6, "COURSE", color=GOLD, ha="center", va="center", fontsize=17, weight="bold",
        family="serif", zorder=9)
ax.text(bx, by - 22, "Completion", color="white", ha="center", va="center", fontsize=10.5, zorder=9)

# ---------- QR code (top right) linking to the repo ----------
qr = qrcode.QRCode(border=0, box_size=1, error_correction=qrcode.constants.ERROR_CORRECT_M)
qr.add_data(REPO); qr.make(fit=True)
m = np.array(qr.get_matrix(), dtype=float)
qa = fig.add_axes([(W - 250) / W, (H - 270) / H, 150 / W, 150 / H])
qa.imshow(1 - m, cmap="gray", vmin=0, vmax=1, interpolation="nearest"); qa.axis("off")
ax.text(W - 175, H - 290, "Scan to verify the work", ha="center", fontsize=9, color=NAVY)

# ---------- title ----------
ax.text(W / 2, H - 150, "CERTIFICATE", ha="center", va="center", fontsize=54, family="serif", color="#1a1a1a")
ax.text(W / 2 + 150, H - 205, "OF COMPLETION", ha="center", va="center", fontsize=16, color=GOLD,
        family="serif", weight="bold")

ax.text(W / 2, H - 300, "This certificate is presented to", ha="center", fontsize=17, color="#333")
ax.text(W / 2, H - 370, name, ha="center", va="center", fontsize=40, style="italic", family="serif", color=NAVY)
ax.plot([W / 2 - 270, W / 2 + 270], [H - 405, H - 405], color=GOLD, lw=1.6)
ax.text(W / 2, H - 450, "for successfully completing the self-study programme", ha="center", fontsize=15, color="#333")
ax.text(W / 2, H - 500, "Python for Data Analytics: Hands-On", ha="center", va="center", fontsize=28,
        weight="bold", family="serif", color="#1a1a1a")
ax.text(W / 2, H - 545, "Data cleaning \u00b7 SQL \u00b7 aggregation \u00b7 time series \u00b7 visualization \u00b7 statistics \u00b7 "
        "machine learning \u00b7 dashboards \u00b7 automated reporting", ha="center", fontsize=11.5, color="#444")

# ---------- details ----------
ax.text(150, 150, f"Date:  {today:%d %B %Y}", fontsize=14, color="#1a1a1a")
ax.text(150, 118, f"Certificate ID:  {cert_id}", fontsize=14, color="#1a1a1a")
ax.add_patch(Circle((W / 2, 150), 56, fc="white", ec=NAVY, lw=2, zorder=4))
ax.add_patch(Circle((W / 2, 150), 48, fill=False, ec=GOLD, lw=1.2, zorder=4))
ax.text(W / 2, 160, "VERIFIED", ha="center", va="center", fontsize=11, weight="bold", color=NAVY, zorder=5)
ax.text(W / 2, 140, "PROJECT FILES", ha="center", va="center", fontsize=8, color=NAVY, zorder=5)
ax.text(W - 200, 150, "Issued by", ha="right", fontsize=11, color="#555")
ax.text(W - 200, 124, "Dantech Developers", ha="right", fontsize=16, family="serif", weight="bold", color=NAVY)
ax.text(W / 2, 70, "Self-study certificate. Not accredited. Verify the work via the QR code.", ha="center", fontsize=9.5, color="#555", zorder=5)

(BASE / "outputs").mkdir(exist_ok=True)
with PdfPages(BASE / "outputs" / "certificate.pdf") as pdf:
    pdf.savefig(fig)
fig.savefig(BASE / "outputs" / "certificate.png", dpi=130)
print("Saved outputs/certificate.pdf and outputs/certificate.png for", name, "|", cert_id)
