"""Rebuild the three publication studies. Run with Iris requirements installed."""

import csv
import os
import sys
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "skills/iris/templates/plates"))
os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("SOURCE_DATE_EPOCH", "1797724800")
import drawing as art
import matplotlib as mpl
import matplotlib.pyplot as plt
from canvas import Canvas, Style, scale
from drawing import blue, ink, muted, rule, teal, white, wine

DATA = HERE / "data"
OUT = HERE / "figures"
W, H = 178, 149
CLASSES = {
    "Specialist": (wine, "diamond"),
    "Standard": (blue, "circle"),
    "Generalist": (teal, "square"),
}


def read(key):
    with (DATA / f"{key}.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def txt(
    p, x, y, val, size=8, a="left", b=False, c=ink, italic=False, serif=False, gid=None
):
    obj = p.text(x, y, val, size, a, b, c, italic, gid)
    if serif:
        obj.set_fontfamily("DejaVu Serif")
    return obj


def panel(p, x, y, key, title):
    txt(p, x, y, key, 10.6, b=True, gid=f"panel-{key}")
    txt(p, x + 5.4, y, title, 9, b=True)


def start(i, field, title, source, doi):
    p = Canvas(Style(width=W, settings={"font": "DejaVu Sans"}), H)
    p.fig.set_dpi(180)
    mpl.rcParams.update(
        {
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
            "svg.hashsalt": "iris-real-studies",
            "pdf.compression": 9,
        }
    )
    txt(p, 5, 5.7, f"0{i}    /    {field}", 7.5, b=True, c=blue)
    txt(p, 173, 5.7, source, 7.5, "right", c=muted)
    txt(p, 4.65, 14.1, title, 18.9, serif=True)
    p.rule(5, 21, 173, 21, ink, 0.66)
    p.rule(5, 139.5, 173, 139.5, rule, 0.55)
    txt(p, 5, 144, "Iris   /   Scientific figures", 7.2, b=True, c=blue)
    txt(p, 173, 144, "doi.org/" + doi, 7.4, "right", c=muted).set_url(
        "https://doi.org/" + doi
    )
    return p


def call(p, pts, c=muted):
    p.line(pts, c, 0.48)
    p.oval(*pts[0], 0.97, 0.97, c, white, 0.29)


