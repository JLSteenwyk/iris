# <picture><source media="(prefers-color-scheme: dark)" srcset="brand/iris-dark.svg"><img src="brand/iris.svg" width="44" height="44" align="absmiddle" alt=""></picture> Iris

This compact edition contains the complete set of skills, including the rendering and review scripts, starter data and plugin manifests. The [illustrated gallery](https://jlsteenwyk.com/iris/) has a worked example for each skill. For offline examples, tests and editable projects, use the [full release kit](https://github.com/JLSteenwyk/iris/releases/latest).

The [Iris CNS workflow](skills/iris/references/cns.md) covers graphical overviews, dense results and illustrations tied to measurements. [Compare three published panels with Iris redraws](https://jlsteenwyk.com/iris/cns.html) and download the data or editable slides.

## Use the skills in a project

Extract the archive. Choose one way to install the skills. For direct installs, start with `/iris` in Claude Code, `$iris` in Codex or “Use the iris skill” in [OpenCode](https://opencode.ai/docs/skills/).

- **Local files.** Copy the folders inside [skills](skills/) into your project's `.agents/skills/` for Codex or OpenCode, or `.claude/skills/` for Claude Code. Keep each folder intact. To start with a single skill, choose [iris](skills/iris/SKILL.md).
- **Skills CLI.** In your project, run `npx skills@latest add /path/to/Iris` with the actual path to this extracted directory. Choose your assistant and the skills you want.
- **Claude Code plugin.** In Claude Code, run `/plugin marketplace add /path/to/Iris`, then `/plugin install iris@iris`. Invoke `/iris:iris`. The other plugin skills use the same prefix.

Start a new session after installation. Try this request with a measurement file of your own.

> Use the iris skill to show the paired observations in measurements.csv at 89 mm. Identify missing pairs. Include a schematic of the measurement if the protocol supports it. Return the editable source, a vector proof, a caption and alt text.

## Iris Memory

[Watch the 48-second demo](https://jlsteenwyk.com/iris/memory.html) · [Compare paired plots](https://jlsteenwyk.com/iris/atlas.html#memory)

Ask Iris to remember an approved convention for paired measurements or to explain its current choices. The main skill includes [memory controls](skills/iris/references/memory.md) and [reference and sharing tools](skills/iris/references/memory-gallery.md). Use the same absolute `IRIS_MEMORY_DIR` across clients to share a private profile. Leave that directory outside this package. A standalone specialist can draft a guide using your project files.

## Try a simulated figure

In this extracted directory with an active Python 3.12 or newer virtual environment and a new output folder, run

```sh
python -m pip install -r skills/iris/requirements.txt
python skills/iris/scripts/figures.py time --journal nature --width-mm 89 --out first-proof
```

Open `first-proof/figure.pdf`. Look for plant L2 at day five and check which plants contribute to the median. [Adapt the starter](skills/iris/references/figure-starters.md#replace-the-example) or see [R setup](skills/iris/references/style.md#setup). Dependencies are installed separately.

To make a figure colorblind-friendly, install [colorblind-friendly](skills/colorblind-friendly/SKILL.md) on its own or alongside [Iris](skills/iris/SKILL.md). The [proof script](skills/colorblind-friendly/scripts/figure_proof.py) runs independently.

To try the [illustrated paired plots](skills/iris/references/joint-plots.md), run `python skills/iris/templates/joint/plate.py --out iris-proof`. Open `iris-proof/index.html` and switch between lengths and widths for record 102. Compare the same positions in different color schemes.

[MIT](LICENSE) covers the original code and skill instructions. See [credits and data terms](CREDITS.md) and [the release revision](REVISION.txt). Verify your source data, permissions, journal requirements and disclosures for each study.
