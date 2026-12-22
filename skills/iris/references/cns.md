# Designing a Cell, Nature or Science figure

Treat “CNS-like” as a request for a clear scientific argument at print scale. **CNS is not a shared publisher specification.** Keep the requested language, colors and target medium. For a submission, check the exact journal, article type, stage, placement and artwork policy using [Journal preparation](journals.md). For an exploration, say which design target you chose. The [profiles](journal-profiles.csv) are working settings. Cell remains provisional.

## Choose a reading task

Write the shortest answer a reader should be able to verify. Name the measurement, comparison, most consequential control and exception. If the input is just prose, an unscaled conceptual drawing or a labelled plan is appropriate. Leave absent data panels out of the proof. Never sketch a plausible trend in place of results.

| Role | Make the reader able to… | Composition | What to check |
|---|---|---|---|
| Overview | Identify the system, intervention or sample, and readout | Locate the object, magnify the relevant part, then show the measured dimension. For a process, use stages and branch comparisons from the same starting point. | Could an arrow be mistaken for causation? Mark hypotheses and distinguish independent alternatives from a sequence. |
| Results | Make one comparison and test its limits | Give the decisive plot space for its individual points. For equal comparisons align scales across small multiples. For many endpoints put intervals and observations on matching rows. | Check the independent unit, denominator and order. Preserve sign, missingness, ties, uncertainty, exclusions and the strongest counterexample. |
| Hybrid | Trace a structure or procedure to a particular mark | Draw just enough anatomy to locate the measurement. Use the same orientation, labels and keys in the drawing and data. Give the measurement diagram its own panel when it explains multiple scales. | Trace a landmark to a source field and then to an axis. The quantitative panels should still work when the schematic is removed. |

For a paper set, map each panel to its source, transformation, unit, question and failure case. Hold the same group order, symbols, type and shared limits across related figures using [one style file](figure-starters.md). Keep any control that could overturn the headline visible beside it. Move repetitive diagnostics to supporting figures and cross-reference them. When exploring alternatives, compare two reading orders with identical evidence, such as a small overview beside a large paired plot versus a shared evidence grid. Preserve the rejected drafts separately.

## Placement and detail

- **Nature**. Compare 183 and 89 mm if appropriate. Reserve room for lowercase panel tags and for the legend below. Recompose the narrow version at its actual width. At 89 mm repeat row keys after a break instead of reducing the type.
- **Science**. For the manuscript profile try 184 and 121 mm. Leave space for uppercase tags and larger symbols. A 57 mm panel usually needs a simpler dedicated design. Use the separate `science-art` profile only when the production instructions call for it. Keep a measurement-only version when illustration eligibility needs review.
- **Cell**. For a provisional exploration try 174 and 114 mm. Pair each primary image with its calibration and quantification, maintain traceable links to uncropped originals, and use a compact assay drawing only if it explains a readout. Confirm dimensions and artwork eligibility with the current title.

Preserve original pixels in research images. Use the [illustration guide](illustration.md) and source references for original drawings. Familiar forms still need a pose and landmark check. Avoid filling empty space with unrelated art.

## Reading a reference figure

Read the figure before the legend. Sketch the panel order, the relative area of the key comparison, which labels or controls are shared, and how the reader moves from a measured feature to a value. Apply those decisions only where the new data support them. For microscopy, keep comparable crops, calibrated scale bars, channels, display ranges and quantification together. For an atlas, align a specimen or category across views and show the missing or discordant case. For model comparisons, show a baseline, the uncertainty definition and the independent test unit. Use distinct annotations for observations, hypotheses and proposed mechanisms.

## Replot a published panel

1. Identify the article version, panel letters, comparison, population, denominator, units, exclusions and uncertainty definition in the caption and methods. Link the exact table, sheet or archive file. Keep a checksum and the row keys. Check the paper and the particular panel for separate rights or credits. If displaying the original is restricted or uncertain, link to it and show only your permitted work.
2. Use the most granular evidence actually available. With **printed summaries**, transcribe each label twice or check against the panel, retain its precision and never invent replicates. With **individual observations**, preserve IDs and ties. Offset points only across the measurement axis. With **derived counts**, check each row’s inclusion and classification before aggregating. Reconcile the totals and exceptions. Label digitized coordinates as estimates and report the calibration and limits if no numerical source exists.
3. Choose one reading task. Try connecting paired rates, sharing an axis between comparable groups, or printing the subset beside the total. Explain which question becomes easier to answer and what the new view deemphasizes. Preserve panel letters when possible. Use `canvas.heading(..., tag="d")` to start with a particular letter. Distinguish copied statistics from recomputed estimates. Reproduce an inferential test only if the design, analysis and units justify it.
4. Read values back from the exported PDF using the labelled ticks, independent of the drawing code. Count marks, check endpoints and error bars, and inspect the most crowded region at final size. Resolve disagreements before claiming a match. In comparisons clearly label the original and redraw, credit the authors, link the license and describe all changes. Keep an untouched source file, the plotting table, the transformation and the caption together.

