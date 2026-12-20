"""Regression checks for illustration review. Coordinates here are synthetic."""

import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/illustrate-science/scripts"))
from landmarks import compare, points, report


class LandmarkTest(unittest.TestCase):
    def setUp(self):
        self.ref = {"a": 1 + 2j, "b": 5 + 2j, "c": 3 + 3j}
        self.anchors = ["a", "b"]

    def test_similarity(self):
        drawing = {k: 2j * v + 11 + 2j for k, v in self.ref.items()}
        self.assertEqual(
            compare(self.ref, drawing, self.anchors), {"c": (drawing["c"], 0)}
        )

    def test_reflection_and_shift(self):
        drawing = dict(self.ref, c=3 + 1j)
        self.assertEqual(compare(self.ref, drawing, self.anchors)["c"], (3 + 3j, 50))
        drawing["c"] = 4 + 3j
        self.assertEqual(compare(self.ref, drawing, self.anchors)["c"][1], 25)

    def test_unusable_views(self):
        for d in [dict(self.ref, b=self.ref["a"]), {"a": 0j, "b": 1j}]:
            with self.assertRaises(ValueError):
                compare(self.ref, d, self.anchors)
        with self.assertRaises(ValueError):
            points({"size": [3, 5], "points": {"a": [3, 4]}})
        with self.assertRaises(ValueError):
            compare(self.ref, self.ref, ["a", "a"])

    def test_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            Image.new("RGB", (20, 20), "white").save(root / "test.png")
            ref = {
                "size": [20, 20],
                "points": {"a": [2, 10], "b": [12, 10], "c": [7, 4]},
            }
            drawing = dict(ref, image="test.png", name="Draft", observation="Check tip")
            spec = {
                "subject": "A & B",
                "pose": "profile",
                "anchors": self.anchors,
                "reference": dict(ref, credit="Local example", use="Side view"),
                "limits": "unknown scale",
                "drawings": [drawing],
            }
            html = report(spec, root)
            for text in ("A &amp; B", "0.0%", "data:image/png;base64,", "Check tip"):
                self.assertIn(text, html)
            drawing["size"] = [25, 25]
            with self.assertRaisesRegex(ValueError, "dimensions"):
                report(spec, root)
            drawing["image"] = "../outside.png"
            with self.assertRaisesRegex(ValueError, "local PNG"):
                report(spec, root)


if __name__ == "__main__":
    unittest.main()
