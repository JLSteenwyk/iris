#!/usr/bin/env python3
"""Build editable overview, results and hybrid plates at a specified placement."""

import argparse
import csv
import hashlib
import json
import statistics
from pathlib import Path

import check_profile
import figures as fg  # Registers the bundled plate modules.
import profile_reader
from iris_memory import render as memory

import evidence_grid as grid  # isort: skip
import paired_profile  # isort: skip
from canvas import Style, allowed, label, require

MAIZE = fg.INPUT / "darwin-maize.csv"
SOURCE = "Darwin (1876), The Effects of Cross and Self Fertilisation in the Vegetable Kingdom, Table XCVII, p. 234."


def maize():
    """Recompute the row summaries from the archived measurements, before rounding."""
    normalized = MAIZE.read_text(encoding="utf-8").encode()
    require(
        hashlib.sha256(normalized).hexdigest()
        == "850ccafb287705bfab9c43d9ccf7f2fe74004994c4d4836c90f54294a7bd42ea",
        "Demo source changed. Supply your own data, caption and alt text with --spec and --data.",
    )
    raw = fg.read_rows(MAIZE, ("pot", "pair", "crossed_eighths", "self_eighths"))
    rows = []
    pairs = []
    for pot in dict.fromkeys(r["pot"] for r in raw):
        group = sorted((r for r in raw if r["pot"] == pot), key=lambda r: r["pair"])
        changes = []
        row = {"Pot": pot}
        for j, r in enumerate(group, 1):
            require(j == int(r["pair"]), "Unexpected within-pot pair key.")
            a, b = (int(r[k + "_eighths"]) * 2.54 / 8 for k in ("crossed", "self"))
            row[str(j)] = a - b
            changes.append(a - b)
            pairs.append(
                {
                    "pot": pot,
                    "pair": r["pair"],
                    "crossed_cm": a,
                    "self_cm": b,
                    "difference_cm": a - b,
                }
            )
        for j in range(len(group) + 1, 6):
            row[str(j)] = ""
        row.update(
            crossed=statistics.mean(int(r["crossed_eighths"]) for r in group)
            * 2.54
            / 8,
            selfed=statistics.mean(int(r["self_eighths"]) for r in group) * 2.54 / 8,
            average=statistics.mean(changes),
            low=min(changes),
            high=max(changes),
        )
        rows.append(row)
    cfg = {
        "source": SOURCE,
        "id": "Pot",
        "overview": "Comparing maize seedlings",
        "arrows": True,
        "stages": [
            {"drawing": "maize", "label": "Crossed or selfed"},
            {"drawing": "pot", "label": "Pair within a pot"},
            {"drawing": "height", "label": "Measure height"},
        ],
        "concept": "Each pair compares a crossed and a self-fertilised maize plant grown in the same pot. Plants and measuring guides are schematic and unscaled.",
        "panels": [
            {
                "kind": "matrix",
                "title": "Height difference by pair",
                "unit": "Crossed − selfed (cm)",
                "fields": list("12345"),
                "labels": ["01", "02", "03", "04", "05"],
                "limits": [-25, 25],
                "center": 0,
            },
            {
                "kind": "paired",
                "title": "Mean height",
                "unit": "Height (cm)",
                "fields": ["crossed", "selfed"],
                "labels": ["Crossed", "Selfed"],
                "limits": [30, 60],
            },
            {
                "kind": "interval",
                "title": "Pot differences",
                "show_values": True,
                "unit": "Mean difference (cm)",
                "interval": "Mean and full range",
                "fields": ["average", "low", "high"],
                "reference": 0,
                "limits": [-25, 25],
            },
        ],
        "caption": "Maize height by pot. The 15 pairs share four pots with 3, 3, 5 and 4 pairs respectively. Columns 01–05 identify pairs within each pot. Each numbered tile gives crossed minus self-fertilised height in cm. Dashes denote unused slots. The linked symbols compare pot means. The last panel shows the mean and observed minimum to maximum of the paired differences, with zero dashed. Values were converted from eighths of an inch before rounding. Only pot I has a negative mean difference.",
        "alt": "Crossed maize was taller in 13 of 15 pairs. Pair 02 in pot I and pair 04 in pot IV reversed direction. Only pot I had a negative mean difference. None of the ranges represent uncertainty about the mean.",
    }
    return cfg, rows, {"pairs": pairs, "source": raw}


