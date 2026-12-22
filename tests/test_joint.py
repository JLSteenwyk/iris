"""Check both sizes against the CSV and challenge the reusable template and reader."""

import json
import shutil
import sys
import tempfile
import unittest
from argparse import Namespace
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
IRIS = ROOT / "examples/scientific-plotting/iris"
JOINT = ROOT / "skills/iris/templates/joint"
sys.path.insert(0, str(JOINT))
import plate

# The publication gallery also imports a standalone module named verify.
# Keep the joint plot reader local when both suites run in the same process.
_spec = spec_from_file_location("joint_verify", JOINT / "verify.py")
verify = module_from_spec(_spec)
_spec.loader.exec_module(verify)

CSV = JOINT / "iris.csv"
SETTINGS = JOINT / "iris.json"
CUSTOM = """id,g,x,y,u,v
a,A,1,2,3,4
b,A,1,2,3,5
c,B,2,2,3,4
d,B,1,,4,5
"""


def read(folder):
    return json.loads((folder / "marks.json").read_text())


class JointTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.data = self.folder / "records.csv"
        self.config = self.folder / "settings.json"
        self.data.write_text(CUSTOM)
        self.config.write_text(
            json.dumps(
                {
                    "id": "id",
                    "group": "g",
                    "groups": {"A": "One", "B": "Two"},
                    "axes": [
                        {"column": k, "label": k.upper(), "unit": "mm", "step": "1", "tick": "1"}
                        for k in "xyuv"
                    ],
                    "panels": ["First", "Second"],
                    "credit": "Simulated example.",
                }
            )
        )

    def render(self, **options):
        args = Namespace(
            **dict(
                {
                    "data": self.data,
                    "settings": self.config,
                    "id": None,
                    "palette": None,
                    "focus": False,
                    "width": [183],
                },
                **options,
            )
        )
        path = self.folder / "proof"
        plate.fg.transaction(path, lambda out: plate.build(out, args))
        return path

    def test_published_sizes(self):
        self.assertEqual(CSV.read_bytes(), (IRIS / "iris.csv").read_bytes())
        for width in ("89", "183"):
            self.assertEqual(verify.verify(IRIS / "joint" / width, CSV, SETTINGS), (150, 221, 123))

    def test_row_order(self):
        header, *rows = CSV.read_text().splitlines()
        self.data.write_text("\n".join([header, *reversed(rows)]) + "\n")
        base = self.render(settings=SETTINGS) / "183"
        self.assertEqual(verify.verify(base, self.data, SETTINGS), (150, 221, 123))
        for field in ("selected", "sites", "bars", "rows"):
            self.assertEqual(read(base)[field], read(IRIS / "joint/183")[field])

    def test_missing_values(self):
        base = self.render(width=[183, 89], id="b", focus=True)
        for width in ("183", "89"):
            folder = base / width
            self.assertEqual(verify.verify(folder, self.data, self.config), (3, 4, 6))
            info = read(folder)
            self.assertEqual(info["excluded"], {"d": ["y"]})
            self.assertEqual(info["selected"], ["a", "b"])
            self.assertFalse(info["art"])
            for i in range(4):
                count = sum(len(b["ids"]) for b in info["bars"].values() if b["axis"] == i)
                self.assertEqual(count, 3)

    def test_rejections(self):
        with self.assertRaisesRegex(ValueError, "Use both"):
            self.render(settings=None)
        with self.assertRaisesRegex(ValueError, "absent or incomplete"):
            self.render(id="d")
        for row, error in [
            ("a,B,1,2,3,4", "Duplicate ID"),
            ("e,B,1.5,2,3,4", "off the measurement grid"),
        ]:
            self.data.write_text(CUSTOM + row + "\n")
            with self.assertRaisesRegex(ValueError, error):
                self.render()
            self.assertFalse((self.folder / "proof").exists())

    def test_damaged_export(self):
        dest = self.folder / "broken"
        shutil.copytree(IRIS / "joint/183", dest)
        svg = dest / "figure.svg"
        tree = ET.parse(svg)
        tree.find(".//*[@id='bar-0-0']/{*}path").set("d", "M 0 0 L 1 0 L 1 1 L 0 1 z")
        tree.write(svg)
        with self.assertRaisesRegex(ValueError, "Position or count"):
            verify.verify(dest, CSV, SETTINGS)

    def test_offset_count_axis(self):
        dest = self.folder / "misaligned"
        shutil.copytree(IRIS / "joint/89", dest)
        svg = dest / "figure.svg"
        for axis, coordinate in (("count-y-0", 1), ("count-x-1", 2)):
            with self.subTest(axis=axis):
                tree = ET.parse(IRIS / "joint/89/figure.svg")
                line = tree.find(f".//*[@id='{axis}']/{{*}}path")
                words = line.get("d").split()
                for index in (coordinate, coordinate + 3):
                    words[index] = str(float(words[index]) - 72 / 25.4)
                line.set("d", " ".join(words))
                tree.write(svg)
                with self.assertRaisesRegex(ValueError, axis):
                    verify.verify(dest, CSV, SETTINGS)

    def test_named_mapping_stays_fixed(self):
        root = self.render(palette="contrast_three")
        report = json.loads((root / "colors.json").read_text())
        self.assertEqual(report["choice"], "contrast_three")
        self.assertEqual(list(report["candidates"]), ["contrast_three"])
        # Only two groups were drawn. The unused gold slot must not trigger a warning.
        self.assertFalse(report["review"])
        self.assertEqual(read(root / "183")["palette"], "contrast_three")

    def test_no_palette_ranking_for_new_data(self):
        root = self.render()
        report = json.loads((root / "colors.json").read_text())
        self.assertEqual(list(report["candidates"]), ["deep_three"])
        self.assertEqual(report["choice"], read(root / "183")["palette"])


if __name__ == "__main__":
    unittest.main()
