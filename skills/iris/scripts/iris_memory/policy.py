"""A closed vocabulary. Neither import nor recall can modify scientific settings."""

import csv
import re
from pathlib import Path

CHECKS = {
    "lines": "Check the weight of the connecting strokes and trace both endpoints.",
    "labels": "Match group names to their marks, including ties and incomplete rows.",
    "panel_case": "Check every printed panel letter against the venue profile.",
    "layout": "Compare reading order and all model predictions with the source.",
    "box": "Match the box, counts and individual observations within every group.",
    "detail": "Confirm orientation, scale and attachment points against the reference.",
    "leaders": "Trace each leader to one landmark. Check crossings and anatomy.",
    "reading": "Find one value and its source, then check the proposed reading order.",
}
VALUES = {
    "lines": ("standard", "light"),
    "labels": ("key", "direct"),
    "panel_case": ("lower", "upper"),
    "layout": ("integrated", "mechanism", "evidence"),
    "box": ("left", "right"),
    "detail": ("inset", "alongside"),
    "leaders": ("straight", "elbow"),
    "reading": ("subject-first", "evidence-first"),
}
TASKS = {
    "paired": ("lines", "labels", "panel_case"),
    "nested": ("lines", "labels", "panel_case"),
    "mechanism": ("layout", "panel_case"),
    "time": ("lines", "panel_case"),
    "distribution": ("box",),
    "illustration": ("detail", "leaders"),
    "composition": ("reading",),
    **{key: ("panel_case",) for key in ("cns", "profile", "genome", "spatial", "library")},
    # A task can have its own reference gallery without a renderer override.
    **{key: () for key in ("traits", "quartet", "joint", "infographic", "graphical-abstract")},
}
REASONS = ("readability", "hierarchy", "less-clutter", "consistency", "fewer-lookups", "preference")
SOURCES = ("request", "comparison", "guide")
with (Path(__file__).resolve().parents[2] / "references/journal-profiles.csv").open(
    encoding="utf-8"
) as src:
    JOURNALS = {row["journal"]: row["panel_case"] for row in csv.DictReader(src)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def schema(obj, keys):
    require(isinstance(obj, dict) and set(obj) == set(keys), f"Expected only {', '.join(keys)}.")


def scope(value):
    require(
        isinstance(value, str)
        and re.fullmatch(r"personal|(?:lab|manuscript):[A-Za-z0-9][A-Za-z0-9_-]{0,39}", value),
        "Use personal, lab:alias or manuscript:alias. Choose a short alias with letters, digits, hyphens or underscores.",
    )
    return value.lower()


def validate(task, key, value):
    require(isinstance(task, str) and task in TASKS, "Unknown figure task.")
    require(
        key in TASKS[task] and value in VALUES[key],
        f"Unsupported choice for {task}. Keep evidence, limits, units and journals outside memory.",
    )


def parse(task, pairs):
    result = {}
    for pair in pairs:
        key, _, value = pair.partition("=")
        validate(task, key, value)
        require(key not in result, "Specify each choice only once.")
        result[key] = value
    return result


def proposal(task, values, target, reason, source="request"):
    require(reason in REASONS and source in SOURCES, "Choose a listed reason and origin.")
    require(isinstance(values, dict) and values, "Choose at least one convention.")
    rules = []
    for key, value in values.items():
        validate(task, key, value)
        rules.append(
            {
                "task": task,
                "key": key,
                "value": value,
                "scope": scope(target),
                "reason": reason,
                "source": source,
                "check": CHECKS[key],
                "approved": False,
            }
        )
    return rules


def check_rule(row):
    schema(row, ("task", "key", "value", "scope", "reason", "source", "check", "approved"))
    validate(row["task"], row["key"], row["value"])
    require(scope(row["scope"]) == row["scope"], "Use the normalized scope in saved conventions.")
    require(
        row["reason"] in REASONS
        and row["source"] in SOURCES
        and row["check"] == CHECKS[row["key"]]
        and row["approved"] is True,
        "Invalid or unapproved convention.",
    )


def identity(row):
    return row["task"], row["key"], row["scope"]


def save_rules(state, proposed):
    """One active decision per trigger and scope. The last authorized edit wins."""
    from uuid import uuid4

    rules = state["rules"]
    result = {}
    for item in proposed:
        item = dict(item, approved=True)
        check_rule(item)
        old = next((i for i, row in rules.items() if identity(row) == identity(item)), None)
        uid = old or "rule-" + uuid4().hex[:16]
        rules[uid] = result[uid] = item
    return result


def scopes(lab=None, manuscript=None):
    result = ["personal"]
    if lab is not None:
        result.append(scope("lab:" + lab))
    if manuscript is not None:
        result.append(scope("manuscript:" + manuscript))
    return result


def defaults(task, journal):
    if task in ("illustration", "composition"):
        return {}  # Custom artwork has no implicit renderer settings.
    choices = {k: VALUES[k][0] for k in TASKS[task]}
    if "panel_case" in choices and JOURNALS[journal] != "any":
        choices["panel_case"] = JOURNALS[journal]
    return choices


def resolve(
    state,
    task,
    *,
    lab=None,
    manuscript=None,
    journal="general",
    project=None,
    once=None,
    explore=False,
):
    """Return a reproducible choice set and a private explanation, kept separate."""
    require(task in TASKS and journal in JOURNALS, "Unknown figure task or journal.")
    choices, explanation = {}, []
    active = scopes(lab, manuscript)

    def apply(key, value, origin):
        validate(task, key, value)
        if key in choices and choices[key] != value:
            origin += f" (overrides {choices[key]})"
        choices[key] = value
        explanation.append(f"{key}={value} from {origin}")

    if state["enabled"]:
        triggers = ("paired", "nested") if task == "nested" else (task,)
        # Profile files are serialized by random ID. Use the decision itself
        # for report order, keeping scope and trigger precedence explicit.
        rules = sorted(state["rules"].items(), key=lambda item: identity(item[1]))
        for level in active:
            for trigger in triggers:
                for uid, row in rules:
                    if row["task"] == trigger and row["scope"] == level:
                        apply(
                            row["key"],
                            row["value"],
                            f"{level} {trigger} {uid}, {row['source']}, {row['reason']}",
                        )
    else:
        explanation.append("Memory is off.")
    for key, value in (project or {}).items():
        apply(key, value, "project settings")
    if explore:
        key = next(
            (k for k in TASKS[task] if k != "panel_case" or JOURNALS[journal] == "any"), None
        )
        require(key, "No compatible alternative for this task and journal.")
        options = VALUES[key]
        apply(
            key,
            options[(options.index(choices.get(key, options[0])) + 1) % len(options)],
            "one-figure exploration",
        )
    for key, value in (once or {}).items():
        apply(key, value, "this figure only")
    forced = JOURNALS[journal]
    if "panel_case" in choices and forced != "any" and choices["panel_case"] != forced:
        apply("panel_case", forced, f"required {journal} panel case")
    effective = defaults(task, journal)
    for key, value in effective.items():
        if key not in choices:
            source = f"{journal} profile" if key == "panel_case" else "renderer default"
            explanation.append(f"{key}={value} from {source}")
    effective.update(choices)
    return {
        "task": task,
        "choices": choices,
        "effective": effective,
        "explanation": explanation,
        "checks": [CHECKS[k] for k in choices],
    }
