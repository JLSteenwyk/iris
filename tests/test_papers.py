"""Recover the three panels' values from their PDF paths, independent of Iris."""

import csv
import hashlib
import json
import math
import os
import statistics
import unittest
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "examples/cns/papers"
PROOFS = Path(os.environ.get("IRIS_REDRAWS", EX / "proof"))
DOCS = ROOT / "docs/cns"
MM = 72 / 25.4


def centre(rect):
    return (rect.tl + rect.br) / 2


def extract(name, low, high):
    with (EX / "source" / f"{name}.csv").open(encoding="utf-8") as stream:
        table = list(csv.DictReader(stream))
    with pymupdf.open(PROOFS / name / "figure.pdf") as pdf:
        (page,) = pdf
        paths = page.get_drawings()
        words = page.get_text("words")

    def tick(label):
        (box,) = [pymupdf.Rect(*w[:4]) for w in words if w[4] == str(label)]
        (pos,) = [
            r.x0
            for path in paths
            if path["type"] == "s"
            for r in [path["rect"]]
            if r.width < 0.001
            and abs(r.height - MM) < 0.01
            and abs(r.x0 - centre(box).x) < 0.3
        ]
        return pos

    a, b = tick(low), tick(high)

    def read(x):
        return low + (x - a) * (high - low) / (b - a)

    return table, paths, read, [w[4] for w in words]


