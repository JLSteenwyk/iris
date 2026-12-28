"""Compare predeclared simulated preferences on whole held-out Iris projects."""

import argparse
import csv
import hashlib
import json
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from proofs import HERE, SCRIPTS, check, proof, read

ROOT = HERE.parents[1]
EX = ROOT / "examples"
INPUT = SCRIPTS.parent / "templates/plates/inputs"
PLAN = HERE / "cases.json"
FLIES = EX / "cns/papers/source/nature.csv"
FLOWERS = EX / "scientific-plotting/iris/iris.csv"
MAIZE = INPUT / "darwin-maize.csv"
RAW = {
    "flies": FLIES,
    "maize": MAIZE,
    "flowers": FLOWERS,
    "nested": INPUT / "paired.csv",
    "timeline": INPUT / "time.csv",
    "planets": EX / "published-studies/data/transit.csv",
}


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(out):
    """Keep fly measurements unpaired. Each identifier names a source sheet and cell."""
    fly_csv = out / "flies.csv"
    groups = [f"{sex} {level}%" for sex in ("Female", "Male") for level in (8, 2, 1)]
    with (
        FLIES.open(encoding="utf-8") as f,
        fly_csv.open("x", encoding="utf-8", newline="") as dest,
    ):
        writer = csv.writer(dest)
        writer.writerow(["group", "id", "value"])
        for row in csv.DictReader(f):
            writer.writerow(
                [
                    row["sex"] + " " + row["larval_yeast_pct"] + "%",
                    row["sheet"] + "-" + row["cell"],
                    row["weight_ug"],
                ]
            )
    settings = out / "flies.json"
    dump(
        settings,
        {
            "options": {
                "label": "Fly mass",
                "unit": "µg",
                "groups": groups,
                "group_label": "Sex and larval yeast concentration",
            }
        },
    )
    planets = out / "planets.csv"
    planets.write_bytes(subprocess.check_output([sys.executable, EX / "cns/planets.py"]))
    return {
        "maize": ("cns", "--demo", "--width-mm", "183"),
        "nested": ("figures", "paired", "--width-mm", "89"),
        "flies": (
            "figures",
            "distribution",
            "--data",
            fly_csv,
            "--settings",
            settings,
            "--width-mm",
            "183",
        ),
        "timeline": ("figures", "time", "--width-mm", "89"),
        "flowers": (
            "cns",
            "--spec",
            INPUT / "flowers.json",
            "--data",
            FLOWERS,
            "--width-mm",
            "183",
        ),
        "planets": (
            "cns",
            "--spec",
            EX / "cns/planets.json",
            "--role",
            "results",
            "--data",
            planets,
            "--width-mm",
            "183",
        ),
    }


def render_pairs(out):
    plan = read(PLAN)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        env = dict(os.environ, IRIS_MEMORY_DIR=str(Path(tmp).resolve() / "profile"))

        def call(script, *args):
            command = [sys.executable, SCRIPTS / (script + ".py"), *args]
            p = subprocess.run(command, capture_output=True, text=True, env=env, check=False)
            check(p.returncode == 0, p.stderr)
            return p.stdout

        check(
            not json.loads(call("memory", "explain", "paired"))["choices"],
            "Initial profile not empty.",
        )
        for lesson in plan["lessons"]:
            call("memory", "remember", *lesson)
        jobs = prepare(out)
        check(jobs.keys() == plan["tests"].keys(), "Evaluation plan changed.")
        for name, args in jobs.items():
            for arm in ("default", "personal"):
                print(name, arm, flush=True)
                call(
                    *args,
                    "--journal",
                    "nature",
                    "--out",
                    out / name / arm,
                    *(["--memory"] if arm == "personal" else []),
                )

        # Stress tests after all first drafts. No later correction enters a primary score.
        call(
            *jobs["maize"],
            "--journal",
            "nature",
            "--out",
            out / "maize/labels",
            "--prefer",
            "labels=direct",
        )

        def paired(name, *extra):
            folder = out / name
            call(
                *jobs["nested"],
                "--journal",
                "nature",
                "--out",
                folder,
                "--memory",
                *extra,
            )
            return proof(folder)

        initial = proof(out / "nested/personal")
        check(
            paired("editor", "--prefer", "labels=key") != initial,
            "Editor exception missed.",
        )
        check(paired("next") == initial, "Editor instruction escaped its figure.")
        call("memory", "remember", "paired", "labels=key", "--scope", "lab:oak")
        call(
            "memory",
            "remember",
            "paired",
            "labels=direct",
            "--scope",
            "manuscript:leaf",
        )
        check(
            paired("lab", "--lab", "oak") == proof(out / "editor"),
            "Lab convention lost.",
        )
        check(
            paired("paper", "--lab", "oak", "--manuscript", "leaf") == initial,
            "Manuscript should take priority.",
        )
        call("memory", "remember", "paired", "labels=key", "lines=standard")
        check(paired("changed") == proof(out / "nested/default"), "New preference missed.")
        call("memory", "undo")
        check(paired("undo") == initial, "Undo did not restore the previous proof.")
        call("memory", "remember", "nested", "labels=key")
        check(paired("specific") == proof(out / "editor"), "Nested exception failed.")
        call(*jobs["maize"], "--journal", "nature", "--out", out / "recheck", "--memory")
        check(
            proof(out / "recheck") == proof(out / "maize/personal"),
            "Nested exception spread to endpoints.",
        )


