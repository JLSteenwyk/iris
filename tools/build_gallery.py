"""Build a portable gallery with a dedicated page and exact previews for each skill."""

import csv
import html
import io
import json
import shutil
import subprocess
import sys
import tempfile
from functools import cache
from pathlib import Path
from xml.etree import ElementTree as ET

import pymupdf
from cases import CASES
from frontispiece import plate
from icon import build as build_icons
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"
REPO = "JLSteenwyk/iris"
GIT = f"https://github.com/{REPO}"
RELEASE = f"{GIT}/releases/latest"
COMMAND = f"npx skills@latest add {REPO}"
CLAUDE = f"/plugin marketplace add {REPO}\n/plugin install iris@iris"
BY_NAME = {c.slug: c for c in CASES}
SECTIONS = ("Draw", "Arrange", "Explain", "Check", "Guide")
IRIS = "examples/scientific-plotting/iris/proof/figure.svg"
USED = {}


def esc(s):
    return html.escape(str(s), quote=True)


def source(path, label):
    if path.startswith("@"):
        return f'<a href="{esc(path[1:])}">{esc(label)}</a>'
    if not (ROOT / path).is_file():
        raise ValueError(f"Missing gallery resource {path}")
    href = f"{GIT}/blob/main/{path}"
    return f'<a href="{esc(href)}" data-local="../{esc(path)}">{esc(label)}</a>'


@cache
def proof(filename, width):
    path = ROOT / filename
    if not path.is_file():
        raise ValueError(f"No proof at {filename}")
    label = path.stem
    if label in ("figure", "draft", "attenuation"):
        label = path.parent.name + "-" + label
        if path.parent.name == "proof":
            label = path.parent.parent.name + "-figure"
    name = f"images/{label}-{width}.webp"
    with pymupdf.open(path) as document:
        if document.page_count != 1:
            raise ValueError(f"Expected a single page in {filename}")
        page = document[0]
        scale = min(width / page.rect.width, 1.34 * width / page.rect.height)
        pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
        # Encode the RGB render without resampling, cropping or retouching.
        data = io.BytesIO()
        Image.frombytes("RGB", (pix.width, pix.height), pix.samples).save(
            data, "WEBP", lossless=True, method=4
        )
        blob = data.getvalue()
        if name in USED and USED[name] != filename:
            raise ValueError(f"Duplicate preview name {name}")
        USED[name] = filename
        target = OUT / name
        if not target.exists() or target.read_bytes() != blob:
            target.write_bytes(blob)
        return name, pix.width, pix.height


def img(view, width=1640, lazy=False):
    file, w, h = proof(view.file, width)
    loading = 'loading="lazy"' if lazy else 'fetchpriority="high"'
    return f'<img src="{file}" width="{w}" height="{h}" {loading} decoding="async" alt="{esc(view.alt)}">'


EMBLEM = '<img class="emblem" width="44" height="44" src="iris-logo.svg" alt=""/>'
ARROW = '<svg class="arrow" width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M2 10h15m-6.5-6.5L17 10l-6.5 6.5"/></svg>'
GITHUB = '<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 .7a11.6 11.6 0 0 0-3.67 22.6c.58.1.78-.25.78-.55v-2.17c-3.22.71-3.91-1.37-3.91-1.37-.52-1.34-1.29-1.7-1.29-1.7-1.06-.72.08-.71.08-.71 1.17.08 1.78 1.2 1.78 1.2 1.04 1.78 2.72 1.27 3.39.97.1-.75.4-1.26.74-1.55-2.58-.3-5.29-1.3-5.29-5.76 0-1.27.45-2.31 1.2-3.12-.12-.29-.52-1.48.11-3.09 0 0 .97-.31 3.19 1.19a11.1 11.1 0 0 1 5.79 0c2.21-1.5 3.18-1.19 3.18-1.19.64 1.61.23 2.8.12 3.09a4.55 4.55 0 0 1 1.19 3.12c0 4.47-2.72 5.46-5.31 5.75.42.36.79 1.08.79 2.18v3.16c0 .3.21.66.8.55A11.6 11.6 0 0 0 12 .7Z"/></svg>'


