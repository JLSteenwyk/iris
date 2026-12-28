"""Inspect real print geometry. No renderer imports or plot transforms are used."""

import csv
import statistics as stats
import sys
from collections import defaultdict
from itertools import pairwise
from pathlib import Path
from xml.etree import ElementTree

import numpy as np
import pymupdf
from proofs import SCRIPTS, check, proof, read

sys.path.insert(0, str(SCRIPTS))
import check_alignment
import check_profile

PT = 72 / 25.4
ROOT = Path(__file__).resolve().parents[2]
INPUT = SCRIPTS.parent / "templates/plates/inputs"


def csv_rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def close(a, b, tol=0.001):
    check(abs(a - b) <= tol, f"Expected {b}, found {a} in export.")


def match(items, expected, tol=0.001):
    for a, b in zip(sorted(items), sorted(expected), strict=True):
        close(a, b, tol)


def only(items):
    (row,) = items
    return row


def cx(rect):
    return (rect[0] + rect[2]) / 2


def cy(rect):
    return (rect[1] + rect[3]) / 2


def calibration(a, b, low, high):
    return lambda t: low + (t - a) * (high - low) / (b - a)


class Print:
    def __init__(self, folder):
        self.root = folder
        with pymupdf.open(folder / "figure.pdf") as doc:
            page = doc[0]
            self.paths = page.get_cdrawings()
            self.bounds = [
                (w[0], cy(w), w[2], w[4].replace("−", "-")) for w in page.get_text("words")
            ]
            self.words = [((x0 + x1) / 2, y, t) for x0, y, x1, t in self.bounds]
            self.text = " ".join(w[2] for w in self.words)
            self.width = page.rect.width / PT

    def strokes(self, width):
        return [
            p["rect"] for p in self.paths if p["type"] == "s" and abs(p["width"] - width) < 0.001
        ]

    def dots(self, shape, *, start=0):
        return [
            p["rect"]
            for p in self.paths
            if p["type"] == "fs"
            and abs(p["width"] - 0.58) < 0.001
            and p["items"][0][0] == shape
            and cy(p["rect"]) > start
        ]

    def x(self, low, high):
        def tick(value):
            # One mm vertical ticks with a numeric label beneath.
            return only(
                a
                for a, b, c, d in self.strokes(0.55)
                if abs(a - c) < 0.01
                and abs(d - b - PT) < 0.01
                and any(
                    text == str(value) and abs(x - a) < 0.4 and 7 < y - b < 12
                    for x, y, text in self.words
                )
            )

        return calibration(tick(low), tick(high), low, high)

    def row(self, label):
        return only(y for x, y, text in self.words if text == label and x < 17)

    def check_labels(self, *labels):
        for label in labels:
            check(label in self.text, f"Missing {label} in printed labels.")


def endpoints(p, pairs, names):
    """Read condition names next to marks and trace every printed connector end to end."""
    top = min(cy(dot) for row in pairs for dot in row if dot) - 2
    bottom = max(cy(dot) for row in pairs for dot in row if dot) + 2
    words = [(x0, y, x1, t) for x0, y, x1, t in p.bounds if top < y < bottom and t in names]
    if not words:
        p.check_labels(" ".join(names))
    else:
        for pair in pairs:
            for dot, label in zip(pair, names, strict=True):
                if dot is None:
                    continue
                # The descender in "Early" shifts its font box 0.6 pt from the
                # optical center. Adjacent tied endpoints are 6.2 pt apart.
                word = only(
                    w
                    for w in words
                    if w[3] == label
                    and abs(w[1] - cy(dot)) < 0.8
                    and abs(min(abs(w[0] - cx(dot)), abs(w[2] - cx(dot))) - 5.25) < 0.25
                )
                words.remove(word)
        check(not words, "Extra group label in the data region.")
    links = [
        (path["items"][0], path["width"])
        for path in p.paths
        if path["type"] == "s"
        and path["items"][0][0] == "l"
        and top < cy(path["rect"]) < bottom
        and round(path["width"], 2) in (0.55, 0.67)
    ]
    widths = set()
    for row in pairs:
        if None in row:
            continue
        desired = sorted((cx(d), cy(d)) for d in row)
        segment = only(
            link for link in links if np.allclose(sorted(link[0][1:]), desired, atol=0.01, rtol=0)
        )
        widths.add(round(segment[1], 2))
        links.remove(segment)
    check(not links, "A connector lacks a complete pair of observations.")
    labeled = any(top < y < bottom and text in names for _, y, text in p.words)
    return {
        "labels": "direct" if labeled else "key",
        "lines": "standard" if only(widths) == 0.67 else "light",
    }