class TestPublishedPanels(unittest.TestCase):
    def test_cell(self):
        rows, paths, read, labels = extract("cell", 0, 20)
        self.assertEqual(labels[0], "C")
        self.assertEqual(
            [(r["Ins"], r["Del"]) for r in rows],
            [
                ("20.1", "14.9"),
                ("8.3", "3.2"),
                ("3.9", "1.8"),
                ("9.2", "4.7"),
                ("2.4", "3.5"),
            ],
        )
        # Curved paths are insertion circles. Straight paths are deletion triangles.
        for kind, field in [("c", "Ins"), ("l", "Del")]:
            marks = [
                p["rect"]
                for p in paths
                if p["fill"]
                and p["items"][0][0] == kind
                and abs(p["rect"].width - 1.6 * MM) < 0.01
            ]
            for row, rect in zip(rows, sorted(marks, key=lambda r: r.y0), strict=True):
                self.assertAlmostEqual(
                    read(centre(rect).x), float(row[field]), places=4
                )
                self.assertIn(row[field], labels)

    def test_nature(self):
        rows, paths, read, labels = extract("nature", 500, 1500)
        self.assertEqual(len({(r["sheet"], r["cell"]) for r in rows}), 180)
        self.assertEqual([w for w in labels if w in ("d", "e")], ["d", "e"])
        self.assertEqual(
            [w for w in labels if w.startswith(("0.", "<"))],
            ["0.0056", "<0.0001", "0.0578", "<0.0001"],
        )
        # The six groups are separated vertically. Within each group only x encodes mass.
        dots = sorted(
            [
                centre(p["rect"])
                for p in paths
                if p["fill"] and abs(p["rect"].width - 0.8 * MM) < 0.001
            ],
            key=lambda p: p.y,
        )
        self.assertEqual(len(dots), 180)
        for i, dot in enumerate(dots):
            self.assertTrue(all(abs(other - dot) > 0.8 * MM for other in dots[:i]))
        groups = [(sex, pct) for sex in ("Female", "Male") for pct in "821"]
        for i, (sex, pct) in enumerate(groups):
            values = sorted(
                int(r["weight_ug"])
                for r in rows
                if r["sex"] == sex and r["larval_yeast_pct"] == pct
            )
            points = dots[30 * i : 30 * i + 30]
            self.assertEqual(sorted(round(read(p.x), 2) for p in points), values)
            mean = statistics.mean(values)
            sem = statistics.stdev(values) / math.sqrt(30)
            self.assertIn(f"{mean:.1f}", labels)
            (point,) = [
                centre(p["rect"])
                for p in paths
                if p["fill"]
                and abs(p["rect"].width - 0.78 * MM) < 0.001
                and 0 < points[0].y - centre(p["rect"]).y < 4 * MM
            ]
            self.assertAlmostEqual(read(point.x), mean, places=2)
            (whisker,) = [
                p["rect"]
                for p in paths
                if p["type"] == "s"
                and p["rect"].width > 0
                and abs(p["rect"].y0 - point.y) < 0.01
            ]
            for x, target in [(whisker.x0, mean - sem), (whisker.x1, mean + sem)]:
                self.assertAlmostEqual(read(x), target, places=2)

    def test_science(self):
        rows, paths, read, labels = extract("science", 0, 800)
        self.assertEqual(labels[0], "D")
        self.assertEqual(len({r["row_id"] for r in rows}), 2219)
        counts = Counter()
        for row in rows:
            score = sum(float(row[c]) > 0 for c in list(row)[3:14])
            self.assertEqual(score, int(row["conserved"]))
            counts[score, row["specific_adj"]] += 1
        self.assertEqual(
            (
                counts[2, "pristi_specific"],
                counts[9, "cel_specific"],
                counts[11, "core"],
            ),
            (34, 109, 786),
        )
        bars = [
            p["rect"]
            for p in paths
            if p["fill"] and abs(p["rect"].height - 2.98 * MM) < 0.01
        ]
        lines = sorted({round(r.y0, 3) for r in bars})
        self.assertEqual(len(lines), 11)
        for i, y in enumerate(lines, 1):
            row = sorted([r for r in bars if round(r.y0, 3) == y], key=lambda r: r.x0)
            cursor = 0
            parts = [
                counts[i, k]
                for k in ("not specific", "cel_specific", "pristi_specific", "core")
                if counts[i, k]
            ]
            for rect, n in zip(row, parts, strict=True):
                self.assertAlmostEqual(read(rect.x0), cursor, places=2)
                cursor += n
                self.assertAlmostEqual(read(rect.x1), cursor, places=2)
            self.assertIn(str(cursor), labels)

    def test_artifacts(self):
        for name, n in [("cell", 10), ("nature", 180), ("science", 13)]:
            folder = PROOFS / name
            manifest = json.loads((folder / "manifest.json").read_text())
            self.assertEqual(
                json.loads((folder / "preflight.json").read_text())["fixes"], []
            )
            for file, digest in manifest["files"].items():
                self.assertEqual(
                    hashlib.sha256((folder / file).read_bytes()).hexdigest(), digest
                )
            for path in (EX / "source" / f"{name}.csv", EX / "render.py"):
                self.assertEqual(
                    hashlib.sha256(path.read_bytes()).hexdigest(),
                    manifest["input_sha256"][path.name],
                )
            license_url = "https://creativecommons.org/licenses/by/4.0/"
            with pymupdf.open(folder / "figure.pdf") as pdf:
                self.assertIn(license_url, pdf.metadata["subject"])
            self.assertIn(license_url, (folder / "figure.svg").read_text())
            with ZipFile(folder / "figure.pptx") as slide:
                self.assertIn(
                    license_url.encode(), slide.read("ppt/notesSlides/notesSlide1.xml")
                )
                self.assertIsNone(slide.testzip())
                self.assertGreater(
                    slide.read("ppt/slides/slide1.xml").count(b"<p:sp>"), n
                )
            ids = {el.get("id") for el in ET.parse(folder / "figure.svg").iter()}
            marks = json.loads((folder / "marks.json").read_text())
            self.assertEqual(len(marks), n)
            self.assertEqual(len({m["svg_id"] for m in marks} & ids), n)
            for suffix in (".csv", "-original.png"):
                self.assertEqual(
                    (DOCS / (name + suffix)).read_bytes(),
                    (EX / "source" / (name + suffix)).read_bytes(),
                )
            for ext in ("pdf", "svg", "pptx", "caption.txt"):
                self.assertEqual(
                    (DOCS / f"{name}.{ext}").read_bytes(),
                    (EX / "proof" / name / f"figure.{ext}").read_bytes(),
                )


if __name__ == "__main__":
    unittest.main()