def evaluate(out):
    from verify import inspect_pair

    scores = {}
    failures = {}
    for name, expected in read(PLAN)["tests"].items():
        try:
            arms, evidence = inspect_pair(name, out / name)
        except (ValueError, OSError, KeyError, AssertionError) as exc:
            failures[name] = str(exc)
            continue
        scores[name] = {
            "target": expected,
            "observed": arms,
            "verified": evidence,
            "source": str(RAW[name].relative_to(ROOT)),
            "source_sha256": sha(RAW[name]),
        }
    if failures:
        dump(out / "failures.json", failures)
        raise ValueError(f"Scientific checks failed. Do not score these proofs. {failures}")
    summary = {
        "protocol": "Simulated setting agreement on held-out datasets. No human ratings.",
        "plan_sha256": sha(PLAN),
        "projects": scores,
    }
    for arm in ("default", "personal"):
        total = sum(len(case["target"]) for case in scores.values())
        edits = [
            (name, k)
            for name, case in scores.items()
            for k, v in case["target"].items()
            if case["observed"][arm][k] != v
        ]
        summary[arm] = {
            "agreement": total - len(edits),
            "settings": total,
            "simulated_corrections": edits,
        }
    controls = [name for name, case in scores.items() if not case["target"]]
    regression = [
        (name, k)
        for name, case in scores.items()
        for k, v in case["target"].items()
        if case["observed"]["default"][k] == v and case["observed"]["personal"][k] != v
    ]
    changed = [
        name for name in controls if proof(out / name / "default") != proof(out / name / "personal")
    ]
    summary.update(
        regressions=regression,
        unrelated=controls,
        unexpected_control_changes=len(changed),
        detected_integrity_failures=len(failures),
        stress_checks=[
            "cold start",
            "one-figure exception",
            "next figure",
            "conflicting lab and manuscript",
            "changed mind",
            "undo",
            "nested exception",
            "unaffected endpoints",
        ],
    )
    dump(out / "results.json", summary)
    return summary


def packets(out):
    """Balance order and sheet across the six permutations. Keep all keys separate."""
    tasks = ("maize", "nested", "flies")
    orders = []
    # At each position, every task appears once in each direction. Switch the
    # letter pattern on reversal so position cannot predict the treatment.
    for cycle, letters in ((tasks, "ABA"), (tasks[::-1], "BAB")):
        for i in range(3):
            orders.append((cycle[i:] + cycle[:i], letters))
    secrets.SystemRandom().shuffle(orders)
    target = out / "packets"
    target.mkdir()
    with (out / "readers/PRIVATE-order.csv").open("x", encoding="utf-8", newline="") as log:
        writer = csv.writer(log)
        writer.writerow(["packet", "position", "task", "sheet", "sha256"])
        for number, (order, letters) in enumerate(orders, 1):
            name = f"set-{number:02}.zip"
            with zipfile.ZipFile(target / name, "x") as book:
                for pos, (task, letter) in enumerate(zip(order, letters, strict=True), 1):
                    sheet = out / "readers" / task / (letter + ".html")
                    # No file timestamps, original paths, other variants or answer keys.
                    book.writestr(
                        zipfile.ZipInfo(f"{pos}.html"),
                        sheet.read_bytes(),
                        compress_type=zipfile.ZIP_DEFLATED,
                    )
                    writer.writerow([name, pos, task, letter, sha(sheet)])


def readers(out):
    sys.path.insert(0, str(SCRIPTS))
    import reader_test

    (out / "readers").mkdir()
    shutil.copyfile(HERE / "scoring.md", out / "readers/PRIVATE-scoring.md")

    for name, prompts in {
        "maize": [
            "Which pot has a negative mean difference?",
            "Which pairs reversed in direction?",
            "What do the two ends of a horizontal bar represent?",
        ],
        "nested": [
            "Which plant is missing a visit?",
            "How many plants enter the mean change?",
            "Which complete plant did not change?",
        ],
        "flies": [
            "How many female flies are shown for 2% larval yeast?",
            "Which male group has the lowest median?",
            "Do points on one row represent matched flies?",
        ],
    }.items():
        base = out / name
        caption = (base / "default/figure.caption.txt").read_text(encoding="utf-8")
        if name == "flies":
            caption += (
                "\nUnpaired measurements. Adapted from Kosakamoto et al. (2026), "
                "Nature, Fig. 1d,e, https://doi.org/10.1038/s41586-026-11031-3. "
                "© The Author(s) 2026. CC BY 4.0, https://creativecommons.org/licenses/by/4.0/. "
                "The exploratory display replaces the paper’s summaries with box plots."
            )
        # Isolate labels (both with standard or both with light strokes) or box position.
        left = out / "editor" if name == "nested" else base / "default"
        right = base / "labels" if name == "maize" else base / "personal"
        reader_test.prepare_set(
            (left / "figure.pdf", right / "figure.pdf"),
            caption,
            prompts + ["How confident are you (1–5)? What made this difficult?"],
            out / "readers" / name,
            pad_height=True,
            code_prefix=name + "-",
        )
    packets(out)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True, help="A fresh private output directory")
    output = cli.parse_args().out
    output.mkdir(parents=True, exist_ok=False)
    render_pairs(output)
    report = evaluate(output)
    readers(output)
    print(json.dumps({k: v for k, v in report.items() if k != "projects"}, indent=2))
