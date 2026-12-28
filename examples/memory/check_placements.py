"""Check the five supported quantitative treatments against an existing all-profile Atlas run."""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from proofs import HERE, SCRIPTS, check, proof, read

sys.path[:0] = [str(HERE.parent / "scientific-plotting/atlas"), str(SCRIPTS)]
from iris_memory.references import digest, from_proof
from render import LAYOUTS, PLACEMENTS


def evidence(folder):
    """Keep source keys, grouping, labels, values and intervals independent of placement."""
    return [
        {k: v for k, v in obj.items() if k not in {"x_mm", "y_mm", "svg_id", "panel"}}
        for obj in read(folder / "marks.json")
    ]


def compare(root, out):
    for journal, width in PLACEMENTS:
        for family, design in LAYOUTS:
            folder = root / "-".join(filter(None, (family, design, f"{journal}{width}")))
            hints = from_proof(folder, digest((folder / "figure.png").read_bytes()))
            if family == "mechanism":
                expected = {"mechanism": "above", "evidence": "below", "integrated": "beside"}[
                    design
                ]
                check(
                    hints["illustration"]["value"] == expected,
                    f"Misplaced illustration in {folder.name}.",
                )
    print(f"{len(PLACEMENTS) * len(LAYOUTS)} Atlas references inspected.", flush=True)
    out.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(dir=out) as scratch:
        env = dict(os.environ, IRIS_MEMORY_DIR=str(Path(scratch).resolve() / "trial"))

        def run(command, *args):
            proc = subprocess.run(
                [sys.executable, "-B", SCRIPTS / (command + ".py"), *args],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            check(proc.returncode == 0, proc.stderr + proc.stdout)

        run("memory", "remember", "paired", "labels=direct", "lines=light")
        run("memory", "remember", "time", "lines=light")
        run("memory", "remember", "mechanism", "layout=evidence")
        run("memory", "remember", "distribution", "box=right")
        count = 0
        for journal, width in PLACEMENTS:
            tag = f"{journal}{width}"
            options = ("--journal", journal, "--width-mm", str(width))
            for task in ("time", "distribution", "paired", "mechanism", "maize"):
                case = f"{task}-{tag}"
                trial = out / case
                if task == "maize":
                    base = out / f"original-{tag}"
                    args = ("cns", "--demo", "--role", "results")
                    run(*args, *options, "--out", base)
                else:
                    args = ("figures", task)
                    base = root / (f"mechanism-evidence-{tag}" if task == "mechanism" else case)
                run(*args, *options, "--out", trial, "--memory")
                report = read(trial / "preflight.json")
                check(
                    not report["fixes"] and abs(report["placed_mm"][0] - width) < 0.01,
                    f"Unexpected placement or preflight failure for {case}.",
                )
                for name in ("records.csv", "figure.alt.txt", "figure.caption.txt"):
                    check(
                        (trial / name).read_bytes() == (base / name).read_bytes(),
                        f"{case} changed {name}.",
                    )
                check(evidence(trial) == evidence(base), f"Evidence changed for {case}.")
                check(
                    read(trial / "manifest.json")["style"]["case"]
                    == read(base / "manifest.json")["style"]["case"],
                    f"Venue lettering changed for {case}.",
                )
                # This Atlas entry explicitly requests the same layout as the
                # approved mechanism rule. Other controls use default settings.
                check(
                    (proof(trial) == proof(base)) == (task == "mechanism"),
                    f"Unexpected pixels for {case}.",
                )
                count += 1
            print(f"{journal}, {width} mm passed.", flush=True)
    print(f"{count} personalized placements passed. Inspect the rendered results at print size.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("atlas", type=Path, help="Output of the Atlas render.py --all-profiles run")
    parser.add_argument("--out", required=True, type=Path, help="New review directory")
    args = parser.parse_args()
    compare(args.atlas, args.out)
