# What the checks cover

Use a Python 3.12 or newer environment and run these commands from the repository root.

```sh
python -m pip install -r skills/iris/requirements.txt
python -m pip install PyYAML markdown-it-py
python tools/check_collection.py
python tests/test_discovery.py
python tests/test_exports.py
python tests/test_cns.py
python tests/test_papers.py
python tests/test_joint.py
python tests/test_colors.py
python tests/test_landmarks.py
python examples/published-studies/verify.py
```

[The CNS tests](test_cns.py) read 28 quantities from the plotted PDF geometry at each of two widths, replay the maize recipe, check for crossed labels and reject invalid data. They also check every tile in two 450-mark iris proofs, read the calibrated organ dimensions from the printed scale bar, and test changed records, missing pairs and an intentionally altered PDF. To include the native PowerPoint test, install `python-pptx>=1.0.2` before running the suite.

[The paper comparisons](test_papers.py) recover rates, fly weights, means, standard errors and stacked counts from print PDFs. They also check provenance hashes, SVG identifiers and downloadable copies. See the [rebuild instructions](../examples/cns/papers/README.md) to check a fresh render.

[The landmark tests](test_landmarks.py) check rotation, scale, reflection, missing points and the standalone review report. They do not assess anatomy.

[The discovery tests](test_discovery.py) read the static HTML with JavaScript off. They check crawlable links from the homepage, canonical addresses, distinct share previews, structured citations, paper summaries, the CSV shared by both flower readers, plain text index destinations and sitemap coverage. Each atlas download must contain the same files and bytes as its folder in the full archive. Every skill must link to the right worked example. These checks cannot measure search rankings or referrals.

[The export reader](test_exports.py) parses saved vector graphics independently of the drawing scripts. It verifies public penguin IDs, position and multiplicity of each symbol, correlations, slopes, line endpoints, group counts and identical plot pixels after removing the portraits. The Venus checks reconstruct all three locations, the lit side, spin and orbit directions, angular positions and durations. It checks the files and deliberately supplies wrong signs, units, IDs and scale to the renderers. To read fresh exports, set `IRIS_EXAMPLES` to the directory containing rebuilt `graphical-abstract/` and `infographic/` folders.

[The paired plot tests](test_joint.py) check both iris print sizes against the CSV, reverse the input order, render a second dataset with a missing value and test duplicate IDs and off-grid values. They also damage a saved bar to check detection and verify that ordinary plots use only their fixed or supplied mapping. The [color tests](test_colors.py) exercise the standalone skill, including rendered before-and-after views, palette locks, opacity, backgrounds and a case where no trio qualifies.

## Iris Memory

Run the following in the same Python environment. The tests create isolated profiles and separate processes. They never rely on a developer's saved preferences.

```sh
python tests/test_memory.py
python tests/test_memory_gallery.py
python tests/test_memory_benchmark.py
python examples/memory/benchmark.py --out build/memory-trial
```

The tests cover approvals, scopes, concurrent writers, migration, recovery, frozen replay, forgetting, curated sharing, reference ranking and unsafe input. The benchmark reads exported vector geometry and creates six randomized reader packets. Check letter and order balance and keep the [scoring protocol](../examples/memory/scoring.md) separate. A displaced spine, unexplained percentage, lost range or cropped observation must fail. These are software checks with simulated preferences.

For a packaging check, build both archives from a clean revision as described in [the contribution guide](../CONTRIBUTING.md). Open `Iris/Start-here.html` in the full kit and follow the maize memory link without a network connection. Both packagers and the public tree check reject profiles, recovery files and private gallery reviews, including those inside nested ZIPs. They recognize Iris formats. Inspect the rest of a distribution for private material separately.

### Client compatibility

