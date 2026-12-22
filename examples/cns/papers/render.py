"""Draw three comparisons using Iris's physical canvas, CNS marks and print checks."""

import argparse
import csv
import math
import statistics as st
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "skills/iris/scripts"))
import cns
import editable
from canvas import INK, MID, RULE, Canvas, Style, require, scale, tint

CREDITS = {
    "cell": "Hansen et al., Cell (2026), Fig. 3C, doi:10.1016/j.cell.2026.06.016.",
    "nature": "Kosakamoto et al., Nature (2026), Fig. 1d,e, doi:10.1038/s41586-026-11031-3.",
    "science": "Cook et al., Science (2025), Fig. 6D, doi:10.1126/science.adx2143.",
}
fg = cns.fg
mark = cns.grid.mark


def cell(rows):
    p = Canvas(Style("cell", 85), 60)
    p.heading(2, 3.6, "Indel discrepancies", 52, tag="C")
    p.key(28, 10, "first", "Insertion")
    p.key(48, 10, "second", "Deletion")
    for x, title in [(2, "Assembly"), (19, "Year"), (67, "Ins"), (76, "Del")]:
        p.text(x, 10, title, p.s.small, "left", True)
    project = scale(0, 22, 26, 63)
    for i, row in enumerate(rows):
        name = row["Assembly"]
        y = 16.4 + 6.8 * i
        a, b = (float(row[k]) for k in ("Ins", "Del"))
        if i:
            p.rule(2, y - 3.4, 83, y - 3.4, "#e0e4e8", 0.5)
        p.text(2, y, name, align="left", bold=b > a, span=16)
        p.text(24.5, y, row["Year"], p.s.small, "right", c=MID)
        p.rule(project(a), y, project(b), y, MID, 0.8)
        for k, x, v, role in [("Ins", 71, a, "first"), ("Del", 80, b, "second")]:
            gid = mark(p, name, k, v, project(v), y)
            col, shape = p.s.role(role)
            p.dot(project(v), y, 1.6, col, shape, gid=gid)
            p.text(x, y, row[k], align="right", bold=b > a)
    p.axis(26, 63, 48.7, (0, 22), "Errors per megabase", [0, 5, 10, 15, 20])
    return (
        p,
        (
            "Within-alignment insertion and deletion rates against HG002v1.1 exclude alleles matching the alternate haplotype at heterozygous sites. Lines join rates within each assembly. "
            "Bold type identifies a higher deletion rate. Transcribed from the ten published labels at one decimal place."
        ),
    )


