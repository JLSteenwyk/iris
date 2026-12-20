# Contributing

Start with a reading task and one failure a reader could encounter. If a current skill already covers that task, add a better example, a check, or a reference to it. Introduce a new skill when the input, the action or the expected deliverable meaningfully differs.

## A useful contribution

1. Write a realistic request. Describe available files, audience, constraints and what would make the result wrong. Keep projects self-contained. Use public, licensed observations or explicitly simulated examples. Remove private metadata, IDs, machine paths and unpublished studies.
2. Make an original drawing or a plot with readable labels. Keep measured shapes, illustrative features and hypothetical states distinct. Use a named palette and a second visual cue. Preserve editable files, source data or retrieval instructions, a build command and a proof at the actual target size.
3. Explain one reading path through the figure. Include an exception, denominator or value that a reviewer can verify. Check it independently from the export. Add a test that fails if that particular feature drifts. Record the limits of the check.
4. For a new skill, add `skills/<name>/SKILL.md` with a matching name and trigger description, plus `agents/openai.yaml`. Make the instructions useful if installed separately. Put shared rendering or validation tools in `iris`, with a clear fallback when it is absent.
5. Add the corresponding entry to [the gallery cases](tools/cases.py). Use at least two views, a precise prompt, a reading test and working source links. Label simulated and intentionally flawed examples. Add a page title, description, practical question, answer and two related skills in [methods.py](tools/methods.py). Link original data sources for examples based on real observations. Add one task row to the main README and a routing entry to [ask-viz](skills/ask-viz/SKILL.md). Update the credits and any counts affected by the change.

The standalone `colorblind-friendly` skill and the Iris plotting templates share the same color measurements. When changing `skills/colorblind-friendly/scripts/color_metrics.py`, copy it to `skills/iris/templates/plates/color_metrics.py`. The collection check detects differences. Keep palette advice in the specialist.

## Gallery discovery

Use the [Iris discovery skill](tools/maintainer/iris-discovery/SKILL.md) for gallery reviews. It is maintained outside the 17 research skills. After a rename, check links from a sibling checkout with `python tools/maintainer/iris-discovery/scripts/check_release.py --science-skills ../science-skills`. The optional `--live` check compares the deployed site with the local release.

Give each skill an example link ending in `#example`. For each new view, add an entry to [the captions](tools/captions.py) keyed by slug and view label. State a finding readers can verify in the proof. Keep the alt text focused on what the picture shows.

The [atlas builder](tools/atlas_pages.py) splits the checked editable archive into individual downloads. To refresh the source material, follow the [atlas instructions](examples/scientific-plotting/atlas/README.md) and compare the new proofs against the archive before replacing them. Both widths use a single layout entry. Update [print tools](tools/print_tools.py) together with the calculator and simulator tests in `tests/gallery.cjs`.

## Rebuild and review

Use Python 3.12 or later. Run from the repository root with a fresh virtual environment active.

```sh
python -m pip install -r skills/iris/requirements.txt
python -m pip install PyYAML markdown-it-py
python tools/build_gallery.py
python tools/check_collection.py
python tests/test_exports.py
python tests/test_joint.py
```

The site consists of local HTML, CSS, JavaScript and images under `docs/`. Change content in `tools/cases.py` or `tools/build_gallery.py`, edit `docs/site.css` and `docs/site.js` directly, and commit the rebuilt pages. Open `docs/index.html` with a narrow viewport and a desktop viewport. Try a filter, a keyboard-only comparison, zoom and a copied prompt. Check grayscale, source links, licensing and the [tests related to your change](tests/README.md).

[Discovery metadata](tools/discovery.py), the image sitemap and the plain text index are generated from the same pages. After changing a title, featured proof or cover, run `node tools/cover.cjs` with the [browser dependencies](tests/README.md#gallery-in-a-browser) to refresh the 1200 × 630 sharing images. Run `python tests/test_discovery.py` after rebuilding and include the generated files with the sources. The hosted gallery lives under `https://jlsteenwyk.com/iris/`. Keep the standalone examples usable offline.

The [iris](brand/) identifies the collection. Keep the logo on the interface and packaging, separate from scientific figures. For new skills, copy the two `icon_` paths and `brand_color` from [ask-viz](skills/ask-viz/agents/openai.yaml). Running `python tools/build_gallery.py` refreshes each skill's local assets from the two drawings. Run `node tools/cover.cjs` after a logo change.

The [opening illustration](tools/frontispiece.py) is generated as part of the gallery. The iris outline and dial are schematic. The inset comes from the project CSV. Preserve the position of every measurement, including ties. After changing the opening plate or its typography, run `node tools/cover.cjs` with the [browser test dependencies](tests/README.md#gallery-in-a-browser) and inspect `docs/images/cover.png` at 1200 × 630. The SVG, scripts, fonts and cover are served locally.

For a plugin change, run `claude plugin validate . --profile directory` and test an installation in a disposable project. To prepare a release, match the version in `CITATION.cff` and `.claude-plugin/plugin.json`. Build the [offline kit](examples/scientific-plotting/atlas/#build-the-offline-starter-kit) from a clean commit. Build the smaller download with `python tools/package_skills.py skills-only.zip` from the same commit. The compact archive keeps all skills and plugin metadata and links examples in its credits to that exact revision. Reopen the extracted full kit without a network connection and test both installations before distribution.
