#!/usr/bin/env python3
"""Preview, save and inspect local Iris conventions. No assistant account required."""

import argparse
import json

from iris_memory import gallery, policy, references, sharing, store
from iris_memory.policy import require


def add_context(parser):
    parser.add_argument("--lab", help="Active lab alias")
    parser.add_argument("--manuscript", help="Active manuscript alias")


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    gallery.arguments(commands)
    commands.add_parser("choices", help="List supported tasks, options and reasons")
    commands.add_parser("inspect", help="Current profile without undo history")
    commands.add_parser("guide", help="Read the current style guide as Markdown")
    for name, desc in [
        ("propose", "Preview a correction without recording it"),
        ("remember", "Save an explicitly approved correction, or edit the same scoped choice"),
    ]:
        p = commands.add_parser(name, help=desc)
        p.add_argument("task", choices=[name for name, keys in policy.TASKS.items() if keys])
        p.add_argument("choice", nargs="+", metavar="KEY=VALUE")
        p.add_argument(
            "--scope", default="personal", help="personal, lab:alias or manuscript:alias"
        )
        p.add_argument("--reason", default="preference", choices=policy.REASONS)
    p = commands.add_parser("explain", help="Resolve a task without rendering")
    p.add_argument("task", choices=policy.TASKS)
    p.add_argument("--journal", choices=policy.JOURNALS, default="general")
    p.add_argument("--prefer", action="append", default=[], metavar="KEY=VALUE")
    p.add_argument("--explore", action="store_true")
    add_context(p)
    for name in ("disable", "enable", "undo"):
        commands.add_parser(name)
    p = commands.add_parser("forget", help="Permanently remove IDs and clear all undo history")
    p.add_argument("ids", nargs="+")
    for name in ("reset", "recover"):
        commands.add_parser(name).add_argument("--confirm", action="store_true")
    p = commands.add_parser("export", help="Export selected conventions without profile data")
    p.add_argument("ids", nargs="+")
    p.add_argument("--out", required=True)
    p = commands.add_parser(
        "import", help="Preview a guide or browser decision, then --apply its review code"
    )
    p.add_argument("file")
    p.add_argument("--scope", help="Destination personal, lab:alias or manuscript:alias")
    p.add_argument("--apply", metavar="REVIEW")
    return parser


def guide(state):
    lines = [
        "# Iris style guide",
        "",
        "Memory is on." if state["enabled"] else "Memory is off.",
        "",
    ]
    for uid, rule in sorted(state["rules"].items()):
        lines.append(
            "- **{scope}** · {task} · {key} = {value} ({reason}, {source}). {check} ".format(**rule)
            + f"[{uid}]"
        )
    if not state["rules"]:
        lines.append("No saved conventions.")
    if state["votes"]:
        lines.extend(("", "## Reference feedback", ""))
        for uid, v in sorted(state["votes"].items()):
            ref = state["references"][v["reference"]]
            lines.append(
                f"- **{v['scope']}** · {ref['task']} · {v['decision']} {ref['name']} "
                f"({v['reason']}) [{uid}]"
            )
    return "\n".join(lines)


def undo(state):
    require(state["undo"], "Nothing to undo.")
    state.update(state["undo"].pop())
    return {"undone": True}


def run(args):
    command = args.command
    if command == "export":
        return sharing.export(store.inspect(), args.ids, args.out)
    if command == "import":
        return sharing.import_file(args.file, args.scope, args.apply)
    if command == "choices":
        return {
            "tasks": policy.TASKS,
            "choices": policy.VALUES,
            "reasons": policy.REASONS,
            "reference_features": references.FEATURES,
        }
    if command in ("reference", "vote", "tag", "rank"):
        return gallery.run(args)
    if command in ("remember", "propose"):
        rules = policy.proposal(
            args.task, policy.parse(args.task, args.choice), args.scope, args.reason
        )
        if command == "propose":
            return rules
        return store.change(lambda state: policy.save_rules(state, rules))
    if command == "explain":
        state = store.inspect()
        report = policy.resolve(
            state,
            args.task,
            lab=args.lab,
            manuscript=args.manuscript,
            journal=args.journal,
            once=policy.parse(args.task, args.prefer),
            explore=args.explore,
        )
        candidates, _, excluded = gallery.available(state, args)
        report["matching_references"] = len(candidates) - len(excluded)
        return report
    if command == "guide":
        return guide(store.inspect())
    if command == "inspect":
        return {k: v for k, v in store.inspect().items() if k != "undo"}
    if command == "forget":
        return store.change(lambda s: store.forget(s, args.ids), mode="forget")
    if command == "undo":
        return store.change(undo, mode="undo")
    if command in ("enable", "disable"):

        def toggle(state):
            state["enabled"] = command == "enable"
            return {"enabled": state["enabled"]}

        return store.change(toggle)
    if command == "recover" and not args.confirm:
        return guide(store.load(store.directory() / "recovery.json"))
    if command in ("recover", "reset"):
        require(args.confirm, "Reset removes all local conventions and references. Add --confirm.")
        return store.change(
            lambda state: {"action": command, "rules": len(state["rules"])}, mode=command
        )
    raise ValueError("Unknown command.")


def main():
    parser = build_parser()
    try:
        response = run(parser.parse_args())
        print(
            response
            if isinstance(response, str)
            else json.dumps(response, indent=2, ensure_ascii=False)
        )
    except (ValueError, TypeError, OSError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
