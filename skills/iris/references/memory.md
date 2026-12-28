# Iris Memory

Use a fresh figure to test a convention. A revision of an existing project starts from its recipe and frozen settings. Never reapply live defaults to a rebuild.

## At the start of a new figure

From the installed `iris` skill directory, set `M=scripts/memory.py`. The memory commands use Python 3.12+ and the standard library. For image inspection install Pillow. To draw proofs use the [renderer environment](figure-starters.md).

```sh
python "$M" choices
python "$M" explain paired
python scripts/cns.py --demo --memory --width-mm 183 --journal nature --out maize
```

A lookup on an empty installation writes nothing. Retrieve only the task at hand. Add `--lab oak` or `--manuscript leaf` only when that context is active. Use a short non-sensitive alias. Aliases are case-insensitive. In `explain`, `choices` lists the applied decisions and `effective` includes renderer defaults. The assistant interprets the user's words. The CLI only takes structured decisions.

| Request or situation | Response |
|---|---|
| “Make these lines lighter.” | Apply `--prefer lines=light` once. Do not write a rule. |
| “I keep asking for direct labels.” | Apply now. Offer one short suggestion to save it if repeated in the visible work. |
| “Remember this for my lab.” | Save the specific agreed choice with `remember` and `--scope lab:oak` using the active lab alias. No further permission is needed. |
| “Use my usual style except for this one.” | Use `--memory` with the requested `--prefer` overrides. Repeat the flag for multiple settings. |
| “Surprise me.” | Try `--memory --explore` for a single alternative. Check its reading cost. |
| “Those axes are off” or “Check the godwit tail.” | Check export geometry or a pose-matched reference and repair the figure. These are accuracy issues. |
| “Great” or an accepted proof | Do not record a like, infer a convention, or add the figure. |

```sh
python "$M" propose paired lines=light labels=direct --reason fewer-lookups
python "$M" remember paired lines=light labels=direct --reason fewer-lookups
python "$M" explain paired --journal nature
python "$M" guide
```

`propose` is a dry run. Use `remember` only with explicit approval. Split corrections with distinct reasons or scopes. Use the reason the researcher gives. Leave it at `preference` if the reason is unknown. Keep sample names and raw messages out of commands.

## Supported decisions

| Task | Choices | Where to check |
|---|---|---|
| `paired` | `lines=standard\|light`, `labels=key\|direct` | In CNS paired panels, trace connectors and endpoint names through reversals and ties. |
| `nested` | Same choices as `paired` | Use for the `figures.py paired` starter. Within each scope it inherits paired defaults, then applies any more specific nested choice. Check change stems and condition rows. Never link unpaired subsamples. |
| `time` | `lines=standard\|light` | Inspect individual tracks, missing visits and the unchanged median. |
| `distribution` | `box=left\|right` | Trace points, repeated values and summaries within the same group. |
| `mechanism` | `layout=integrated\|mechanism\|evidence` | Compare reading order, schematic states, observations and model predictions. |
| Lettered plates | `panel_case=lower\|upper` per supported task | Inspect the journal profile. Use `profile` for paired recording grids, `paired` for CNS panels with linked endpoints and `cns` for other CNS plates. |
| `illustration` | `detail=inset\|alongside`, `leaders=straight\|elbow` | Assistant guidance for custom artwork. Recheck attachment points, pose, scale and leader crossings. |
| `composition` | `reading=subject-first\|evidence-first` | Assistant guidance for custom layouts. Verify a reader can locate one underlying observation. |
| `traits`, `quartet`, `joint`, `infographic`, `graphical-abstract` | Reference retrieval only | Rank examples for the specific task. Apply approved custom composition or illustration guidance separately. |

`choices` lists the exact options per task. For custom code, use the resolved choices explicitly, record them with the editable project and inspect the exported result. The assistant implements illustration and composition guidance. Unsupported tasks continue normally. Color changes stay with the colorblind-friendly specialist.

Personal defaults apply first. A selected lab overrides personal defaults. A selected manuscript overrides both. Explicit project settings and then current one-figure choices take precedence. The latest approved edit for one task, setting and scope replaces the previous value under the same ID. A journal requirement takes priority over preference and is reported. Contradictory project styles must be resolved. If a choice does not fit the placement, inspect the issue and choose a compatible alternative for this proof only. Never hide data, alter group identity, move extremes, change uncertainty or weaken accessibility to satisfy a preference.

## Rebuild without drift

```sh
python scripts/cns.py --demo --memory --prefer lines=standard --out first
python scripts/cns.py --demo --appearance first/appearance.json --out replay
python scripts/figures.py paired --memory --out nested
python scripts/figures.py paired --appearance nested/appearance.json --out nested-replay
python scripts/paper.py init paper
python scripts/paper.py personalize paper/paper.json --lab oak --out paper/approved.json
python scripts/paper.py build paper/approved.json --out review
python scripts/paper.py audit review --project paper/approved.json
```

For supported renderers the sidecar freezes the visual choices, including defaults. Keep the original data, style, analysis settings, width, role, journal and renderer version with it. Replay using the same arguments and `--appearance` in place of `--memory`. The manuscript command creates a separate sibling recipe. Its build and audit never read the live profile. If a preference would mix upper and lower case across a manuscript, the shared manuscript style takes precedence and Iris reports the conflict. Keep history out of `style.json`.

## Manage local decisions

`inspect` lists active records and their IDs. Read `guide` for a Markdown view. Edit with another explicitly requested `remember` for the same task, key and scope. Use `undo` for the last saved edit, import or vote. Use `forget ID [ID ...]` to remove records permanently and clear all undo snapshots. Removing a reference removes its votes. Derived guides and rankings are computed on demand. Previously exported guides, reviews, backups outside Iris and frozen figures remain independent.

`disable` pauses recall and ranking. `enable` resumes them. Explicit one-off choices still work. `reset --confirm` erases all decisions, references and undo history. Confirm intent to reset the entire profile. Use `recover` to inspect the mirror after a damaged file and `recover --confirm` to restore it.

## Files and recovery

The default location is `~/.iris/memory/`. Set `IRIS_MEMORY_DIR` to an absolute private directory to isolate projects or tests. Use a local filesystem with working locks. Avoid shared network drives. Files are plaintext. No network service, model training or telemetry is used. The CLI never edits installed skills.

- `profile.json` holds version 2 rules, references, votes, revision, enabled state and up to eight undo snapshots. A validated version 1 profile with rules only gains empty reference and vote tables on load. The next write saves version 2. Unknown or damaged structures stop recall. A plain render without `--memory` and a frozen replay remain available.
- Each writer holds `.lock`, reads the latest state, validates it, stages both copies, then atomically replaces the primary file. A write above 4 MiB fails before replacement. Forget an unused reference to free space.
- `recovery.json` mirrors the current state. A mirror failure after a successful primary write produces a warning. Inspect before restoring. A later successful write refreshes it. Forget and reset clear the old mirror before committing, so an interrupted refresh cannot resurrect deleted decisions. Previously exported copies and system backups require separate handling.

See [reference ranking and curated guides](memory-gallery.md) for choosing an anchor, transferring a lab convention and importing an Atlas comparison.
