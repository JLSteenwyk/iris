"""End-to-end evaluation, mutation tests and blind-key separation."""

import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from itertools import permutations, product
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "skills/iris/scripts"
M = ROOT / "examples/memory"
sys.path[:0] = [str(M), str(S)]
import check_alignment
import reader_test
from verify import Print, flies, maize, nested


class Trials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(scratch.cleanup)
        cls.root = Path(scratch.name).resolve()
        cls.out = cls.root / "trial"
        cls.env = dict(os.environ, IRIS_MEMORY_DIR=str(cls.root / "profile"))
        subprocess.run(
            [sys.executable, M / "benchmark.py", "--out", cls.out],
            env=cls.env,
            check=True,
            stdout=subprocess.PIPE,
        )

    def test_declared_score_and_controls(self):
        report = json.loads((self.out / "results.json").read_text())
        self.assertEqual(len(report["projects"]), 6)
        self.assertEqual(report["default"]["agreement"], 1)
        self.assertEqual(report["personal"]["agreement"], 4)
        self.assertEqual(report["personal"]["settings"], 5)
        self.assertEqual(report["regressions"], [["nested", "labels"]])
        self.assertEqual(report["unexpected_control_changes"], 0)
        self.assertEqual(report["detected_integrity_failures"], 0)
        self.assertEqual(
            nested(Print(self.out / "specific"))[0], {"lines": "light", "labels": "key"}
        )
        self.assertEqual(
            maize(Print(self.out / "recheck"))[0], {"lines": "light", "labels": "direct"}
        )

    def test_reader_versions_do_not_contain_assignment(self):
        for case in ("nested", "flies", "maize"):
            base = self.out / "readers" / case
            sizes = []
            for letter in "AB":
                page = (base / f"{letter}.html").read_text()
                self.assertNotRegex(
                    page, r"(personal/|default/|editor/|IRIS_MEMORY_DIR|key.txt|SHA-256)"
                )
                self.assertIn("data:image/png;base64,", page)
                if case == "flies":
                    self.assertIn("Sex and larval yeast concentration", page)
                    self.assertIn("https://doi.org/10.1038/s41586-026-11031-3", page)
                    self.assertIn("CC BY 4.0", page)
                sizes.append(re.search(r"@page\{size:([^;]+)", page)[1])
            self.assertEqual(sizes[0], sizes[1])
            key = (base / "key.txt").read_text()
            self.assertEqual(len(set(re.findall("[a-f0-9]{64}", key))), 2)

    def test_packets_balance_each_position_without_shipping_the_key(self):
        with (self.out / "readers/PRIVATE-order.csv").open(encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        names = ("maize", "nested", "flies")
        self.assertCountEqual(
            [(r["task"], r["position"], r["sheet"]) for r in rows], product(names, "123", "AB")
        )
        orders = []
        for file in sorted((self.out / "packets").iterdir()):
            assignments = [r for r in rows if r["packet"] == file.name]
            orders.append(tuple(r["task"] for r in assignments))
            with zipfile.ZipFile(file) as packet:
                self.assertEqual(packet.namelist(), ["1.html", "2.html", "3.html"])
                for row in assignments:
                    name, letter = row["task"], row["sheet"]
                    data = packet.read(row["position"] + ".html")
                    self.assertEqual(hashlib.sha256(data).hexdigest(), row["sha256"])
                    original = self.out / "readers" / name / (letter + ".html")
                    self.assertEqual(original.read_bytes(), data)
                    self.assertIn(f"reading-{name}-{letter}.txt", data.decode())
        self.assertCountEqual(orders, permutations(names))
        with self.assertRaisesRegex(ValueError, "task code"):
            reader_test.prepare_set([], "", [], self.out, code_prefix="../")

    def test_deliberately_shifted_axis_and_missing_spine(self):
        with pymupdf.open() as doc:
            page = doc.new_page()
            for i, x in enumerate((20, 20, 20.6)):
                page.draw_line((x * 72 / 25.4, 30 + 60 * i), (x * 72 / 25.4, 80 + 60 * i))
            with self.assertRaisesRegex(ValueError, "differ"):
                check_alignment.audit(page, near_x=20, count=3)
            with self.assertRaisesRegex(ValueError, "expected"):
                check_alignment.audit(page, near_x=20, count=3, radius=0.3)
            with self.assertRaisesRegex(ValueError, "expected"):
                check_alignment.audit(page, near_x=20, count=2)

    def test_removed_negative_range_fails_even_if_manifest_is_unchanged(self):
        source = self.out / "maize/personal"
        target = self.root / "tampered"
        target.mkdir()
        with pymupdf.open(source / "figure.pdf") as doc:
            page = doc[0]
            line = next(
                p
                for p in page.get_cdrawings()
                if p["type"] == "s" and abs(p["width"] - 0.84) < 0.001
            )
            x, y = line["rect"][:2]
            page.add_redact_annot(pymupdf.Rect(x - 0.3, y - 1, x + 0.3, y + 1))
            page.apply_redactions(graphics=2)
            doc.save(target / "figure.pdf")
        with self.assertRaises(ValueError):
            maize(Print(target))

    def test_adversarial_limits_fail_before_export(self):
        source = self.out / "maize/personal"
        recipe = json.loads((source / "recipe.json").read_text())
        recipe["panels"][0]["limits"] = [-20, 20]
        bad = self.root / "cropped.json"
        bad.write_text(json.dumps(recipe))
        out = self.root / "bad"
        result = subprocess.run(
            [
                sys.executable,
                S / "cns.py",
                "--spec",
                bad,
                "--data",
                source / "records.csv",
                "--memory",
                "--out",
                out,
            ],
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("cuts off evidence", result.stderr)
        self.assertFalse(out.exists())

    def test_mislabeled_fly_cell_fails_even_if_the_picture_is_identical(self):
        damaged = self.root / "swapped"
        shutil.copytree(self.out / "flies/personal", damaged)
        table = damaged / "marks.json"
        rows = json.loads(table.read_text())
        rows[0]["members"], rows[-1]["members"] = rows[-1]["members"], rows[0]["members"]
        table.write_text(json.dumps(rows))
        with self.assertRaisesRegex(ValueError, "Fly source identity"):
            flies(Print(damaged))

    def test_fly_percentages_require_a_quantity_on_the_printed_figure(self):
        source = self.out / "flies/personal"
        damaged = self.root / "unexplained-percent"
        damaged.mkdir()
        with pymupdf.open(source / "figure.pdf") as doc:
            page = doc[0]
            (word,) = page.search_for("yeast")
            page.add_redact_annot(word)
            page.apply_redactions()
            doc.save(damaged / "figure.pdf")
        with self.assertRaisesRegex(ValueError, "Missing Sex and larval yeast concentration"):
            flies(Print(damaged))


if __name__ == "__main__":
    unittest.main()
