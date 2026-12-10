# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""ROC and precision-recall curves: a Research Visualization Atlas template.

Shows how well binary classifiers separate two classes across all thresholds.
The ROC panel has the chance diagonal; the precision-recall panel has its own
baseline, the prevalence, which matters when classes are imbalanced. The
legend gives the area under the ROC curve (AUC) and the average precision (AP).

Data (data.csv): one row per case in held-out evaluation data.
  case                category  case identifier
  label               number    true class, 1 or 0
  model_a, model_b    number    one score column per model; higher means class 1

Replace data.csv with your own table, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example scores are synthetic.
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
OUTPUT = HERE / "output" / "roc-pr"
WIDTH_MM, HEIGHT_MM = 120, 60
MODELS = {"model_a": "Model A", "model_b": "Model B"}   # score column: display name
COLORS = ["#0072B2", "#E69F00", "#009E73", "#56B4E9"]    # Okabe–Ito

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


def curves(label, score):
    """ROC and precision-recall points at every distinct score threshold, highest first."""
    order = np.argsort(-score, kind="mergesort")
    label, score = label[order], score[order]
    last = np.r_[np.flatnonzero(np.diff(score)), len(score) - 1]   # last case at each threshold
    tp = np.cumsum(label)[last]
    fp = (last + 1) - tp
    tpr, fpr = tp / label.sum(), fp / (len(label) - label.sum())
    precision = tp / (tp + fp)
    auc = np.trapezoid(np.r_[0, tpr], np.r_[0, fpr])
    ap = np.sum(np.diff(np.r_[0, tpr]) * precision)   # step-wise average precision
    return np.r_[0, fpr], np.r_[0, tpr], tpr, precision, auc, ap


# Data ---------------------------------------------------------------------
with DATA.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
label = np.array([int(r["label"]) for r in rows])
if set(label) != {0, 1}:
    raise SystemExit("label must contain both classes, coded 1 and 0.")
prevalence = label.mean()

# Plot ---------------------------------------------------------------------
fig, (roc, pr) = plt.subplots(1, 2, figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
roc.plot([0, 1], [0, 1], color="#AAAAAA", linewidth=0.5, linestyle=(0, (3, 2)))
pr.axhline(prevalence, color="#AAAAAA", linewidth=0.5, linestyle=(0, (3, 2)))
pr.text(0.55, prevalence + 0.02, f"prevalence {prevalence:.2f}", ha="center", va="bottom", fontsize=5.5, color="#666666")
for i, (column, name) in enumerate(MODELS.items()):
    score = np.array([float(r[column]) for r in rows])
    fpr, tpr, recall, precision, auc, ap = curves(label, score)
    roc.plot(fpr, tpr, color=COLORS[i], linewidth=0.9, label=f"{name}, AUC {auc:.2f}")
    pr.step(np.r_[0, recall], np.r_[precision[0], precision], where="pre", color=COLORS[i], linewidth=0.9,
            label=f"{name}, AP {ap:.2f}")
for ax, (xl, yl) in zip((roc, pr), (("False-positive rate", "True-positive rate"), ("Recall", "Precision"))):
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.02)
    ax.set_aspect("equal")
    ax.set_xlabel(xl)
    ax.set_ylabel(yl)
roc.legend(loc="lower right", handlelength=1.2)
pr.legend(loc="lower left", bbox_to_anchor=(0, 0.16), handlelength=1.2)
fig.suptitle(f"Held-out cases: n = {len(label)}, {label.sum()} positive", fontsize=6, color="#444444", x=0.02, ha="left")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
