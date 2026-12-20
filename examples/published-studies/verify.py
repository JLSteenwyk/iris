"""Independent export reader. Optionally compare the CSVs with the published sources."""

import argparse
import csv
import hashlib
import io
import re
import statistics
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from datetime import datetime
from math import isclose, sqrt
from pathlib import Path

import pymupdf

BASE = Path(__file__).resolve().parent
SCALE = 72 / 25.4


def check(condition, msg):
    if not condition:
        raise ValueError(msg)


def close(actual, expected, eps=0.002):
    check(
        isclose(actual, expected, abs_tol=eps), f"Expected {expected}, found {actual}"
    )


def data(name):
    with (BASE / "data" / f"{name}.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def originals(path):
    import openpyxl

    for name, digest in {
        "class.zip": "2d124ced10f08e6d9baeff27f86b939a511c9ec1a9c7936c04b44f09fb5925c9",
        "flight.pdf": "d02c283c0dcf8ddcb31c25719c03931d0ad045d247918e4defa354f0228444f5",
        "transit.pdf": "3f8f3db8b88313d22cb3880244f782c9f07f758dc8110af130c0625e2d2b1aa2",
    }.items():
        check(
            hashlib.sha256((path / name).read_bytes()).hexdigest() == digest,
            "Review source version " + name,
        )
    with zipfile.ZipFile(path / "class.zip") as archive:
        book = openpyxl.load_workbook(
            io.BytesIO(
                archive.read(next(i for i in archive.namelist() if i.endswith(".xlsx")))
            ),
            read_only=True,
        )
        table = book["Sheet1"]
        expected = {
            str(i): [str(r[0]), r[1].strip(), str(r[2]), r[4]]
            for i, r in enumerate(table.iter_rows(min_row=2, values_only=True), start=2)
        }
        check(
            expected
            == {
                r["row"]: [r[k] for k in ("strain", "species", "breadth", "class")]
                for r in data("yeast")
            },
            "Workbook mismatch",
        )
    with pymupdf.open(path / "flight.pdf") as doc:
        lines = doc[5].get_text().splitlines()
        for row in data("flight"):
            k = next(
                i for i, t in enumerate(lines) if t.startswith(row["id"]) and len(t) < 4
            )
            check(
                lines[k + 1][0].upper() == row["sex"]
                and lines[k + 2] == {"implant": "i", "external": "s"}[row["tag"]],
                "Tag mismatch",
            )
            check(
                datetime.strptime(lines[k + 3], "%d %b %Y").date().isoformat()
                == row["departure"],
                "Departure mismatch",
            )
            check(
                [lines[k + 4].replace(" ", ""), lines[k + 5]]
                == [row["km"], row["days"]],
                "Track mismatch",
            )
    with pymupdf.open(path / "transit.pdf") as doc:
        a, b = [doc[i].get_text().replace("\uf0a0", "").splitlines() for i in (14, 17)]
        for r in data("transit"):
            col = a.index(r["planet"], a.index("Planet:")) - a.index("Planet:")
            check(b[b.index("Planet:") + col] == r["planet"], "Planet header mismatch")
            for label, fields in [
                ("Rp/R*", ("rp_over_rstar", "rp_err")),
                ("Depth (%)", ("depth_pct", "depth_err_pct")),
                ("T (minutes)", ("duration_min", "duration_err_min")),
            ]:
                check(
                    a[a.index(label) + col] == "±".join(r[q] for q in fields),
                    "Table 5 mismatch",
                )
            for lines, label, fields in [
                (a, "b/R*", ("impact", "impact_minus", "impact_plus")),
                (b, "ρ(ρ⊕)", ("rho_earth", "rho_minus", "rho_plus")),
            ]:
                offset = lines.index(label) + 4 * (col - 1) + 1
                check(
                    " ".join(lines[offset : offset + 4]).split()
                    == ["-", "+"] + [r[q] for q in fields],
                    "Asymmetric errors mismatch",
                )
    print(
        "Matched original workbook fields, bird IDs, dates, tags, distances and times, and 84 numeric planetary entries."
    )


class Proof:
    def __init__(self, key):
        base = BASE / "figures" / key
        self.root = ET.parse(base.with_suffix(".svg")).getroot()
        self.dom = {e.get("id"): e for e in self.root.iter() if e.get("id")}
        self.doc = pymupdf.open(base.with_suffix(".pdf"))
        page = self.doc[0]
        close(page.rect.width / SCALE, 178)
        close(page.rect.height / SCALE, 149)
        self.drawings = {
            tuple(round(v, 2) for v in d["rect"]) for d in page.get_drawings()
        }
        self.text = " ".join(page.get_text().split())
        self.used = set()

    def bounds(self, key):
        path = self.dom[key].find("{http://www.w3.org/2000/svg}path")
        coords = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", path.get("d"))]
        x = coords[::2]
        y = coords[1::2]
        box = min(x), min(y), max(x), max(y)
        # These marks are rectangles, symmetric circles, diamonds and lines.
        rounded = tuple(round(v, 2) for v in box)
        if rounded not in self.drawings:
            check(
                any(
                    max(abs(a - b) for a, b in zip(box, d)) < 0.011
                    for d in self.drawings
                ),
                "SVG / PDF mismatch " + key,
            )
        check(rounded not in self.used, "Coincident mark " + key)
        self.used.add(rounded)
        return tuple(v / SCALE for v in box)

    def center(self, key):
        x, y, r, b = self.bounds(key)
        return (x + r) / 2, (y + b) / 2


def audit():
    y = Proof("yeast")
    rows = data("yeast")
    check(len(rows) == 853 and len({r["row"] for r in rows}) == 853, "Check row key")
    check(
        Counter(r["strain"] for r in rows).most_common(1) == [("yHAB162", 2)],
        "Check strain labels",
    )
    check(
        Counter(r["class"] for r in rows if r["breadth"] == "5")
        == {"Standard": 61, "Specialist": 3},
        "Check breadth five",
    )
    check(
        len([k for k in y.dom if k.startswith("record-")]) == len(rows), "Record count"
    )
    slots = set()
    for row in rows:
        key = "record-" + row["row"]
        x, v = y.center(key)
        n = round((x - 10) * 18 / 158)
        check(n == int(row["breadth"]), "Wrong source count " + key)
        color = {
            "Specialist": "#993052",
            "Standard": "#004488",
            "Generalist": "#1f9698",
        }[row["class"]]
        check(
            "fill: " + color in next(iter(y.dom[key])).get("style"),
            "Wrong class " + key,
        )
        slot = n, round((118 - v) / 1.65), round((x - 10 - n * 158 / 18) / 0.845)
        check(slot not in slots, "Hidden record " + key)
        slots.add(slot)
    for group, t, m in [
        ("Specialist", 110, 4),
        ("Standard", 648, 8),
        ("Generalist", 95, 12),
    ]:
        g = [int(r["breadth"]) for r in rows if r["class"] == group]
        check(
            len(g) == t and statistics.median(g) == m and f"n = {t}" in y.text,
            "Wrong summary " + group,
        )
        check(
            sum(
                "#f1f4f6" not in next(iter(y.dom[f"count-{group}-{j}"])).get("style")
                for j in range(1, 19)
            )
            == m,
            "Median glyphs",
        )
    print("853 individual marks and all three class summaries matched.")
    f = Proof("flight")
    birds = data("flight")
    check(len(birds) == 9, "Bird count")
    for j, r in enumerate(sorted(birds, key=lambda d: -int(d["km"]))):
        x, v = f.center("km-" + r["id"])
        t, h = f.center("days-" + r["id"])
        close((x - 15) * 12000 / 51, int(r["km"]))
        close(5 + (t - 85.8) / 5.8, float(r["days"]))
        close(v, h)
        close(h, 86 + 4.97 * j)
        check(
            r["id"] in f.text
            and format(int(r["km"]), ",") in f.text
            and r["endpoint"] in f.text,
            "Bird labels",
        )
        for k in ("km-", "days-"):
            hollow = "fill: #ffffff" in next(iter(f.dom[k + r["id"]])).get("style")
            check(hollow == (r["report"] == "last signal"), "Endpoint code")
    print("Nine distance/time pairs and endpoint encodings matched.")
    t = Proof("transit")
    planets = data("transit")
    check(sorted(r["planet"] for r in planets) == list("bcdefgh"), "Planet IDs")
    for r in planets:
        k = r["planet"]
        x, v = t.center("density-" + k)
        x0, y0, x1, y1 = t.bounds("interval-" + k)
        rho = float(r["rho_earth"])

        def density(y):
            return 0.65 + (125 - y) * 0.44 / 41

        close(x, 26 + 23 * "bcdefgh".index(k))
        close(x, x1)
        close(x, x0)
        close(density(v), rho)
        close(density(y0), rho + float(r["rho_plus"]))
        close(density(y1), rho - float(r["rho_minus"]))
        u, a, w, b = t.bounds("silhouette-" + k)
        close((u + w) / 2, x)
        close((w - u) / 18.36, float(r["rp_over_rstar"]), 1e-6)
        chord = t.bounds("chord-" + k)
        close((44 - (a + b) / 2) / 9.18, float(r["impact"]), 1e-6)
        close(chord[1], (a + b) / 2)
        close(chord[2] - chord[0], 18.36 * sqrt(1 - float(r["impact"]) ** 2))
        close(100 * float(r["rp_over_rstar"]) ** 2, float(r["depth_pct"]), 0.00016)
        check(
            f"{float(r['duration_min']):.1f} min" in t.text
            and f"{float(r['depth_pct']):.3f}%" in t.text,
            "Transit label",
        )
    print(
        "Seven silhouettes, chords, density estimates and both endpoints of each interval matched."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path)
    args = parser.parse_args()
    if args.sources:
        originals(args.sources)
    audit()
