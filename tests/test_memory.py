"""Exercise preference changes through fresh CLIs and saved, independently read exports."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "skills/iris/scripts"
sys.path[:0] = [str(S), str(ROOT / "examples/memory")]
import demo
from iris_memory import policy, store
from verify import Print, timeline


class Sandbox(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.profile = self.root / "profile"
        self.env = dict(os.environ, IRIS_MEMORY_DIR=str(self.profile))

    def command(self, *argv, script="memory", error=False, profile=None):
        proc = subprocess.run(
            [sys.executable, S / (script + ".py"), *argv],
            env=self.env if not profile else dict(self.env, IRIS_MEMORY_DIR=str(profile)),
            capture_output=True,
            text=True,
            check=False,
        )
        if error:
            self.assertNotEqual(proc.returncode, 0, argv)
            self.assertNotIn("Traceback", proc.stderr)
            return proc.stderr
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc.stdout

    def mem(self, *argv, **kwargs):
        return json.loads(self.command(*argv, **kwargs))

    def save(self, *choices, scope="personal", profile=None):
        return self.mem("remember", "paired", *choices, "--scope", scope, profile=profile)

    def choices(self, *args, profile=None):
        return self.mem("explain", "paired", *args, profile=profile)["choices"]


class TestMemory(Sandbox):
    def test_independent_approvals_produce_the_same_ordered_report(self):
        state = store.empty()
        first, second = policy.proposal(
            "paired", {"lines": "light", "labels": "direct"}, "personal", "readability"
        )
        policy.save_rules(state, [first, second])
        report = policy.resolve(state, "paired")
        state["rules"] = dict(reversed(list(state["rules"].items())))
        # Reordering a serialized profile cannot change the order of checks.
        self.assertEqual(json.dumps(report), json.dumps(policy.resolve(state, "paired")))
        other = store.empty()
        policy.save_rules(other, [second, first])
        updated = policy.resolve(other, "paired")
        self.assertEqual(report["checks"], updated["checks"])
        self.assertEqual(list(report["choices"]), list(updated["choices"]))

    def test_full_loop(self):
        out = self.root / "demo"
        report = demo.demo(out)
        self.assertEqual([item["lines"] for item in report["lab_proofs"]], ["light", "standard"])
        self.assertEqual(
            [item["direct"] for item in report["reference_scores"].values()], [15, 17, 13, 15]
        )
        serialized = (out / "report.json").read_text()
        self.assertNotIn(str(self.root), serialized)
        self.assertNotRegex(serialized, r"(?:vote|rule|ref)-[a-f0-9]{16}")
        self.assertFalse(list(out.rglob("profile.json")))
        self.assertFalse(list(out.rglob("recovery.json")))

    def test_timeline_changes_only_individual_tracks(self):
        common = ("time", "--journal", "nature", "--width-mm", "89")
        old, new = self.root / "original", self.root / "new"
        self.command(*common, "--out", old, script="figures")
        self.mem("remember", "time", "lines=light")
        self.command(*common, "--memory", "--out", new, script="figures")
        timeline(Print(old))
        timeline(Print(new), light=True)
        self.assertEqual(demo.read(old / "marks.json"), demo.read(new / "marks.json"))
        self.assertNotEqual(demo.proof(old), demo.proof(new))

    def test_mechanism_layout_and_manual_guidance_are_separate(self):
        self.mem("remember", "mechanism", "layout=evidence")
        self.mem("remember", "illustration", "leaders=elbow", "detail=inset")
        self.mem("remember", "composition", "reading=subject-first")
        self.assertEqual(
            self.mem("explain", "illustration")["choices"], {"leaders": "elbow", "detail": "inset"}
        )
        self.assertEqual(
            self.mem("explain", "composition")["choices"], {"reading": "subject-first"}
        )

        def draw(name, *opts):
            path = self.root / name
            self.command(
                "mechanism",
                "--journal",
                "nature",
                "--width-mm",
                "89",
                "--out",
                path,
                *opts,
                script="figures",
            )
            return path

        recalled = draw("recalled", "--memory")
        manual = draw("manual", "--design", "evidence")
        current = draw("current", "--memory", "--design", "integrated")
        self.assertEqual(demo.proof(recalled), demo.proof(manual))
        self.assertNotEqual(demo.proof(current), demo.proof(recalled))
        for file in ("records.csv", "figure.caption.txt", "figure.alt.txt"):
            self.assertEqual((current / file).read_bytes(), (recalled / file).read_bytes())
        self.assertEqual(
            demo.read(current / "appearance.json")["choices"],
            {"panel_case": "lower", "layout": "integrated"},
        )
        self.assertEqual(self.mem("explain", "mechanism")["choices"], {"layout": "evidence"})
        for path, expected in (
            (recalled, "below"),
            (current, "beside"),
            (draw("above", "--design", "mechanism"), "above"),
        ):
            candidate = self.mem(
                "reference",
                path,
                "--name",
                expected,
                "--task",
                "mechanism",
                "--structure",
                "mixed",
                "--audience",
                "specialist",
                "--width-mm",
                "89",
            )
            (ref,) = candidate.values()
            self.assertEqual(
                ref["features"]["illustration"], {"value": expected, "basis": "geometry"}
            )
            self.assertEqual(ref["features"]["reading"]["basis"], "estimate")
        self.command(
            "time",
            "--appearance",
            recalled / "appearance.json",
            "--out",
            self.root / "bad",
            script="figures",
            error=True,
        )
        self.assertFalse((self.root / "bad").exists())

    def test_preview_scopes_edit_undo_venue_off(self):
        self.assertFalse(self.mem("propose", "paired", "lines=light")[0]["approved"])
        self.assertEqual(self.choices(), {})
        self.assertFalse(self.profile.exists())
        (uid,) = self.save("lines=light")
        self.assertEqual(list(self.save("lines=standard")), [uid])
        self.mem("undo")
        self.assertEqual(self.choices(), {"lines": "light"})
        self.save("lines=standard", scope="lab:oak")
        self.save("lines=light", "panel_case=upper", scope="manuscript:spring")
        self.assertEqual(self.choices("--lab", "oak"), {"lines": "standard"})
        active = ("--lab", "oak", "--manuscript", "spring")
        self.assertEqual(self.choices(*active), {"lines": "light", "panel_case": "upper"})
        resolved = self.mem(
            "explain", "paired", *active, "--prefer", "lines=standard", "--journal", "nature"
        )
        self.assertEqual(resolved["choices"], {"lines": "standard", "panel_case": "lower"})
        self.assertIn("required nature", " ".join(resolved["explanation"]))
        self.assertEqual(self.choices("--explore"), {"lines": "standard"})
        self.assertEqual(self.choices(), {"lines": "light"})
        self.assertFalse(self.mem("explain", "time")["choices"])
        self.mem("disable")
        self.assertFalse(self.choices(*active))
        self.assertEqual(self.choices("--prefer", "labels=key"), {"labels": "key"})
        self.mem("enable")
        self.assertIn(uid, self.command("guide"))
        self.mem("forget", uid)
        self.assertNotIn(uid, self.command("guide"))
        self.command("undo", error=True)
        for name in self.profile.iterdir():
            self.assertNotIn(uid.encode(), name.read_bytes())
        self.command("reset", error=True)
        self.mem("reset", "--confirm")
        self.assertFalse(self.choices(*active))

    def test_readonly_lookup_and_one_time_decision_without_a_profile(self):
        self.profile.mkdir()
        self.assertFalse(self.choices())
        self.command("guide")
        self.mem("inspect")
        self.assertEqual(list(self.profile.iterdir()), [])
        file = self.root / "this-figure.json"
        file.write_text(
            json.dumps(
                {
                    "format": "iris-comparison/1",
                    "task": "paired",
                    "key": "labels",
                    "value": "direct",
                    "reason": "preference",
                    "decision": "once",
                    "scope": "figure",
                }
            )
        )
        self.command("import", file, "--apply", "anything", error=True)
        self.assertEqual(list(self.profile.iterdir()), [])
        damaged = self.profile / "profile.json"
        damaged.write_text("damaged")
        self.assertEqual(
            self.mem("import", file), {"once": "--prefer labels=direct", "stored": False}
        )
        self.assertEqual(damaged.read_text(), "damaged")

    def test_safety_no_evidence_or_palette_channel(self):
        for pair in (
            "limits=10,12",
            "crop=extremes",
            "exclude=exception",
            "omit=NA",
            "hide=outliers",
            "unit=seconds",
            "labels=none",
            "palette=auto",
            "lines=invisible",
            "panel_case=import os",
        ):
            self.command("remember", "paired", pair, error=True)
        self.command("remember", "paired", "lines=light", "--scope", "lab:../x", error=True)
        self.assertFalse(self.profile.exists())

    def test_off_reproduces_original_and_replay_ignores_broken_profile(self):
        def draw(folder, *opts):
            destination = self.root / folder
            self.command("--demo", "--out", destination, *opts, script="cns")
            return destination

        self.save("lines=light", "labels=direct")
        standard = draw("standard")
        approved = draw("approved", "--memory")
        self.assertNotEqual(demo.proof(standard), demo.proof(approved))
        self.mem("disable")
        disabled = draw("off", "--memory")
        self.assertEqual(demo.proof(standard), demo.proof(disabled))
        self.assertEqual({p.name for p in standard.iterdir()}, {p.name for p in disabled.iterdir()})
        once = draw("once", "--memory", "--prefer", "lines=light")
        self.assertEqual(demo.read(once / "appearance.json")["choices"]["labels"], "key")
        self.mem("enable")
        (self.profile / "profile.json").write_text("broken")
        self.command("--demo", "--memory", "--out", self.root / "fail", script="cns", error=True)
        frozen = draw("frozen", "--appearance", approved / "appearance.json")
        self.assertEqual(demo.proof(approved), demo.proof(frozen))
        self.assertEqual((self.profile / "profile.json").read_text(), "broken")

    def test_nested_exception_cannot_rewrite_endpoint_preference(self):
        self.save("labels=direct", "lines=light")
        self.mem("remember", "nested", "labels=key")
        self.assertEqual(
            self.mem("explain", "nested")["choices"], {"labels": "key", "lines": "light"}
        )
        self.assertEqual(self.choices(), {"labels": "direct", "lines": "light"})
        self.save("labels=direct", scope="lab:oak")
        self.assertEqual(
            self.mem("explain", "nested", "--lab", "oak")["choices"]["labels"], "direct"
        )

    def test_alias_and_default_explanation(self):
        saved = self.save("lines=light", "labels=direct", scope="lab:Orchid")
        self.assertEqual(self.choices("--lab", "Orchid"), self.choices("--lab", "orchid"))
        self.mem("forget", next(uid for uid, item in saved.items() if item["key"] == "labels"))
        report = self.mem("explain", "nested", "--lab", "ORCHID", "--journal", "science")
        self.assertEqual(report["choices"], {"lines": "light"})
        self.assertEqual(
            report["effective"], {"lines": "light", "labels": "key", "panel_case": "upper"}
        )
        self.assertIn("labels=key from renderer default", report["explanation"])

    def test_concurrency(self):
        def save(i):
            self.save("labels=direct", scope=f"lab:l{i}")

        with ThreadPoolExecutor(max_workers=6) as pool:
            list(pool.map(save, range(14)))
        state = self.mem("inspect")
        self.assertEqual(len(state["rules"]), 14)
        self.assertEqual(state["revision"], 14)
        self.assertEqual(
            (self.profile / "profile.json").read_bytes(),
            (self.profile / "recovery.json").read_bytes(),
        )

    def test_migration_corruption_recovery_and_failed_write(self):
        (uid,) = self.save("labels=direct")
        path = self.profile / "profile.json"
        record = demo.read(path)
        v1 = {k: record[k] for k in ("rules", "enabled", "revision")}
        path.write_text(json.dumps(dict(v1, version=1)))
        self.assertEqual(self.choices(), {"labels": "direct"})
        self.save("lines=light")
        self.assertEqual(demo.read(path)["version"], 2)
        for data in (
            '{"partial"',
            '{"version":2,"version":1}',
            '{"v":NaN}',
            json.dumps(dict(record, version=99)),
        ):
            path.write_text(data)
            self.command("remember", "paired", "lines=standard", error=True)
            self.assertEqual(path.read_text(), data)
            self.assertIn(uid, self.command("recover"))
            self.mem("recover", "--confirm")
            self.assertEqual(self.choices(), {"labels": "direct", "lines": "light"})
        original = path.read_bytes()
        with (
            mock.patch.dict(os.environ, self.env),
            mock.patch("os.replace", side_effect=OSError),
            self.assertRaises(OSError),
        ):
            store.change(lambda state: state["rules"].clear())
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual((self.profile / "recovery.json").read_bytes(), original)
        self.assertFalse(list(self.profile.glob("*.tmp")))

    def test_interrupted_mirror_cannot_restore_forgotten_rule(self):
        (uid,) = self.save("labels=direct")
        rename = os.replace

        def interrupt(old, new):
            if Path(new).name == "recovery.json":
                raise OSError("Failed to publish mirror")
            rename(old, new)

        with (
            mock.patch.dict(os.environ, self.env),
            mock.patch("os.replace", side_effect=interrupt),
            mock.patch("sys.stderr") as stderr,
        ):
            store.change(lambda s: store.forget(s, [uid]), mode="forget")
            self.assertTrue(stderr.write.called)
        self.assertFalse(self.choices())
        self.command("recover", "--confirm", error=True)
        self.save("lines=light")
        self.mem("recover", "--confirm")
        self.assertEqual(self.choices(), {"lines": "light"})
        for file in self.profile.iterdir():
            self.assertNotIn(uid.encode(), file.read_bytes())

    def test_task_specific_lettering_cannot_break_a_manuscript(self):
        folder = self.root / "paper"
        self.command("init", folder, "--family", "paired", "--family", "time", script="paper")
        path = folder / "paper.json"
        doc = demo.read(path)
        doc["journal"] = "general"
        path.write_text(json.dumps(doc))
        self.save("panel_case=upper", "labels=direct")
        recipe = folder / "frozen.json"
        self.command("personalize", path, "--out", recipe, script="paper")
        figures = demo.read(recipe)["figures"]
        self.assertEqual(
            [f["appearance"]["choices"]["panel_case"] for f in figures], ["lower", "lower"]
        )
        self.assertEqual(figures[0]["appearance"]["choices"]["labels"], "direct")
        self.assertEqual(self.choices()["panel_case"], "upper")
        self.command("build", recipe, "--out", self.root / "result", script="paper")

    def test_frozen_manuscript(self):
        folder = self.root / "paper"
        self.command("init", folder, "--family", "paired", "--family", "time", script="paper")
        self.save("labels=direct", scope="lab:orchid")
        recipe = folder / "frozen.json"
        self.command(
            "personalize", folder / "paper.json", "--lab", "orchid", "--out", recipe, script="paper"
        )
        self.assertNotIn("orchid", recipe.read_text())
        self.assertNotIn("appearance", (folder / "paper.json").read_text())
        self.assertNotIn("labels", demo.read(recipe)["figures"][1]["appearance"]["choices"])
        self.mem("disable")
        self.save("labels=key", scope="lab:orchid")
        self.command("build", recipe, "--out", self.root / "result", script="paper")
        self.command("audit", self.root / "result", "--project", recipe, script="paper")
        printed = self.root / "result/fig1-paired"
        self.assertEqual(demo.read(printed / "appearance.json")["choices"]["labels"], "direct")
        self.assertIn('id="direct-1-1"', (printed / "figure.svg").read_text())
        (printed / "appearance.json").write_text("{}")
        self.command("audit", self.root / "result", script="paper", error=True)

    def test_share_update_two_profiles(self):
        second = self.root / "other-profile"
        (uid,) = self.save("labels=direct", scope="lab:private")
        self.save("lines=light")
        self.save("lines=standard", profile=second)
        self.save("labels=key", scope="lab:team", profile=second)
        path = self.root / "team.json"
        self.mem("export", uid, "--out", path)
        for token in ("private", "lines", str(self.root), uid, "source", "scope", "approved"):
            self.assertNotIn(token, path.read_text())
        args = ("import", path, "--scope", "lab:team")
        plan = self.mem(*args, profile=second)
        self.assertEqual(plan["changes"][0]["action"], "replace")
        self.assertEqual(self.choices("--lab", "team", profile=second)["labels"], "key")
        self.save("lines=light", scope="manuscript:paper", profile=second)
        self.command(*args, "--apply", plan["review"], profile=second, error=True)
        for profile, own in ((self.profile, "light"), (second, "standard")):
            self.mem(*args, "--apply", self.mem(*args, profile=profile)["review"], profile=profile)
            self.assertEqual(
                self.choices("--lab", "team", profile=profile), {"lines": own, "labels": "direct"}
            )
            self.assertEqual(self.mem(*args, profile=profile)["changes"][0]["action"], "unchanged")
        self.assertEqual(self.choices(profile=second), {"lines": "standard"})
        self.mem("undo", profile=second)
        self.assertEqual(self.choices("--lab", "team", profile=second)["labels"], "key")

    def test_malicious_imports_and_browser(self):
        item = {"task": "paired", "key": "labels", "value": "direct", "reason": "hierarchy"}
        path = self.root / "review.json"
        args = ("import", path, "--scope", "personal")
        for items in (
            [dict(item, source="../../malicious.py")],
            [item, item],
            [dict(item, value="hide")],
            [dict(item, key="limits")],
            [dict(item, reason="../")],
        ):
            path.write_text(json.dumps({"format": "iris-guide/1", "rules": items}))
            self.command(*args, error=True)
        path.write_text('{"format":"iris-guide/1","rules":[],"rules":[]}')
        self.command(*args, error=True)
        link = self.root / "link.json"
        link.symlink_to(path)
        self.command("import", link, error=True)
        vote = dict(item, format="iris-comparison/1", decision="once", scope="figure")
        path.write_text(json.dumps(vote))
        self.assertEqual(self.mem("import", path)["once"], "--prefer labels=direct")
        self.command(*args, error=True)
        self.assertFalse(self.profile.exists())
        path.write_text(json.dumps(dict(vote, decision="avoid", scope="personal")))
        self.mem(*args, "--apply", self.mem(*args)["review"])
        self.assertEqual(self.choices(), {"labels": "key"})

    def test_preview_discloses_nested_exception_and_changed_reason(self):
        self.save("labels=direct")
        self.mem("remember", "nested", "labels=key")
        path = self.root / "team.json"
        item = {"task": "paired", "key": "labels", "value": "direct", "reason": "fewer-lookups"}
        path.write_text(json.dumps({"format": "iris-guide/1", "rules": [item]}))
        args = ("import", path, "--scope", "personal")
        plan = self.mem(*args)
        change = plan["changes"][0]
        self.assertEqual(change["action"], "update-reason")
        self.assertEqual(
            change["other_scopes"], [{"scope": "personal", "task": "nested", "value": "key"}]
        )
        self.mem(*args, "--apply", plan["review"])
        self.assertIn("fewer-lookups", self.command("guide"))
        self.assertEqual(self.mem("explain", "nested")["choices"]["labels"], "key")
        self.mem("undo")
        self.assertNotIn("fewer-lookups", self.command("guide"))


if __name__ == "__main__":
    unittest.main()
