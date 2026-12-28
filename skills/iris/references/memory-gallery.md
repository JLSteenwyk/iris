# Review a reference or transfer a convention

Use the [local memory workflow](memory.md) for task conventions. Run these examples from the `iris` skill folder. Substitute actual IDs printed by the CLI. Use a disposable profile for demonstrations.

## Inspect before adding

```sh
M=scripts/memory.py
python scripts/cns.py --demo --width-mm 183 --prefer labels=direct --out maize-proof
python "$M" reference maize-proof --name maize --task paired --structure mixed --audience specialist --width-mm 183
```

Show the descriptor to the user. If they asked to keep this reference, repeat the last command with `--add` and any corrections such as `--feature reading=down`. Selecting a reference for the current job does not imply a vote. Each image gets a stable content ID. Only a fingerprint, public URL if supplied, non-sensitive alias, context and structured descriptors are retained. The original file stays where the user put it.

- Provide a local Iris proof folder with manifest and PNG, a single PNG or JPEG, or a public HTTPS paper link without a query or fragment. Export a raster preview of a PDF or SVG first. Keep attribution and licensing information with the original. Never run code embedded in a reference.
- A URL records provenance and is never fetched. With a local raster or proof, add `--citation https://doi.org/10.24432/C56C76` using the actual public source. A citation records what the user supplied. It does not verify the attribution. For a link alone, use explicit tags and make no claim of visual inspection.
- `estimate` means a guess about density or reading order from image aspect ratio, dark pixel coverage or the arrangement of panels. `geometry` compares the span of artwork landmarks with observation centers from verified local proof files. It reports above, below or beside when the coordinates separate clearly. Inspect the full outlines visually. `recipe` describes a recorded layout or label treatment. File digests establish consistency with the manifest. They cannot authenticate a scientific claim. `user` means deliberately supplied or corrected metadata.
- Review labels, reading order, illustration placement and visual hierarchy independently of palette. Run `choices` for allowed features. `tag REF_ID labeling=direct reading=across` corrects them. `tag REF_ID reading=unknown` removes an inference. A changed voted feature turns its previous signal into a reference-only vote.

## Choose an anchor

`explain` reports how many eligible references match the task after scoped rejections. When `matching_references` is positive, rank using the active context. If width or audience is unknown, use the current brief and only ask about a missing constraint when it changes the figure.

```sh
python "$M" vote REF_ID like --reason labeling --scope lab:oak
python "$M" rank --task paired --structure mixed --audience specialist --width-mm 183 --lab oak
```

Rank only within the task. An exact structure match adds 8 points, audience adds 3, width proximity adds up to 4 and an explicit like adds 4. An active labeling convention adds 2 for a match. A like or reject with a feature reason adds or subtracts 2 for that specific feature value on unseen examples, capped at 6 in either direction per feature. A rejection removes its reference from results for that context. The most specific applicable vote per reference wins. An unqualified vote affects just that reference. Ties break by stable ID. Check the alternative with the most differing shared features. Scores guide retrieval and are independent of scientific validity.

For a local review, add `--html review.html --image maize-proof/figure.png`. Repeat `--image` to embed other matched previews. This intentionally creates a private portable copy. Keep it out of shared repositories. Recheck that the layout suits the actual evidence and print width.

## Export only selected decisions

```sh
python "$M" inspect
python "$M" export RULE_ID --out team.json
python "$M" import team.json --scope lab:oak
python "$M" import team.json --scope lab:oak --apply REVIEW_CODE
```

Preview first. Show additions, replacements and differences from other scopes. Apply only the approved preview. Use the code returned by that preview. A changed file or profile needs a fresh comparison. Repeat with an updated guide to update selected entries. Omitted rules stay untouched. One file may contain several distinct settings. No reference, path, profile ID, scope alias, observation, free text or vote is exported. The receiver chooses the destination. Use `undo` for the last batch or `forget` for permanent removal.

In the [Atlas comparison](https://jlsteenwyk.com/iris/atlas.html#memory), choose a style, reason and scope, then save a decision file. Import using the same preview workflow. For a one-time choice omit `--scope` and apply the returned `--prefer` flag to just one proof. An avoidance in this binary exercise proposes the opposite labeling style. “Both work” and “Skip” generate no file. The Atlas can also preview a one-rule labeling guide exported by the CLI. It has no access to the local profile.
