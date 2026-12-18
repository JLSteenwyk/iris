"""Render the collection's orbital plot symbol for the plugin and gallery."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse
from pypubfigs import friendly_pal

ROOT = Path(__file__).resolve().parents[1]
NAVY, CREAM = "#0d2b45", "#fffaf1"
_, ROSE, GOLD = friendly_pal("contrast_three")


def draw():
    fig = plt.figure(figsize=(4, 4), facecolor=NAVY)
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, 100), ylim=(0, 100))
    ax.set_axis_off()
    ax.add_patch(Ellipse((50, 50), 90, 42, angle=39, fill=False, lw=7.4, ec=CREAM))
    for x, y, r, fill in (
        (22, 29, 6.7, GOLD),
        (50, 50, 8, GOLD),
        (36, 73, 4.4, CREAM),
        (65, 27, 4.4, CREAM),
        (78, 71, 6.7, ROSE),
    ):
        ax.add_patch(Circle((x, y), r+2, color=NAVY))
        ax.add_patch(Circle((x, y), r, color=fill))
    fig.savefig(ROOT / ".claude-plugin/icon.png", dpi=192)
    fig.savefig(ROOT / "docs/icon.png", dpi=48)
    plt.close(fig)


if __name__ == "__main__":
    draw()
