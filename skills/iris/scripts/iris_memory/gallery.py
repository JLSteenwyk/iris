"""Explainable reference ranking. Recompute from current consent, never from cached weights."""

import base64
import html
import io
import re
from pathlib import Path

from . import policy, store
from . import references as refs
from .policy import require, schema


def validate_gallery(state):
    for uid, ref in state["references"].items():
        refs.validate_reference(uid, ref)
    seen = set()
    for uid, vote in state["votes"].items():
        schema(vote, ("reference", "scope", "decision", "reason"))
        require(policy.scope(vote["scope"]) == vote["scope"], "Invalid vote scope.")
        key = vote["reference"], vote["scope"]
        require(
            re.fullmatch("vote-[0-9a-f]{16}", uid)
            and key not in seen
            and vote["decision"] in ("like", "reject")
            and vote["reference"] in state["references"]
            and (
                vote["reason"] == "this-only"
                or vote["reason"] in state["references"][vote["reference"]]["features"]
            ),
            "Invalid or duplicate vote. Forget a vote before removing its reason.",
        )
        seen.add(key)


def vote(state, args):
    ref = state["references"].get(args.id)
    require(ref is not None, "Unknown gallery reference.")
    target = policy.scope(args.scope)
    require(
        args.reason == "this-only" or args.reason in ref["features"],
        "Choose a feature present on the reference.",
    )
    uid = "vote-" + refs.digest(f"{args.id}/{target}".encode())[:16]
    item = {"reference": args.id, "decision": args.decision, "reason": args.reason, "scope": target}
    state["votes"][uid] = item
    return {uid: item}


def available(state, args):
    """Only reveal the requested task. The most specific vote wins for each example."""
    if not state["enabled"]:
        return {}, {}, set()
    candidates = {uid: ref for uid, ref in state["references"].items() if ref["task"] == args.task}
    levels = policy.scopes(args.lab, args.manuscript)
    active = {}
    for level in levels:
        for uid, v in state["votes"].items():
            if v["scope"] == level and v["reference"] in candidates:
                active[v["reference"]] = (uid, v)
    excluded = {uid for uid, (_, v) in active.items() if v["decision"] == "reject"}
    return candidates, active, excluded


def rank(state, args):
    """Choose an anchor and one contrasting treatment. Report every score term."""
    refs.context(args.task, args.structure, args.audience, args.width_mm)
    if not state["enabled"]:
        return {"ranked": [], "alternative": None, "explanation": "Memory is off."}
    candidates, active, excluded = available(state, args)
    signals = {}
    for uid, (vid, v) in active.items():
        reason = v["reason"]
        if reason != "this-only":
            key = reason, candidates[uid]["features"][reason]["value"]
            signals.setdefault(key, []).append((vid, 1 if v["decision"] == "like" else -1))
    choices = policy.resolve(state, args.task, lab=args.lab, manuscript=args.manuscript)["choices"]
    ranked = []
    for uid, ref in candidates.items():
        if uid in excluded:
            continue
        terms = []

        def score(n, reason, entries=terms):
            entries.append({"points": n, "reason": reason})

        if args.structure == ref["structure"]:
            score(8, f"same structure ({args.structure})")
        if args.audience == ref["audience"]:
            score(3, f"same audience ({args.audience})")
        width = ref["width_mm"]
        score(
            max(0, 4 - round(8 * abs(args.width_mm - width) / args.width_mm)),
            f"{width:g} mm placement",
        )
        if uid in active:
            score(4, f"explicit like {active[uid][0]}")
        for key, feature in ref["features"].items():
            value = feature["value"]
            if key == "labeling" and value == choices.get("labels"):
                score(2, f"matches approved labels={value}")
            votes = signals.get((key, value), [])
            if votes:
                strength = max(-3, min(3, sum(delta for _, delta in votes)))
                score(
                    2 * strength,
                    f"{key}={value} ({feature['basis']}) via " + ", ".join(vid for vid, _ in votes),
                )
        ranked.append(
            {
                "id": uid,
                "name": ref["name"],
                "score": sum(t["points"] for t in terms),
                "features": ref["features"],
                "source": ref["source"],
                "reasons": terms,
            }
        )
    ranked.sort(key=lambda r: (-r["score"], r["id"]))
    alternative = None
    if len(ranked) > 1:

        def distance(row):
            best = ranked[0]["features"]
            return sum(
                best[k]["value"] != f["value"] for k, f in row["features"].items() if k in best
            )

        alternative = max(ranked[1:], key=distance)["id"]
    return {"ranked": ranked, "alternative": alternative, "excluded": sorted(excluded)}