def shell(title, description, content):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{esc(description)}">
<meta name="theme-color" content="#faf9f4">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="website">
<meta property="og:image" content="https://jlsteenwyk.com/iris/images/cover.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Iris. A blue iris beside a plot of petal and sepal lengths.">
<meta name="twitter:card" content="summary_large_image">
<title>{esc(title)}</title>
<link rel="apple-touch-icon" sizes="192x192" href="icon.png">
<link rel="icon" type="image/png" sizes="192x192" href="icon.png">
<link rel="icon" type="image/svg+xml" href="emblem.svg">
<link rel="stylesheet" href="site.css">
<script src="site.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="wrap top"><a class="brand" href="index.html">{EMBLEM}Iris</a>
<nav aria-label="Main"><a class="nav-library" href="index.html#skills">Skills</a><a class="nav-study" href="index.html#study">Case study</a>
<a class="nav-source" href="{GIT}" aria-label="GitHub">{GITHUB}<span>GitHub</span></a>
<a class="nav-install" href="index.html#install">Install {ARROW}</a></nav></header>
<main id="main" class="wrap">{content}</main>
<footer class="wrap">
<div><a class="brand" href="index.html">{EMBLEM}Iris</a><p>By Jacob L. Steenwyk &nbsp;·&nbsp; AI-assisted examples</p></div>
<nav aria-label="Resources">{source("CREDITS.md", "Data & credits")}{source("tests/README.md", "Checks")}
<a href="{GIT}/releases">Releases</a>{source("LICENSE", "MIT")}</nav>
</footer>
<dialog aria-label="Enlarged proof" id="viewer">
<div class="viewerbar"><strong id="proof-title">Figure</strong><div>
<button type="button" data-size="fit">Fit</button>
<button type="button" data-size="large">Zoom in</button>
<button type="button" id="close">Close <span aria-hidden="true">×</span></button></div></div>
<div class="scroll" tabindex="0" aria-label="Zoomed proof. Use arrow keys to pan."><img id="proof-image" alt=""></div>
</dialog>
<p id="status" role="status" class="sr"></p>
</body>
</html>
"""


def copybox(code, desc, kind=""):
    return f"""<div class="copybox {kind}"><pre><code>{esc(code)}</code></pre>
<button type="button" class="copy" aria-label="Copy {esc(desc)}" hidden>Copy</button></div>"""


def install():
    return f"""<section id="install" class="install">
<div><span class="eyebrow kicker">Get started</span><h2>Install Iris</h2>
<p>Choose the skills you need or install all {len(CASES)}. For direct installs, start with <code>/iris</code> in Claude Code or <code>$iris</code> in Codex.</p>
<a class="textlink" href="{RELEASE}">Get the offline kit {ARROW}</a></div>
<div class="setup">
<h3>Skills CLI</h3>
{copybox(COMMAND, "Skills CLI command")}
<h3>Claude Code plugin</h3>
{copybox(CLAUDE, "Claude Code plugin commands")}
<p>Run the two slash commands in Claude Code. Start with <code>/iris:iris</code> or ask <code>/iris:ask-viz</code> which skill to use.</p>
<details><summary>Rebuild figures with Python or R</summary><p>Install the rendering packages separately in your project. From a checkout with Python 3.12 or later, use a fresh virtual environment and run</p>
{copybox("python -m pip install -r skills/iris/requirements.txt", "Python dependencies")}
<p>For the R starters, use <code>ggplot2</code> and <code>ggpubfigs</code>. {source("skills/iris/references/style.md", "See the setup guide")}.</p></details></div></section>"""


def card(case, i):
    slug = case.slug
    cover = case.views[{"figure-series": 0, "prototype-figure": 1}.get(slug, -1)]
    keys = f"{slug} {case.title} {case.brief} {case.tag} {case.question} {case.finding} {case.verify} {cover.alt}"
    return f"""<li data-section="{case.section}" data-search="{esc(keys)}">