def visits(p):
    p.check_labels("Length (mm)", "5 of 6 complete")
    length = p.x(10, 20)
    raw = csv_rows(Path(__file__).with_name("visits.csv"))
    pairs = []
    for record in raw:
        mid = p.row(record["Sapling"])
        pair = []
        for field, shape in (("first", "c"), ("second", "l")):
            dots = [r for r in p.dots(shape) if abs(cy(r) - mid) < 4]
            if record[field] == "NA":
                check(not dots, "A missing visit was drawn as an observation.")
                pair.append(None)
            else:
                dot = only(dots)
                close(length(cx(dot)), float(record[field]))
                pair.append(dot)
        if record["first"] == record["second"]:
            check(pair[0][3] < pair[1][1], "Tied endpoints overlap.")
        pairs.append(pair)
    return endpoints(p, pairs, ("Early", "Late")), "11 observed visits, five pairs, a tie and a gap"


def maize(p):
    raw = csv_rows(INPUT / "darwin-maize.csv")
    p.check_labels("Height (cm)", "Mean difference (cm)", "Mean and full range", "Schematic")
    height, difference = p.x(30, 60), p.x(-20, 20)
    top = p.row("I") - 6
    circles, triangles = p.dots("c", start=top), p.dots("l", start=top)
    check(
        len(circles) == 8 and len(triangles) == 4,
        "Expected 12 endpoint and mean marks.",
    )
    pairs = []
    for pot in ("I", "II", "III", "IV"):
        y = p.row(pot)
        rows = sorted((r for r in raw if r["pot"] == pot), key=lambda r: r["pair"])
        a, b = [
            [int(r[field + "_eighths"]) * 2.54 / 8 for r in rows] for field in ("crossed", "self")
        ]
        changes = [x - y for x, y in zip(a, b, strict=True)]
        first, effect = sorted((r for r in circles if abs(cy(r) - y) < 4), key=cx)
        second = only(r for r in triangles if abs(cy(r) - y) < 4)
        pairs.append((first, second))
        close(height(cx(first)), stats.mean(a))
        close(height(cx(second)), stats.mean(b))
        close(difference(cx(effect)), stats.mean(changes))
        (lo, _, hi, _) = only(r for r in p.strokes(0.84) if abs(cy(r) - y) < 0.4)
        close(difference(lo), min(changes))
        close(difference(hi), max(changes))
        # Matrix cells sorted by horizontal position, including the five unused slots.
        cells = sorted((x, t) for x, yy, t in p.words if 14 < x < 200 and abs(y - yy) < 1)
        check(len(cells) == 5, f"Wrong matrix count in pot {pot}.")
        for j, (_, text) in enumerate(cells):
            if j < len(changes):
                close(float(text), changes[j], 0.051)
            else:
                check(text == "—", "Empty pair invented.")
    check("4 of 4 complete" not in p.text, "Pot means must not imply a sample count.")
    return (
        endpoints(p, pairs, ("Crossed", "Selfed")),
        "15 maize pairs, 5 unused slots, 8 means and 4 differences with full ranges in cm",
    )


def weight(p, total, standard, top):
    # The standard paired atom uses one segment per nonempty row. Ignore one-mm ticks.
    lines = [r for r in p.strokes(standard) if cy(r) > top]
    if len(lines) == total:
        return "standard"
    light = [
        r
        for r in p.strokes(0.55)
        if cy(r) > top
        and abs(r[3] - r[1] - PT) > 0.01
        and (standard == 0.67 or abs(r[1] - r[3]) < 0.01)
    ]
    check(len(light) == total, f"Unrecognized linking strokes ({len(light)}).")
    return "light"