def load(args):
    quant = args.role != "overview"
    if args.demo:
        require(
            not args.data and not args.spec,
            "Use --demo alone or supply a project specification.",
        )
        cfg, rows, tables = maize()
        return (
            cfg,
            rows if quant else [],
            tables if quant else {},
            {"maize": fg.sha(MAIZE)},
        )
    require(
        args.spec is not None,
        "Provide --spec for your project or --demo for the maize example.",
    )
    cfg = fg.json_file(args.spec)
    allowed(
        cfg,
        (
            "source",
            "id",
            "overview",
            "arrows",
            "stages",
            "concept",
            "panels",
            "paired_profile",
            "iris_widths",
            "question",
            "caption",
            "alt",
            "simulated",
        ),
        "figure",
    )
    require(
        type(cfg.get("simulated", False)) is bool, "simulated must be true or false."
    )
    inputs = {"spec": fg.sha(args.spec)}
    rows = []
    if "question" in cfg:
        require(
            "paired_profile" in cfg and label(cfg["question"]),
            "The reader question needs a paired profile.",
        )
    if "paired_profile" in cfg:
        require(
            "alt" not in cfg and "caption" not in cfg,
            "Profiles derive captions and alt text from records. Add reviewed interpretation after rendering.",
        )

        require(
            quant and args.data is not None,
            "Paired profiles need --data and the results or hybrid role.",
        )
        require(
            "panels" not in cfg, "Use a paired profile or summary panels separately."
        )
        if args.role == "hybrid" and "iris_widths" not in cfg:
            require(
                isinstance(cfg.get("stages"), list)
                and 1 <= len(cfg["stages"]) <= 4
                and type(cfg.get("arrows", False)) is bool,
                "Supply one to four stages for a hybrid, or select --role results.",
            )
        inputs["data"] = fg.sha(args.data)
        return cfg, fg.read_rows(args.data, paired_profile.columns(cfg)), {}, inputs
    require("iris_widths" not in cfg, "Use iris_widths with paired_profile.")
    if quant:
        require(
            args.data is not None,
            "Supply a CSV or TSV with --data for measured panels.",
        )
        panels = cfg["panels"]
        require(
            isinstance(panels, list) and panels,
            "Define at least one quantitative panel.",
        )
        key = label(cfg["id"])
        require(key == cfg["id"], "Trim the ID field name.")
        fields = list(dict.fromkeys(k for panel in panels for k in grid.fields(panel)))
        require(key not in fields, "Use a distinct ID column.")
        rows = fg.read_rows(args.data, [key, *fields])
        inputs["data"] = fg.sha(args.data)
    else:
        require(args.data is None, "Use hybrid for data and a schematic together.")
    return cfg, rows, {}, inputs