def pack(xs, pitch):
    """Place dots in the nearest unoccupied lane. Never perturb a measured mass."""
    used = []
    for i, x in sorted(enumerate(xs), key=lambda t: t[1]):
        for j in range(len(xs) + 1):
            y = (-1 if j % 2 else 1) * ((j + 1) // 2) * pitch
            if all(math.hypot(x - u, y - v) >= pitch - 0.0001 for _, u, v in used):
                used.append((i, x, y))
                break
    assert len(used) == len(xs)
    return sorted(used)


def nature(rows):
    p = Canvas(Style("nature", 89), 105)
    proj = scale(500, 1600, 13, 62)
    for i, sex in enumerate(["Female", "Male"]):
        top = 3.4 + 39.5 * i
        p.heading(2, top, sex, 32, tag="de"[i])
        p.text(87, top, "30 flies per group", p.s.small, "right", c=MID)
        p.text(28, top, "Mean ± s.e.m.", p.s.small, "left")
        p.rule(23, top, 27, top, INK, 0.65)
        for x in (23, 27):
            p.rule(x, top - 0.55, x, top + 0.55, INK, 0.55)
        p.oval(25, top, 0.78, 0.78, INK, "none")
        for x, txt in [(2, "Yeast"), (65, "Mean"), (76, "P vs 8%")]:
            p.text(x, top + 5, txt, p.s.small, "left", True)
        p.text(13, top + 5, "Body weight (µg)", p.s.small, "left")
        for j, treatment in enumerate(["8", "2", "1"]):
            subset = [
                r
                for r in rows
                if r["sex"] == sex and r["larval_yeast_pct"] == treatment
            ]
            vals = [int(r["weight_ug"]) for r in subset]
            assert len(vals) == 30 and min(vals) >= 500 and max(vals) <= 1600
            y = top + (15.1 + 11.9 * j if i else 12.4 + 9.2 * j)
            color = [INK, p.s.role("first")[0], p.s.role("second")[0]][j]
            p.text(2, y, treatment + "%", align="left", bold=True)
            for idx, x, v in pack([proj(val) for val in vals], 0.91):
                require(
                    abs(v) <= (4.6 if i else 2.75),
                    "Widen vertical intervals to separate these weights.",
                )
                row = subset[idx]
                gid = p.record(
                    row["sheet"] + "-" + row["cell"],
                    x,
                    y + v,
                    vals[idx],
                    field="weight_ug",
                    panel=p.panels[-1],
                )
                p.oval(x, y + v, 0.80, 0.80, tint(color, 0.78), "none", gid=gid)
            mean = st.mean(vals)
            sem = st.stdev(vals) / math.sqrt(len(vals))
            # The black point and whisker are on their own baseline above the raw values.
            ys = y - (5.95 if i else 4.15)
            p.rule(
                proj(mean - sem), ys, proj(mean + sem), ys, INK, 0.8, gid=f"sem-{i}-{j}"
            )
            for v in (mean - sem, mean + sem):
                p.rule(proj(v), ys - 0.58, proj(v), ys + 0.58, INK, 0.55)
            p.oval(proj(mean), ys, 0.78, 0.78, INK, "none", gid=f"mean-{i}-{j}")
            p.text(72, y, f"{mean:.1f}", p.s.small, "right")
            value = [["—", "0.0056", "<0.0001"], ["—", "0.0578", "<0.0001"]][i][j]
            p.text(87, y, value, p.s.small, "right")
        if not i:
            p.rule(2, top + 35.5, 87, top + 35.5, RULE)
    p.axis(
        13,
        62,
        92,
        (500, 1600),
        "Body weight at day 1 (µg)",
        [500, 750, 1000, 1250, 1500],
    )
    return p, (
        "Individual weights of adult Canton-S fruit flies by sex and larval yeast concentration. Each dot represents one fly. "
        "Black points and whiskers above the dots give the recomputed mean and standard error of the mean. "
        "The P values are the published Dunnett comparisons with 8% yeast after one-way ANOVA. The dash marks the reference group."
    )


def science(rows):
    p = Canvas(Style("science", 121), 81)
    p.heading(2, 3.5, "Neuron pairs adjacent across 11 datasets", 115, tag="D")
    fields = ["not specific", "cel_specific", "pristi_specific", "core"]
    labels = ["Not specific", "C. elegans", "P. pacificus", "Shared"]
    cols = ["#9eabb6", p.s.role("second")[0], p.s.role("first")[0], "#243449"]
    counts = Counter((int(r["conserved"]), r["specific_adj"]) for r in rows)
    require(
        {k for _, k in counts} == set(fields) and len(rows) == 2219,
        "Check classifications.",
    )
    p.text(2, 10, "Datasets", p.s.small, "left", True)
    p.text(76, 10, "Total", p.s.small, "right", True)
    p.text(89, 10, "Variable", p.s.small, "right", True)
    p.text(95, 10, "Subset", p.s.small, "left", True)
    p.text(119, 10, "Pairs", p.s.small, "right", True)
    p.rule(2, 12.7, 119, 12.7, RULE)
    project = scale(0, 800, 16, 68)
    for n in range(1, 12):
        y = 16.4 + (n - 1) * 4.65
        p.text(9, y, n, align="right")
        start = 0
        for j, (key, col) in enumerate(zip(fields, cols, strict=True)):
            count = counts[n, key]
            if not count:
                continue
            x, end = project(start), project(start + count)
            gid = p.record(
                n, (x + end) / 2, y, count, kind="count", field=key, panel=p.panels[-1]
            )
            p.box(x, y - 1.49, end - x, 2.98, col, gid=gid)
            start += count
            if j == 0:
                p.text(89, y, count, align="right", c=MID)
            else:
                p.box(91, y - 1, 2, 2, col)
                p.text(95, y, labels[j], align="left", italic=j != 3)
                p.text(119, y, count, align="right", bold=True)
        p.text(76, y, start, align="right", bold=n == 11)
    p.axis(16, 68, 66.3, (0, 800), "Adjacent neuron pairs", [0, 200, 400, 600, 800])
    return p, (
        "Adjacency across electron microscopy datasets. Each bar counts neuron pairs observed adjacent in exactly that many of the 11 series. "
        "Subsets are specific to the named species or shared across all series. Variable pairs have no assigned specificity. These categories come from Data S7. Adjacency does not establish a synapse."
    )


ALTS = {
    "cell": "Only ONT/LC24 has more deletions than insertions, 3.5 versus 2.4 errors per megabase.",
    "nature": "Mean weight at 1% yeast is lower than at 8% for both sexes. The individual measurements overlap across diets.",
    "science": "786 of 2,219 neuron pairs are adjacent in all 11 datasets. At two datasets 34 are P. pacificus specific, and at nine 109 are C. elegans specific.",
}


def render(dest, name):
    source = HERE / "source" / f"{name}.csv"
    with source.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    p, caption = {"nature": nature, "science": science, "cell": cell}[name](rows)
    p.check()
    cns.grid.check_guides(p)
    credit = f"Adapted from {CREDITS[name]} CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)."
    caption += " " + credit
    spec = {
        "family": "evidence_grid",
        "role": "results",
        "journal": name,
        "width_mm": p.w,
        "evidence_sha256": cns.signature(p),
        "powerpoint": editable.save(
            p, dest / "figure.pptx", caption=caption, alt=ALTS[name]
        ),
    }
    spec["powerpoint"]["python-pptx"] = fg.version("python-pptx")
    inputs = {
        "attribution": credit,
        "tables": {},
        "notes": [],
        "inputs": {
            source.name: fg.sha(source),
            "render.py": fg.sha(Path(__file__)),
            "cns.py": fg.sha(Path(cns.__file__)),
            "editable.py": fg.sha(Path(editable.__file__)),
        },
        "mark_labels": {
            m["svg_id"]: f"{m['key']} · {m['field']} · {m['value']}" for m in p.evidence
        },
    }
    proof = fg.save((p, rows, caption, ALTS[name], inputs, spec), dest)
    require(not proof["fixes"], str(proof["fixes"]))
    fg.plt.close(p.fig)


def build(dest):
    for name in CREDITS:
        folder = dest / name
        folder.mkdir()
        render(folder, name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    fg.transaction(parser.parse_args().out, build)