def nested(p):
    p.check_labels("Leaf span (mm)", "Change (mm)", "Mean of 7 paired changes", "NA = incomplete")
    values, delta = p.x(10, 20), p.x(0, 4)
    rows = csv_rows(INPUT / "paired.csv")
    y = [p.row(f"P{j}") for j in range(1, 9)]
    differences = []
    # Row heights change with ties. Use the visible alternating bands, not midpoints.
    bounds = [
        v
        for path in p.paths
        if path["type"] == "f" and path["rect"][0] > 1 and path["items"][0][0] == "re"
        for v in path["rect"][1::2]
    ]
    bounds.append(only(r[1] for r in p.strokes(0.65) if r[0] < 4))
    check(len(bounds) == 9, "Expected eight plant rows.")
    for i, mid in enumerate(y):

        def inside(rect, lower=bounds[i], upper=bounds[i + 1]):
            return lower < cy(rect) < upper

        cells = []
        for name, shape in (("early", "c"), ("late", "l")):
            expected = [
                float(r["value"])
                for r in rows
                if r["unit"] == f"P{i + 1}" and r["condition"] == name and r["value"] != "NA"
            ]
            dots = [r for r in p.dots(shape) if inside(r)]
            check(len({(cx(d), cy(d)) for d in dots}) == len(expected), "Tie hidden.")
            match([values(cx(d)) for d in dots], expected)
            cells.append(expected)
        counts = f"{len(cells[0])}/{len(cells[1])}"
        check(
            any(t == counts and abs(b - mid) < 1 for _, b, t in p.words),
            "Wrong nested counts.",
        )
        match(
            [values(cx(r)) for r in p.strokes(1.2) if inside(r)],
            [stats.mean(c) for c in cells if c],
        )
        dots = [r for r in p.dots("re") if inside(r)]
        if all(cells):
            differences.append(stats.mean(cells[1]) - stats.mean(cells[0]))
            close(delta(cx(only(dots))), differences[-1])
        else:
            check(
                not dots and any(t == "NA" and abs(b - mid) < 1 for _, b, t in p.words),
                "Incomplete plant counted.",
            )
    diamond = only(r for r in p.dots("l") if cy(r) > bounds[-1])
    close(delta(cx(diamond)), stats.mean(differences))
    # Independently reproduce the fixed demonstration bootstrap, including its unit of resampling.
    draws = np.random.default_rng(21).choice(differences, (10000, len(differences)))
    ci = np.quantile(np.mean(draws, axis=1), [0.025, 0.975])
    lo, _, hi, _ = only(p.strokes(1.05))
    match([delta(lo), delta(hi)], ci)
    p.check_labels("95% bootstrap CI")
    direct = sum(1 for _, b, t in p.words if b > 54 and t in ("early", "late"))
    check(direct in (0, 16), "Incomplete direct labeling.")
    return (
        {
            "labels": "direct" if direct else "key",
            "lines": weight(p, 7, 0.82, 54),
        },
        "33 observed values, ties, one missing visit, seven paired changes and bootstrap limits",
    )


def vertical(p, low, high, left_limit):
    def tick(label):
        return only(
            y
            for x, y, u, v in p.strokes(0.55)
            if abs(y - v) < 0.01
            and abs(u - x - PT) < 0.01
            and u < left_limit
            and any(t == str(label) and xx < u and abs(yy - y) < 0.4 for xx, yy, t in p.words)
        )

    return calibration(tick(low), tick(high), low, high)