The directory follows the [Skills CLI project targets](https://github.com/vercel-labs/skills/blob/main/docs/agents.md). With `skills@1.12.2` on PATH and an isolated home and cache, run `python tests/agent_installs.py` or pass the extracted compact Iris directory as its argument. Each of 77 clients and the Universal fallback gets a fresh project. Check all 17 folders, compare files (allowing Eve’s equivalent YAML formatting), and run the installed Memory choices command. This tests packaging independently of client discovery. To refresh the directory, update `tools/agent_targets.py`, run `python tools/agent_targets.py` and rebuild the gallery. Verify the installed clients separately.

From separate disposable projects, install the extracted compact kit using `npx skills@1.12.2 add /path/to/Iris -p --copy -a codex --skill '*' -y`. Repeat with `claude-code` and `opencode`. Use an isolated home, configuration and cache directories, and one absolute test-only `IRIS_MEMORY_DIR` for all three. Confirm the following before trying conversational prompts.

| Local client tested | Direct install path | Runtime discovery check |
|---|---|---|
| Claude Code 2.1.358 | `.claude/skills/iris/` | Local initialization returned `iris` and `learn-figure-style`. The plugin returned names with the `iris:` prefix. |
| Codex CLI 0.180.0 | `.agents/skills/iris/` | The local app server returned both enabled skills via `skills/list`. |
| OpenCode 1.19.6 | `.agents/skills/iris/` | `opencode debug skill` listed all 17 project skills with local paths. |

We saved a lab convention from the Claude Code installation, rendered it with Codex’s installed Python scripts, then explained and forgot it from OpenCode’s installation. Installing only `iris` reproduced the frozen proof. We also checked the fallback instructions in a separate `learn-figure-style` installation. These checks covered discovery and script execution. No live model conversations or human ratings were used.

To update the static examples after changing a renderer, run `python examples/memory/demo.py --out build/atlas-memory --atlas` with a fresh destination, then `python tools/build_gallery.py`. Inspect both label treatments, the two maize proofs and the four editable SVGs.

For a full placement regression, run the Atlas first in the same environment. The final command applies personal choices to five renderers at each of the 11 available placements. It checks preflight, physical width, panel lettering, records, captions, units, intervals and expected visual changes. Keep the directories for final-size inspection.

```sh
python examples/scientific-plotting/atlas/render.py build/print-check --all-profiles
python examples/scientific-plotting/atlas/check_projects.py build/print-check
python examples/memory/check_placements.py build/print-check --out build/memory-placements
```

## Gallery in a browser

Use a checkout or the extracted full kit. Install these test dependencies locally with Node.js and npm available.

```sh
npm install --no-save --package-lock=false playwright@1.66.1 axe-core@4.14.1
npx playwright install chromium --only-shell
node tests/gallery.cjs
node tests/discovery.cjs
node tests/memory.cjs
```

[The script-free reader tests](discovery.cjs) check that the three interactive examples still show their figures, measurements and data links when JavaScript is disabled. They also follow each CNS table link at phone and desktop sizes. Run `node tests/discovery.cjs https://jlsteenwyk.com/iris/` for the live website.

The default gallery test runs with the network disabled in fresh headless Chromium contexts. To exercise the published pages instead, run `node tests/gallery.cjs https://jlsteenwyk.com/iris/` against the corresponding checkout. The local memory test checks keyboard selection, zoom, undo, JSON downloads, CLI imports, browser preview, unsafe fields, offline use, disabled JavaScript and accessibility at desktop and phone widths. Set `FIGURE_PYTHON` to the active Python executable if necessary.

The test covers all 17 cases, the Python and R tutorial, the editable atlas and both print calculators at five viewport widths. It checks filtering, controls, input validation, resets and local image handling. At desktop width it compares every color simulation pixel against the Python renders within one 8-bit step. It switches 37 skill views, opens the detail viewer, checks local links or the online clipboard, and exercises filters and keyboard controls. It checks each of the 344 penguin rows against the CSV and reconstructs the selected point locations from the axes. It also counts the 123 keyboard targets in the iris SVG. The landing-page checks exercise the opening sequence, replay, reduced motion, the keyboard magnifier and the 150 records behind the iris inset. It follows a three-way tie through both iris projections, checks keyboard selection, and exercises every marker and marginal count against the source table at desktop width. An axe-core scan runs at desktop width. Review screenshots, actual-size exports, reading order and assistive technology behavior separately. These checks cannot establish accessibility or comprehension on their own.

## Research examples

```sh
F=examples/scientific-plotting
S=skills/iris
python "$F/iris/verify.py"
python "$S/templates/leaf-series/verify.py" "$F/leaves/proof"
python "$F/three-studies/check.py"
python "$F/benchmark/botany/verify.py" "$F/benchmark/botany/brief/maize.csv" "$F/benchmark/botany/proof"
python "$F/journals/verify.py" "$F"/journals/bills_*.pdf --detail "$F/journals/detail.pdf"
python "$F/benchmark/author/seal.py"
for suite in test_plate journals/test_proof journals/test_preflight reader-study/test_review benchmark/solutions/test_revisions atlas/test_atlas atlas/test_density atlas/test_native
do
  python "$F/$suite.py" || exit 1
done
```

For a longer test render the [full atlas](../examples/scientific-plotting/atlas/#run-the-checks) at all profile widths and verify the starter projects. [R and Python starters](../examples/scientific-plotting/#reproduce-the-examples) and [journal checks](../examples/scientific-plotting/journals/) include further rebuilds. For distribution changes, run `Rscript examples/scientific-plotting/atlas/test_density.R` with the R dependencies installed.

## How the skills were tried

During development one independent AI pass matched example requests to the original 16 task descriptions. Another inspected an unfamiliar simulated SVG and CSV using the evidence review instructions and identified four planted errors. The [public exercise](../examples/comparisons/) now discloses the defects. These were formative checks, not an estimate of success on new work. Use unseen inputs and lock an answer key before the next independent trial. See [the protocol](../skills/iris/references/independent-evaluation.md) and [earlier benchmark limitations](../examples/scientific-plotting/benchmark/).

The [reader comparison workflow](../examples/scientific-plotting/reader-study/) is provided for future human testing. No human reader study or physical print test is claimed.
