"""Interchange an explicit subset of conventions, never a profile or file references."""

import hashlib
import json
from pathlib import Path

from . import policy, store
from .policy import require, schema

GUIDE = "iris-guide/1"
VOTE = "iris-comparison/1"


def export(state, ids, out):
    require(len(set(ids)) == len(ids) and 1 <= len(ids) <= 64, "Choose 1–64 distinct rules.")
    result = []
    for uid in ids:
        require(uid in state["rules"], "Only active rule IDs can be exported.")
        row = state["rules"][uid]
        result.append({key: row[key] for key in ("task", "key", "value", "reason")})
    bundle = {"format": GUIDE, "rules": result}
    decode(bundle)
    path = Path(out)
    require(
        path.suffix == ".json" and not path.resolve().is_relative_to(store.directory().resolve()),
        "Choose a new JSON file outside your private profile.",
    )
    with path.open("x", encoding="utf-8") as f:
        json.dump(bundle, f, indent=2, sort_keys=True)
        f.write("\n")
    return bundle


def decode(bundle):
    """Return a neutral decision list plus its allowed scope, without applying anything."""
    require(isinstance(bundle, dict), "Expected an Iris guide or comparison.")
    if bundle.get("format") == VOTE:
        schema(bundle, ("format", "task", "key", "value", "reason", "decision", "scope"))
        require(
            bundle["task"] == "paired" and bundle["key"] == "labels",
            "Unknown comparison. Only the paired labeling proof is supported.",
        )
        decision, target = bundle["decision"], bundle["scope"]
        require(
            decision in ("once", "prefer", "avoid")
            and target in ("personal", "lab", "manuscript", "figure")
            and (target == "figure") == (decision == "once"),
            "Invalid decision or scope.",
        )
        item = {k: bundle[k] for k in ("task", "key", "value", "reason")}
        policy.validate(item["task"], item["key"], item["value"])
        if decision == "avoid":
            item["value"] = "direct" if item["value"] == "key" else "key"
        items = [item]
    else:
        schema(bundle, ("format", "rules"))
        require(bundle["format"] == GUIDE, "Choose a supported Iris guide version.")
        items, target = bundle["rules"], None
    require(isinstance(items, list) and 1 <= len(items) <= 64, "Choose 1–64 conventions.")
    seen = set()
    for item in items:
        schema(item, ("task", "key", "value", "reason"))
        policy.validate(item["task"], item["key"], item["value"])
        require(item["reason"] in policy.REASONS, "Invalid reason.")
        key = item["task"], item["key"]
        require(key not in seen, "Share one choice per task and setting.")
        seen.add(key)
    return items, target


def plan(state, bundle, target):
    items, requested = decode(bundle)
    if requested == "figure":
        require(not target, "Use this decision only on the current figure.")
        return {"once": "--prefer labels=" + items[0]["value"], "stored": False}
    require(target, "Choose an explicit destination with --scope.")
    target = policy.scope(target)
    require(
        requested is None or requested == target.split(":")[0],
        "Choose the scope selected in the browser.",
    )
    existing = {policy.identity(row): row for row in state["rules"].values()}
    changes = []
    for item in items:
        task, key = item["task"], item["key"]
        (row,) = policy.proposal(
            task,
            {key: item["value"]},
            target,
            item["reason"],
            "comparison" if requested else "guide",
        )
        old = existing.get(policy.identity(row))
        if not old:
            status = "add"
        elif old["value"] != row["value"]:
            status = "replace"
        elif old["reason"] != row["reason"]:
            status = "update-reason"
        else:
            status = "unchanged"
        related = ("paired", "nested") if task in ("paired", "nested") else (task,)
        differences = [
            {"scope": scope, "task": t, "value": r["value"]}
            for (t, k, scope), r in existing.items()
            if t in related
            and k == key
            and (scope != target or t != task)
            and r["value"] != row["value"]
        ]
        changes.append(
            {
                "action": status,
                "current": old["value"] if old else None,
                "current_reason": old["reason"] if old else None,
                "proposed": row,
                "other_scopes": differences,
            }
        )
    # Bind the preview to both the reviewed content and the current set of decisions.
    snapshot = json.dumps([state["revision"], bundle, changes], sort_keys=True).encode()
    return {"changes": changes, "review": hashlib.sha256(snapshot).hexdigest()[:20]}


def import_file(path, scope, review):
    bundle = store.read_json(path, limit=32768)
    _, requested = decode(bundle)
    if requested == "figure":
        require(not review, "A one-figure choice cannot be saved. Use the returned --prefer flag.")
        return plan(store.empty(), bundle, scope)
    if not review:
        return plan(store.inspect(), bundle, scope)

    def apply(state):
        preview = plan(state, bundle, scope)
        require(
            preview.get("review") == review,
            "Preview again. The review is stale or not a saved choice.",
        )
        return policy.save_rules(
            state, [c["proposed"] for c in preview["changes"] if c["action"] != "unchanged"]
        )

    return store.change(apply)
