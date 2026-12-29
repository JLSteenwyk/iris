# <picture><source media="(prefers-color-scheme: dark)" srcset="brand/iris-dark.svg"><img src="brand/iris.svg" width="44" height="44" align="absmiddle" alt=""></picture> Iris

This compact edition contains the complete set of skills, including the rendering and review scripts, starter data and plugin manifests. The [illustrated gallery](https://jlsteenwyk.com/iris/) has a worked example for each skill. For offline examples, tests and editable projects, use the [full release kit](https://github.com/JLSteenwyk/iris/releases/latest).

The [Iris CNS workflow](skills/iris/references/cns.md) covers graphical overviews, dense results and illustrations tied to measurements. [Compare three published panels with Iris redraws](https://jlsteenwyk.com/iris/cns.html) and download the data or editable slides.

## Use the skills in a project

[Choose from 77 clients](https://jlsteenwyk.com/iris/#agents), including Cursor, GitHub Copilot, Gemini CLI, Antigravity, Cline, Posit Assistant, Windsurf and Zed. For a local install use `npx skills@1.12.2 add /path/to/Iris -p --copy -a cursor --skill '*' -y`. Replace `cursor` using the directory below. Choose a skill-aware mode and ask “Use the iris skill.” Rendering requires a local shell and dependencies. Memory requires persistent writable storage.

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
