# Iris Memory on unseen datasets

[Compare two label treatments in the Atlas](../../docs/atlas.html#memory) · [Manage memory](../../skills/iris/references/memory.md) · [Share conventions](../../skills/iris/references/memory-gallery.md)

The shared key and direct labels below describe the same 11 simulated observations. Which leaf got shorter? Follow the pair in S3 and check the tied points in S4. The missing second measurement belongs to S5.

| Shared key | Direct labels |
|---|---|
| [![Early circles and late triangles. S3 drops from 15 to 11 mm.](../../docs/images/iris-lesson-1200.webp)](../../docs/memory/iris-lesson.pdf) | [![Names follow each endpoint. S4 stays at 13 mm. S5 lacks a second reading.](../../docs/images/iris-labels-1200.webp)](../../docs/memory/iris-labels.pdf) |
| [Editable SVG](../../docs/memory/iris-lesson.svg) | [Editable SVG](../../docs/memory/iris-labels.svg) |

## Try it locally

From the repository root with Python 3.12 or newer in an active environment, choose unused output folders.

```sh
python -m pip install -r skills/iris/requirements.txt
python examples/memory/demo.py --out build/first-memory
python examples/memory/benchmark.py --out build/memory-trial
```

Open `build/first-memory/index.html`. No server or account is needed. Each program launches separate processes and removes its temporary profiles after the run. The proofs include editable SVG, print PDF, PNG, data tables, mark identities, captions, accessibility descriptions and file digests.

The [demo](demo.py) starts with [simulated visits](visits.csv) and a [recipe](visits.json). It previews the request, applies a temporary change, then explicitly approves direct labels and lighter connecting lines. A fresh process applies those choices to the published maize measurements. The code checks the PDF labels and endpoints, SVG strokes, and every observation’s identity, value and position. An unrelated overview stays unchanged. Forgetting returns the rendered pixels to the original. The frozen appearance still reproduces the approved proof.

[![A schematic of maize plants above the 15 differences, linked means and observed ranges. Only pot I has a negative mean.](../../docs/images/iris-remembered-1960.webp)](../../docs/memory/iris-remembered.pdf)

[Default PDF](../../docs/memory/iris-baseline.pdf) · [Personalized PDF](../../docs/memory/iris-remembered.pdf) · [Default SVG](../../docs/memory/iris-baseline.svg) · [Personalized SVG](../../docs/memory/iris-remembered.svg)

## Try sharing and retrieval

The [exchange exercise](exchange.py) exports only the labeling decision to `shared-labels.json`. Two disposable profiles import it after checking the proposed change. On the same 183 mm maize plate, both researchers get direct labels while retaining their own line weights. Preview the guide from **Try Iris Memory** in the Atlas. The page cannot change your profile. Only import an approved file with the [reviewed CLI workflow](../../skills/iris/references/memory-gallery.md).

In a separate gallery, two unrated maize examples with identical line weights each earn 15 points for the same structure, audience and width. A lab likes the sapling proof. When it specifically likes the labeling, the matching maize example rises to 17. Replacing that vote with a rejection for the same reason reduces the score to 13. Forgetting the vote restores the tie. The personal scores stay fixed. These are retrieval scores under the documented algorithm, independent of reading accuracy.

## What the benchmark measures

The [fixed scenario](cases.json) specifies two simulated requests and target preferences. Each whole test project stays out of the feedback supplied to Iris. The renderer receives only the lessons and the current requested task. The scorer reads actual PDF geometry and printed labels independently of the profile. No model or human chose the target settings. These examples are regression fixtures after this evaluation.

| Test | Baseline | With memory | Observation |
|---|---:|---:|---|
| Maize pot means | 0/2 | 2/2 | Direct labels and lighter connectors |
| Nested leaf measurements | 1/2 | 1/2 | The researcher silently prefers a key here. The light stems transfer correctly. |
| Fly masses | 0/1 | 1/1 | Summary box on the right |
| Timeline, flowers and planets | 3 controls | 3 unchanged | Compare rendered pixels against the respective baseline |

The recorded run matched 1 of 5 settings by default and 4 of 5 using memory. This corresponds to four versus one simulated corrections if each mismatched setting costs one edit. One previously correct choice became wrong. A later explicit `remember nested labels=key` fixed that exception without changing the maize result. This follow-up is excluded from the initial score. Three unrelated controls stayed identical. No checked scientific property failed. These numbers measure rule application under the stated assumptions. They cannot establish reader preference, human revision time or publication readiness.

See `build/memory-trial/results.json` for the actual run, input hashes, regression list and stress checks. The first drafts are preserved. The tests exercise cold start, a one-off editor request, conflicting lab and manuscript styles, a changed preference, undo and the narrower exception. A failed evidence check stops scoring. [Mutation tests](../../tests/test_memory_benchmark.py) displace a spine, remove an interval, switch source identities without changing the picture and attempt to crop extreme values.

## Sources and checks

- **Maize.** Charles Darwin (1876), [Table XCVII, p. 234](../../CREDITS.md), [15 pairs in four pots](../../skills/iris/templates/plates/inputs/darwin-maize.csv). Eighths of an inch are converted to cm before analysis. Verify every printed matrix difference, unused cell, paired mean and range. Ranges describe observed extremes.
- **Flies.** [Kosakamoto et al. (2026), Fig. 1d,e](https://doi.org/10.1038/s41586-026-11031-3), [source and terms](../cns/papers/README.md), [data](../cns/papers/source/nature.csv). The new exploratory view places each of 180 observations beside quartiles and medians, retaining source sheet and cell IDs. The shared axis, caption and alt text identify sex and larval yeast concentration. The percentage must remain interpretable when the print proof is detached from this page. No fly pairing or new significance tests are implied. Read back values, medians, quartiles, group sizes and units.
- **Flowers.** [Fisher (1936), UCI Iris](https://doi.org/10.24432/C56C76), [corrected records](../scientific-plotting/iris/iris.csv). The existing independent tile reader checks 300 lengths and 150 within-flower differences at the recorded precision. The flower is schematic.
- **Planets.** [Agol et al. (2021), Tables 5 and 6](https://doi.org/10.3847/PSJ/abd022), [seven rows](../published-studies/data/transit.csv). Read both endpoints of each asymmetric interval, fitted densities and transit durations. The names b and c also appear as panel letters. Verify their distinct positions visually.
- **Simulations.** [Nested pairs](../../skills/iris/templates/plates/inputs/paired.csv) include ties, missingness, 33 observed records, seven complete plants and a simulated unit-level bootstrap. [Leaf development](../../skills/iris/templates/plates/inputs/time.csv) includes one missing visit, 27 observed measurements and a median series. Inspect the gap and five aligned vertical axes. The synthetic plant stages illustrate the measurement context.

Keep the [original data licenses and credits](../../CREDITS.md) with adaptations. UCI Iris, the Nature data adaptation and Agol et al. retain [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No personal profile, private image or prior conversation is needed. PDF geometry checks in [verify.py](verify.py) target these examples. They cannot establish anatomical accuracy, causal inference, rights to new data or legibility for every reader.

## Independent reader exercise

Open one ZIP in `packets/` from the benchmark output. Each contains three self-contained HTML sheets, one per dataset. Six packets cover all task orders. Every task appears once in each version at each position. The software shuffles both the A/B assignments and the packet numbers on each build. Keep `readers/` private. It contains both versions, assignment keys, order and the [scoring protocol](scoring.md). No participants were contacted.

## Design decisions

We reviewed the [self-evolving workflow](https://github.com/Dsadd4/AgentFigureGallery#self-evolving-workflow), [preference loop](https://github.com/Dsadd4/AgentFigureGallery/blob/main/docs/HUMAN_PREFERENCE_LOOP.md) and [implementation](https://github.com/Dsadd4/AgentFigureGallery/blob/main/agentfiguregallery/evolution.py). Iris uses a fixed vocabulary and a transparent sum of scores. This limits how feedback can transfer. The analytical recipe, the journal profile and the color accessibility workflow remain independent.

[AgentFigureGallery](https://github.com/Dsadd4/AgentFigureGallery) separates current selections from longer-lived feedback and ranks references using previous choices. Iris adopts that separation and the idea of a readable guide. Its [local profile](../../skills/iris/scripts/iris_memory/store.py) stores approved choices and minimal reference descriptors. Only an explicit reason generalizes a vote to a feature, and the [ranking](../../skills/iris/scripts/iris_memory/gallery.py) is recomputed from the current records. The guide is generated on demand. Replay uses a project snapshot. These choices make a convention explainable and removable without editing skills or retaining an archive of unpublished artwork.
