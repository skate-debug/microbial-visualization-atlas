# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Kaplan-Meier survival curve: a Research Visualization Atlas template.

Shows the estimated probability of remaining event-free over time for each
group, with 95% confidence bands, censored observations marked and the
number at risk below. Bands use the Greenwood variance on the log scale, as
R's survfit does by default.

Data (data.csv): one row per subject.
  subject    category  subject identifier
  group      category  group compared
  time_days  number    time from origin to event or censoring
  event      number    1 if the event happened, 0 if censored

Replace data.csv with your own table in the same shape, edit the settings,
then run:  python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example data are synthetic.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "survival"
WIDTH_MM, HEIGHT_MM = 89, 72
X_LABEL = "Days since inoculation"
Y_LABEL = "Fraction of hosts surviving"
RISK_TIMES = [0, 10, 20, 30, 40, 50, 60]   # times for the number-at-risk table
COLORS = ["#0072B2", "#E69F00", "#009E73", "#56B4E9"]  # Okabe–Ito

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 7, "axes.labelsize": 7, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5,
    "legend.fontsize": 6.5, "legend.frameon": False,
    "axes.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
    "svg.fonttype": "none",   # text stays editable in vector editors
    "pdf.fonttype": 42,       # embeds TrueType fonts, as most journals require
    "svg.hashsalt": "atlas",  # stable element ids between runs
})

# Data ---------------------------------------------------------------------
with DATA.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
groups = list(dict.fromkeys(r["group"] for r in rows))


def kaplan_meier(time, event):
    """Product-limit estimate with 95% log-scale Greenwood bands, stepping at each event time."""
    times, surv, low, high = [0.0], [1.0], [1.0], [1.0]
    s, greenwood = 1.0, 0.0
    for t in np.unique(time[event == 1]):
        at_risk = np.sum(time >= t)
        deaths = np.sum((time == t) & (event == 1))
        s *= 1 - deaths / at_risk
        greenwood += deaths / (at_risk * (at_risk - deaths)) if at_risk > deaths else np.inf
        se = np.sqrt(greenwood)
        times.append(t)
        surv.append(s)
        low.append(s * np.exp(-1.96 * se) if s > 0 else 0.0)
        high.append(min(1.0, s * np.exp(1.96 * se)) if s > 0 else 0.0)
    return np.array(times), np.array(surv), np.array(low), np.array(high)


# Plot ---------------------------------------------------------------------
fig, (ax, table) = plt.subplots(2, 1, figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), sharex=True,
                                gridspec_kw={"height_ratios": [4, 1]}, layout="constrained")
for i, g in enumerate(groups):
    time = np.array([float(r["time_days"]) for r in rows if r["group"] == g])
    event = np.array([int(r["event"]) for r in rows if r["group"] == g])
    t, s, low, high = kaplan_meier(time, event)
    end = time.max()
    t_step, s_step = np.r_[t, end], np.r_[s, s[-1]]
    ax.fill_between(t_step, np.r_[low, low[-1]], np.r_[high, high[-1]], step="post", color=COLORS[i], alpha=0.15, linewidth=0)
    ax.step(t_step, s_step, where="post", color=COLORS[i], linewidth=1, label=f"{g} (n = {len(time)})")
    censored = time[event == 0]
    ax.scatter(censored, s[np.searchsorted(t, censored, side="right") - 1], marker="|", s=10, color=COLORS[i], linewidths=0.6)
    for x in RISK_TIMES:
        table.text(x, len(groups) - 1 - i, str(int(np.sum(time >= x))), ha="center", va="center", fontsize=6, color=COLORS[i])
ax.set_ylim(0, 1.03)
ax.set_ylabel(Y_LABEL)
ax.legend(loc="lower left", handlelength=1.4)
table.set_yticks(range(len(groups)), groups[::-1])
table.set_ylim(-0.6, len(groups) - 0.4)
table.set_xticks(RISK_TIMES)
table.set_xlabel(X_LABEL)
table.set_title("Number at risk", fontsize=6, loc="left", color="#444444")
table.tick_params(axis="y", length=0)
table.spines["left"].set_visible(False)
ax.set_xlim(-1, max(RISK_TIMES) + 1)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
