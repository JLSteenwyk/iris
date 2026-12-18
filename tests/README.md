# What the checks cover

Use a Python 3.12 or newer environment and run these commands from the repository root.

```sh
python -m pip install -r skills/scientific-plotting/requirements.txt
python -m pip install PyYAML markdown-it-py
python tools/check_collection.py
python tests/test_exports.py
```

[The export reader](test_exports.py) parses saved vector graphics independently of the drawing scripts. It verifies public penguin IDs, position and multiplicity of each symbol, correlations, slopes, line endpoints, group counts and identical plot pixels after removing the portraits. The Venus checks reconstruct all three locations, the lit side, spin and orbit directions, angular positions and durations. It checks the files and deliberately supplies wrong signs, units, IDs and scale to the renderers. To read fresh exports, set `SCIVIZ_EXAMPLES` to the directory containing rebuilt `graphical-abstract/` and `infographic/` folders.

## Research examples

```sh
F=examples/scientific-plotting
S=skills/scientific-plotting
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

During development one independent AI pass matched example requests to all 16 task descriptions. Another inspected an unfamiliar simulated SVG and CSV using the evidence review instructions and identified four planted errors. The [public exercise](../examples/comparisons/) now discloses the defects. These were formative checks, not an estimate of success on new work. Use unseen inputs and lock an answer key before the next independent trial. See [the protocol](../skills/scientific-plotting/references/independent-evaluation.md) and [earlier benchmark limitations](../examples/scientific-plotting/benchmark/).

The [reader comparison workflow](../examples/scientific-plotting/reader-study/) is provided for future human testing. No human reader study or physical print test is claimed.
