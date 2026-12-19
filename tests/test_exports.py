"""Read the actual plotted positions without importing either figure script."""

import csv
import math
import os
import re
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FIGURES = Path(os.environ.get("IRIS_EXAMPLES", os.environ.get("SCIVIZ_EXAMPLES", ROOT / "examples")))
BILLS = ROOT / "skills/iris/templates/bills/measurements.csv"
VENUS = ROOT / "skills/infographic/assets/venus.csv"
MM = 25.4 / 72
NUMBER = re.compile(r"[-+]?(?:\d*\.)?\d+(?:[eE][-+]?\d+)?")


def read(file):
    with file.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def group(root, name):
    element = root.find(f".//*[@id='{name}']")
    if element is None:
        raise AssertionError(f"missing SVG group {name}")
    return element


def path(root, name):
    d = group(root, name).find("{*}path").get("d")
    return np.array([float(x) for x in NUMBER.findall(d)]).reshape(-1, 2) * MM


def center(root, name):
    points = path(root, name)
    return (points.min(axis=0) + points.max(axis=0)) / 2


def uses(root, name):
    return group(root, name).findall(".//{*}use")


def pos(mark):
    return np.array([float(mark.get(axis)) for axis in "xy"]) * MM


def close(a, b):
    np.testing.assert_allclose(a, b, atol=0.00002, rtol=0)


