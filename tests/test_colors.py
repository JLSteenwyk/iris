"""Check the standalone accessibility workflow against source rows and rendered exports."""

import csv
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/colorblind-friendly"
EXAMPLE = ROOT / "examples/colorblind-friendly"
sys.path.insert(0, str(SKILL / "scripts"))
import color_proof
import figure_proof


class ColorTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dest = Path(tmp.name) / "review"

    def test_example_data(self):
        with (ROOT / "skills/iris/templates/plates/inputs/time.csv").open() as source:
            rows = list(csv.DictReader(source))
        expected = {f"plant-{r['id']}-day-{r['time']}": (float(r["time"]), float(r["value"]))
                    for r in rows if r["value"] != "NA"}
        self.assertEqual((len(expected), len(set(expected.values()))), (27, 24))
        versions = []
        for stem in ("color-only", "with-cues"):
            svg = ET.parse(EXAMPLE / (stem + ".svg"))
            xy = {}
            for node in svg.findall(".//{*}g[@id]"):
                if node.get("id").startswith("plant-"):
                    use = node.find(".//{*}use")
                    xy[node.get("id")] = (float(use.get("x")), float(use.get("y")))
            self.assertEqual(set(xy), set(expected))
            # Fixed 125 by 85 mm axes. Recover time and span from each symbol center.
            for key, (x, y) in xy.items():
                day = (x / (125 * 72 / 25.4) - .13) / .80 * 13.7 - .5
                span = (1 - y / (85 * 72 / 25.4) - .20) / .61 * 17.5 + 5.5
                self.assertAlmostEqual(day, expected[key][0], places=5)
                self.assertAlmostEqual(span, expected[key][1], places=5)
            lines = [svg.find(f".//{{*}}g[@id='series-L{i}']/{{*}}path") for i in range(1, 5)]
            self.assertEqual(lines[1].get("d").count("M"), 2)
            styles = [p.get("style") for p in lines]
            self.assertEqual(sum("stroke-dasharray" in s for s in styles),
                             3 if stem == "with-cues" else 0)
            colors = [s.split("stroke: ")[1].split(";")[0] for s in styles]
            versions.append((xy, colors))
        self.assertEqual(*versions)

    def test_export_pair(self):
        first = EXAMPLE / "color-only.pdf"
        second = EXAMPLE / "with-cues.pdf"
        figure_proof.build(first, self.dest, after=second, width_mm=125, dpi=100)
        report = json.loads((self.dest / "report.json").read_text())
        self.assertEqual(len(list(self.dest.glob("*.png"))), 10)
        for label, file in (("before", first), ("after", second)):
            info = report["inputs"][label]
            self.assertEqual(info["sha256"], hashlib.sha256(file.read_bytes()).hexdigest())
            self.assertAlmostEqual(info["pixels"][0], 125 * 100 / 25.4, delta=1)
            for mode in report["views"]:
                with Image.open(self.dest / f"{label}-{mode}.png") as im:
                    self.assertEqual(im.size, tuple(info["pixels"]))
                    pixels = np.array(im)
                    if mode == "gray":
                        self.assertTrue(np.all(pixels[:, :, 0:1] == pixels))
                    else:
                        self.assertTrue(np.any(pixels[:, :, 0:1] != pixels))
        with self.assertRaises(ValueError):
            figure_proof.build(first, self.dest)

    def test_known_samples_and_failed_revision(self):
        path = self.dest.parent / "pixels.png"
        im = Image.new("RGB", (80, 16), "white")
        im.paste((255, 0, 0), (0, 0, 40, 16))
        im.save(path)
        with self.assertRaises(ValueError):
            figure_proof.build(path, self.dest, after=path.with_suffix(".bad"))
        self.assertFalse(self.dest.exists())
        figure_proof.build(path, self.dest, width_mm=25.4, dpi=80, task="Which value is < 5?")
        self.assertIn("Which value is &lt; 5?", (self.dest / "index.html").read_text())
        with Image.open(self.dest / "before-gray.png") as gray:
            self.assertEqual(gray.getpixel((10, 8)), (127, 127, 127))
            self.assertEqual(gray.getpixel((60, 8)), (255, 255, 255))
        self.assertEqual(len(list(self.dest.glob("*.png"))), 5)

    def test_script_runs_with_only_the_skill(self):
        import shutil

        folder = self.dest.parent / "skill"
        shutil.copytree(SKILL, folder)
        subprocess.run(
            [sys.executable, "scripts/figure_proof.py", EXAMPLE / "with-cues.svg",
             "--out", self.dest, "--dpi", "100"],
            cwd=folder, check=True,
        )
        self.assertTrue((self.dest / "index.html").is_file())
        self.assertTrue((self.dest / "before-deuteranomaly.png").is_file())

    def test_color_decisions(self):
        compare = color_proof.compare
        self.assertEqual(compare()["choice"], "deep_three")
        locked = compare(locked="contrast_three")
        self.assertTrue(locked["review"])
        self.assertEqual(locked["choice"], "contrast_three")
        self.assertAlmostEqual(
            locked["candidates"]["contrast_three"]["views"]["original"]["ratios"][2], 2.13, places=2
        )
        self.assertIsNone(compare(alpha=0.08)["choice"])
        self.assertTrue(compare(background="#101826", locked="deep_three")["review"])
        self.assertEqual(compare(use="text")["minimum"], 4.5)
        with self.assertRaisesRegex(ValueError, "opaque"):
            compare(background="none")


if __name__ == "__main__":
    unittest.main()