<a href="{slug}.html" class="case-link"><div class="thumbnail">{img(cover, 680, True)}<span class="enter">{ARROW}</span></div>
<div class="meta"><span>{i + 1:02d} &nbsp; / &nbsp; {case.section}</span><span>{esc(case.tag)}</span></div>
<h3>{esc(case.title)}</h3><p>{esc(case.brief)}</p></a></li>"""


def panel(case, start, label, hero=False):
    tabs, frames = [], []
    for i, v in enumerate(case.views):
        selected = i == start
        tabs.append(
            f'<button type="button" aria-pressed="{str(selected).lower()}" aria-controls="view-{i}" data-view="{i}">{esc(v.label)}</button>'
        )
        ext = Path(v.file).suffix[1:].upper()
        notice = (
            '<span class="warning">Deliberate errors · Teaching example</span>'
            if "Faulty" in v.label
            else ""
        )
        _, w, h = proof(v.file, 1640)
        frame = "view wide" if w / h > 1.5 else "view"
        frames.append(f"""<figure id="view-{i}" class="{frame}" {"hidden" if not selected else ""}>
{notice}<a class="enlarge" aria-label="Enlarge {esc(v.label)}" href="{proof(v.file, 1640)[0]}" data-label="{esc(case.title + " · " + v.label)}">{img(v, 1640, not selected)}<span aria-hidden="true">⤢</span></a>
<figcaption>{source(v.file, "Original " + ext)}<span>{esc(case.tag)}</span></figcaption></figure>""")
    tickets = "".join(source(v.file, v.label) for v in case.views)
    return f"""<div class="panel {"feature" if hero else ""}" data-panel>
<div class="paneltop"><span class="eyebrow">{label}</span>
<div class="switch" role="group" aria-label="Compare versions" hidden>{"".join(tabs)}</div></div>
{"".join(frames)}<noscript><p class="resources">{tickets}</p></noscript></div>"""


def index():
    c = BY_NAME["graphical-abstract"]
    chips = "".join(
        f'<button type="button" data-filter="{s}" aria-pressed="{str(s == "All").lower()}">{s}</button>'
        for s in ("All", *SECTIONS)
    )
    cards = "".join(card(item, i) for i, item in enumerate(CASES))
    return shell(
        "Iris · The art of scientific visualization",
        "Agent skills for scientific plotting, illustration, graphical abstracts and infographics. Explore worked comparisons and trace figures to their data.",
        f"""