class Exports(unittest.TestCase):
    def open_view(self, folder, name, width, height):
        base = FIGURES / folder
        pdf = pymupdf.open(base / f"{name}.pdf")
        self.addCleanup(pdf.close)
        self.assertEqual(len(pdf), 1)
        page = pdf[0]
        close(np.array([page.rect.width, page.rect.height]) * MM, [width, height])
        self.assertEqual(page.get_images(), [])
        for xref, _, kind, *_ in page.get_fonts():
            self.assertNotIn("Type3", kind)
            self.assertTrue(pdf.extract_font(xref)[3])
        with Image.open(base / f"{name}.png") as im:
            self.assertAlmostEqual(im.width / im.height, width / height, places=2)
            self.assertGreaterEqual(im.width / width * 25.4, 220)
        svg = ET.parse(base / f"{name}.svg").getroot()
        ids = [n.get("id") for n in svg.iter() if n.get("id")]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(svg.findall(".//{*}text"))
        alt = (base / f"{name}.alt.txt").read_text(encoding="utf-8").strip()
        self.assertGreater(len(alt), 70)
        self.assertEqual(pdf.metadata["subject"], alt)
        self.assertIn(alt, "".join(svg.itertext()))
        self.assertTrue((base / f"{name}.caption.txt").is_file())
        return page, svg

    def test_penguin_records(self):
        folder = "graphical-abstract"
        raw = read(BILLS)
        rows = [r for r in raw if "NA" not in (r["length_mm"], r["depth_mm"])]
        self.assertEqual((len(raw), len(rows)), (344, 342))
        estimates = {r["group"]: r for r in read(FIGURES / folder / "estimates.csv")}
        plots = []
        for view in ("figure", "data-only", "pooled"):
            compact = view == "pooled"
            pdf, svg = self.open_view(folder, view, 103 if compact else 218, 104)
            text = pdf.get_text().replace("−", "-")
            if not compact:
                plots.append(
                    pdf.get_pixmap(dpi=200, clip=pymupdf.Rect(0, 0, 153 / MM, 104 / MM)).samples
                )
            for cohort in ("All", "Adelie", "Chinstrap", "Gentoo"):
                if compact and cohort != "All":
                    continue
                pooled = cohort == "All"
                left, span = (17, 73 if compact else 63) if pooled else (88, 63)
                keys = {
                    f"{cohort}-{r['species']}-{r['sample']}": (
                        float(r["length_mm"]),
                        float(r["depth_mm"]),
                    )
                    for r in rows
                    if pooled or r["species"] == cohort
                }

                def mm(x, y, left=left, span=span):
                    # Anchors from the printed 35/60 mm and 14/22 mm ticks.
                    return [left + (x - 31) * span / 30, 78 - (y - 12.5) * 5.1]

                marks = uses(svg, "observations-" + cohort)
                self.assertCountEqual([m.get("id") for m in marks], keys)
                for m in marks:
                    x, y = keys[m.get("id")]
                    close(pos(m), mm(x, y))
                    tip = m.find("{*}title").text
                    self.assertIn(m.get("id").split("-", 1)[1], tip)
                    self.assertIn(f"{x:.1f} mm", tip)
                    self.assertIn(f"{y:.1f} mm", tip)
                a, b = np.array(list(keys.values())).T
                r = np.corrcoef(a, b)[0, 1]
                slope, intercept = np.polyfit(a, b, 1)
                est = estimates[cohort]
                self.assertEqual(int(est["n"]), len(keys))
                for k, value in (("r", r), ("slope", slope), ("intercept", intercept)):
                    self.assertAlmostEqual(float(est[k]), value)
                self.assertIn(f"r = {r:+.2f}", text)
                self.assertEqual(r < 0, pooled)
                close(
                    path(svg, "fit-" + cohort),
                    [mm(x, slope * x + intercept) for x in (min(a), max(a))],
                )
                if pooled:
                    ties = sorted(pt for pt, n in Counter(keys.values()).items() if n == 2)
                    self.assertEqual(len(ties), 4)
                    for layer in ("pooled",) if compact else ("pooled", "grouped"):
                        offset = 71 if layer == "grouped" else 0
                        close(
                            sorted(pos(m).tolist() for m in uses(svg, "pairs-" + layer)),
                            [mm(x + offset * 30 / span, y) for x, y in ties],
                        )
                else:
                    self.assertIn(f"n = {len(keys)}", text)
                    self.assertEqual(
                        any(g.get("id", "").startswith(cohort + "-eye-") for g in svg.iter()),
                        view == "figure",
                    )
        self.assertTrue(plots[0] == plots[1], "illustration changed the plotted data")

    def test_venus_geometry(self):
        values = {r["quantity"]: float(r["value"]) for r in read(VENUS)}
        spin = -values["sidereal_rotation"]
        year = values["sidereal_orbit"] * 365.25
        self.assertAlmostEqual(spin, 243.018)
        self.assertAlmostEqual(year, 224.700799215)
        # Simultaneous fractional revolutions add to one at the next noon.
        solar = spin * year / (spin + year)
        self.assertAlmostEqual(solar / spin + solar / year, 1)
        self.assertLess(solar, spin / 2)
        for name in ("periods", "figure"):
            page, svg = self.open_view("infographic", name, 166, 85 if name == "periods" else 206)
            for i, d in enumerate([solar, year, spin]):
                x = path(svg, f"duration-{i}")[:, 0]
                close(x.min(), 59)
                close(np.ptp(x) * 250 / 84, d)
                self.assertIn(f"{d:.1f}", page.get_text())
        states = read(FIGURES / "infographic/positions.csv")
        self.assertEqual([r["event"] for r in states], ["Noon", "Midnight", "Next noon"])
        sun = np.array([83, 101])
        for j, row in enumerate(states):
            t = solar * j / 2
            self.assertAlmostEqual(float(row["elapsed_days"]), t)
            planet = center(svg, f"disk-{j}")
            dot = center(svg, f"mark-{j}")
            radial = (planet - sun) / 39
            spot = (dot - planet) / (7.6 * 0.89)
            angle = math.tau * t / year
            turn = math.tau * t / spin
            close(radial, [math.cos(angle), -math.sin(angle)])
            close(spot, [-math.cos(turn), -math.sin(turn)])
            close(np.dot(-radial, spot), (-1) ** j)
            self.assertAlmostEqual(float(row["meridian_rad"]), math.pi - turn)
            self.assertAlmostEqual(float(row["orbit_rad"]), angle)
            close(float(row["sun_alignment"]), np.dot(-radial, spot))
            light = path(svg, f"daylight-{j}") - planet
            self.assertGreater((light @ -radial).min(), -0.001)
            self.assertGreater((light @ -radial).max(), 7.59)
        for arrow, origin, sign in (
            ("orbit-1", sun, -1),
            ("orbit-2", sun, -1),
            ("spin", center(svg, "disk-0"), 1),
        ):
            a = path(svg, arrow) - origin
            # SVG y increases down. Clockwise rotation increases the screen angle.
            angles = np.unwrap(np.arctan2(a[:, 1], a[:, 0]))
            self.assertTrue(np.all(np.diff(angles) * sign > 0))

    def test_changed_inputs_stop_before_export(self):
        for file, script, changes in (
            (
                VENUS,
                "infographic/scripts/venus.py",
                [("-243.018", "243.018"), ("Julian years", "Earth days")],
            ),
            (
                BILLS,
                "graphical-abstract/scripts/abstract.py",
                [("Adelie,N1A2,2,", "Adelie,N1A1,2,"), ("39.1,18.7", "999,18.7")],
            ),
        ):
            for old, new in changes:
                with self.subTest(change=old), tempfile.TemporaryDirectory() as tmp:
                    data, out = Path(tmp) / "data.csv", Path(tmp) / "proof"
                    original = file.read_text()
                    self.assertIn(old, original)
                    data.write_text(original.replace(old, new, 1))
                    result = subprocess.run(
                        [sys.executable, ROOT / "skills" / script, "--data", data, "--out", out],
                        check=False,
                        capture_output=True,
                        text=True,
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("ValueError", result.stderr)
                    self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