def yeast():
    rows = sorted(read("yeast"), key=lambda r: int(r["row"]))
    groups = {k: [int(r["breadth"]) for r in rows if r["class"] == k] for k in CLASSES}
    bins = {i: [r for r in rows if int(r["breadth"]) == i] for i in range(19)}
    split = bins[5]
    counts = [sum(r["class"] == k for r in split) for k in CLASSES]
    if (
        len(rows) != 853
        or counts != [3, 61, 0]
        or len(bins[17]) != 1
        or max(map(len, bins.values())) > 108
    ):
        raise ValueError(
            "The paper-specific annotations need review against the source."
        )
    p = start(
        1,
        "BUDDING YEAST",
        "Five carbon sources, two classifications",
        "Opulente et al.   /   Science   /   2024",
        "10.1126/science.adj4503",
    )
    panel(p, 5, 26, "a", "Budding cell")
    anchors = art.yeast(p, 23, 43.4, 0.628)
    call(p, [anchors["neck"], (35, 40.5), (39, 40.5)])
    txt(p, 40, 40.5, "Neck", 7.4, c=muted)
    call(p, [anchors["scar"], (8.7, 42), (8.7, 36.3)])
    txt(p, 5.2, 34, "Bud scar", 7.35, c=muted)
    txt(p, 40, 32, "Bud", 7.4, c=muted)
    call(p, [anchors["bud"], (39.1, 32)])
    panel(p, 59, 26, "b", "Median number of carbon sources used")
    txt(p, 173, 26, f"{len(rows)} records", 7.8, "right", c=muted)
    for i, (name, values) in enumerate(groups.items()):
        y = 34.1 + 8.15 * i
        col, shape = CLASSES[name]
        p.dot(60.6, y, 1.92, col, shape)
        txt(p, 64.1, y, name, 8.15, b=True)
        txt(p, 102, y, f"n = {len(values)}", 7.75, "right", c=muted)
        m = int(median(values))
        for j in range(18):
            p.box(
                107 + j * 3.09,
                y - 1.64,
                2.2,
                3.28,
                col if j < m else "#f1f4f6",
                col if j < m else rule,
                0.4,
                0.34,
                gid=f"count-{name}-{j + 1}",
            )
        txt(p, 173, y, m, 10.6, "right", True)
    p.rule(5, 58, 173, 58, rule, 0.6)
    panel(p, 5, 63.2, "c", "Carbon breadth of each worksheet record")
    txt(p, 173, 63.2, "One symbol per record, four per full row", 7.8, "right", c=muted)
    pos = scale(0, 18, 10, 168)
    bottom = 119.7
    p.rule(5.5, bottom, 172.5, bottom, ink, 0.55)
    for k, g in bins.items():
        x = pos(k)
        p.rule(x, bottom, x, bottom + 1.25, ink, 0.54)
        txt(p, x, bottom + 3.6, k, 7.5, "center", k == 5, wine if k == 5 else ink)
        g.sort(key=lambda r: list(CLASSES).index(r["class"]), reverse=True)
        for j, r in enumerate(g):
            col, shape = CLASSES[r["class"]]
            n = min(4, len(g) - 4 * (j // 4))
            xx = x + (j % 4 - (n - 1) / 2) * 1.69
            yy = bottom - 1.7 - j // 4 * 1.65
            p.dot(
                xx,
                yy,
                1.03 if shape != "diamond" else 1.23,
                col,
                shape,
                gid="record-" + r["row"],
            )
        if k != 5:
            txt(
                p,
                x,
                bottom - 1.7 - ((len(g) - 1) // 4) * 1.65 - 3.3 if g else bottom - 3.4,
                len(g),
                7.1,
                "center",
                c=muted,
            )
    txt(p, 7, 73, f"{len(split)} records at five sources", 8.4, b=True)
    txt(p, 7, 78.4, f"{counts[0]} specialists and {counts[1]} standard", 7.9, c=muted)
    call(p, [(pos(5) + 1, 91.15), (pos(5) + 1, 86), (42, 81.5)], wine)
    txt(p, 132, 77, "Only one record", 8.15, b=True)
    txt(p, 132, 82, "used 17 sources.", 7.9, c=muted)
    call(p, [(pos(17), 111), (pos(17), 87), (154, 84.5)], teal)
    txt(p, 89, 129, "Carbon sources used out of 18 tested", 8.45, "center", True)
    txt(
        p,
        89,
        135,
        "The authors used a permutation test to assign classes. The drawing is schematic.",
        7.75,
        "center",
        c=muted,
    )
    return p


def flight():
    rows = sorted(read("flight"), key=lambda r: -int(r["km"]))
    longest = rows[0]
    if longest["id"] != "E7" or len(rows) != 9:
        raise ValueError("Review flight annotation.")
    p = start(
        2,
        "BAR-TAILED GODWIT",
        "Across the Pacific in eight days",
        "Gill et al.   /   Proc. R. Soc. B   /   2009",
        "10.1098/rspb.2008.1142",
    )
    panel(p, 5, 26, "a", "Southbound from Alaska")
    art.bird(p, 7.0, 29.1, 0.55)
    txt(p, 40, 63, "Limosa lapponica baueri", 8.25, "center", italic=True, serif=True)
    alaska, nz = art.globe(p, 136, 43.7, 19.1, DATA / "land.geojson")
    for pt, lbl, yy in [(alaska, "Alaska", 30), (nz, "New Zealand", 59)]:
        p.line([pt, (151, yy), (153.15, yy)], ink, 0.53)
        p.oval(*pt, 1.97, 1.97, wine, white, 0.5)
        txt(p, 154.5, yy, lbl, 7.15, "left", True)
    txt(p, 80.3, 34, "Bird " + longest["id"], 8.25, b=True, c=wine)
    txt(p, 80.3, 42, f"{int(longest['km']):,} km", 13.4, c=wine, serif=True)
    txt(p, 80.3, 48.4, f"in {longest['days']} days", 9.7, b=True)
    txt(p, 80.3, 55.2, "Longest track", 7.7, c=muted)
    txt(p, 80.3, 59.4, "of the nine birds", 7.7, c=muted)
    p.rule(5, 68.5, 173, 68.5, rule, 0.55)
    panel(p, 5, 74, "b", "Track distance (km)")
    panel(p, 84, 74, "c", "Time (days)")
    txt(p, 126.2, 74, "Track endpoint", 8.6, b=True)
    dx = scale(0, 12000, 15, 66)
    tx = scale(5, 10, 85.8, 114.8)
    for fun, ticks in [(dx, [0, 4000, 8000, 12000]), (tx, [5, 6, 7, 8, 9, 10])]:
        for n in ticks:
            x = fun(n)
            p.rule(x, 83.5, x, 128.1, "#d3dfe6", 0.4)
            txt(p, x, 80.3, f"{n:,}", 7.15, "center", c=muted)
    for j, row in enumerate(rows):
        k = row["id"]
        d = int(row["km"])
        t = float(row["days"])
        y = 86 + 4.97 * j
        lost = row["report"] == "last signal"
        key = k == "E7"
        color = wine if key else blue
        txt(p, 5.2, y, k, 8, b=True, c=color)
        p.rule(dx(0), y, dx(d), y, color if key else "#869daf", 1.05 if key else 0.72)
        for x, field in ((dx(d), "km"), (tx(t), "days")):
            p.dot(
                x,
                y,
                1.93 if not lost else 2.05,
                color,
                "diamond" if lost else "circle",
                open=lost,
                gid=f"{field}-{k}",
            )
        txt(p, 80.5, y, f"{d:,}", 7.75, "right", key, wine if key else ink)
        txt(p, 122.9, y, row["days"], 7.75, "right", key, wine if key else ink)
        txt(p, 126.2, y, row["endpoint"], 7.35, b=key, c=wine if key else ink)
    p.dot(6.5, 134.2, 1.92, blue)
    txt(p, 9.5, 134.2, "First landfall", 7.65)
    p.dot(36, 134.2, 2.05, blue, "diamond", True)
    txt(p, 39.1, 134.2, "Last signal", 7.65)
    txt(
        p,
        173,
        134.2,
        "2006–07   /   Intermittent tracking. Map shows E7’s start and end regions.",
        7.35,
        "right",
        c=muted,
    )
    return p


def transit():
    rows = sorted(read("transit"), key=lambda r: r["planet"])
    p = start(
        3,
        "TRAPPIST-1",
        "Seven planets crossing one star",
        "Agol et al.   /   Planet. Sci. J.   /   2021",
        "10.3847/PSJ/abd022",
    )
    panel(p, 5, 26, "a", "Transit geometry")
    txt(
        p,
        173,
        26,
        "Planet size and path offset to scale within each disc",
        7.75,
        "right",
        c=muted,
    )
    centers = [26 + 23 * i for i in range(7)]
    for x, row in zip(centers, rows):
        k = row["planet"]
        txt(p, x, 32, k, 8.75, "center", True)
        art.transit(p, x, 44, 9.18, row)
        txt(p, x, 58, f"{float(row['depth_pct']):.3f}%", 8, "center", True)
        txt(p, x, 63.2, f"{float(row['duration_min']):.1f} min", 7.8, "center")
    txt(p, 5, 58, "Depth", 7.4, c=muted)
    txt(p, 5, 63.2, "Time", 7.4, c=muted)
    p.rule(5, 69, 13, 69, ink, 0.57)
    txt(p, 15, 69, "Transit chord", 7.4, c=muted)
    p.rule(45, 69, 53, 69, "#946548", 0.49, True)
    txt(p, 55, 69, "Stellar diameter", 7.4, c=muted)
    txt(
        p,
        173,
        69,
        "Depth is the fraction of the stellar disc covered.",
        7.4,
        "right",
        c=muted,
    )
    p.rule(5, 73.5, 173, 73.5, rule, 0.55)
    panel(p, 5, 78.7, "b", "Planet density relative to Earth")
    txt(
        p,
        173,
        78.7,
        "Reported estimates and uncertainties (Table 6)",
        7.75,
        "right",
        c=muted,
    )
    sy = scale(0.65, 1.09, 125, 84)
    p.rule(15.2, 84, 15.2, 125, ink, 0.54)
    for val in [0.7, 0.8, 0.9, 1]:
        y = sy(val)
        txt(p, 13, y, f"{val:.1f}", 7.6, "right", c=muted)
        p.rule(14.2, y, 15.2, y, ink, 0.56)
        if val != 1:
            p.rule(15.4, y, 172.6, y, "#dae2e9", 0.46)
    for v, name in [(1, "Earth"), (0.713, "Mars")]:
        y = sy(v)
        p.rule(15.4, y, 173, y, muted, 0.53, True)
        txt(p, 172.7 if v == 1 else 154, y - 2.45, name, 7.2, "right", True, muted)
    near = []
    for x, row in zip(centers, rows):
        k = row["planet"]
        rho = float(row["rho_earth"])
        lo = rho - float(row["rho_minus"])
        hi = rho + float(row["rho_plus"])
        if lo <= 1 <= hi:
            near.append(k)
        col = wine if k in near else blue
        p.rule(x, sy(lo), x, sy(hi), col, 1.16, gid="interval-" + k)
        for endpoint in (lo, hi):
            p.rule(x - 1.35, sy(endpoint), x + 1.35, sy(endpoint), col, 0.81)
        p.dot(
            x,
            sy(rho),
            2.26,
            col,
            "diamond" if k in near else "circle",
            gid="density-" + k,
        )
        txt(p, x, sy(hi) - 2.95, row["rho_earth"], 7.6, "center", True, col)
        txt(p, x, 127.1, k, 8.85, "center", True)
    if near != ["b", "c"] or not all(float(r["rho_earth"]) < 1 for r in rows):
        raise ValueError("Review the density comparison.")
    txt(
        p,
        89,
        134.5,
        "All seven estimates fall below Earth’s density. The intervals for b and c include it.",
        8.15,
        "center",
        True,
    )
    return p


def main():
    OUT.mkdir(exist_ok=True)
    for key, render in [("yeast", yeast), ("flight", flight), ("transit", transit)]:
        p = render()
        p.check()
        for fmt in ("pdf", "svg", "png"):
            p.fig.savefig(OUT / f"{key}.{fmt}", dpi=360, facecolor=white)
        plt.close(p.fig)
        print("Rendered", key, flush=True)


if __name__ == "__main__":
    main()
