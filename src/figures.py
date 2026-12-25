#!/usr/bin/env python3
"""Figures generated from results files only.  Never hand edited."""
import csv, json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(ROOT, "results/summary.json")))
os.makedirs(os.path.join(ROOT, "figures"), exist_ok=True)
plt.rcParams.update({"font.size": 8, "axes.spines.top": False,
                     "axes.spines.right": False})

# Fig 1: headline probabilities on a log scale
rows = list(csv.DictReader(open(os.path.join(ROOT, "results/headline.csv"))))
labels = [r["label"].replace(", ", ",\n") for r in rows]
vals = [100 * float(r["probability"]) for r in rows]
lo = [100 * float(r["low"]) for r in rows]; hi=[100*float(r["high"]) for r in rows]
fig, ax = plt.subplots(figsize=(3.4, 3.6))
y = np.arange(len(rows))
ax.barh(y, vals, color="#4a7c59")
ax.errorbar(vals, y, xerr=[[max(v-l,0) for v,l in zip(vals,lo)],[max(h-v,0) for v,h in zip(vals,hi)]],
            fmt="none", ecolor="#333333", elinewidth=0.8, capsize=2)
ax.set_yticks(y, labels, fontsize=6.5)
ax.set_xscale("log")
ax.set_xlabel("Percent (log scale), whiskers are Monte Carlo intervals")
ax.invert_yaxis()
for yi, val in zip(y, vals):
    ax.text(val * 1.4, yi, f"{val:.2g}%", va="center", fontsize=6.5)
ax.set_xlim(1e-7, 1e3)
fig.tight_layout()
fig.savefig(os.path.join(ROOT, "figures/fig_headline.pdf"))
plt.close(fig)

# Fig 2: estimand 1 stress ranges by species
rows = list(csv.DictReader(open(os.path.join(ROOT, "results/stress_estimand1.csv"))))
fig, axes = plt.subplots(1, 2, figsize=(3.4, 2.8), sharey=True)
for ax, key, title in zip(axes, ("p_grey", "p_red"),
                          ("Grey partridge", "Red-legged partridge")):
    vals = [100 * float(r[key]) for r in rows]
    y = np.arange(len(rows))
    ax.barh(y, vals, color="#7a9e43")
    ax.set_xscale("log")
    ax.set_title(title, fontsize=8)
    ax.set_xlabel("Percent of instants", fontsize=7)
    ax.tick_params(labelsize=6.5)
axes[0].set_yticks(np.arange(len(rows)), [r["label"] for r in rows], fontsize=6.5)
axes[0].invert_yaxis()
fig.tight_layout()
fig.savefig(os.path.join(ROOT, "figures/fig_stress.pdf"))
plt.close(fig)

# Fig 3: cumulative gifts and cumulative cost by day
rows = list(csv.DictReader(open(os.path.join(ROOT, "results/by_day.csv"))))
days = [int(r["day"]) for r in rows]
fig, ax = plt.subplots(figsize=(3.4, 2.8))
ax.plot(days, [float(r["cum_units"]) for r in rows], marker="o", ms=3,
        color="#4a7c59", label="Cumulative gift units")
ax.set_xlabel("Day")
ax.set_ylabel("Cumulative gift units", color="#4a7c59")
ax2 = ax.twinx()
ax2.plot(days, [float(r["cum_cost"]) / 1000 for r in rows], marker="s", ms=3,
         color="#b5651d", label="Cumulative cost")
ax2.set_ylabel("Cumulative cost (thousand dollars)", color="#b5651d")
ax2.spines["top"].set_visible(False)
ax.set_xticks(days)
fig.tight_layout()
fig.savefig(os.path.join(ROOT, "figures/fig_cumulative.pdf"))
plt.close(fig)

# Fig 4: true cost by gift, repetitions included
rows = list(csv.DictReader(open(os.path.join(ROOT, "results/gift_table.csv"))))
fig, ax = plt.subplots(figsize=(3.4, 3.2))
vals = [float(r["cost_true_usd"]) / 1000 for r in rows]
y = np.arange(len(rows))
ax.barh(y, vals, color="#8a6d3b")
ax.set_yticks(y, [r["gift"] for r in rows], fontsize=6.5)
ax.set_xlabel("True cost (thousand dollars)")
ax.set_xlim(0, max(vals) * 1.18)
ax.invert_yaxis()
for yi, val in zip(y, vals):
    ax.text(val + 1, yi, f"{val:.2g}", va="center", fontsize=6.5)
fig.tight_layout()
fig.savefig(os.path.join(ROOT, "figures/fig_cost.pdf"))
plt.close(fig)
print("figures written")
