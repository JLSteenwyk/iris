# The sign changes when we separate the species

[![Bill length and depth have a negative pooled correlation and a positive correlation within each of three penguin species.](figure.png)](figure.pdf)

[Illustrated PDF](figure.pdf) · [Editable SVG](figure.svg) · [Data-only PDF](data-only.pdf) · [Pooled view](pooled.pdf) · [Caption](figure.caption.txt) · [Alt text](figure.alt.txt) · [Estimates](estimates.csv)

**Try it.** Open the pooled view first. Predict which way the line runs within each species. Now compare the two panels of the abstract. All 342 complete records contribute once to each view, on identical axes. The overall Pearson correlation is −0.24. The species-specific values are +0.39, +0.65 and +0.64.

**[Explore the source records](https://jlsteenwyk.com/scientific-visualization-skills/graphical-abstract.html#trace).** Use the species and sample selectors or choose one of the three example records. Blue crosshairs follow the record between views. The detail shows nearby observations of the same species at the recorded precision. Both omitted records are selectable and have no plotted position. The 344 public records are bundled with the page. Keep private identifiers and data out of public HTML.

A ring marks two observations with identical measurements at its center. Search the [SVG](figure.svg) for `Gentoo-Gentoo-22` to find two adults with 45.1 mm bill length and 14.5 mm bill depth. The adjacent mark just below them belongs to a third adult. The [full research figure and detail](../scientific-plotting/journals/) resolve this neighborhood and check all three seasons. Two of the original 344 records lack measurements. Some birds were breeding partners. The relationships describe these records and do not establish causation or statistical independence.

## Make another proof

From the repository root with Python 3.12 or later, choose a new output directory.

```sh
python -m pip install -r skills/scientific-plotting/requirements.txt
python skills/graphical-abstract/scripts/abstract.py --out bill-abstract
```

[Script](../../skills/graphical-abstract/scripts/abstract.py) · [Portraits](../../skills/graphical-abstract/scripts/portraits.py) · [Measurements](../../skills/scientific-plotting/templates/bills/measurements.csv) · [Evidence checks](../../tests/test_exports.py)

The 218 × 104 mm composition is a teaching example. Recompose for the target slot. Portraits are schematic identification keys. The neck line, eye ring, strap and white cap were built as original vector paths. Compare species descriptions from the Australian Antarctic Program for [Adélie](https://www.antarctica.gov.au/about-antarctica/animals/penguins/adelie-penguin/), [chinstrap](https://www.antarctica.gov.au/about-antarctica/animals/penguins/chinstrap-penguin/) and [gentoo](https://www.antarctica.gov.au/about-antarctica/animals/penguins/gentoo-penguin/). The [portrait-free version](data-only.svg) retains the two sets of marks and the key.

Data from Kristen Gorman and Palmer Station LTER, distributed with [palmerpenguins](https://allisonhorst.github.io/palmerpenguins/) under CC0. See [Gorman, Williams and Fraser (2014)](https://doi.org/10.1371/journal.pone.0090081), the [transcription notes](../../skills/scientific-plotting/references/palmer-study.md) and [artwork and software credits](../../CREDITS.md).
