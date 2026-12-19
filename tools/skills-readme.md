# <picture><source media="(prefers-color-scheme: dark)" srcset="brand/iris-dark.svg"><img src="brand/iris.svg" width="44" height="44" align="absmiddle" alt=""></picture> Scientific Visualization Skills

This compact edition contains the complete set of skills, including the rendering and review scripts, starter data and plugin manifests. The [illustrated gallery](https://jlsteenwyk.com/scientific-visualization-skills/) has a worked example for each skill. For offline examples, tests and editable projects, use the [full release kit](https://github.com/JLSteenwyk/scientific-visualization-skills/releases/latest).

## Use the skills in a project

Extract the archive. Choose one way to install the skills. If you already use `scientific-plotting` from `science-skills`, keep one installation of that skill per assistant.

- **Local files.** Copy the folders inside [skills](skills/) into your project's `.agents/skills/` for Codex or `.claude/skills/` for Claude Code. Keep each folder intact. To start with a single skill, choose [scientific-plotting](skills/scientific-plotting/SKILL.md).
- **Skills CLI.** In your project, run `npx skills@latest add /path/to/Scientific-visualization-skills` with the actual path to this extracted directory. Choose your assistant and the skills you want.
- **Claude Code plugin.** In Claude Code, run `/plugin marketplace add /path/to/Scientific-visualization-skills`, then `/plugin install sciviz@scientific-visualization-skills`. Invoke `/sciviz:scientific-plotting`. The other plugin skills use the same prefix.

Start a new session after installation. Try this request in Codex with a measurement file of your own.

> Use $scientific-plotting to show the paired observations in measurements.csv at 89 mm. Identify missing pairs. Include a schematic of the measurement if the protocol supports it. Return the editable source, a vector proof, a caption and alt text.

## Try a simulated figure

In this extracted directory with an active Python 3.12 or newer virtual environment and a new output folder, run

```sh
python -m pip install -r skills/scientific-plotting/requirements.txt
python skills/scientific-plotting/scripts/figures.py time --journal nature --width-mm 89 --out first-proof
```

Open `first-proof/figure.pdf`. Look for plant L2 at day five and check which plants contribute to the median. [Adapt the starter](skills/scientific-plotting/references/figure-starters.md#replace-the-example) or see [R setup](skills/scientific-plotting/references/style.md#setup). Dependencies are installed separately.

To try the [illustrated paired plots](skills/scientific-plotting/references/joint-plots.md), run `python skills/scientific-plotting/templates/joint/plate.py --out iris-proof`. Open `iris-proof/index.html` and switch between lengths and widths for record 102. Compare the same positions in different color schemes.

[MIT](LICENSE) covers the original code and skill instructions. See [credits and data terms](CREDITS.md) and [the release revision](REVISION.txt). Verify your source data, permissions, journal requirements and disclosures for each study.