def flies(p):
    raw = csv_rows(ROOT / "examples/cns/papers/source/nature.csv")
    expected = defaultdict(list)
    for r in raw:
        expected[r["sex"], r["larval_yeast_pct"] + "%"].append(int(r["weight_ug"]))
    group_axis = "Sex and larval yeast concentration"
    p.check_labels("Fly mass (µg)", group_axis)
    for text in ("figure.alt.txt", "figure.caption.txt"):
        check(
            group_axis in (p.root / text).read_text(encoding="utf-8"),
            "Missing diet context.",
        )
    axis_y = only(y for _, y, word in p.words if word == "yeast")
    counts = [y for _, y, word in p.words if word == "30"]
    check(
        len(counts) == 6 and max(counts) < axis_y,
        "Expected a shared title below all six counts.",
    )
    groups = [
        ("Female", "8%"),
        ("Female", "2%"),
        ("Female", "1%"),
        ("Male", "8%"),
        ("Male", "2%"),
        ("Male", "1%"),
    ]
    mass = vertical(p, 500, 1500, 45)
    dots = sorted(
        (r["rect"] for r in p.paths if r["type"] == "f" and r["items"][0][0] == "c"),
        key=cx,
    )
    medians = sorted(p.strokes(1), key=cx)
    boxes = sorted(
        [r["rect"] for r in p.paths if r["type"] == "fs" and r["items"][0][0] == "re"],
        key=cx,
    )
    check(
        (len(dots), len(medians), len(boxes)) == (180, 6, 6),
        "Expected six groups of 30 flies.",
    )
    check(len({(cx(r), cy(r)) for r in dots}) == 180, "Coincident fly records.")
    # Match every original sheet and cell to a single point in both exports.
    cells = {
        r["sheet"] + "-" + r["cell"]: (
            r["sex"] + " " + r["larval_yeast_pct"] + "%",
            int(r["weight_ug"]),
        )
        for r in raw
    }
    marks = read(p.root / "marks.json")
    check(len(cells) == len(marks) == 180, "Duplicated source cell or missing fly.")
    svg = ElementTree.parse(p.root / "figure.svg")
    remaining = list(dots)
    for item in marks:
        group, value = cells.pop(only(item["members"]))
        check(
            (group, value) == (item["key"], item["value"]),
            "Fly source identity changed.",
        )
        node = svg.find(f".//*[@id='{item['svg_id']}']/{{*}}path")
        check(node is not None, "An editable observation is missing.")
        # The SVG circles have an initial move followed by cubic arcs.
        numbers = [float(tok) for tok in node.attrib["d"].split() if tok not in ("M", "C", "z")]
        xs, ys = numbers[::2], numbers[1::2]
        x, y = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        close(x, item["x_mm"] * PT)
        close(y, item["y_mm"] * PT)
        dot = only(r for r in remaining if abs(cx(r) - x) < 0.001 and abs(cy(r) - y) < 0.001)
        close(mass(cy(dot)), value, 0.002)
        remaining.remove(dot)
    check(
        "180 of 180 observations" in (p.root / "figure.caption.txt").read_text(encoding="utf-8"),
        "Caption denominator or exclusion changed.",
    )
    sides = set()
    for i, group in enumerate(groups):
        v = expected[group]
        points = dots[i * 30 : i * 30 + 30]
        rect, line = boxes[i], medians[i]
        match([mass(cy(r)) for r in points], v, 0.002)
        close(mass(cy(line)), stats.median(v))
        q1, q3 = np.quantile(v, [0.25, 0.75])
        match([mass(rect[1]), mass(rect[3])], (q1, q3))
        inner = [n for n in v if q1 - 1.5 * (q3 - q1) <= n <= q3 + 1.5 * (q3 - q1)]
        bars = [r for r in p.strokes(0.55) if abs(cx(r) - cx(rect)) < 0.001]
        stem = only(r for r in bars if abs(r[0] - r[2]) < 0.001)
        match([mass(stem[1]), mass(stem[3])], [min(inner), max(inner)], 0.002)
        match([mass(cy(r)) for r in bars if r != stem], [min(inner), max(inner)], 0.002)
        sides.add(
            "left" if line[2] < points[0][0] else "right" if line[0] > points[-1][2] else "overlap"
        )
        low, high = min(rect[0], points[0][0]) - 2, max(rect[2], points[-1][2]) + 2
        printed = [
            t
            for x, y, t in p.words
            if low < x < high and max(d[3] for d in dots) + 1 < y < axis_y - 1
        ]
        check(printed == [*group, "n", "=", "30"], f"Fly grouping changed {printed}.")
    (side,) = sides
    check(side != "overlap", "Box obscures individual observations.")
    return (
        {"box": side},
        (
            "180 source cells in SVG and PDF, fly mass in µg, sex and larval yeast concentration, "
            "six groups, counts, medians, quartiles and whiskers"
        ),
    )