<section class="hero" aria-labelledby="title">
<div class="intro">
<span class="eyebrow kicker">For Codex &amp; Claude Code</span>
<h1 id="title"><span>Iris</span></h1>
<p class="tagline">The art of <em>scientific visualization.</em></p>
<p>Turn data into figures, illustrations and graphical abstracts with {len(CASES)} open-source AI skills.</p>
<div class="actions"><a class="primary" href="#skills">Explore skills {ARROW}</a><a class="textlink" href="#install">How to install {ARROW}</a></div>
</div>
<div class="botanical">
{plate()}
<div class="plate-key"><span class="eyebrow">Fig. 01</span><a href="show-individuals.html" aria-label="See the iris data and flower measurements"><i>Iris anatomy</i> {ARROW}</a></div>
<div class="plate-tools">
<button hidden class="magnify" type="button" aria-label="Magnify illustration" aria-describedby="lens-keys" title="Magnify illustration" aria-pressed="false"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.65" aria-hidden="true"><circle cx="10" cy="10" r="6.9"/><path d="M15 15l6 6M6.5 10h7M10 6.5v7"/></svg></button>
<button hidden class="replay" type="button" aria-label="Replay illustration" title="Replay illustration"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" width="18" height="18" stroke-width="1.6" aria-hidden="true"><path d="M4.5 9A8 8 0 1 1 5 16M4 3v6.5h6.5"/></svg></button>
</div>
<span id="lens-keys" class="sr">Use the arrow keys to move. Hold Shift for finer steps. Home finds the two flowers with matching lengths. Escape closes the lens.</span>
<span id="glass-help" class="glass-help" hidden>Move or tap to inspect. Home finds the ring.</span>
</div></section>
<section id="skills"><div class="catalog-title"><h2>Skill library<sup>{len(CASES)}</sup></h2>
<a class="textlink" href="ask-viz.html">Help me choose {ARROW}</a></div>
<div class="filters" hidden><div role="group" aria-label="Filter by task">{chips}</div>
<label class="search"><span class="sr">Search the skill gallery</span><svg viewBox="0 0 24 24" width="21" height="21" aria-hidden="true"><circle cx="10" cy="10" r="6.5" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M15 15 L21 21" stroke="currentColor" stroke-width="1.7"/></svg>
<input id="search" type="search" autocomplete="off" placeholder="Search skills or studies"></label></div>
<p id="empty" hidden>No matching skills. <button type="button" data-reset>Clear filters</button></p>
<ul class="catalog">{cards}</ul></section>
<section id="study" class="spotlight">
<div><span class="eyebrow kicker">Case study &nbsp; / &nbsp; Palmer penguins</span>
<h2>One dataset, <em>opposite trends.</em></h2>
<p>Longer bills look shallower when the species are pooled. Within each species, the trend reverses. Compare the three views, then trace an individual penguin across both plots.</p>
<a class="textlink" href="{c.slug}.html#trace">Explore the study {ARROW}</a></div>
{panel(c, 2, "Graphical abstract", True)}</section>
{install()}""",
    )


def record_explorer():
    """Extract public sample keys and actual rendered centers from the proof SVGs."""
    folder = ROOT / "examples/graphical-abstract"
    samples = "skills/iris/templates/bills/measurements.csv"
    with (ROOT / samples).open(encoding="utf-8", newline="") as fp:
        rows = list(csv.DictReader(fp))
    views = {}
    for name in ("pooled", "figure", "data-only"):
        svg = ET.parse(folder / f"{name}.svg").getroot()
        x, y, w, h = map(float, svg.get("viewBox").split())
        if x or y:
            raise ValueError("Check the SVG origin.")
        views[name] = {
            mark.get("id"): [round(float(mark.get("x")) / w, 8), round(float(mark.get("y")) / h, 8)]
            for mark in svg.findall(".//{*}use")
            if mark.get("id")
        }
    if views["figure"] != views["data-only"]:
        raise ValueError("Check that the paired views align before mapping the points.")
    records = []
    for row in rows:
        sp = row["species"]
        key = sp + "-" + row["sample"]
        item = {"s": sp, "id": row["sample"], "season": row["season"]}
        if "NA" not in (row["length_mm"], row["depth_mm"]):
            item.update(
                x=float(row["length_mm"]),
                y=float(row["depth_mm"]),
                pooled=views["pooled"]["All-" + key],
                both=[views["figure"]["All-" + key], views["figure"][sp + "-" + key]],
            )
        records.append(item)
    if (len(records), len(views["pooled"]), len(views["figure"])) != (344, 342, 684):
        raise ValueError("Review the sample counts in the explorer.")
    raw = json.dumps(records, separators=(",", ":")).replace("<", r"\u003c")
    return f"""
<section id="record-viewer" class="trace" hidden aria-label="Interactive record viewer">
<details>
<summary>Trace a source record</summary>
<p>Choose a sample or select a point in the detail plot. Blue crosshairs locate that record in the figure. The original files stay unchanged.</p>
<div class="trace-controls">
<label>Species<select id="species"></select></label>
<label>Sample<select id="sample"></select></label>
<div class="move"><button id="back" type="button" aria-label="Previous record">←</button>
<button id="forward" type="button" aria-label="Next record">→</button></div></div>
<div class="shortcuts"><span>Try</span><button type="button" data-example="Gentoo-22">A tie</button><button type="button" data-example="Gentoo-53">A near neighbor</button><button type="button" data-example="Adelie-4">Missing</button></div>
<div class="record-body"><div class="readout" role="status" aria-atomic="true">
<strong id="sample-name"></strong><p id="sample-values"></p><p id="sample-note"></p></div>
<div id="lens"></div></div>
<div class="ledger">{source(samples, "All 344 records")}<span>Gorman &amp; Palmer Station LTER · CC0</span></div>
</details>
</section><script type="application/json" id="measurements">{raw}</script>
<script src="records.js" defer></script>"""


def worked_panel(case):
    view = panel(case, len(case.views) - 1, "Compare")
    if case.slug == "graphical-abstract":
        return f'<div id="trace" class="with-trace">{view}{record_explorer()}</div>'
    return view


def detail(case, i):
    prev, nxt = CASES[i - 1], CASES[(i + 1) % len(CASES)]
    resources = "".join(source(path, label) for label, path in case.resources)
    code = f"Use ${case.slug} with my files. {case.prompt}"
    raw = "skills/" + case.slug + "/SKILL.md"
    links = (
        '<a href="#trace" id="trace-link" hidden>Trace a record</a>'
        if case.slug == "graphical-abstract"
        else ""
    )
    return shell(
        case.title + " · Iris",
        case.brief,
        f"""
