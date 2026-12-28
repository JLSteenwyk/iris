"""Run the whole loop, isolating both the profile and each agent invocation."""

import argparse
import html
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree

import exchange
from proofs import HERE, SCRIPTS, check, proof, read
from verify import Print, maize, visits


def verify(out):
    for name in ("lesson", "labels", "revision", "baseline", "remembered", "restored", "replay"):
        path = out / name
        check(not read(path / "preflight.json")["fixes"], f"Preflight failed on {name}.")
        tree = ElementTree.parse(path / "figure.svg")
        direct = tree.findall(".//*[@id]")
        direct = [node for node in direct if node.get("id").startswith("direct-")]
        links = [node for node in tree.findall(".//*[@id]") if node.get("id").startswith("pair-")]
        learned = name in ("revision", "remembered", "replay")
        lesson = name in ("lesson", "labels", "revision")
        labeled = learned or name == "labels"
        check(len(direct) == ((11 if lesson else 8) if labeled else 0), "Wrong label count.")
        check(len(links) == (5 if lesson else 4), "Missing or invented pair.")
        for link in links:
            style = link.find("{*}path").attrib["style"]
            check(
                ("stroke-width: 0.55" if learned else "stroke-width: 0.67") in style,
                "Unexpected connecting stroke in the editable output.",
            )
        observed, _ = (visits if lesson else maize)(Print(path))
        check(
            observed
            == {
                "lines": "light" if learned else "standard",
                "labels": "direct" if labeled else "key",
            },
            "Print proof does not match the approved choices.",
        )
    for a, b in [("lesson", "revision"), ("baseline", "remembered")]:
        check(proof(out / a) != proof(out / b), "The intended appearance did not change.")
        for file in ("records.csv", "figure.caption.txt", "figure.alt.txt"):
            check(
                (out / a / file).read_bytes() == (out / b / file).read_bytes(),
                "Study records or interpretation changed.",
            )
        check(
            read(out / a / "manifest.json")["evidence_sha256"]
            == read(out / b / "manifest.json")["evidence_sha256"],
            "Evidence changed.",
        )
        check(
            read(out / a / "marks.json") == read(out / b / "marks.json"),
            "A comparison changed the position of a mark.",
        )
    for a, b in [("remembered", "replay"), ("baseline", "restored"), ("other", "control")]:
        check(proof(out / a) == proof(out / b), f"Unexpected difference between {a} and {b}.")


def showcase(out, scores):
    def panel(folder, label):
        alt = html.escape((out / folder / "figure.alt.txt").read_text(encoding="utf-8").strip())
        return f"""<figure id="{folder}">
<a href="{folder}/figure.pdf"><img alt="{alt}" src="{folder}/figure.png"></a>
<figcaption><b>{label}</b><a href="{folder}/figure.pdf">PDF</a>
<a download href="{folder}/figure.svg">Editable SVG</a>
<a href="{folder}/records.csv">Data</a></figcaption></figure>"""

    page = (HERE / "showcase.html").read_text(encoding="utf-8")
    for tag, items in {
        "@MAIZE@": [
            ("baseline", "Default"),
            ("remembered", "With memory"),
            ("restored", "After forgetting"),
            ("replay", "Frozen replay"),
        ],
        "@VISITS@": [("lesson", "First draft"), ("revision", "Approved revision")],
    }.items():
        page = page.replace(tag, "".join(panel(*item) for item in items))
    labels = {
        "reference_only": "Like this proof",
        "like_labeling": "Like its labeling",
        "reject_labeling": "Avoid its labeling",
        "after_forgetting": "Forget the vote",
    }
    table = []
    for key, name in labels.items():
        cells = []
        for score in (scores[key]["key"], scores[key]["direct"]):
            cell = f"<strong>{score}</strong>" if score > min(scores[key].values()) else str(score)
            cells.append("<td>" + cell + "</td>")
        table.append(f'<tr><th scope="row">{name}</th>{"".join(cells)}</tr>')
    page = page.replace("@RANKING@", "".join(table))
    shutil.copytree(HERE.parents[1] / "docs/fonts", out / "fonts")
    shutil.copyfile(HERE.parents[1] / "brand/iris.svg", out / "iris.svg")
    (out / "index.html").write_text(page, encoding="utf-8")


