# <picture><source media="(prefers-color-scheme: dark)" srcset="brand/iris-dark.svg"><img src="brand/iris.svg" width="44" height="44" align="absmiddle" alt=""></picture> Scientific Visualization Skills

**Make a figure a reader can check.** Start from a measurement, draw the relevant anatomy, show the individual observations and follow the result back to its source.

[Explore all 16 skills](https://jlsteenwyk.com/scientific-visualization-skills/) · [Install](#install) · [Download the offline kit or skills only](https://github.com/JLSteenwyk/scientific-visualization-skills/releases/latest) · [Get 22 editable projects](examples/scientific-plotting/atlas/editable-projects.zip)

[![The pooled association between penguin bill length and depth is negative. It is positive within each of three species, identified by shape and original schematic portraits.](examples/graphical-abstract/figure.png)](examples/graphical-abstract/)

**Try reading the pooled panel first.** The other panel uses the same 342 records. Separating the species reverses the sign of the association in every group. [Compare the versions](https://jlsteenwyk.com/scientific-visualization-skills/graphical-abstract.html) · [Trace an individual record](https://jlsteenwyk.com/scientific-visualization-skills/graphical-abstract.html#trace) · [Check the data](examples/graphical-abstract/) · [Inspect the full research figure](examples/scientific-plotting/journals/)

## Install

Use the [Skills CLI](https://github.com/vercel-labs/skills) in your project to select an assistant and the skills you want.

```sh
npx skills@latest add JLSteenwyk/scientific-visualization-skills
```

For just the main skill, append `--skill scientific-plotting`. The full set includes the shared plotting tools and 15 focused workflows. Already using `scientific-plotting` from [science-skills](https://github.com/JLSteenwyk/science-skills)? Your existing copy still works. Choose a single source for that skill in each assistant to avoid duplicate names.

Alternatively, install the plugin in **Claude Code** by running these two commands in order.

```text
/plugin marketplace add JLSteenwyk/scientific-visualization-skills
/plugin install sciviz@scientific-visualization-skills
```

Use `/sciviz:scientific-plotting` in the plugin or `$scientific-plotting` in Codex. For a manual install, copy the selected folders under [skills/](skills/) intact into your assistant’s skill directory. The examples, gallery and test suite live in the repository and offline kit. [Python and R dependencies](#rebuild-a-first-figure) are installed separately.

## Start with your question

> Use $scientific-plotting with measurements.csv and my sampling diagram. Show each subject and the paired change at 89 mm. Draw how the measurement was taken. Identify missing visits and the subject moving against the trend. Return the code, a vector proof, a caption and alt text.

The main skill works on its own. Use a specialist when a particular step needs more attention. Every page in the [gallery](https://jlsteenwyk.com/scientific-visualization-skills/) has an example, a prompt and a check you can try.

| I want to… | Skill | Worked example |
|---|---|---|
| Build a scientific figure from data | [scientific-plotting](skills/scientific-plotting/SKILL.md) | [15 pairs of seedlings](https://jlsteenwyk.com/scientific-visualization-skills/scientific-plotting.html) |
| Draw original anatomy or apparatus | [illustrate-science](skills/illustrate-science/SKILL.md) | [Construct an iris](https://jlsteenwyk.com/scientific-visualization-skills/illustrate-science.html) |
| Connect a proposed mechanism to a test | [integrate-evidence](skills/integrate-evidence/SKILL.md) | [Find the decisive control](https://jlsteenwyk.com/scientific-visualization-skills/integrate-evidence.html) |
| Reveal ties, repeated units and gaps | [show-individuals](skills/show-individuals/SKILL.md) | [150 flowers at 123 positions](https://jlsteenwyk.com/scientific-visualization-skills/show-individuals.html) |
| Fit panels to the actual print width | [compose-figure](skills/compose-figure/SKILL.md) | [Two widths, one time series](https://jlsteenwyk.com/scientific-visualization-skills/compose-figure.html) |
| Compare different reading orders | [prototype-figure](skills/prototype-figure/SKILL.md) | [Three layouts on the same data](https://jlsteenwyk.com/scientific-visualization-skills/prototype-figure.html) |
| Link a main figure to its supplement | [figure-series](skills/figure-series/SKILL.md) | [Trace 70 leaves](https://jlsteenwyk.com/scientific-visualization-skills/figure-series.html) |
| Summarize a paper at a glance | [graphical-abstract](skills/graphical-abstract/SKILL.md) | [The sign reversal](https://jlsteenwyk.com/scientific-visualization-skills/graphical-abstract.html) |
| Explain a concept to a wider audience | [infographic](skills/infographic/SKILL.md) | [Two clocks on Venus](https://jlsteenwyk.com/scientific-visualization-skills/infographic.html) |
| Critique a draft before editing | [review-figure](skills/review-figure/SKILL.md) | [Spot four planted faults](https://jlsteenwyk.com/scientific-visualization-skills/review-figure.html) |
| Revise without altering the analysis | [improve-figure](skills/improve-figure/SKILL.md) | [A point almost at zero](https://jlsteenwyk.com/scientific-visualization-skills/improve-figure.html) |
| Check a claim against an export | [verify-evidence](skills/verify-evidence/SKILL.md) | [Check the denominator](https://jlsteenwyk.com/scientific-visualization-skills/verify-evidence.html) |
| Test the code on difficult inputs | [stress-test-figure](skills/stress-test-figure/SKILL.md) | [60 exact ties](https://jlsteenwyk.com/scientific-visualization-skills/stress-test-figure.html) |
| Inspect submission files at placement | [journal-ready](skills/journal-ready/SKILL.md) | [What fits in one column?](https://jlsteenwyk.com/scientific-visualization-skills/journal-ready.html) |
| Save project conventions | [learn-figure-style](skills/learn-figure-style/SKILL.md) | [Visit labels and shapes](https://jlsteenwyk.com/scientific-visualization-skills/learn-figure-style.html) |
| Get a recommendation and a prompt | [ask-viz](skills/ask-viz/SKILL.md) | [One study or three?](https://jlsteenwyk.com/scientific-visualization-skills/ask-viz.html) |

## Figure studies

[![Three studies. Two iris flowers share lengths, an exceptional maize pair changes a pot mean, and two oak leaves change rank. Each drawing sits beside its quantitative test.](examples/scientific-plotting/three-studies/proof/figure.png)](examples/scientific-plotting/three-studies/)

[Three studies on one page](examples/scientific-plotting/three-studies/) · [Trace both iris plots](https://jlsteenwyk.com/scientific-visualization-skills/joint.html) · [Interactive iris](https://jlsteenwyk.com/scientific-visualization-skills/iris.svg) · [Main and supplementary leaf figures](examples/scientific-plotting/leaves/) · [Simulated illustrated atlas](examples/scientific-plotting/atlas/) · [Design comparisons](examples/comparisons/)

| [Scientific illustration](examples/comparisons/proof/flower.svg) | [Scientific infographic](examples/infographic/) |
|---|---|
| [![A botanical key with leaders attached to a petal and a sepal.](docs/images/flower-680.webp)](examples/comparisons/) | [![Venus rotates backward. The infographic relates three positions of a marked spot to a mean solar day of 116.8 Earth days.](docs/images/infographic-figure-680.webp)](examples/infographic/) |

The illustrated cases use original drawings, measured geometry where available and the [ggpubfigs and pypubfigs palette system](skills/scientific-plotting/references/style.md). The [composition guide](skills/scientific-plotting/references/illustrated-series.md) explains how to borrow reading strategies from a figure reference and build new artwork from the study itself.

The [figure examples](examples/scientific-plotting/) use navy, berry and ochre for small categorical marks. In the [plant time series](examples/scientific-plotting/atlas/proofs/time-183.pdf), ink and teal distinguish individual measurements from the median, while pine identifies the drawings. The [editable projects](examples/scientific-plotting/atlas/) include the color and symbol assignments for each proof.

## Rebuild a first figure

In a checkout or the extracted kit, use Python 3.12 or later. With a fresh virtual environment active, run

```sh
python -m pip install -r skills/scientific-plotting/requirements.txt
python skills/scientific-plotting/scripts/figures.py time --journal nature --width-mm 89 --out first-proof
```

Open `first-proof/figure.pdf`. The example is simulated. Find plant L2 at day five and count which plants contribute to the median. [Replace the example data](skills/scientific-plotting/references/figure-starters.md#replace-the-example) before using it in a study. Use a new output folder for each run.

- **R.** Follow the [package setup](skills/scientific-plotting/references/style.md#setup) and choose a [native R starter](examples/scientific-plotting/#reproduce-the-examples). The interactive atlas and the two visual summaries use Python.
- **Offline.** Unzip the [release kit](https://github.com/JLSteenwyk/scientific-visualization-skills/releases/latest) and open `Start-here.html`. The example pages work directly in a browser.
- **Contributing.** See [the checks](tests/README.md), [how to add a skill](CONTRIBUTING.md) and [benchmark limitations](examples/scientific-plotting/benchmark/).

## Before publication

[Journal checks](skills/scientific-plotting/references/journals.md) cover technical properties such as dimensions, type, fonts and resolution. Check the current venue’s rules, scientific interpretation, permissions and AI disclosure separately. The Cell profile is provisional. These examples have not undergone human comprehension testing or editorial clearance.

## Credits and license

The blue iris is the official logo of Scientific Visualization Skills. [Get the logo](brand/) in SVG and PNG, including small and dark-background versions.

[MIT](LICENSE) covers the original code and skill instructions. Third-party datasets retain their own terms. See [data sources, changes, licenses and AI assistance](CREDITS.md) and [software citations](skills/scientific-plotting/references.bib). The organization draws inspiration from [Emil Kowalski’s skills](https://github.com/emilkowalski/skills).
