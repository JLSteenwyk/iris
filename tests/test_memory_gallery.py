"""Exercise reference-only learning independently of the renderer."""

import io
import json
import sys
import unittest
import zipfile

from PIL import Image
from test_memory import ROOT, Sandbox

sys.path.insert(0, str(ROOT / "tools"))
from iris_memory.references import arrangement
from memory_privacy import check_archive, check_public_tree


class GalleryTest(Sandbox):
    def test_read_geometry_without_inventing_a_missing_landmark(self):
        art = [{"landmarks_mm": {"tail": None, "start": [5, 10], "end": [12, 10]}}]
        self.assertEqual(arrangement(art, [{"x_mm": 10, "y_mm": 25}]), "above")
        self.assertIsNone(arrangement(art, [{"x_mm": 10, "y_mm": 10}]))
        self.assertIsNone(arrangement(art, [{"x_mm": 50, "y_mm": 25}]))
        with self.assertRaises(ValueError):
            arrangement(art, [{"x_mm": 10, "y_mm": float("nan")}])

    def test_gallery_does_not_require_an_automatic_renderer_choice(self):
        args = (
            "--task",
            "joint",
            "--structure",
            "groups",
            "--audience",
            "general",
            "--width-mm",
            "178",
        )
        self.mem("reference", "https://example.org/study", "--name", "joint", *args, "--add")
        self.assertEqual(self.mem("explain", "joint")["matching_references"], 1)
        self.assertEqual(self.mem("rank", *args)["ranked"][0]["name"], "joint")
        self.assertEqual(self.mem("explain", "traits")["matching_references"], 0)
        self.command("remember", "joint", "labels=direct", error=True)

    def test_release_rejects_private_reviews_and_nested_renamed_profiles(self):
        (uid,) = self.save("labels=direct")
        public = self.root / "public"
        public.mkdir()
        self.mem("export", uid, "--out", public / "lab.json")
        check_public_tree(public)
        private = public / "reference.html"
        self.mem("rank", *self.context(), "--html", private)
        with self.assertRaisesRegex(ValueError, "Private reference"):
            check_public_tree(public)
        private.unlink()
        for name in ("profile.json", "recovery.json"):
            nested = io.BytesIO()
            with zipfile.ZipFile(nested, "w") as bundle:
                bundle.writestr("project/renamed.json", (self.profile / name).read_bytes())
            with zipfile.ZipFile(public / "kit.zip", "w") as bundle:
                bundle.writestr("folder/studies.zip", nested.getvalue())
            with (
                zipfile.ZipFile(public / "kit.zip") as bundle,
                self.assertRaisesRegex(ValueError, "Private memory profile"),
            ):
                check_archive(bundle)
            with self.assertRaisesRegex(ValueError, "Private memory profile"):
                check_public_tree(public)

    def context(self, task="paired", width=89):
        return (
            "--task",
            task,
            "--structure",
            "paired",
            "--audience",
            "specialist",
            "--width-mm",
            str(width),
        )

    def ref(self, name, feature, width=89):
        result = self.mem(
            "reference",
            f"https://example.org/papers/{name}",
            "--add",
            "--name",
            name,
            *self.context(width=width),
            "--feature",
            f"labeling={feature}",
            "--feature",
            "illustration=above",
        )
        return next(iter(result))

    def test_transfer_by_selected_reason_only(self):
        first = self.ref("example", "direct", 183)
        key = self.ref("candidate-a", "key")
        direct = self.ref("candidate-b", "direct", 100)

        def order(*args):
            ranked = self.mem("rank", *self.context(), *args)
            self.assertIsNotNone(ranked["alternative"])
            return [r["id"] for r in ranked["ranked"] if r["id"] != first]

        self.assertEqual(order(), [key, direct])
        self.mem("vote", first, "like", "--scope", "lab:b")
        self.assertEqual(order("--lab", "b"), [key, direct])
        (uid,) = self.mem("vote", first, "like", "--scope", "lab:b", "--reason", "labeling")
        self.assertEqual(order("--lab", "b"), [direct, key])
        self.assertEqual(order(), [key, direct])
        self.assertEqual(self.mem("rank", *self.context("time"))["ranked"], [])
        self.assertEqual(self.choices(), {})
        self.assertIn(uid, self.command("guide"))
        self.mem("vote", first, "reject", "--scope", "lab:b", "--reason", "labeling")
        rows = self.mem("rank", *self.context(), "--lab", "b")
        self.assertEqual(rows["excluded"], [first])
        self.assertEqual(self.mem("explain", "paired", "--lab", "b")["matching_references"], 2)
        self.assertEqual(self.mem("explain", "paired")["matching_references"], 3)
        self.assertEqual(self.mem("explain", "time")["matching_references"], 0)
        self.assertNotIn(first, self.command("explain", "paired"))
        self.assertEqual(rows["ranked"][0]["id"], key)
        self.mem("undo")
        self.assertEqual(order("--lab", "b"), [direct, key])
        self.mem("disable")
        self.assertEqual(self.mem("explain", "paired")["matching_references"], 0)
        self.assertFalse(self.mem("rank", *self.context())["ranked"])
        self.mem("enable")
        self.mem("tag", first, "labeling=key")
        self.assertEqual(self.mem("inspect")["votes"][uid]["reason"], "this-only")
        self.mem("undo")
        self.mem("forget", uid)
        self.assertEqual(order("--lab", "b"), [key, direct])
        self.assertNotIn(uid, self.command("guide"))
        (rule,) = self.save("labels=direct")
        self.assertEqual(order(), [direct, key])
        self.mem("forget", rule)
        self.assertEqual(order(), [key, direct])
        self.mem("vote", first, "like", "--reason", "labeling")
        self.mem("forget", first)
        self.assertFalse(self.mem("inspect")["votes"])
        for file in self.profile.iterdir():
            for token in (uid, rule, first):
                self.assertNotIn(token.encode(), file.read_bytes())

    def test_pixels_are_ephemeral_and_tags_editable(self):
        file = self.root / "forbidden-private-name.png"
        Image.new("RGB", (80, 40), "white").save(file)
        command = ("reference", file, "--name", "control", *self.context())
        preview = self.mem(*command)
        (uid,) = preview
        self.assertEqual(
            preview[uid]["features"]["density"], {"value": "open", "basis": "estimate"}
        )
        self.assertFalse(self.profile.exists())
        self.assertEqual(self.mem(*command, "--add"), preview)
        self.command(*command, "--add", error=True)
        self.mem("tag", uid, "reading=down", "density=unknown")
        html = self.root / "private.html"
        row = self.mem("rank", *self.context(), "--html", html, "--image", file)["ranked"][0]
        self.assertEqual(row["features"], {"reading": {"basis": "user", "value": "down"}})
        self.assertIn("data:image/png", html.read_text())
        self.assertNotIn(file.name, html.read_text())
        for item in self.profile.iterdir():
            self.assertNotIn(file.name.encode(), item.read_bytes())
            self.assertNotIn(b"base64", item.read_bytes())

    def test_proof_and_untrusted_files(self):
        out = self.root / "proof"
        self.command("--demo", "--prefer", "labels=direct", "--out", out, script="cns")
        args = ("--name", "maize", *self.context(width=183))
        result = self.mem("reference", out, *args)
        (row,) = result.values()
        self.assertEqual(row["features"]["labeling"], {"basis": "recipe", "value": "direct"})
        self.assertEqual(row["features"]["illustration"], {"value": "above", "basis": "geometry"})
        art = out / "art.json"
        before = art.read_bytes()
        art.write_text("[]")
        self.command("reference", out, *args, "--add", error=True)
        art.write_bytes(before)
        (out / "appearance.json").write_text(json.dumps({"script": "../evil.py"}))
        self.command("reference", out, *args, "--add", error=True)
        fake = self.root / "image.svg"
        fake.write_text("<svg><script>unsafe()</script></svg>")
        for item in (
            fake,
            "file:///etc/foo",
            "https://127.0.0.1/paper",
            "https://intranet.local/secret",
            "https://example.org/paper?secret=x",
            "https://foo:secret@example.org/bar",
        ):
            self.command("reference", item, *args, "--add", error=True)
        self.assertFalse(self.profile.exists())

    def test_local_preview_can_carry_explicit_public_provenance(self):
        image = self.root / "paper.png"
        Image.new("RGB", (40, 60), "white").save(image)
        url = "https://doi.org/10.24432/C56C76"
        args = ("reference", image, "--name", "sample", *self.context())
        (uid,) = self.mem(*args)
        self.command(*args, "--citation", "file:///private/workspace", "--add", error=True)
        row = self.mem(*args, "--citation", url, "--add")[uid]
        self.assertEqual(row["source"]["url"], url)
        self.assertEqual(row["source"]["kind"], "image")
        self.assertNotIn(str(image), self.command("inspect"))


if __name__ == "__main__":
    unittest.main()