def demo(out, scripts=SCRIPTS):
    out.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        env = dict(os.environ, IRIS_MEMORY_DIR=str(Path(tmp).resolve() / "profile"))

        def call(script, *args, who="profile"):
            p = subprocess.run(
                [sys.executable, "-B", scripts / script, *args],
                env={**env, "IRIS_MEMORY_DIR": str(Path(tmp).resolve() / who)},
                check=False,
                text=True,
                capture_output=True,
            )
            check(p.returncode == 0, p.stderr or p.stdout)
            return p.stdout

        def memory(*args, who="profile"):
            return json.loads(call("memory.py", *args, who=who))

        def plot(name, *args, who="profile"):
            call("cns.py", "--journal", "nature", "--out", out / name, *args, who=who)

        visits = (
            "--role",
            "results",
            "--spec",
            HERE / "visits.json",
            "--data",
            HERE / "visits.csv",
            "--width-mm",
            "89",
        )
        maize = ("--demo", "--width-mm", "183")
        other = ("--demo", "--role", "overview", "--width-mm", "183")
        plot("lesson", *visits)
        plot("baseline", *maize)
        plot("control", *other)
        choice = ("paired", "lines=light", "labels=direct", "--reason", "fewer-lookups")
        proposal = memory("propose", *choice)
        check(not Path(env["IRIS_MEMORY_DIR"]).exists(), "A preview wrote a profile.")
        plot("labels", *visits, "--prefer", "labels=direct")
        check(
            read(out / "labels/marks.json") == read(out / "lesson/marks.json"),
            "The single-choice comparison moved observations.",
        )
        plot("revision", *visits, "--prefer", "lines=light", "--prefer", "labels=direct")
        saved = memory("remember", *choice)
        plot("remembered", *maize, "--memory")
        explanation = memory("explain", "paired", "--journal", "nature")
        check(explanation["choices"] == {"lines": "light", "labels": "direct"}, "Recall failed.")
        check(
            all(any(uid in line for line in explanation["explanation"]) for uid in saved),
            "Missing rule provenance.",
        )
        plot("other", *other, "--memory")
        label = next(uid for uid, rule in saved.items() if rule["key"] == "labels")
        memory("export", label, "--out", out / "shared-labels.json")
        memory("forget", *saved)
        plot("restored", *maize, "--memory")
        plot("replay", *maize, "--appearance", out / "remembered/appearance.json")
        check(not memory("explain", "paired")["choices"], "Decision remains active.")
        verify(out)
        shared = exchange.share(out, memory, plot, maize)
        scores = exchange.references(out, memory)
        report = {
            "proposal": proposal,
            "recalled": explanation["choices"],
            "checks": explanation["checks"],
            "lab_proofs": shared,
            "reference_scores": scores,
            "result": "Unrelated overview, forgotten baseline and frozen replay matched in pixels.",
        }
        (out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        showcase(out, scores)
        return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="New demonstration directory")
    parser.add_argument(
        "--atlas", action="store_true", help="Also refresh the four public example plates"
    )
    args = parser.parse_args()
    result = demo(args.out)
    if args.atlas:
        target = HERE.parents[1] / "docs/memory"
        target.mkdir(exist_ok=True)
        for name in ("lesson", "labels", "baseline", "remembered"):
            for suffix in ("pdf", "svg"):
                shutil.copyfile(
                    args.out / name / f"figure.{suffix}", target / f"iris-{name}.{suffix}"
                )
    print(json.dumps(result, indent=2))
    print(f"Open {args.out / 'index.html'} for the comparison.")
