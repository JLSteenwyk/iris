# Follow a plant without relying on color

[Compare all five views](https://jlsteenwyk.com/iris/vision/index.html) · [Color alone](color-only.pdf) · [With symbols](with-cues.pdf) · [Editable SVG](with-cues.svg) · [Code](render.py)

Which plants share a leaf span of 14 mm on day seven? The first plot uses four colors with identical circles. One mark covers the other. In the revision a triangle inside a square identifies L3 and L2 at the same location. Follow L3 to 9 mm on day twelve and L2 to 18 mm.

The revised plot preserves all four colors, axis limits, and [27 simulated measurements](../../skills/iris/templates/plates/inputs/time.csv). L2 has a missing visit at day five. The line stays broken. Marker shapes, line patterns and endpoint labels carry the series identities. At three exact ties the larger open symbol surrounds a second, smaller symbol. The symbol sizes at those positions indicate overlap, not a difference in leaf size.

## Rebuild the figures and review

Run these commands from the root of the repository with [the colorblind-friendly dependencies](../../skills/colorblind-friendly/requirements.txt) installed. Use new output folders.

```sh
python examples/colorblind-friendly/render.py --out leaves
python skills/colorblind-friendly/scripts/figure_proof.py leaves/color-only.pdf \
  --after leaves/with-cues.pdf --width-mm 125 --out leaf-review
```

Open `leaf-review/index.html`. Compare the original, grayscale and three simulated views. Look for the nested triangle on days zero, two and seven. The [skill](../../skills/colorblind-friendly/SKILL.md) explains how to check actual figures, including limitations of the simulations. Both versions use the same four slots from `ito_seven` in pypubfigs. See [Steenwyk and Rokas (2021)](https://doi.org/10.1128/MRA.00871-21).

## Optional contrast exercise

The [full-opacity proof](opaque-fills.pdf) and [45% opacity proof](translucent-fills.pdf) isolate the effect of transparency on a separate set of three-color samples. Four of five trios clear the contrast screen at full opacity. None clear it at 45%. See the [full](opaque-fills.json) and [translucent](translucent-fills.json) measurements, and the [proof method](../../skills/colorblind-friendly/references/palettes.md).
