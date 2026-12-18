"""Build the teaching comparisons from public and simulated inputs."""

import argparse
import csv
import json
import shutil
import statistics
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pypubfigs import friendly_pal, theme_simple

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "scientific-plotting"
SKILL = HERE.parents[1] / "skills/scientific-plotting"
sys.path.insert(0, str(SKILL / "scripts"))
import figures as fg

BLUE, ROSE, GOLD = friendly_pal("contrast_three")
INK, MID, PALE = "#172f47", "#445e70", "#d3dce1"


def read(path):
    with path.open(encoding="utf8", newline="") as src:
        return list(csv.DictReader(src))


def save(fig, path):
    fig.savefig(path, metadata={"CreationDate": None, "Creator": "Scientific Visualization Skills"})
    plt.close(fig)


def chart(title, note, height=90):
    fig = plt.figure(figsize=(140 / 25.4, height / 25.4), facecolor="white")
    ax = fig.add_axes((0.16, 0.23, 0.795, 0.56))
    fig.text(0.05, 0.88, title, fontfamily="STIXGeneral", color=INK, fontsize=16, fontweight="bold")
    fig.text(0.05, 0.047, note, color=MID, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set(lw=0.6, color=INK)
    ax.tick_params(labelsize=8.8, colors=INK, width=0.6, length=3)
    ax.grid(axis="y", color=PALE, lw=0.5, zorder=-1)
    ax.set_axisbelow(True)
    return fig, ax


def maize(out):
    raw = read(BASE / "benchmark/botany/brief/maize.csv")
    means = [
        statistics.mean(int(r[c + "_eighths"]) * 0.3175 for r in raw) for c in ("crossed", "self")
    ]
    fig, ax = chart(
        "Mean height of maize seedlings",
        "Darwin, 1876   /   Table XCVII     ·     15 plants per group",
    )
    ax.bar([0, 1], means, color=[BLUE, ROSE], width=0.47)
    ax.set(xlim=(-0.66, 1.66), ylim=(0, 65))
    ax.set_ylabel("Height (cm)", color=INK, fontsize=9.5)
    ax.set_xticks([0, 1], ["Crossed", "Self-fertilised"])
    for x, y in enumerate(means):
        ax.text(x, y + 1.8, f"{y:.2f}", ha="center", color=INK, fontsize=10, fontweight="bold")
    save(fig, out / "means.pdf")


def iris(out):
    raw = read(BASE / "iris/iris.csv")
    fig, ax = chart(
        "Petal and sepal length",
        "Fisher, UCI Iris   /   CC BY 4.0     ·     150 flowers at 123 positions",
        108,
    )
    for sp, shape, color in zip(
        ("setosa", "versicolor", "virginica"), ("o", "D", "s"), (BLUE, ROSE, GOLD), strict=True
    ):
        rows = [r for r in raw if r["species"] == "Iris " + sp]
        ax.scatter(
            [float(r["petal_length_cm"]) for r in rows],
            [float(r["sepal_length_cm"]) for r in rows],
            c=color,
            marker=shape,
            s=20,
            edgecolor=INK,
            linewidth=0.25,
            label=f"I. {sp}",
        )
    ax.legend(
        loc="upper left",
        frameon=False,
        fontsize=8.2,
        labelcolor=INK,
        prop={"style": "italic", "size": 8.2},
    )
    ax.set(xlim=(0.8, 7.1), ylim=(4, 8))
    ax.set_xlabel("Petal length (cm)", color=INK, fontsize=9)
    ax.set_ylabel("Sepal length (cm)", color=INK, fontsize=9)
    save(fig, out / "opaque.pdf")


def anatomy(out):
    """Draw selected construction lines and the botanical key at identical scale."""
    sys.path.insert(0, str(BASE / "iris"))
    from canvas import Canvas, Style
    from flower import iris

    for draft in (True, False):
        p = Canvas(Style("general", 112, {"font": "DejaVu Sans"}), 116)
        p.text(6, 7, "An iris in flower", 13, align="left", bold=True)
        p.text(106, 7, "Construction" if draft else "Anatomy", 9, align="right", c=MID)
        p.rule(6, 13, 106, 13, PALE)
        tips = iris(p, 27, 20, 56)
        if draft:
            for patch in p.ax.patches:
                patch.set_facecolor("none")
                patch.set_edgecolor("#658093")
                patch.set_linewidth(0.37)
                patch.set_alpha(0.67)
            p.rule(55, 16, 55, 109, BLUE, dash=True)
        for label, key, offset in (("Petal", "petal", -5), ("Sepal", "sepal", 6)):
            x, y = tips[key]
            p.line([(25, y + offset), (x - 5, y + offset), (x, y)], INK, 0.6, gid="leader-" + key)
            p.oval(x, y, 1.5, 1.5, ROSE, "white", 0.4, gid="tip-" + key)
            p.text(23, y + offset, label, 9, align="right", bold=True)
        p.text(106, 108, "Schematic", 8, align="right", c=MID)
        p.check()
        path = out / ("construction" if draft else "flower")
        alt = (
            "Unfilled construction lines show the layers of an iris."
            if draft
            else "A flowering iris with upright petals and spreading sepals."
        ) + " Leader dots identify a petal and sepal. Schematic."
        p.fig.savefig(path.with_suffix(".svg"), metadata={"Description": alt, "Date": None})
        fg.group_art(path.with_suffix(".svg"), p.art, alt)
        save(p.fig, path.with_suffix(".pdf"))
        path.with_suffix(".alt.txt").write_text(alt + "\n")
        path.with_suffix(".json").write_text(json.dumps(tips, indent=2) + "\n")


def review(out):
    raw = read(HERE / "samples.csv")
    records = {row["tray"] + "-" + row["item"]: row for row in raw}
    draft = ET.parse(HERE / "draft.svg")
    seen = {
        node.get("id"): (float(node.get("cx")) - 80) / 20 for node in draft.iterfind(".//{*}circle")
    }
    obs = {k: int(r["diameter_mm"]) for k, r in records.items() if r["diameter_mm"] != "NA"}
    if set(obs) != set(seen) or [k for k in obs if obs[k] != seen[k]] != ["II-04"]:
        raise ValueError("The planted position discrepancy changed.")
    means = [
        statistics.mean(v for k, v in obs.items() if k.split("-")[0] == tray)
        for tray in ("I", "II")
    ]
    if Counter(seen.values())[11] != 2 or len(raw) != 10 or means != [14, 12.25]:
        raise ValueError("Check the audit against the new table.")
    fig = plt.figure(figsize=(155 / 25.4, 96 / 25.4), facecolor="white")
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, 155), ylim=(96, 0))
    ax.set_axis_off()

    def text(x, y, s, size=9, color=INK, bold=False, serif=False):
        ax.text(
            x,
            y,
            s,
            fontsize=size,
            va="center",
            fontfamily="STIXGeneral" if serif else "DejaVu Sans",
            fontweight="bold" if bold else "normal",
            color=color,
        )

    text(6, 8, "One draft, four findings", 17, INK, True, True)
    text(113, 8, "SIMULATED DATA", 8.6, BLUE, True)
    data = [
        (
            "01",
            "Direction",
            f"Mean diameter is larger in tray I ({means[0]:.0f} mm) than in tray II",
            f"({means[1]:.2f} mm). The accessible description reverses this.",
        ),
        (
            "02",
            "Position",
            f"II-04 lands at {seen['II-04']:.0f} mm. Its source value is {obs['II-04']} mm.",
            "The axis spans 20 mm between x = 80 and x = 480.",
        ),
        (
            "03",
            "Missing value",
            "II-05 has no diameter. Tray II has four measurements",
            "from five objects. The label gives five measurements.",
        ),
        (
            "04",
            "Coincidence",
            "II-02 and II-03 both measure 11 mm. One symbol hides",
            "the other. Separate them vertically or label the count.",
        ),
    ]
    for i, (n, title, first, second) in enumerate(data):
        y = 17 + i * 18
        ax.plot([6, 149], [y, y], color=PALE, lw=0.67)
        text(6, y + 6, n, 9, ROSE, True)
        text(15, y + 6, title, 9, INK, True)
        text(46, y + 6, first, 9.2)
        text(46, y + 11.5, second, 9.2, MID)
    text(
        6, 91, "Sources    samples.csv    /    draft.svg     ·     Original files unchanged", 8, MID
    )
    save(fig, out / "audit.pdf")


