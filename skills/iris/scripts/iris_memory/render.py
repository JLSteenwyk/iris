"""Opt in only at the start of a new project. Replay takes no dependency on a profile."""

import sys
from pathlib import Path

from . import policy, store


def starter_task(family):
    # The paired starter has repeated observations within a unit, unlike the CNS endpoint panel.
    return "nested" if family == "paired" else family


def arguments(cli):
    source = cli.add_mutually_exclusive_group()
    source.add_argument(
        "--memory", action="store_true", help="Apply approved Iris conventions to a new proof"
    )
    source.add_argument(
        "--appearance", type=Path, help="Replay a saved appearance.json without reading memory"
    )
    cli.add_argument(
        "--prefer",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="Override one design choice for this proof. Repeat as needed.",
    )
    cli.add_argument("--lab", help="Lab alias to activate with --memory")
    cli.add_argument("--manuscript", help="Manuscript alias to activate with --memory")
    cli.add_argument("--explore", action="store_true", help="Try another treatment once")


def replay(frozen, task, journal):
    policy.schema(frozen, ("version", "task", "journal", "choices"))
    policy.require(
        type(frozen["version"]) is int
        and frozen["version"] == 1
        and frozen["task"] == task
        and frozen["journal"] == journal
        and policy.TASKS.get(task)
        and isinstance(frozen["choices"], dict)
        and set(frozen["choices"]) == set(policy.TASKS[task]),
        "Appearance belongs to a different task, version or journal, or is incomplete.",
    )
    report = policy.resolve(store.empty(), task, journal=journal, once=frozen["choices"])
    policy.require(report["choices"] == frozen["choices"], "Frozen choices conflict with venue.")
    return frozen


def resolve(args, task, style, design=None, *, state=None):
    """Layer decision inputs in one place. Return only rendering instructions."""
    recall = getattr(args, "memory", False)
    path = getattr(args, "appearance", None)
    once = getattr(args, "prefer", [])
    explore = getattr(args, "explore", False)
    lab = getattr(args, "lab", None)
    manuscript = getattr(args, "manuscript", None)
    policy.require(recall or not (lab or manuscript), "Use --memory to select a lab or manuscript.")
    if not (recall or path or once or explore):
        return None
    project = {}
    if not policy.TASKS.get(task):
        policy.require(not (once or path or explore), "This renderer has no matching convention.")
        return None
    if "panel_case" in style and "panel_case" in policy.TASKS[task]:
        policy.require(
            policy.JOURNALS[args.journal] in ("any", style["panel_case"]),
            "Project panel case conflicts with the selected journal profile.",
        )
        project["panel_case"] = style["panel_case"]
    if design and task == "mechanism":
        project["layout"] = design
    if path:
        policy.require(not (once or explore), "Replay the frozen appearance on its own.")
        return replay(store.read_json(path, 8192), task, args.journal)
    if state is None:
        state = store.inspect() if recall else store.empty()
    if not state["enabled"] and not (once or explore):
        print("Memory is off. Using the original project settings.", file=sys.stderr)
        return None
    result = policy.resolve(
        state,
        task,
        journal=args.journal,
        project=project,
        lab=lab,
        manuscript=manuscript,
        once=policy.parse(task, once),
        explore=explore,
    )
    for message in result["explanation"]:
        print(message, file=sys.stderr)
    return {"version": 1, "task": task, "journal": args.journal, "choices": result["effective"]}