<nav class="neighbors" aria-label="Skill pages"><a href="index.html#skills">← All skills</a>
<span>{i + 1:02d} / {len(CASES)}</span><div><a href="{prev.slug}.html" aria-label="Previous skill, {esc(prev.title)}">Previous</a>
<a href="{nxt.slug}.html" aria-label="Next skill, {esc(nxt.title)}">Next →</a></div></nav>
<div class="heading"><span class="eyebrow">{case.section} &nbsp; / &nbsp; {case.slug}</span>
<h1>{esc(case.title)}</h1><p>{esc(case.brief)}</p></div>
<section class="study" aria-label="Worked example">
{worked_panel(case)}
<div class="reason"><span class="eyebrow">{esc(case.tag)}</span>
<h2>{esc(case.question)}</h2><p>{esc(case.finding)}</p>
<h3>Check it yourself</h3><p>{esc(case.verify)}</p>
<div class="resources">{links}{resources}</div></div></section>
<section class="try"><div><span class="eyebrow">In your project</span><h2>Try this prompt</h2>
<p>Supply the relevant files or use the linked study. Replace example terms and assumptions with your own.</p></div>
<div class="prompt"><div class="switch" role="group" aria-label="Prompt format" hidden>
<button data-mode="codex" type="button" aria-pressed="true">Codex</button><button type="button" data-mode="claude" aria-pressed="false">Claude Code</button><button type="button" data-mode="plugin" aria-pressed="false">Claude plugin</button><button type="button" data-mode="plain" aria-pressed="false">Plain text</button></div>
<div data-skill="{case.slug}" data-command="{esc(case.prompt)}">{copybox(code, "example prompt", "wide")}</div>
<div class="resources">{source(raw, "Read SKILL.md")}<a href="index.html#install">Installation</a></div></div></section>
<nav class="following" aria-label="Continue"><a class="textlink" href="{prev.slug}.html">← {esc(prev.title)}</a><a class="textlink" href="{nxt.slug}.html">{esc(nxt.title)} →</a></nav>""",
    )


def main():
    if set(BY_NAME) != {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}:
        raise SystemExit("Missing or extra gallery entry.")
    (OUT / "images").mkdir(parents=True, exist_ok=True)
    (OUT / ".nojekyll").touch()
    build_icons()
    study = ROOT / "examples/colorblind-friendly"
    with tempfile.TemporaryDirectory() as temp:
        proof = Path(temp) / "vision"
        subprocess.run(
            [
                sys.executable, ROOT / "skills/colorblind-friendly/scripts/figure_proof.py",
                study / "color-only.pdf", "--after", study / "with-cues.pdf",
                "--width-mm", "125", "--dpi", "240", "--out", proof,
                "--task", "Which two plants meet at 14 mm on day seven? Follow each to day twelve, then check your answer in grayscale.",
            ],
            check=True,
        )
        shutil.copytree(proof, OUT / "vision", dirs_exist_ok=True)
    shutil.copyfile(ROOT / IRIS, OUT / "iris.svg")
    shutil.copyfile(ROOT / "examples/scientific-plotting/iris/joint/index.html", OUT / "joint.html")
    (OUT / "index.html").write_text(index(), encoding="utf-8")
    for i, c in enumerate(CASES):
        (OUT / f"{c.slug}.html").write_text(detail(c, i), encoding="utf-8")
    print(f"{len(CASES)} cases and {len(USED)} previews written to docs/.")


if __name__ == "__main__":
    main()