def signature(p):
    """Independent of position, case, colour and typography."""
    records = [
        {k: v for k, v in r.items() if k not in ("x_mm", "y_mm", "svg_id", "panel")}
        for r in p.evidence
    ]
    return hashlib.sha256(
        json.dumps(records, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()


def draw(args, folder, source, width, appearance=None):
    cfg, rows, tables, inputs = source
    style = fg.json_file(args.style) if args.style else {}
    if args.style:
        inputs["style"] = fg.sha(args.style)
    choices = appearance["choices"] if appearance else {}
    if "panel_case" in choices:
        style["panel_case"] = choices["panel_case"]
    layout = Style(args.journal, width, style)
    profile = "paired_profile" in cfg
    if profile:
        p, stats, caption_text, alt_text = paired_profile.render(
            layout, cfg, rows, args.role
        )
        tables = {**tables, "group-counts": stats}
        cfg_text = {"caption": caption_text, "alt": alt_text}
    else:
        p = grid.render(layout, cfg, rows, args.role, choices)
        cfg_text = cfg
    quant = args.role != "overview"
    art = args.role != "results"
    prefix = "Simulated example. " if cfg.get("simulated") else ""
    concept = (
        label(cfg["concept"]) if art and not (profile and "iris_widths" in cfg) else ""
    )
    caption = " ".join(
        filter(
            None,
            [
                concept,
                label(cfg_text["caption"]) if quant else "",
                label(cfg["source"]),
            ],
        )
    )
    alt = " ".join(filter(None, [concept, label(cfg_text["alt"]) if quant else ""]))
    sig = signature(p)
    spec = {
        "family": "paired_profile" if profile else "evidence_grid",
        "journal": args.journal,
        "width_mm": p.w,
        "role": args.role,
        "simulated": cfg.get("simulated", False),
        "settings": cfg,
        "evidence_sha256": sig,
    }
    if appearance:
        spec["appearance"] = appearance
    assets = {
        "tables": tables,
        "inputs": inputs,
        "attribution": label(cfg["source"]),
        "notes": [],
        "mark_labels": {
            r[
                "svg_id"
            ]: f"{r['key']} · {r['field']} · {r['value'] if r['value'] is not None else 'missing'}"
            for r in p.evidence
        },
    }
    if args.pptx:
        try:
            import editable
        except ModuleNotFoundError as err:
            if err.name != "pptx":
                raise
            raise ValueError(
                "Add python-pptx>=1.0.2 for --pptx, or omit --pptx."
            ) from err

        spec["powerpoint"] = editable.save(
            p, folder / "figure.pptx", caption=prefix + caption, alt=prefix + alt
        )
        spec["powerpoint"]["python-pptx"] = fg.version("python-pptx")
    proof = fg.save((p, rows, prefix + caption, prefix + alt, assets, spec), folder)
    require(not proof["fixes"], "PDF preflight failed. " + " ".join(proof["fixes"]))
    with fg.pymupdf.open(folder / "figure.pdf") as doc:
        doc[0].get_pixmap(dpi=180, colorspace=fg.pymupdf.csGRAY).save(
            folder / "grayscale.png"
        )
    fg.as_json(folder / "recipe.json", cfg)
    manifest = fg.json_file(folder / "manifest.json")
    if args.style or style:
        fg.as_json(folder / "style.json", style)
        manifest["files"]["style.json"] = fg.sha(folder / "style.json")
    for f in ("grayscale.png", "recipe.json"):
        manifest["files"][f] = fg.sha(folder / f)
    for path in (Path(__file__), fg.HERE / "editable.py" if args.pptx else None):
        if path:
            manifest["versioned_sources"][path.name] = fg.sha(path)
    if profile:
        fg.as_json(folder / "axes.json", p.profile_axes)
        manifest["profile_check"] = check_profile.audit(folder)
        manifest["focus"] = p.selected
        manifest["files"]["axes.json"] = fg.sha(folder / "axes.json")
        for module in [grid, paired_profile.iris_art, check_profile]:
            manifest["versioned_sources"][Path(module.__file__).name] = fg.sha(
                Path(module.__file__)
            )
    fg.as_json(folder / "manifest.json", manifest)
    return sig


def run(args):
    source = load(args)
    cfg = source[0]
    task = "cns"
    if "paired_profile" in cfg:
        task = "profile"
    elif args.role != "overview" and any(panel["kind"] == "paired" for panel in cfg["panels"]):
        task = "paired"
    appearance = memory.resolve(args, task, fg.json_file(args.style))

    def build(folder):
        before = set(fg.plt.get_fignums())
        try:
            digest = draw(args, folder, source, args.width_mm, appearance)
            if args.compare_width_mm:
                other = folder / "alternate"
                other.mkdir()
                require(
                    digest == draw(args, other, source, args.compare_width_mm, appearance),
                    "Measurements differ between placements. Check the reflow.",
                )
                require(
                    fg.json_file(folder / "manifest.json")["width_mm"]
                    != args.compare_width_mm,
                    "Choose two different widths.",
                )
            if "paired_profile" in source[0]:
                files = profile_reader.build(folder, source[0], source[1])
                manifest = fg.json_file(folder / "manifest.json")
                manifest["files"]["index.html"] = fg.sha(folder / "index.html")
                for file in files:
                    manifest["versioned_sources"][file.name] = fg.sha(file)
                fg.as_json(folder / "manifest.json", manifest)
        finally:
            for number in set(fg.plt.get_fignums()) - before:
                fg.plt.close(number)

    fg.transaction(args.out, build)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    memory.arguments(ap)
    source = ap.add_mutually_exclusive_group(required=True)
    source.add_argument(
        "--demo", action="store_true", help="Darwin's published maize pairs"
    )
    source.add_argument(
        "--spec", type=Path, help="Project JSON. See references/cns.md."
    )
    ap.add_argument("--data", type=Path)
    ap.add_argument("--style", type=Path, help="Existing Iris paper style JSON")
    ap.add_argument(
        "--role", choices=["overview", "results", "hybrid"], default="hybrid"
    )
    ap.add_argument(
        "--journal",
        choices=["nature", "cell", "science", "science-art", "general"],
        default="general",
    )
    ap.add_argument("--width-mm", type=fg.preflight.positive)
    ap.add_argument(
        "--compare-width-mm",
        type=fg.preflight.positive,
        help="Reflow and compare a second placement",
    )
    ap.add_argument(
        "--pptx",
        action="store_true",
        help="Also generate native PowerPoint shapes with python-pptx",
    )
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    try:
        run(args)
    except (OSError, ValueError, TypeError, KeyError, ImportError, csv.Error) as err:
        ap.error(str(err) if not isinstance(err, KeyError) else f"Missing field {err}")
    print(
        f"Inspect {args.out}/figure.pdf and preflight.json at placement. Confirm artwork policies separately."
    )


if __name__ == "__main__":
    main()
