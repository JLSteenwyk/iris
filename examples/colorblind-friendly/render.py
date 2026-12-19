"""Draw the same four simulated trajectories with and without redundant encodings."""

import argparse
import csv
from collections import Counter
from pathlib import Path

import matplotlib as mpl
import numpy as np
from matplotlib.figure import Figure
from pypubfigs import friendly_pal

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "skills/iris/templates/plates/inputs/time.csv"
SERIES = ("L1", "L2", "L3", "L4")
COLORS = dict(zip(SERIES, friendly_pal("ito_seven")[:4], strict=True))
MARKERS = {"L1": "o", "L2": "s", "L3": "^", "L4": "D"}
LINES = {"L1": "-", "L2": (0, (5, 2)), "L3": (0, (2, 1.5)), "L4": (0, (5, 1.5, 1, 1.5))}
INK = "#172536"


def render(dest, revised):
    with DATA.open(encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    counts = Counter((r["time"], r["value"]) for r in rows)
    fig = Figure(figsize=(125 / 25.4, 85 / 25.4), facecolor="white")
    ax = fig.add_axes([0.13, 0.2, 0.80, 0.61])
    ax.set(xlim=(-0.5, 13.2), ylim=(5.5, 23), xticks=[0, 2, 4, 5, 7, 10, 12],
           yticks=[6, 10, 14, 18, 22], xlabel="Time (days)", ylabel="Leaf span (mm)")
    ax.tick_params(length=3, width=0.6, pad=4)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines["bottom"].set_bounds(0, 12)
    ax.spines["left"].set_bounds(6, 22)
    ax.grid(axis="y", linewidth=0.5, color="#e1e6ea")
    ax.set_axisbelow(True)
    fig.text(.05, .922, "Leaf development", fontsize=12, weight="bold")
    fig.text(.93, .925, "Simulated observations", ha="right", fontsize=8, color="#41576a")
    pending = []
    for key in SERIES:
        group = [r for r in rows if r["id"] == key]
        xs = [int(r["time"]) for r in group]
        ys = [np.nan if r["value"] == "NA" else float(r["value"]) for r in group]
        shape = MARKERS[key] if revised else "o"
        line = LINES[key] if revised else "-"
        color = COLORS[key]
        ax.plot(xs, ys, color=color, linestyle=line, lw=1.35, gid="series-" + key)
        ax.plot([], [], color=color, linestyle=line, lw=1.35, marker=shape, ms=5,
                mec=INK if revised else color, mew=0.55, label=key)
        if revised:
            ax.text(12.44, ys[-1], key, va="center", fontsize=8, weight="bold")
        for row, x, y in zip(group, xs, ys, strict=True):
            if np.isnan(y):
                continue
            shared = counts[row["time"], row["value"]] == 2
            # At a tie, nest one small glyph inside a larger hollow one at the exact value.
            outer = revised and shared and key in ("L2", "L4")
            size = 8 if outer else (3.6 if shared and revised else 5)
            pending.append((outer, key, x, y, shape, color, size))
    for outer, key, x, y, shape, color, size in sorted(pending, key=lambda p: not p[0]):
        ax.plot([x], [y], marker=shape, ms=size, mfc="white" if outer else color,
                mec=color if outer or not revised else INK, mew=1.3 if outer else 0.5,
                zorder=4, gid=f"plant-{key}-day-{x}")
    ax.legend(loc="lower center", bbox_to_anchor=(.46, 1.015), ncols=4, fontsize=8,
              handlelength=2.8, handletextpad=.55, columnspacing=1.8, frameon=False)
    note = "27 of 28 observations. L2 was unmeasured on day 5."
    if revised:
        note += " Nested symbols mark ties."
    fig.text(.05, .035, note, fontsize=7.4)
    fig.savefig(dest.with_suffix(".pdf"), metadata={"CreationDate": None, "Creator": "Iris"})
    svg = dest.with_suffix(".svg")
    fig.savefig(svg, metadata={"Date": None, "Creator": "Iris"})
    svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    folder = parser.parse_args().out
    folder.mkdir(parents=True, exist_ok=False)
    with mpl.rc_context({"font.size": 8, "axes.linewidth": .6, "font.family": "DejaVu Sans",
                         "text.color": INK, "axes.labelcolor": INK, "pdf.fonttype": 42,
                         "svg.fonttype": "none", "svg.hashsalt": "leaf-traces"}):
        render(folder / "color-only", False)
        render(folder / "with-cues", True)