[See all three comparisons](https://jlsteenwyk.com/iris/cns.html) or [inspect the source extracts and plotting code](https://github.com/JLSteenwyk/iris/tree/main/examples/cns/papers). The Cell example uses ten printed rates, Nature shows all 180 source measurements and Science checks the classifications of 2,219 neuron pairs.

## Try the editable example

From the installed `iris` skill directory, use Python 3.12 or newer with [the renderer dependencies](../requirements.txt). Write to a new folder for each draft.

```sh
python scripts/cns.py --demo --role hybrid --journal nature --compare-width-mm 89 --out proof
python scripts/cns.py --demo --role results --journal science --width-mm 121 --out measured
python scripts/cns.py --demo --role overview --journal cell --out concept
```

The [15 recorded pairs](../templates/plates/inputs/darwin-maize.csv) come from [Darwin (1876), Table XCVII, p. 234](https://darwin-online.org.uk/converted/pdf/1876_Fertilisation_F1249.pdf#page=251). Check pot I, pair 02. The raw difference of 96 − 163 eighths of an inch gives −21.2725 cm. This single pair reverses that pot's mean. The bars in the final panel cover observed ranges. Do not interpret them as confidence intervals. Each drawing is an unscaled teaching schematic.

## Compare two measurements on each specimen

When two distributions overlap, check what happens **within the same specimen**. Use `paired_profile` for raw measurements on a regular recording grid with shared units. It can show a repeated length, count or time measurement. For continuous values, use the paired or distribution starter. Never round input data to force a fit.

Use a CSV or TSV with a unique public ID, group and two measurements per record. In the following example the fields are `sample,site,later,earlier`. Choose group order, limits, unit and the instrument's actual recording increment. The two labels follow the field order. The difference always subtracts the **second** from the **first**.

```json
{
  "source": "Original field notebook, table 1",
  "id": "sample",
  "paired_profile": {
    "group": "site", "groups": ["North", "South"],
    "fields": ["later", "earlier"], "labels": ["Later", "Earlier"],
    "measure": "Length", "unit": "mm", "step": 1,
    "limits": [10, 35], "difference_limits": [-12, 12],
    "focus": "closest"
  }
}
```

```sh
python scripts/cns.py --spec profile.json --data samples.csv --role results --journal nature --compare-width-mm 89 --out pairs
```

- Each square is one record at its measured value. The second field stacks above the line and the first below. The difference plot includes every complete pair, even exact zeros. Blanks and `NA` leave a single observed measurement in place. Retain both missing fields in the source ledger. Check the counts in `group-counts.csv`.
- The optional `focus` can name an ID or select the complete pair closest to zero, breaking ties by ID. Triangles locate that observation. State the selection rule. Use `"italic": true` for scientific names. Set difference limits that include zero. Widen the placement or split groups if the stacks exceed the page.
- The caption and alt text are derived from the actual rows. Add sampling and study context before publication. State what was paired and why. A positive count is descriptive. Do not infer significance from stack heights.
- For a hybrid, add `stages`, `concept` and `overview` as described below. For the specific case of iris morphology in centimetres the [iris example](../templates/plates/inputs/flowers.json) uses `iris_widths`. It draws the selected flower’s sepal and petal using the recorded lengths and widths on a common scale. The outlines are illustrative. Verify both attained dimensions and the scale bar. Use a subject-specific drawing for other organisms.

```sh
python scripts/cns.py --spec templates/plates/inputs/flowers.json --data templates/joint/iris.csv --role hybrid --journal nature --compare-width-mm 89 --out flowers
```


**Trace a specimen.** Open the generated `index.html` offline. Select a square or choose an ID. The same record stays selected at either width. The printed focus triangles stay fixed. Set a top-level `question` to give the reader a study-specific title. The reader embeds the plotted records and both SVG proofs. Use only shareable identifiers and values.

**Recheck an export.** Run `python scripts/check_profile.py flowers` and repeat with `flowers/alternate`. The [PDF check](../scripts/check_profile.py) reads printed ticks and vector rectangles, checks groups and baselines, then compares every tile with the linked record. It runs automatically during rendering. It expects the native vector layout and associated files. It does not validate the original study design, annotation content, artwork or another program’s edits. Independently check the source pair and the calibration bar.

Use the [paired profile template](../templates/plates/paired_profile.py) to adapt the anatomy. Preserve independent horizontal and vertical dimensions when both are measured. Keep a labelled scale bar and check the outline actually reaches the calibrated tips and margins. For a sparse plot or journal with a large minimum symbol size, a direct paired plot may fit better.

## Use project data

Choose the [CNS renderer](../scripts/cns.py) when a group, specimen or outcome defines a shared row. It operates on a wide CSV or TSV of measurements or already computed estimates. Keep the script and source IDs that produced summary columns. For raw repeats, joint plots, timelines, spatial images, genome tracks or model discrimination, use the [appropriate dedicated starter](figure-starters.md) or retain the project's R/Python analysis. Never reshape unrelated observations just to fill this grid.

```sh
python scripts/cns.py --role results --data results.csv --spec design.json --journal nature --out fig2
```

Minimal `design.json` for columns `Group,estimate,low,high` with estimates and bounds in millimetres. Supply the actual source, caption, finding, interval definition and limits. Put the correct sample sizes and independent unit in the caption. Never carry example language into a different study without checking it.

```json
{
  "source": "Study measurements, analysis table 2",
  "id": "Group",
  "caption": "Points show estimated differences in length. Lines span the 95% confidence limits.",
  "alt": "Differences in length by group relative to a dashed zero line.",
  "panels": [
    {"kind": "interval", "title": "Length change", "unit": "Difference (mm)",
     "fields": ["estimate", "low", "high"], "interval": "95% confidence interval",
     "reference": 0, "limits": [-5, 5]}
  ]
}
```

One distinct public row key per record, in intended order. Export only shareable fields and identifiers. Every panel has a short `title`, `unit`, ordered `fields` and explicit `limits` spanning its data. Blank or `NA` means missing. Explain unused matrix positions and missing measurements separately. Use `"simulated": true` for a simulation.

| `kind` | Semantics |
|---|---|
| `matrix` | One field per tile column, identical units. Give a `labels` array, optionally `digits` for displayed precision. Supply `center` with symmetric limits for a diverging scale. Printed values remain the quantitative key. |
| `paired` | Two fields and two `labels` in the same order. Each row links matched values. Close points separate vertically, keeping both measured x positions. A single observed endpoint stays unconnected. |
| `point` | One field. Optional numeric `reference` appears as a dashed line. |
| `interval` | Estimate, lower endpoint, upper endpoint, in that order. Supply a short `interval` definition and optional `reference`. Convert error magnitudes to bounds first. No implicit uncertainty model. |

To print the measured value beside each point or interval estimate, set `"show_values": true`. Set `"digits": 3` to retain three decimal places in that column or in a matrix. Choose precision from the source data. Check rounded labels against the reference and the smallest meaningful difference. The renderer rejects a value that would round onto zero or its supplied reference. Keep full precision in the data.

For `--role overview` omit `--data` and provide `source`, `overview` (heading), `concept` (description including schematic status) and `stages`. For `--role hybrid` combine these fields with a results design. Each stage has `drawing` and `label`. Set `"arrows": true` only for a directed sequence.

```json
{
  "source": "Illustrative teaching example",
  "overview": "Leaf development",
  "concept": "Schematic stages of leaf expansion, without a time or size scale.",
  "arrows": true,
  "stages": [
    {"drawing": "bud", "label": "Bud"},
    {"drawing": "opening", "label": "Opening"},
    {"drawing": "expanded", "label": "Expanded"}
  ]
}
```

Use one to four supported motifs. Other choices are `leaf`, `cell`, `mitochondrion`, `chromosome`, `maize`, `pot` and `height`. For another subject, adapt `motif` in a project copy of [the layout source](../templates/plates/evidence_grid.py), using [vector components](drawing-components.md). Make a bespoke drawing or omit it when none fits. Keep color roles consistent via `--style project.json`. For a standalone export use `--width-mm`. The renderer supports 85–195 mm and accepts only the listed placements for named journals. The default is the widest supported placement, or 178 mm when no journal is named.

## Inspect and hand off

- Open `figure.pdf` and `grayscale.png` at the intended size. Check leaders and guide endpoints, adjacent labels, shared baselines and line crossings. Review the `preflight.json` findings and [proof review](proof-review.md). A technical pass cannot certify eligibility.
- Use `marks.json` to find a row, field and editable SVG object. Inspect the exported position against the original table. Compare a typical case, an exception and each missingness pattern. `--compare-width-mm` adds `alternate/` and compares ordered data values and bounds across layouts. This comparison alone cannot catch the same analysis error in both.
- The CNS renderer embeds the source in PDF, SVG and PNG descriptions. With `--pptx` the slide notes carry the caption, source and alt text. Keep them with the figure when sharing it.
- The deliverable includes PDF, SVG, PNG, caption, alt text, a manifest and a rerunnable `recipe.json`. Quantitative proofs include `records.csv`. Rerun the command with these as `--spec` and `--data`, the same role, style and journal. Preserve the original inputs, transformation code, style and the Iris version with them.
- For a native editing copy, install `python-pptx>=1.0.2` and add `--pptx`. Each figure becomes one slide with editable text and vector shapes. These are drawing objects, not spreadsheet-linked charts. Check the installed font and compare the result in PowerPoint to the PDF after editing. Regenerate from data for numerical changes.
