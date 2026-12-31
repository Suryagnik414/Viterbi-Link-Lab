"""Save the full numerical output and a compact, deterministic vector figure."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def save(title, xlabel, ylabel, x, series, summary, log=False):
    out = Path("results")
    out.mkdir(exist_ok=True)
    columns = [x, *series.values()]
    if not all(np.isfinite(c).all() for c in columns):
        raise ValueError("Non-finite output")
    with (out / "samples.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow([xlabel, *series])
        writer.writerows(zip(*columns, strict=True))
    print(summary)
    (out / "summary.txt").write_text(summary + "\n", encoding="utf-8")
    plt.rcParams.update(
        {
            "svg.fonttype": "none",
            "svg.hashsalt": "ece",
            "font.family": "DejaVu Sans",
            "path.simplify_threshold": 0.5,
            "text.color": "#ecf6ff",
            "axes.labelcolor": "#c2d5ed",
            "xtick.color": "#c2d5ed",
            "ytick.color": "#c2d5ed",
        }
    )
    fig, ax = plt.subplots(figsize=(10.5, 5.2), facecolor="#081324")
    fig.subplots_adjust(left=0.115, right=0.965, bottom=0.17, top=0.76)
    ax.set_facecolor("#0c1b30")
    ax.set_axisbelow(True)
    ax.grid(color="#233750", linewidth=0.8)
    for sp in ax.spines.values():
        sp.set_visible(False)
    if log:
        ax.set_yscale("log")
    for j, ((name, y), color) in enumerate(
        zip(series.items(), ["#52f1d0", "#ffb563", "#ae9fff", "#66bafa"])
    ):
        ax.plot(
            x,
            y,
            color=color,
            label=name,
            linewidth=2 if j == 0 else 1.8,
            marker="o" if len(x) < 35 else None,
            markersize=5,
            alpha=0.96,
        )
    ax.margins(x=0.015)
    ax.set_xlabel(xlabel, labelpad=9)
    ax.set_ylabel(ylabel, labelpad=9)
    fig.text(0.09, 0.89, title, fontsize=17, weight="bold")
    ax.legend(
        loc="lower left",
        bbox_to_anchor=(-0.02, 1.01),
        ncol=len(series),
        frameon=False,
        fontsize=10,
    )
    fig.savefig(out / "plot.svg", metadata={"Date": None})
    plt.close(fig)
