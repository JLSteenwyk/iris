# Reading the evidence at print size

A study overview explains the design. A results figure shows the measurements. A hybrid connects what was measured to the conclusion that the data support. The [Iris CNS guide](../../skills/iris/references/cns.md) explains when to choose each approach and how to use a different dataset.

[Compare Cell, Nature and Science panels side by side](https://jlsteenwyk.com/iris/cns.html) · [Rebuild the three papers](papers/README.md) · [Open the interactive flower reader](https://jlsteenwyk.com/iris/flowers.html)

## Is the sepal longer in every flower?

[![The upper and lower stacks for 150 flowers overlap in two species. All 150 paired differences are positive. The smallest is 0.3 cm.](flowers.png)](flowers.pdf)

[183 mm PDF](flowers.pdf) · [89 mm PDF](flowers-89.pdf) · [Offline reader](flowers.html) · [Recipe](../../skills/iris/templates/plates/inputs/flowers.json)

Open the HTML file locally. Select a square in either plot. The rings connect the two measurements to their difference. Identical measurements have separate squares. Compare 073 and 124. Both have a 4.9 cm petal and a 6.3 cm sepal, yet both widths change. The original triangles stay on 101, the smallest observed gap. The dimensions of the highlighted organs are measured. Their contours and the whole flower are illustrative.

The first plot shows variation across individuals. Its overlapping lengths cannot answer the question about pairs on their own. The second plot subtracts the petal length from the sepal length of each flower and retains all 150 differences. Every difference is positive in this sample.

## Maize, planetary transits and leaf expansion

[![Three drawings show how maize was paired and measured. The matrix below shows two reversals among 15 pairs. Crossed maize had a lower mean height in pot I alone.](maize.png)](maize.pdf)

| Question | Proofs at their actual widths | Look for |
|---|---|---|
| How was height measured, and how often did the result reverse? | Nature hybrid · [183 mm](maize.pdf) · [89 mm](maize-89.pdf) | Find the two negative tiles. Follow each pot to its two means and the range of differences. |
| Can the result stand alone? | Science results · [121 mm](maize-121.pdf) | The same 15 values remain after removing the drawing. The pot labels repeat where the panels wrap. |
| Do the reported density intervals include Earth’s density? | Nature results · [183 mm](planets.pdf) · [89 mm](planets-89.pdf) | Only planets b and c span 1. For c the fit is 0.991 and the bounds are 0.948 and 1.031. |
| What changes during leaf expansion? | Cell overview · [114 mm](leaf.pdf) | An unscaled drawing shows three illustrative stages. Neither arrow has a duration. |

These are examples of possible placements. The Cell width is provisional. Check the [journal and artwork guidance](../../skills/iris/references/journals.md) for your exact target. The drawings were created with AI-assisted vector code.

## Rebuild the proofs

Use Python 3.12 or higher from the repository root in a fresh environment. Choose fresh output paths. For editable text and vector shapes on individual slides, install `python-pptx>=1.0.2` and add `--pptx` to each render command.

```sh
python -m pip install -r skills/iris/requirements.txt
python skills/iris/scripts/cns.py --spec skills/iris/templates/plates/inputs/flowers.json --data skills/iris/templates/joint/iris.csv --role hybrid --journal nature --compare-width-mm 89 --out flowers
python skills/iris/scripts/check_profile.py flowers
python skills/iris/scripts/check_profile.py flowers/alternate
python skills/iris/scripts/cns.py --demo --journal nature --compare-width-mm 89 --out maize
python skills/iris/scripts/cns.py --demo --role results --journal science --width-mm 121 --out measured
python examples/cns/planets.py > planets.csv
python skills/iris/scripts/cns.py --role results --journal nature --spec examples/cns/planets.json --data planets.csv --compare-width-mm 89 --out planets
python skills/iris/scripts/cns.py --role overview --journal cell --width-mm 114 --spec examples/cns/leaf.json --out leaf
```

Each folder contains a vector PDF, SVG, PNG, grayscale proof, panel recipe, caption, alt text, manifest and print checks. Compare the second placement in `alternate/`. Read `marks.json` to trace data values to editable objects. Keep the original analysis with every derived table.

## Sources and interpretation

**Flowers.** R. Fisher (1936), [UCI Iris](https://doi.org/10.24432/C56C76), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [corrected measurements](../../skills/iris/templates/joint/iris.csv) use standardized species names and assigned IDs. The plots, paired differences and scaled outlines were derived for this study.

**Maize.** [Darwin (1876), Table XCVII, page 234](https://darwin-online.org.uk/converted/pdf/1876_Fertilisation_F1249.pdf#page=251). Iris converts the [original 15 pairs](../../skills/iris/templates/plates/inputs/darwin-maize.csv) from eighths of an inch into centimetres and computes crossed minus self-fertilised height. Pairs are nested in four pots. Dashes mark unused positions. The bars show observed ranges within pots. In pot I, pair 02 alone changes the sign of the mean. The schematic introduces the measurement without reconstructing the experimental apparatus.

**Planets.** Adapted from [Agol et al. (2021), The Planetary Science Journal 2, 1, Tables 5 and 6](https://doi.org/10.3847/PSJ/abd022) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [conversion script](planets.py) reads [the published values transcribed by planet](../published-studies/data/transit.csv), keeps the fitted transit duration in minutes and derives the lower and upper density endpoints from the reported asymmetric errors. The [layout](planets.json) retains the original precision. The duration panel shows fitted values alone. The density panels display uncertainty.

**Leaf.** The [overview recipe](leaf.json) is an original teaching example with no quantitative inputs.
