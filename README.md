# <picture><source media="(prefers-color-scheme: dark)" srcset="brand/iris-dark.svg"><img src="brand/iris.svg" width="44" height="44" align="absmiddle" alt=""></picture> Iris

[![Skill installs on skills.sh](https://skills.sh/b/jlsteenwyk/iris "Recorded skill installs across the collection")](https://skills.sh/jlsteenwyk/iris)
[![GitHub stars](https://img.shields.io/github/stars/JLSteenwyk/iris?style=flat&color=1b47ae&label=stars)](https://github.com/JLSteenwyk/iris/stargazers)
[![17 skills](https://img.shields.io/badge/included_skills-17-1b47ae)](https://jlsteenwyk.com/iris/#skills)
[![77 AI clients](https://img.shields.io/badge/AI_clients-77-1b47ae)](https://jlsteenwyk.com/iris/#agents)
[![MIT license](https://img.shields.io/badge/license-MIT-1b47ae)](LICENSE)

*The art of scientific visualization.*

**Iris is a collection of 17 open-source scientific visualization skills.** Install Iris with the Skills CLI for **Claude Code, Codex, OpenCode, Cursor, GitHub Copilot, Gemini CLI, Windsurf, Cline, Antigravity, Posit Assistant and more.** Turn a data table into a scientific figure, draw the anatomy behind a measurement, or build a graphical abstract. Each worked example includes a prompt, source files and a check you can repeat.

[Explore all 17 skills](https://jlsteenwyk.com/iris/) · [Install](#install) · [77 clients](#supported-clients) · [Release downloads](https://github.com/JLSteenwyk/iris/releases/latest) · [Browse 22 editable projects](https://jlsteenwyk.com/iris/atlas.html)

## Iris Memory

[![Watch Iris Memory. Teach Iris once, then use the same labeling style on a new dataset.](docs/memory/poster.jpg)](https://jlsteenwyk.com/iris/memory.html)

**[Watch the 48-second demo](https://jlsteenwyk.com/iris/memory.html)** · [Open the MP4](https://jlsteenwyk.com/iris/memory/demo.mp4) · [Read the transcript](docs/memory/transcript.txt)

“For paired measurements, keep the connecting lines light and label the groups directly.” Save that choice once and Iris can use it on a new dataset. A one-figure edit stays local to that figure. You can review, change or forget an approved convention and share selected decisions with your lab.

[Compare the proofs in the Atlas](https://jlsteenwyk.com/iris/atlas.html#memory) · [See the paired examples](examples/memory/) · [Read the controls](skills/iris/references/memory.md)

From this checkout with Python 3.12 or newer and an active virtual environment, run the complete demonstration in a new output folder.

```sh
python -m pip install -r skills/iris/requirements.txt
python examples/memory/demo.py --out build/first-memory
```

Open `build/first-memory/index.html`. The demo uses disposable profiles. It carries feedback from six simulated saplings to Darwin’s 15 maize pairs in a fresh process, then checks forgetting, replay and an unrelated figure. Two simulated researchers share one convention. The reference gallery shows how giving a reason affects which example comes first.

To try a visual choice, open `docs/atlas.html` in a browser and choose **Try Iris Memory**. You can preview the demo’s `shared-labels.json` there. The page never reads or writes a local profile.

| Direct install | Ask your assistant |
|---|---|
| Claude Code | `/iris For paired measurements, keep the specimen lines light and label the groups directly. Remember that for me. Draw the maize example and explain the changes.` |
| Codex | `Use $iris. For paired measurements, keep the specimen lines light and label the groups directly. Remember that for me. Draw the maize example and explain the changes.` |
| OpenCode, Cursor, Gemini CLI, GitHub Copilot and other skill-aware clients | `Use the iris skill. For paired measurements, keep the specimen lines light and label the groups directly. Remember that for me. Draw the maize example and explain the changes.` |

In a new session, ask “Use my usual paired style on these observations. Keep a key for this figure only.” To remove just one preference, ask “Forget my direct-label rule. Keep the light lines.” With a namespaced install, use the skill name shown by your client.

Install `iris` for the local scripts. The optional `learn-figure-style` skill handles approvals, references and guide sharing. The prompts above explicitly save a personal preference. Clients sharing the same profile can recall it. The default location is `~/.iris/memory/`. To isolate a trial, point `IRIS_MEMORY_DIR` at a new, absolute private directory before starting the client.

## Published data and interactive examples

[![The pooled association between penguin bill length and depth is negative. It is positive within each of three species, identified by shape and original schematic portraits.](examples/graphical-abstract/figure.png)](examples/graphical-abstract/)

**Try reading the pooled panel first.** The other panel uses the same 342 records. Separating the species reverses the sign of the association in every group. [Compare the versions](https://jlsteenwyk.com/iris/graphical-abstract.html) · [Trace an individual record](https://jlsteenwyk.com/iris/graphical-abstract.html#trace) · [Check the data](examples/graphical-abstract/) · [Inspect the full research figure](examples/scientific-plotting/journals/)

[Compare original panels from Cell, Nature and Science with Iris redraws](https://jlsteenwyk.com/iris/cns.html). Each comparison includes [how to replot a paper](https://jlsteenwyk.com/iris/cns.html#replot), the source, a numerical check and editable downloads. The CNS workflow is part of the main `iris` skill. For all current examples, [download the main branch](https://github.com/JLSteenwyk/iris/archive/refs/heads/main.zip) and open `docs/index.html` after extraction.

[Explore the interactive figures](https://jlsteenwyk.com/iris/#studies) or [download the reader, data and code](https://jlsteenwyk.com/iris/studies/Iris-studies-source.zip).

| Study | What to look for |
|---|---|
| [Budding yeast](https://jlsteenwyk.com/iris/yeast-carbon-breadth.html) · Opulente, LaBella et al. (2024) | Find the three specialists among the 64 records at five carbon sources. |
| [Bar-tailed godwits](https://jlsteenwyk.com/iris/godwit-migration.html) · Gill et al. (2009) | Compare E7 and E8 to see why the longest track and longest observation belong to different birds. |
| [TRAPPIST-1](https://jlsteenwyk.com/iris/trappist-1-transits.html) · Agol et al. (2021) | Trace the transits of b and c to the two density intervals that include Earth’s density. |

[Print all three figures](https://jlsteenwyk.com/iris/studies/Iris-studies.pdf) · [Source notes and reproduction instructions](examples/published-studies/README.md)

## Install

Use the [Skills CLI](https://github.com/vercel-labs/skills) in your project to select an assistant and the skills you want.

```sh
npx skills@latest add JLSteenwyk/iris
```

To install only the main skill, append `--skill iris`. The full set includes 16 specialist skills. To install only the color accessibility skill, use `--skill colorblind-friendly`.

### Supported clients

[Choose your client and copy its install command](https://jlsteenwyk.com/iris/#agents). For example, install all 17 skills in a Cursor project with

```sh
npx skills@1.12.2 add JLSteenwyk/iris -p --copy -a cursor --skill '*' -y
```

Replace `cursor` with the CLI name for your client, such as `github-copilot`, `gemini-cli`, `windsurf`, `cline`, `posit-assistant`, `zed` or `antigravity`. Start a new session in the project and ask “Use the iris skill to plot my paired measurements. Show every observation and flag missing pairs.”

We checked project installs for **77 named clients** plus Universal. We also verified skill discovery in Claude Code, Codex and OpenCode. Use a client mode with Agent Skills support. Rendering needs a local shell and the plotting dependencies. Memory also needs a writable profile that persists across sessions.

<!-- targets -->
<details><summary>All 77 clients and the Universal option · project folders and CLI names</summary>

Verified with [Skills CLI 1.12.2](https://github.com/vercel-labs/skills/blob/main/docs/agents.md). Each target installed all 17 skills and ran the local Memory choices command. Discovery means the client itself also listed Iris. Model responses and tool permissions vary.

| Client | CLI option | Project folder | Checked |
|---|---|---|---|
| AdaL | `-a adal` | `.adal/skills/` | Install |
| AiderDesk | `-a aider-desk` | `.aider-desk/skills/` | Install |
| Amp | `-a amp` | `.agents/skills/` | Install |
| Antigravity | `-a antigravity` | `.agents/skills/` | Install |
| Antigravity CLI | `-a antigravity-cli` | `.agents/skills/` | Install |
| AstrBot | `-a astrbot` | `data/skills/` | Install |
| Augment | `-a augment` | `.agents/skills/` | Install |
| Autohand Code CLI | `-a autohand-code` | `.agents/skills/` | Install |
| Claude Code | `-a claude-code` | `.claude/skills/` | Install + discovery |
| Cline | `-a cline` | `.agents/skills/` | Install |
| Code Studio | `-a codestudio` | `.agents/skills/` | Install |
| CodeArts Agent | `-a codearts-agent` | `.codeartsdoer/skills/` | Install |
| CodeBuddy | `-a codebuddy` | `.codebuddy/skills/` | Install |
| Codemaker | `-a codemaker` | `.codemaker/skills/` | Install |
| Codex | `-a codex` | `.agents/skills/` | Install + discovery |
| Command Code | `-a command-code` | `.agents/skills/` | Install |
| Continue | `-a continue` | `.continue/skills/` | Install |
| Cortex Code | `-a cortex` | `.agents/skills/` | Install |
| Crush | `-a crush` | `.agents/skills/` | Install |
| Cursor | `-a cursor` | `.agents/skills/` | Install |
| Deep Agents | `-a deepagents` | `.agents/skills/` | Install |
| Devin for Terminal | `-a devin` | `.agents/skills/` | Install |
| Dexto | `-a dexto` | `.agents/skills/` | Install |
| Droid | `-a droid` | `.agents/skills/` | Install |
| Eve | `-a eve` | `agent/skills/` | Install |
| Firebender | `-a firebender` | `.agents/skills/` | Install |
| ForgeCode | `-a forgecode` | `.forge/skills/` | Install |
| fx | `-a fx` | `.agents/skills/` | Install |
| Gemini CLI | `-a gemini-cli` | `.agents/skills/` | Install |
| GitHub Copilot | `-a github-copilot` | `.agents/skills/` | Install |
| Goose | `-a goose` | `.agents/skills/` | Install |
| Grok Build | `-a grok` | `.agents/skills/` | Install |
| Hermes Agent | `-a hermes-agent` | `.agents/skills/` | Install |
| IBM Bob | `-a bob` | `.bob/skills/` | Install |
| inference.sh | `-a inference-sh` | `.inferencesh/skills/` | Install |
| Jazz | `-a jazz` | `.jazz/skills/` | Install |
| Junie | `-a junie` | `.agents/skills/` | Install |
| Kilo Code | `-a kilo` | `.agents/skills/` | Install |
| Kimchi | `-a kimchi` | `.agents/skills/` | Install |
| Kimi Code CLI | `-a kimi-code-cli` | `.agents/skills/` | Install |
| Kiro CLI | `-a kiro-cli` | `.agents/skills/` | Install |
| Kode | `-a kode` | `.kode/skills/` | Install |
| Lingma | `-a lingma` | `.lingma/skills/` | Install |
| Loaf | `-a loaf` | `.agents/skills/` | Install |
| MCPJam | `-a mcpjam` | `.agents/skills/` | Install |
| MiniMax Code | `-a minimax-code` | `.agents/skills/` | Install |
| Mistral Vibe | `-a mistral-vibe` | `.agents/skills/` | Install |
| Moxby | `-a moxby` | `.moxby/skills/` | Install |
| Mux | `-a mux` | `.agents/skills/` | Install |
| Neovate | `-a neovate` | `.neovate/skills/` | Install |
| Ona | `-a ona` | `.agents/skills/` | Install |
| OpenClaw | `-a openclaw` | `.agents/skills/` | Install |
| OpenCode | `-a opencode` | `.agents/skills/` | Install + discovery |
| OpenHands | `-a openhands` | `.agents/skills/` | Install |
| Pi | `-a pi` | `.agents/skills/` | Install |
| Pochi | `-a pochi` | `.agents/skills/` | Install |
| Posit Assistant | `-a posit-assistant` | `.agents/skills/` | Install |
| PromptScript | `-a promptscript` | `.agents/skills/` | Install |
| Qoder | `-a qoder` | `.agents/skills/` | Install |
| Qoder CN | `-a qoder-cn` | `.agents/skills/` | Install |
| Qwen Code | `-a qwen-code` | `.agents/skills/` | Install |
| Reasonix | `-a reasonix` | `.agents/skills/` | Install |
| Replit | `-a replit` | `.agents/skills/` | Install |
| Roo Code | `-a roo` | `.agents/skills/` | Install |
| Rovo Dev | `-a rovodev` | `.agents/skills/` | Install |
| Sarvam Code | `-a sarvam-code` | `.agents/skills/` | Install |
| Tabnine CLI | `-a tabnine-cli` | `.agents/skills/` | Install |
| Terramind | `-a terramind` | `.terramind/skills/` | Install |
| Tinycloud | `-a tinycloud` | `.tinycloud/skills/` | Install |
| Trae | `-a trae` | `.trae/skills/` | Install |
| Trae CN | `-a trae-cn` | `.trae/skills/` | Install |
| Universal | `-a universal` | `.agents/skills/` | Install |
| Warp | `-a warp` | `.agents/skills/` | Install |
| Windsurf | `-a windsurf` | `.agents/skills/` | Install |
| ZCode | `-a zcode` | `.agents/skills/` | Install |
| Zed | `-a zed` | `.agents/skills/` | Install |
| Zencoder | `-a zencoder` | `.agents/skills/` | Install |
| Zenflow | `-a zenflow` | `.agents/skills/` | Install |

</details>
<!-- /targets -->

### OpenCode

To install all 17 skills for [OpenCode](https://opencode.ai/docs/skills/), run this in your project directory.

```sh
npx skills@latest add JLSteenwyk/iris -a opencode --skill '*' -y
```

OpenCode discovers the skills in `.agents/skills/`. Start a new session in the same project and ask for a skill by name.

> Use the iris skill to plot paired measurements from measurements.csv. Show each subject, flag missing pairs and export an editable SVG.

Choose **OpenCode & others** on any [skill page](https://jlsteenwyk.com/iris/iris.html#opencode-prompt) to copy a prompt for that skill. The [Python and R dependencies](#rebuild-a-first-figure) are separate. For the Python renderer, activate a virtual environment with Python 3.12 or newer and run `python -m pip install -r .agents/skills/iris/requirements.txt`.

### Claude Code and Codex

After a direct install, start with `/iris` in Claude Code or `$iris` in Codex. To use the Claude Code plugin instead, run these commands in order.

```text
/plugin marketplace add JLSteenwyk/iris
/plugin install iris@iris
```

The [Claude Code plugin](https://code.claude.com/docs/en/skills) uses `/iris:iris` for the main skill and commands such as `/iris:review-figure` for specialists. For a manual install, copy the selected folders under [skills/](skills/) intact into your assistant’s skill directory. The examples, gallery and test suite live in the repository and offline kit. [Python and R dependencies](#rebuild-a-first-figure) are installed separately.

### Upgrading from version 1

Iris was previously called Scientific Visualization Skills. Install Iris using one method above, then switch existing prompts from `scientific-plotting` to `iris`. In scripts, change `skills/scientific-plotting/` to `skills/iris/`. Study data still live under `examples/scientific-plotting/`. If you installed the old `sciviz` plugin, disable it once you have verified the new installation.

## Start with your question

> Use the iris skill with measurements.csv and my sampling diagram. Show each subject and the paired change at 89 mm. Draw how the measurement was taken. Identify missing visits and the subject moving against the trend. Return the code, a vector proof, a caption and alt text.

The main skill works on its own. Use a specialist when a particular step needs more attention. Every page in the [gallery](https://jlsteenwyk.com/iris/) has an example, a prompt and a check you can try.

| I want to… | Skill | Worked example |
|---|---|---|
| Build a scientific figure from data | [iris](skills/iris/SKILL.md) | [15 pairs of seedlings](https://jlsteenwyk.com/iris/iris.html) |
| Make a figure colorblind-friendly | [colorblind-friendly](skills/colorblind-friendly/SKILL.md) | [Trace two plants at one point](https://jlsteenwyk.com/iris/colorblind-friendly.html) |
| Draw original anatomy or apparatus | [illustrate-science](skills/illustrate-science/SKILL.md) | [Construct an iris](https://jlsteenwyk.com/iris/illustrate-science.html) |
| Connect a proposed mechanism to a test | [integrate-evidence](skills/integrate-evidence/SKILL.md) | [Find the decisive control](https://jlsteenwyk.com/iris/integrate-evidence.html) |
| Reveal ties, repeated units and gaps | [show-individuals](skills/show-individuals/SKILL.md) | [150 flowers at 123 positions](https://jlsteenwyk.com/iris/show-individuals.html) |
| Fit panels to the actual print width | [compose-figure](skills/compose-figure/SKILL.md) | [Two widths, one time series](https://jlsteenwyk.com/iris/compose-figure.html) |
| Compare different reading orders | [prototype-figure](skills/prototype-figure/SKILL.md) | [Three layouts on the same data](https://jlsteenwyk.com/iris/prototype-figure.html) |
| Link a main figure to its supplement | [figure-series](skills/figure-series/SKILL.md) | [Trace 70 leaves](https://jlsteenwyk.com/iris/figure-series.html) |
| Summarize a paper at a glance | [graphical-abstract](skills/graphical-abstract/SKILL.md) | [The sign reversal](https://jlsteenwyk.com/iris/graphical-abstract.html) |
| Explain a concept to a wider audience | [infographic](skills/infographic/SKILL.md) | [Two clocks on Venus](https://jlsteenwyk.com/iris/infographic.html) |
| Critique a draft before editing | [review-figure](skills/review-figure/SKILL.md) | [Spot four planted faults](https://jlsteenwyk.com/iris/review-figure.html) |
| Revise without altering the analysis | [improve-figure](skills/improve-figure/SKILL.md) | [A point almost at zero](https://jlsteenwyk.com/iris/improve-figure.html) |
| Check a claim against an export | [verify-evidence](skills/verify-evidence/SKILL.md) | [Check the denominator](https://jlsteenwyk.com/iris/verify-evidence.html) |
| Test the code on difficult inputs | [stress-test-figure](skills/stress-test-figure/SKILL.md) | [60 exact ties](https://jlsteenwyk.com/iris/stress-test-figure.html) |
| Inspect submission files at placement | [journal-ready](skills/journal-ready/SKILL.md) | [What fits in one column?](https://jlsteenwyk.com/iris/journal-ready.html) |
| Manage Iris Memory and share approved conventions | [learn-figure-style](skills/learn-figure-style/SKILL.md) | [Visit labels and shapes](https://jlsteenwyk.com/iris/learn-figure-style.html) |
| Get a recommendation and a prompt | [ask-viz](skills/ask-viz/SKILL.md) | [One study or three?](https://jlsteenwyk.com/iris/ask-viz.html) |

## Figure studies

[![Three studies. Two iris flowers share lengths, an exceptional maize pair changes a pot mean, and two oak leaves change rank. Each drawing sits beside its quantitative test.](examples/scientific-plotting/three-studies/proof/figure.png)](examples/scientific-plotting/three-studies/)

[Three studies on one page](examples/scientific-plotting/three-studies/) · [Trace both iris plots](https://jlsteenwyk.com/iris/joint.html) · [Interactive iris](https://jlsteenwyk.com/iris/iris.svg) · [Main and supplementary leaf figures](examples/scientific-plotting/leaves/) · [Simulated illustrated atlas](examples/scientific-plotting/atlas/) · [Design comparisons](examples/comparisons/)

| [Scientific illustration](examples/comparisons/proof/flower.svg) | [Scientific infographic](examples/infographic/) |
|---|---|
| [![A botanical key with leaders attached to a petal and a sepal.](docs/images/flower-680.webp)](examples/comparisons/) | [![Venus rotates backward. The infographic relates three positions of a marked spot to a mean solar day of 116.8 Earth days.](docs/images/infographic-figure-680.webp)](examples/infographic/) |

The illustrated cases use original drawings, measured geometry where available and the [ggpubfigs and pypubfigs themes](skills/iris/references/style.md). The [composition guide](skills/iris/references/illustrated-series.md) explains how to borrow reading strategies from a figure reference and build new artwork from the study itself.

Iris preserves the colors in your figure. To make it readable without relying on color alone, ask your assistant to use the `colorblind-friendly` skill, use `$colorblind-friendly` in Codex or run `/colorblind-friendly` in a direct Claude Code install. [Compare the original and revised curves](https://jlsteenwyk.com/iris/vision/) or [review a saved figure](skills/colorblind-friendly/SKILL.md) in grayscale and three simulated color vision views.

## Cell, Nature and Science figures

Ask Iris to design a **CNS-style figure** and name the question a reader should be able to answer. Choose an overview, a results figure or a schematic connected to measurements. Iris can recompose the same evidence at two print widths and export an editable PowerPoint slide.

**[Three papers, redrawn](https://jlsteenwyk.com/iris/cns.html)** places the original panels beside the Iris figures. Compare [five genome assemblies in Cell](https://jlsteenwyk.com/iris/cns.html#cell), [180 fly weights in Nature](https://jlsteenwyk.com/iris/cns.html#nature) and [2,219 neuron pairs in Science](https://jlsteenwyk.com/iris/cns.html#science). Download the editable figures, inspect the [source tables and licenses](examples/cns/papers/) or rerun the plotting code.

[![An iris, a pair of scaled floral organs and 450 squares. Across 150 flowers, every sepal measured longer than its matching petal.](examples/cns/flowers.png)](examples/cns/)

Follow one flower from its anatomy to the data. The [paired example](examples/cns/flowers.pdf) shows all 300 measurements and 150 differences. [Try the interactive reader](https://jlsteenwyk.com/iris/flowers.html) to switch between the two print widths, or open the [standalone HTML file](examples/cns/flowers.html) offline.

[Compare eight proofs](examples/cns/) · [Try your own data](skills/iris/references/cns.md) · [Check journal requirements](skills/iris/references/journals.md)

## Figure templates and browser tools

[Search the figure atlas](https://jlsteenwyk.com/iris/atlas.html) or [download all 22 editable projects](examples/scientific-plotting/atlas/editable-projects.zip). Each of the 11 layouts has a single-column and a two-column version. These examples use simulations and schematic drawings.

Check [label size](https://jlsteenwyk.com/iris/figure-size.html), [image resolution](https://jlsteenwyk.com/iris/figure-size.html#resolution) and [color vision](https://jlsteenwyk.com/iris/colorblind-friendly.html#simulator) in the browser. The tools run locally and do not upload your image.

## Rebuild a first figure

[Compare Python and R on the same illustrated bar chart](https://jlsteenwyk.com/iris/python-r.html). Switch between Matplotlib and ggplot2, run either script, then change a single count to check the result.

In a checkout or the extracted kit, use Python 3.12 or later. With a fresh virtual environment active, run

```sh
python -m pip install -r skills/iris/requirements.txt
python skills/iris/scripts/figures.py time --journal nature --width-mm 89 --out first-proof
```

Open `first-proof/figure.pdf`. The example is simulated. Find plant L2 at day five and count which plants contribute to the median. [Replace the example data](skills/iris/references/figure-starters.md#replace-the-example) before using it in a study. Use a new output folder for each run.

- **R.** Follow the [package setup](skills/iris/references/style.md#setup) and choose a [native R starter](examples/scientific-plotting/#reproduce-the-examples). The interactive atlas and the two visual summaries use Python.
- **Offline.** Unzip the [release kit](https://github.com/JLSteenwyk/iris/releases/latest) and open `Start-here.html`. The example pages work directly in a browser.
- **Contributing.** See [the checks](tests/README.md), [how to add a skill](CONTRIBUTING.md) and [benchmark limitations](examples/scientific-plotting/benchmark/).

## Before publication

[Journal checks](skills/iris/references/journals.md) cover technical properties such as dimensions, type, fonts and resolution. Check the current venue’s rules, scientific interpretation, permissions and AI disclosure separately. The Cell profile is provisional. These examples have not undergone human comprehension testing or editorial clearance.

## Credits and license

[Cite Iris](CITATION.cff) by Jacob L. Steenwyk with the version you used. Cite the original dataset and plotting libraries separately.

The blue iris is the official logo of Iris. [Get the logo](brand/) in SVG and PNG, including small and dark-background versions.

[MIT](LICENSE) covers the original code and skill instructions. Third-party datasets retain their own terms. See [data sources, changes, licenses and AI assistance](CREDITS.md) and [software citations](skills/iris/references.bib). The organization draws inspiration from [Emil Kowalski’s skills](https://github.com/emilkowalski/skills).
