"""Use disposable researchers and published or simulated proofs for a sharing exercise."""

from proofs import check, proof, read
from verify import Print, maize


def share(out, memory, plot, maize_args):
    guide = out / "shared-labels.json"
    results = []
    for stroke in ("light", "standard"):

        def researcher(*args, who=stroke):
            return memory(*args, who=who)

        researcher("remember", "paired", "lines=" + stroke)
        action = ("import", guide, "--scope", "lab:oak")
        diff = researcher(*action)
        check(
            len(diff["changes"]) == 1 and diff["changes"][0]["action"] == "add",
            "The shared file should add one lab choice.",
        )
        researcher(*action, "--apply", diff["review"])
        check(
            researcher("explain", "paired")["choices"] == {"lines": stroke},
            "The lab rule leaked into a personal project.",
        )
        folder = "lab-" + stroke
        plot(folder, *maize_args, "--memory", "--lab", "oak", who=stroke)
        choices, _ = maize(Print(out / folder))
        check(choices == {"lines": stroke, "labels": "direct"}, "Personal preference lost.")
        check(
            read(out / folder / "marks.json") == read(out / "baseline/marks.json"),
            "Sharing moved a mark.",
        )
        check(
            not read(out / folder / "preflight.json")["fixes"], "A lab proof failed print checks."
        )
        results.append(choices)
    check(
        proof(out / "lab-light") == proof(out / "remembered"), "Different approval paths diverged."
    )
    return results


def references(out, memory):
    """Only the sapling example receives feedback. Score two unrated maize proofs."""

    def local(*args):
        return memory(*args, who="gallery")

    context = ("--task", "paired", "--audience", "specialist")
    target = (*context, "--structure", "mixed", "--width-mm", "183")
    (seed,) = local(
        "reference",
        out / "labels",
        "--name",
        "saplings",
        *context,
        "--structure",
        "paired",
        "--width-mm",
        "89",
        "--add",
    )
    vote = ("vote", seed, "like", "--scope", "lab:oak")
    local(*vote)
    local(
        "reference",
        out / "baseline",
        "--name",
        "key",
        *target,
        "--add",
        "--feature",
        "labeling=key",
    )
    local("reference", out / "lab-standard", "--name", "direct", *target, "--add")

    def scores(*scope):
        report = local("rank", *target, *scope)
        rows = [r for r in report["ranked"] if r["id"] != seed]
        check(len(rows) == 2 and report["alternative"] is not None, "Lost alternative.")
        return {r["name"]: r["score"] for r in rows}

    lab = ("--lab", "oak")
    control = scores()
    initial = scores(*lab)
    check(
        initial == control and control["direct"] == control["key"],
        "An unqualified like transferred.",
    )
    local(*vote, "--reason", "labeling")
    liked = scores(*lab)
    check(
        liked["direct"] > liked["key"] and scores() == control,
        "Scoped like did not transfer cleanly.",
    )
    (uid,) = local("vote", seed, "reject", "--scope", "lab:oak", "--reason", "labeling")
    rejected = scores(*lab)
    check(rejected["direct"] < rejected["key"] and scores() == control, "Rejection was misapplied.")
    local("forget", uid)
    cleared = scores(*lab)
    check(cleared == control, "The forgotten vote still influenced retrieval.")
    check(
        not local("explain", "paired", *lab)["choices"], "A reference vote became a rendering rule."
    )
    return {
        "reference_only": initial,
        "like_labeling": liked,
        "reject_labeling": rejected,
        "after_forgetting": cleared,
    }