def timeline(p, *, light=False):
    p.check_labels("Leaf span (mm)", "Time (d)", "No value")
    with pymupdf.open(p.root / "figure.pdf") as doc:
        check_alignment.audit(doc[0], near_x=10.7, count=5, radius=1.2)
    times = p.x(0, 12)
    spine = sorted(p.strokes(0.62), key=cy)
    med = vertical(p, 10, 20, 40)
    controls = csv_rows(INPUT / "time.csv")
    at = defaultdict(list)
    expected = {}
    for r in controls:
        t = int(r["time"])
        if r["value"] != "NA":
            val = int(r["value"])
            at[t].append(val)
            expected[r["id"], t] = val

    def connections(rect, coords, width):
        # Every visible link must terminate at the two adjacent, observed
        # visits. A missing visit leaves two gaps, including on light tracks.
        actual = []
        for path in p.paths:
            if path["type"] != "s" or path["items"][0][0] != "l":
                continue
            _, (x, y), (u, v) = path["items"][0]
            if rect[1] <= (y + v) / 2 <= rect[3] and abs(times(u) - times(x)) >= 0.9:
                if abs((y + v) / 2 - rect[3]) < 0.01:
                    continue  # Printed horizontal axis.
                close(path["width"], width)
                actual.append(sorted([(x, y), (u, v)]))
        desired = [
            sorted([coords[t], coords[u]])
            for t, u in pairwise(sorted(at))
            if t in coords and u in coords
        ]
        check(
            len(desired) == len(actual)
            and np.allclose(sorted(desired), sorted(actual), atol=0.001, rtol=0),
            "Broken timeline or line across a missing visit.",
        )

    for i, rect in enumerate(spine[1:], 1):
        id_ = f"L{i}"
        close(cy(rect), p.row(id_), 0.6)
        for y, tick in ((rect[1], "24"), (rect[3], "6")):
            check(
                any(t == tick and abs(b - y) < 0.5 and a < rect[0] for a, b, t in p.words),
                "Individual axis limit changed.",
            )
        calc = calibration(rect[3], rect[1], 6, 24)
        track = [r for r in p.dots("c") if rect[1] - 0.1 <= cy(r) <= rect[3] + 0.1]
        match([times(cx(r)) for r in track], [t for k, t in expected if k == id_])
        for point in track:
            close(calc(cy(point)), expected[id_, round(times(cx(point)))])
        connections(
            rect,
            {round(times(cx(r))): (cx(r), cy(r)) for r in track},
            0.55 if light else 0.85,
        )
    triangles = p.dots("l")
    check(len(triangles) == 7, "Missing median.")
    for tri in triangles:
        t = round(times(cx(tri)))
        close(med(cy(tri)), stats.median(at[t]))
        check(
            any(
                abs(x - cx(tri)) < 0.4 and 10 < y - spine[0][3] < 14 and word == str(len(at[t]))
                for x, y, word in p.words
            ),
            "Timepoint denominator changed.",
        )
    crosses = [r for r in p.strokes(1) if abs(cy(r) - cy(spine[2])) < 0.1]
    check(
        len(crosses) == 2 and all(abs(times(cx(r)) - 5) < 0.01 for r in crosses),
        "Missing visit lost.",
    )
    connections(spine[0], {round(times(cx(r))): (cx(r), cy(r)) for r in triangles}, 0.85)
    return (
        {},
        "27 leaf measurements, seven medians and counts, missing day 5, five aligned vertical axes",
    )


def planets(p):
    p.check_labels("Duration (min)", "Density (Earth = 1)", "Reported bounds")
    duration, density = p.x(30, 80), p.x(0.7, 0.9)
    source = ROOT / "examples/published-studies/data/transit.csv"
    dots, ranges = p.dots("c"), p.strokes(0.84)
    check((len(dots), len(ranges)) == (14, 7), "Missing points or intervals.")
    for r in csv_rows(source):
        y = p.row(r["planet"])
        x, u = sorted(cx(d) for d in dots if abs(cy(d) - y) < 2)
        a, _, b, _ = only(d for d in ranges if abs(cy(d) - y) < 2)
        center = float(r["rho_earth"])
        close(duration(x), float(r["duration_min"]))
        for v, target in (
            (density(u), center),
            (density(a), center - float(r["rho_minus"])),
            (density(b), center + float(r["rho_plus"])),
        ):
            close(v, target, 0.0001)
    return {}, "Seven transit durations, seven densities and 14 asymmetric bounds"


def flowers(p):
    p.check_labels("Length (cm)", "50/50 positive", "Schematic")
    result = check_profile.audit(p.root)
    check(result["tiles"] == 450 and result["differences"] == 150, "Missing flower tiles.")
    return (
        {},
        "300 measurements, 150 within-flower differences and all 450 tiles at recorded precision",
    )


READERS = {
    "maize": maize,
    "nested": nested,
    "timeline": timeline,
    "flies": flies,
    "flowers": flowers,
    "planets": planets,
}


def inspect_pair(name, base):
    observed = {}
    for arm in ("default", "personal"):
        folder = base / arm
        p = Print(folder)
        report = read(folder / "preflight.json")
        check(not report["fixes"], f"Print-size preflight failed in {name}/{arm}.")
        close(p.width, 89 if name in ("timeline", "nested") else 183)
        observed[arm], verified = READERS[name](p)
        svg = ElementTree.parse(folder / "figure.svg")
        ids = {obj.get("id") for obj in svg.iter()}
        check(
            all(m["svg_id"] in ids for m in read(folder / "marks.json")),
            "Broken SVG key.",
        )
    left, right = base / "default", base / "personal"
    for f in ("records.csv", "figure.caption.txt", "figure.alt.txt"):
        check(
            (left / f).read_bytes() == (right / f).read_bytes(),
            f"Changed {f} in {name}.",
        )
    unchanged = proof(left) == proof(right)
    check(
        unchanged == (observed["default"] == observed["personal"]),
        f"Unexpected visual change in {name}.",
    )
    return observed, verified