def rebuild_plates(out):
    cfg = json.loads((HERE / "style.json").read_text())

    def plate(name, family, **kwargs):
        folder = out / name
        fg.render(folder, family, journal="nature", width=89, **kwargs)
        return json.loads((folder / "marks.json").read_text())

    unstyled = plate("paired", "paired")
    styled = plate("restyled", "paired", style=cfg)
    if unstyled != styled:
        raise ValueError("Style changed the records or coordinates.")
    shutil.rmtree(out / "paired")
    plate("typical", "distribution")
    data = read(out / "typical/records.csv")
    file = out / "ties.csv"
    with file.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["group", "id", "value"], lineterminator="\n")
        writer.writeheader()
        writer.writerows({**r, "value": 1} for r in data)
    cfg = json.loads((SKILL / "templates/plates/inputs/distribution.json").read_text())
    cfg["simulated"] = True
    marks = plate("ties", "distribution", data=file, settings=cfg)
    if [len(m["members"]) for m in marks] != [20] * 3 or sorted(
        k for m in marks for k in m["members"]
    ) != sorted(r["id"] for r in data):
        raise ValueError("The tie stress case lost records.")
    for folder in ("typical", "ties", "restyled"):
        for item in (out / folder).iterdir():
            # Keep portable exports only. Full diagnostics are available during a rebuild.
            if item.name in ("manifest.json", "preflight.json", "figure.png"):
                item.unlink()
            elif item.suffix == ".csv":
                item.write_bytes(item.read_bytes().replace(b"\r\n", b"\n"))


def main(out):
    out.mkdir(parents=True, exist_ok=False)
    theme_simple(base_size=9)
    matplotlib.rcParams.update(
        {
            "pdf.fonttype": 42,
            "svg.fonttype": "none",
            "svg.hashsalt": "iris-anatomy",
            "savefig.bbox": None,
            "font.family": "DejaVu Sans",
        }
    )
    maize(out)
    iris(out)
    review(out)
    anatomy(out)
    rebuild_plates(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="New directory")
    main(parser.parse_args().out)