def write_html(report, out, images):
    """Build a portable review only from files selected again by the user."""
    path = Path(out)
    require(
        path.suffix == ".html" and not path.resolve().is_relative_to(store.directory().resolve()),
        "Create an HTML review outside the private profile.",
    )
    cards = []
    previews = {}
    allowed = {r["source"]["digest"] for r in report["ranked"]}
    for image in images:
        key, small = refs.thumbnail(Path(image))
        require(key in allowed, "A selected image is not in these ranked results.")
        buf = io.BytesIO()
        small.save(buf, "PNG")
        previews[key] = base64.b64encode(buf.getvalue()).decode("ascii")
    for ref in report["ranked"]:
        source = ref["source"]
        thumb = previews.get(source["digest"])
        desc = ", ".join(f"{k} {v['value']} ({v['basis']})" for k, v in ref["features"].items())
        why = "".join(
            f"<li>{t['points']:+} · {html.escape(t['reason'])}</li>" for t in ref["reasons"]
        )
        name = html.escape(ref["name"])
        head = f'<a href="{html.escape(source["url"])}">{name}</a>' if source["url"] else name
        photo = (
            f'<img src="data:image/png;base64,{thumb}" alt="Preview of {name}">' if thumb else ""
        )
        alt = " · Alternative" if ref["id"] == report["alternative"] else ""
        cards.append(
            f"<article><small>{ref['id']}{alt}</small><h2>{head} · {ref['score']}</h2>"
            f"{photo}<p>{html.escape(desc)}</p><ul>{why}</ul></article>"
        )
    with path.open("x", encoding="utf-8") as f:
        f.write(
            """<!doctype html><html lang="en" data-iris-private="reference-review"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Iris · Reference review</title>
<style>body{background:#fbfaf5;color:#12243b;font:1rem/1.55 system-ui;margin:6vw}h1,h2{font:italic 2rem Georgia}
h1{font-size:3rem}main{display:grid;gap:2rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,22rem),1fr))}
article{border-top:1px solid;padding-top:1rem;overflow-wrap:anywhere}img{display:block;width:100%}
small,a{color:#17479f}</style><h1>Iris reference review</h1><p>Private copy · Scores rank design matches.
Check source data independently.</p><main>"""
            + ("".join(cards) or "No active matches.")
            + "</main></html>"
        )


def arguments(commands):
    def context(p):
        p.add_argument("--task", choices=policy.TASKS, required=True)
        p.add_argument("--structure", choices=refs.STRUCTURES, required=True)
        p.add_argument("--audience", choices=refs.AUDIENCES, required=True)
        p.add_argument("--width-mm", type=float, required=True)

    p = commands.add_parser("reference", help="Inspect a proof folder, raster image or paper URL")
    p.add_argument("input")
    p.add_argument("--citation", help="Public HTTPS source link for a local preview")
    p.add_argument("--name", required=True, help="Non-sensitive local alias")
    p.add_argument("--feature", action="append", default=[])
    p.add_argument("--add", action="store_true", help="Intentionally retain the descriptor")
    context(p)
    p = commands.add_parser("tag", help="Correct inferred traits with KEY=VALUE or KEY=unknown")
    p.add_argument("id")
    p.add_argument("features", nargs="+")
    p = commands.add_parser("vote", help="Like or reject one reference, optionally by feature")
    p.add_argument("id")
    p.add_argument("decision", choices=("like", "reject"))
    p.add_argument("--scope", default="personal")
    p.add_argument("--reason", choices=["this-only", *refs.FEATURES], default="this-only")
    p = commands.add_parser("rank", help="Explain reference choices for a new task")
    context(p)
    p.add_argument("--lab")
    p.add_argument("--manuscript")
    p.add_argument("--html", help="Optional standalone private HTML review")
    p.add_argument(
        "--image", action="append", default=[], help="Explicitly embed this matching raster"
    )


def run(args):
    if args.command == "rank":
        report = rank(store.inspect(), args)
        require(args.html or not args.image, "Use --image with --html.")
        if args.html:
            write_html(report, args.html, args.image)
        return report
    if args.command == "vote":
        return store.change(lambda s: vote(s, args))
    if args.command == "tag":

        def correct(state):
            ref = state["references"].get(args.id)
            require(ref, "Unknown reference.")
            previous = ref["features"].copy()
            refs.annotate(ref["features"], args.features)
            for v in state["votes"].values():
                reason = v["reason"]
                if v["reference"] == args.id and reason in previous:
                    # Editing a feature does not mean the user voted for its replacement.
                    now = ref["features"].get(reason, {}).get("value")
                    if previous[reason]["value"] != now:
                        v["reason"] = "this-only"
            return {args.id: ref}

        return store.change(correct)
    uid, ref = refs.candidate(args)
    if not args.add:
        return {uid: ref}

    def add(state):
        require(uid not in state["references"], "Already present. Use tag to correct features.")
        state["references"][uid] = ref
        return {uid: ref}

    return store.change(add)
