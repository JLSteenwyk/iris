"""Read final CNS proofs at print size and exercise the custom-data entry point."""

import csv
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from argparse import Namespace
from pathlib import Path
from zipfile import ZipFile

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "examples/cns"
sys.path.insert(0, str(ROOT / "skills/iris/scripts"))
import cns


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def axis_reader(words, paths, low, high):
    """Find two tick strokes by printed label, independent of the data or manifest."""

    def tick(value):
        (label,) = [w for w in words if w[4] == str(value)]
        x = (label[0] + label[2]) / 2
        return next(
            a
            for path in paths
            if path["type"] == "s"
            for a, b, c, d in [path["rect"]]
            if abs(a - x) < 0.3 and abs(c - x) < 0.3 and abs(d - b - 72 / 25.4) < 0.1
        )

    a, b = tick(low), tick(high)
    return lambda x: low + (x - a) * (high - low) / (b - a)


class TestCNS(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def render(self, name="proof", **overrides):
        args = Namespace(
            **(
                {
                    "out": self.folder / name,
                    "spec": None,
                    "demo": True,
                    "data": None,
                    "style": None,
                    "role": "hybrid",
                    "journal": "nature",
                    "width_mm": None,
                    "compare_width_mm": None,
                    "pptx": False,
                }
                | overrides
            )
        )
        cns.run(args)
        return args.out

    def check_proof(self, path, width):
        manifest = read(path / "manifest.json")
        for name, digest in manifest["files"].items():
            self.assertEqual(
                hashlib.sha256((path / name).read_bytes()).hexdigest(), digest
            )
        self.assertEqual(read(path / "preflight.json")["fixes"], [])
        with pymupdf.open(path / "figure.pdf") as pdf:
            self.assertAlmostEqual(pdf[0].rect.width * 25.4 / 72, width, places=2)
        svg = ET.parse(path / "figure.svg")
        for mark in read(path / "marks.json"):
            self.assertIsNotNone(svg.find(f".//*[@id='{mark['svg_id']}']"))
        return manifest["evidence_sha256"]

    def test_maize_reflow_and_replay(self):
        wide = self.render(compare_width_mm=89)
        digest = self.check_proof(wide, 183)
        slim = wide / "alternate"
        self.assertEqual(self.check_proof(slim, 89), digest)
        with pymupdf.open(slim / "figure.pdf") as pdf:
            self.assertEqual(pdf[0].get_text().splitlines().count("Pot"), 2)
        replay = self.render(
            "replay",
            demo=False,
            spec=wide / "recipe.json",
            data=wide / "records.csv",
            role="results",
            journal="science",
            width_mm=121,
        )
        self.assertEqual(self.check_proof(replay, 121), digest)
        with pymupdf.open(replay / "figure.pdf") as pdf:
            self.assertNotIn("Schematic", pdf[0].get_text())
        cells = {
            (r["key"], r["field"]): r["value"]
            for r in read(slim / "marks.json")
            if r["kind"] == "matrix"
        }
        self.assertEqual(sum(v is None for v in cells.values()), 5)
        with (
            ROOT / "examples/scientific-plotting/benchmark/botany/brief/maize.csv"
        ).open() as raw:
            for r in csv.DictReader(raw):
                diff = (int(r["crossed_eighths"]) - int(r["self_eighths"])) * 2.54 / 8
                self.assertAlmostEqual(cells[r["pot"], str(int(r["pair"]))], diff)
        with self.assertRaisesRegex(ValueError, "already exists"):
            self.render()

    def test_planets_from_printed_geometry(self):
        # Recompute all 28 positions from the original columns, not the converted CSV.
        data = self.folder / "planets.csv"
        data.write_bytes(subprocess.check_output([sys.executable, EX / "planets.py"]))
        wide = self.render(
            demo=False,
            spec=EX / "planets.json",
            data=data,
            role="results",
            compare_width_mm=89,
        )
        with (EX.parent / "published-studies/data/transit.csv").open() as raw:
            rows = list(csv.DictReader(raw))
        self.assertEqual(len(rows), 7)
        for folder, width in [(wide, 183), (wide / "alternate", 89)]:
            self.check_proof(folder, width)
            with pymupdf.open(folder / "figure.pdf") as doc:
                words = doc[0].get_text("words")
                paths = doc[0].get_cdrawings()
            duration = axis_reader(words, paths, 30, 80)
            density = axis_reader(words, paths, 0.7, 0.9)
            dots = [p["rect"] for p in paths if p["type"] == "fs"]
            lines = [
                p["rect"]
                for p in paths
                if p["type"] == "s" and abs(p["width"] - 0.84) < 0.0001
            ]
            self.assertEqual((len(dots), len(lines)), (14, 7))
            self.assertIn("0.700", [w[4] for w in words])
            for r in rows:
                row = min(
                    (w for w in words if w[4] == r["planet"] and w[0] < 10),
                    key=lambda w: w[1],
                )
                y = (row[1] + row[3]) / 2
                (xt, yt), (xr, yr) = sorted(
                    ((a + c) / 2, (b + d) / 2)
                    for a, b, c, d in dots
                    if abs((b + d) / 2 - y) < 2
                )
                ((lo, yl, hi, _),) = [line for line in lines if abs(line[1] - y) < 2]
                self.assertAlmostEqual(yt, yr, places=3)
                self.assertAlmostEqual(yr, yl, places=3)
                center = float(r["rho_earth"])
                actual = duration(xt), density(xr), density(lo), density(hi)
                expected = (
                    float(r["duration_min"]),
                    center,
                    center - float(r["rho_minus"]),
                    center + float(r["rho_plus"]),
                )
                for observed, target in zip(actual, expected, strict=True):
                    self.assertAlmostEqual(observed, target, delta=0.0001)

    def test_overview_only(self):
        style = cns.fg.INPUT / "protein-style.json"
        folder = self.render(
            demo=False,
            spec=EX / "leaf.json",
            role="overview",
            style=style,
            journal="cell",
            width_mm=114,
        )
        self.check_proof(folder, 114)
        self.assertFalse((folder / "records.csv").exists())
        self.assertEqual(read(folder / "marks.json"), [])
        self.assertEqual(read(folder / "style.json"), read(style))

    @unittest.skipUnless(importlib.util.find_spec("pptx"), "Optional python-pptx")
    def test_native_powerpoint(self):
        folder = self.render(pptx=True)
        with ZipFile(folder / "figure.pptx") as z:
            slide = ET.fromstring(z.read("ppt/slides/slide1.xml"))
            notes = ET.fromstring(z.read("ppt/notesSlides/notesSlide1.xml"))
            content = " ".join(notes.itertext())
            for field in ("caption", "alt"):
                self.assertIn((folder / f"figure.{field}.txt").read_text().strip(), content)
        self.assertFalse(slide.findall(".//{*}pic"))
        names = {s.get("name") for s in slide.findall(".//{*}cNvPr")}
        self.assertTrue(all(f"Panel {key}" in names for key in "abcd"))
        self.assertIn("Measure height", [v.text for v in slide.findall(".//{*}t")])
        self.assertTrue(
            all(mark["svg_id"] in names for mark in read(folder / "marks.json"))
        )

    def test_failures_leave_no_partial_proof(self):
        with self.assertRaisesRegex(ValueError, "different widths"):
            self.render(compare_width_mm=183)
        self.assertFalse((self.folder / "proof").exists())
        bad = self.folder / "data.tsv"
        bad.write_text(
            "Planet\tDuration\tDensity\tLower\tUpper\nb\t44\t.84\t.8\t.9\nb\t40\t.81\t.7\t.9\n"
        )
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.render(demo=False, spec=EX / "planets.json", data=bad, role="results")
        self.assertFalse((self.folder / "proof").exists())

    def test_validation_and_missingness(self):
        panel = read(EX / "planets.json")["panels"][1]
        row = {"Density": 0.991, "Lower": 0.948, "Upper": 1.031}
        for changed in [
            {"Lower": "NA"},
            {"Upper": 0.98},
            {"Lower": 0.6},
            {"Upper": "inf"},
        ]:
            with self.assertRaises(ValueError):
                cns.grid.prepare(panel, [row | changed])
        with self.assertRaises(ValueError):
            cns.grid.prepare(panel | {"uncertainty": "SD"}, [row])
        missing = dict.fromkeys(row, "NA")
        self.assertEqual(cns.grid.prepare(panel, [row, missing])[1], [None] * 3)
        with self.assertRaisesRegex(ValueError, "Rounding"):
            cns.grid.formatted(0.991, panel)
        self.assertEqual(cns.grid.formatted(0.991, panel | {"digits": 3}), "0.991")

    def test_leader_through_label(self):
        canvas = cns.grid.Canvas(cns.Style(), 50)
        self.addCleanup(cns.fg.plt.close, canvas.fig)
        canvas.text(30, 25, "Text")
        canvas.rule(20, 25, 40, 25, "black")
        with self.assertRaisesRegex(ValueError, "guide crosses"):
            cns.grid.check_guides(canvas)

    def test_raw_profile_and_scaled_shapes(self):
        wide = self.render(
            demo=False,
            spec=cns.fg.INPUT / "flowers.json",
            data=ROOT / "skills/iris/templates/joint/iris.csv",
            compare_width_mm=89,
        )
        digest = self.check_proof(wide, 183)
        self.assertEqual(self.check_proof(wide / "alternate", 89), digest)
        for folder in (wide, wide / "alternate"):
            result = cns.check_profile.audit(folder)
            self.assertEqual(
                (result["raw_measurements"], result["differences"]), (300, 150)
            )
            self.assertLess(result["max_horizontal_error_mm"], 0.005)
            self.assertEqual(read(folder / "manifest.json")["focus"], "101")
            # Locate actual printed contours via the start of the 1 cm scale bar.
            with pymupdf.open(folder / "figure.pdf") as doc:
                paths = doc[0].get_drawings()
            (bar,) = [
                r["rect"]
                for r in paths
                if r["type"] == "s" and abs(r["width"] - 1.1) < 0.001
            ]
            organs = [
                r["rect"]
                for r in paths
                if r["type"] == "fs" and abs(r["rect"].x0 - bar.x0) < 0.005
            ]
            for rect, (length, width) in zip(
                organs, [(6.0, 2.5), (6.3, 3.3)], strict=True
            ):
                self.assertAlmostEqual(rect.width / bar.width, length, places=4)
                self.assertAlmostEqual(rect.height / bar.width, width, places=4)
        html = (wide / "index.html").read_text(encoding="utf-8")
        data = json.loads(
            html.split('id="data" type="application/json">')[1].split("</script>")[0]
        )
        self.assertEqual([len(t["marks"]) for t in data["profiles"]], [450, 450])
        self.assertEqual(len(data["rows"]), 150)
        self.assertEqual(data["diff"]["101"], 0.3)
        # Damage an actual PDF rectangle and confirm that the reader refuses it.
        with pymupdf.open(wide / "figure.pdf") as doc:
            doc[0].draw_rect(pymupdf.Rect(200, 60, 201, 61), color=None, fill=(0, 0, 0))
            doc.save(wide / "edited.pdf")
        (wide / "edited.pdf").replace(wide / "figure.pdf")
        with self.assertRaisesRegex(ValueError, "tile"):
            cns.check_profile.audit(wide)

    def profile(self):
        return {
            "source": "Simulated observations.",
            "simulated": True,
            "id": "bird",
            "paired_profile": {
                "group": "site",
                "groups": ["A", "B"],
                "measure": "Wing length",
                "labels": ["After", "Before"],
                "fields": ["post", "pre"],
                "limits": [20, 40],
                "difference_limits": [-10, 10],
                "unit": "mm",
                "step": 1,
                "focus": "closest",
            },
        }

    def test_profile_reversal_ties_and_missingness(self):
        spec = self.folder / "data.json"
        cfg = self.profile()
        cfg["question"] = "Do pairs agree? </script>"
        spec.write_text(json.dumps(cfg))
        sample = self.folder / "birds.tsv"
        rows = [
            "01\tA\t31\t31",
            "02\tA\t34\t31",
            "03\tB\t26\t31",
            "04\tB\t\t32",
            "05\tB\t30\tNA",
            "06\tA\t\t",
        ]

        def build(name):
            sample.write_text("bird\tsite\tpost\tpre\n" + "\n".join(rows) + "\n")
            return self.render(
                name, demo=False, spec=spec, data=sample, role="results", width_mm=89
            )

        proof = build("normal")
        rows.reverse()
        same = build("reversed")
        self.assertEqual(read(proof / "marks.json"), read(same / "marks.json"))
        self.assertEqual(read(proof / "manifest.json")["focus"], "01")
        self.assertEqual(cns.check_profile.audit(proof)["tiles"], 11)
        with (proof / "group-counts.csv").open() as f:
            a, b = csv.DictReader(f)
        self.assertEqual(
            [a["equal"], a["paired"], b["paired"], b["first"], b["second"]],
            ["1", "2", "1", "2", "2"],
        )
        self.assertNotIn("agree? </script>", (proof / "index.html").read_text())
        rows[-1] = "01\tA\t25\t31"
        different = build("changed")
        self.assertEqual(read(different / "manifest.json")["focus"], "02")
        self.assertNotEqual(
            (proof / "figure.alt.txt").read_text(),
            (different / "figure.alt.txt").read_text(),
        )

    def test_reject_profile_distortions(self):
        rows = [
            {"bird": "001", "site": "A", "pre": "32", "post": "33"},
            {"bird": "002", "site": "B", "pre": "34", "post": "35"},
        ]
        for changed in (
            {"groups": ["B"]},
            {"step": 2},
            {"limits": [33, 37]},
            {"difference_limits": [1, 4]},
            {"fields": ["pre", "pre"]},
            {"focus": "000"},
        ):
            cfg = self.profile()
            cfg["paired_profile"].update(changed)
            with self.assertRaises(ValueError):
                cns.paired_profile.prepare(cfg, rows)


if __name__ == "__main__":
    unittest.main()
