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
from types import SimpleNamespace
from xml.etree import ElementTree as ET

import cns_gallery
from memory_atlas import memory_feature, memory_page
import pymupdf
from atlas_pages import atlas_html, publish_projects
from captions import CAPTIONS
from cases import CASES
from discovery import (
    ATLAS_PAGE,
    AUTHOR,
    CNS,
    GIT,
    HOME,
    MEMORY,
    PLUGIN,
    SIZE_PAGE,
    SKILLS,
    STUDY_PAGES,
    TUTORIAL,
    head,
    indexes,
    publish_viewer,
)
from agent_targets import CLI, COUNT, DISCOVERY, TARGETS
from frontispiece import plate
from icon import build as build_icons
from methods import METHODS, SOURCES
from PIL import Image
from print_tools import calculator, simulator
from studies import publish_files, related, studies_section, study_html
from viewer_pages import IRIS_CSV

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"
REPO = GIT.removeprefix("https://github.com/")
RELEASE = f"{GIT}/releases/latest"
COMMAND = f"npx skills@latest add {REPO}"
INSTALL = f"npx skills@{CLI} add {REPO} -p --copy"
CLAUDE = f"/plugin marketplace add {REPO}\n/plugin install iris@iris"
BY_NAME = {c.slug: c for c in CASES}
SECTIONS = ("Draw", "Arrange", "Explain", "Check", "Guide")
IRIS = "examples/scientific-plotting/iris/proof/figure.svg"
USED = {}


def esc(s):
    return html.escape(str(s), quote=True)


def source(path, label):
    if path.startswith("@"):
        offline = ' data-local="vision/index.html"' if path == "@vision/" else ""
        return f'<a href="{esc(path[1:])}"{offline}>{esc(label)}</a>'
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


def shell(page, content):
    memory = (
        '<link rel="stylesheet" href="memory.css"><script defer src="memory.js"></script>'
        if page == ATLAS_PAGE
        else ""
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="preload" href="fonts/newsreader.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/dm-sans.woff2" as="font" type="font/woff2" crossorigin>
<meta name="theme-color" content="#faf9f4">
{head(page, proof)}
<link rel="apple-touch-icon" sizes="192x192" href="icon.png">
<link rel="icon" type="image/png" sizes="192x192" href="icon.png">
<link rel="icon" type="image/svg+xml" href="emblem.svg">
<link rel="stylesheet" href="site.css">
<script src="site.js" defer></script>{memory}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="wrap top"><a class="brand" href="./">{EMBLEM}Iris</a>
<nav aria-label="Main"><a class="nav-library" href="./#skills">Skills</a><a href="./#studies">Studies</a><a href="atlas.html">Atlas</a><a class="nav-study" href="figure-size.html">Print tools</a>
<a class="nav-source" href="{GIT}" aria-label="GitHub">{GITHUB}<span>GitHub</span></a>
<a class="nav-install" href="./#install">Install {ARROW}</a></nav></header>
<main id="main" class="wrap">{content}</main>
<footer class="wrap">
<div><a class="brand" href="./">{EMBLEM}Iris</a><p>By <a id="author" href="https://jlsteenwyk.com/">{esc(AUTHOR)}</a> &nbsp;·&nbsp; AI-assisted examples</p></div>
<nav aria-label="Resources"><a href="figure-size.html">Print tools</a><a href="colorblind-friendly.html#simulator">Color vision</a><a href="python-r.html">Python &amp; R</a><a href="./#cite">Cite Iris</a>{source("CREDITS.md", "Data & credits")}{source("tests/README.md", "Checks")}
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
    # Keep command flags together across line breaks without changing the clipboard text.
    snippet = (
        " ".join(f"<span>{esc(part)}</span>" for part in code)
        if isinstance(code, tuple)
        else esc(code)
    )
    return f"""<div class="copybox {kind}"><pre><code>{snippet}</code></pre>
<button type="button" class="copy" aria-label="Copy {esc(desc)}" hidden>Copy</button></div>"""


def install():
    options = "".join(
        f'<option value="{key}" data-folder="{path}" data-discovery="{int(key in DISCOVERY)}"'
        f'{" selected" if key == "opencode" else ""}>{esc(name)}</option>'
        for name, key, path in TARGETS
    )
    return f"""<section id="install" class="install">
<div><span class="eyebrow kicker">Get started</span><h2>Install Iris</h2>
<p>Choose your assistant for a project install. Run the command from your project folder and open a fresh session.</p>
<p>The Skills CLI installed all {len(CASES)} skills for {COUNT} named clients plus Universal. We also verified that Claude Code, Codex and OpenCode discover Iris.</p>
<p>Use a mode that supports Agent Skills. Rendering requires shell access and dependencies. Iris Memory needs persistent local storage.</p>
<p>{source("tests/README.md", "How we tested compatibility")}</p>
<a class="textlink" href="{GIT}/archive/refs/heads/main.zip">Download current source (ZIP) {ARROW}</a></div>
<div class="setup">
<div id="agents"><div id="opencode">
<h3><label for="client">Choose your assistant</label></h3>
<select id="client" data-install="{INSTALL}" disabled>{options}</select>
<p id="client-check" aria-live="polite">OpenCode · Install and discovery verified</p>
{copybox((INSTALL, "-a opencode", "--skill '*' -y"), "project install command")}
<p>Project folder &nbsp;<code id="client-path">.agents/skills/</code></p>
<p>Start with <span id="client-prompt">“Use the iris skill”</span> or <a href="iris.html#opencode-prompt">copy a plotting prompt</a>.</p>
<noscript>For other clients, use the interactive CLI below or see the {source("README.md", "client directory")}.</noscript>
</div></div>
<h3>Choose individual skills</h3>
{copybox(COMMAND, "Skills CLI command")}
<h3>Claude Code plugin</h3>
{copybox(CLAUDE, "Claude Code plugin commands")}
<p>Run the two slash commands in Claude Code. Start with <code>/iris:iris</code> or ask <code>/iris:ask-viz</code> which skill to use.</p>
<details><summary>Rebuild figures with Python or R</summary><p>Install the rendering packages separately in your project. From a checkout with Python 3.12 or later, use a fresh virtual environment and run</p>
{copybox("python -m pip install -r skills/iris/requirements.txt", "Python dependencies")}
<p>For the selected project install, use this command in your virtual environment.</p>
{copybox("python -m pip install -r .agents/skills/iris/requirements.txt", "project Python dependencies", "client-pip")}
<p>For the R starters, use <code>ggplot2</code> and <code>ggpubfigs</code>. {source("skills/iris/references/style.md", "See the setup guide")}.</p></details></div></section>"""


def getting_started():
    return f"""<section class="install notes" id="about">
<div><span class="eyebrow kicker">Field notes</span><h2>Using Iris</h2>
<p>Iris works with the open Agent Skills format. <a href="#agents">Find your client</a>, including Cursor, GitHub Copilot, Gemini CLI, Claude Code, Codex, OpenCode, Antigravity, Cline, Posit Assistant, Windsurf and Zed. Each skill gives your assistant instructions for a specific part of making or reviewing a scientific figure.</p>
<a href="python-r.html" class="textlink">Build a first figure in Python or R {ARROW}</a></div>
<div>
<h3 id="inputs">What should I give the assistant?</h3>
<p>Start with your table, the units, a record ID and the question the reader should be able to answer. For paired data, include the pairing key. See how <a href="iris.html#example">one maize seedling pair changes the story</a> or <a href="ask-viz.html">choose a skill for your task</a>.</p>
<h3 id="published">Can Iris replot a published figure?</h3>
<p>Yes. Give the <a href="iris.html">Iris plotting skill</a> the original panel and source data. Its CNS workflow covers <a href="cns.html#cell">published rates in Cell</a>, <a href="cns.html#nature">individual weights in Nature</a> and <a href="cns.html#science">grouped counts in Science</a>. <a href="cns.html#replot">See how to check a redraw</a>.</p>
<h3 id="offline">Can I use Iris without an AI assistant?</h3>
<p>Yes. Download the <a href="{GIT}/archive/refs/heads/main.zip">current source ZIP</a> for the CNS examples. Extract it and open <code>docs/index.html</code>. The <a href="{RELEASE}">full release kit</a> includes the offline gallery and Iris Memory demo. The {source("LICENSE", "MIT license")} covers the original code and skill instructions. The {source("CREDITS.md", "datasets have their own terms")}.</p>
<h3 id="cite">How do I cite Iris?</h3>
<p>{esc(AUTHOR)}. <i>Iris</i>, version {esc(PLUGIN["version"])}. <a href="{GIT}">GitHub</a>. For work from the main branch, record the commit. Cite the dataset and plotting libraries separately.</p>
<div class="resources">{source("CITATION.cff", "Citation file")}{source("skills/iris/references.bib", "Software references")}<a href="llms.txt">Plain text index</a><a href="sitemap.xml">Sitemap</a></div>
</div></section>"""


def method(slug):
    item = METHODS[slug]
    links = "".join(
        f'<a href="{name}.html">{esc(BY_NAME[name].title)}</a>' for name in item.related
    )
    if slug == "iris":
        links += '<a href="python-r.html">Python and R tutorial</a>'
    other = {
        "show-individuals": ("atlas.html#paired", "Paired data template"),
        "compose-figure": ("atlas.html#time", "Time series template"),
        "integrate-evidence": ("atlas.html#spatial", "Calibrated image template"),
        "illustrate-science": ("atlas.html#library", "Editable drawing library"),
        "prototype-figure": ("atlas.html#mechanism-integrated", "Compare three model layouts"),
        "learn-figure-style": ("atlas.html#memory", "Try Iris Memory on real data"),
        "stress-test-figure": ("atlas.html#distribution", "Distribution template"),
        "journal-ready": ("figure-size.html", "Calculate print size"),
        "improve-figure": ("figure-size.html#resolution", "Check raster resolution"),
        "colorblind-friendly": ("#simulator", "Try your own image"),
        "iris": ("atlas.html", "All editable projects"),
    }
    if slug == "iris":
        links += '<a href="flowers.html">Compare 150 paired measurements</a>'
    if slug == "verify-evidence":
        links += '<a href="cns.html#science">Check the neuron pair counts</a>'
    if slug == "show-individuals":
        links += '<a href="cns.html#nature">See all 180 fly weights</a>'
    if slug in other:
        url, label = other[slug]
        links += f'<a href="{url}">{label}</a>'
    return f"""<section class="install notes" id="method">
<div><span class="eyebrow kicker">Method</span><h2>{esc(item.question)}</h2></div>
<div><p>{esc(item.answer)}</p><nav class="resources" aria-label="Related skills">{links}</nav></div>
</section>"""


def tutorial():
    example = SimpleNamespace(slug="python-r", title="Coating and wear", tag="Simulated · 30 specimens", views=TUTORIAL.views)
    py = "skills/iris/templates/rows_template.py"
    r = "skills/iris/templates/rows_template.R"
    python_cmd = f"python -m pip install -r skills/iris/requirements.txt\nmkdir wear-python && (cd wear-python && python ../{py})"
    r_cmd = f"mkdir wear-r && (cd wear-r && Rscript ../{r})"
    return shell(TUTORIAL, f"""
<nav class="neighbors" aria-label="Tutorial"><a href="./#skills">← All skills</a>
<a href="iris.html">Scientific plotting →</a></nav>
<div class="heading"><span class="eyebrow">Tutorial &nbsp; / &nbsp; Matplotlib and ggplot2</span>
<h1>Scientific figures in Python and R</h1>
<p>Build the same illustrated bar chart in either language. The sketches identify the groups. The bars show how often a specimen had visible wear.</p></div>
<section class="study" id="example" aria-label="Compare plotting libraries">
{panel(example, 1, "Compare")}
<div class="reason"><span class="eyebrow">Reading the chart</span>
<h2>Why keep the counts beside the bars?</h2>
<p>The two groups differ in size. Among specimens with a continuous coating, 2 of 18 show wear (11%). For a broken coating, 7 of 12 show wear (58%). Both scripts divide the count by the total for that row.</p>
<h3>What does the drawing tell us?</h3>
<p>The gap marks a broken coating. Its width is schematic. These simulated counts illustrate a comparison and cannot establish that a break caused wear.</p>
<div class="resources">{source(py, "Python source")}{source(r, "R source")}</div></div></section>
<section class="install notes" id="rebuild">
<div><span class="eyebrow kicker">Reproduce the chart</span><h2>Choose a language</h2>
<p>Start in the root of the <a href="{GIT}">Iris repository</a> or extracted <a href="{RELEASE}">offline kit</a>. Run one set of shell commands in a Unix terminal. Each creates a new folder for <code>rows.pdf</code> and <code>rows.png</code>.</p></div>
<div><h3 id="python">Python with Matplotlib</h3>
<p>Activate a fresh Python 3.12 or newer virtual environment. The script positions the sketches in the left margin and shares each bar’s vertical coordinate.</p>
{copybox(python_cmd, "Python example")}
<h3 id="r">R with ggplot2</h3>
<p>Install <code>ggplot2</code> and <code>ggpubfigs</code> using the {source("skills/iris/references/style.md", "package setup guide")}. The script matches each sketch to the bar by coating name.</p>
{copybox(r_cmd, "R example")}</div></section>
<section class="install notes" id="check"><div><span class="eyebrow kicker">Check the result</span><h2>Try a change</h2></div>
<div><p>In a working copy of the script, change the worn count for the broken group from 7 to 6. Keep the total at 12 and run it in a new folder. Only the broken bar should change length. It should end at 50% and read <code>6/12 (50%)</code>.</p>
<nav class="resources" aria-label="Next steps"><a href="integrate-evidence.html">Align diagrams with evidence</a><a href="verify-evidence.html">Check denominators</a><a href="journal-ready.html">Inspect the PDF</a></nav></div></section>""")


def card(case, i):
    slug = case.slug
    cover = case.views[{"figure-series": 0, "prototype-figure": 1}.get(slug, -1)]
    keys = f"{METHODS[slug].question} {METHODS[slug].title} {slug} {case.title} {case.brief} {case.tag} {case.question} {case.finding} {case.verify} {cover.alt}"
    if slug == "iris":
        keys += " CNS Cell Nature Science published panel replot PowerPoint"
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
<figcaption><span class="takeaway">{esc(CAPTIONS[case.slug][v.label])}</span>
<span class="proof-links">{source(v.file, "Original " + ext)}<span>{esc(case.tag)}</span></span></figcaption></figure>""")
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
        HOME,
        f"""
<section class="hero" aria-labelledby="title">
<div class="intro">
<span class="eyebrow kicker">{len(CASES)} skills · {COUNT} AI clients</span>
<h1 id="title"><span>Iris</span></h1>
<p class="tagline">The art of <em>scientific visualization.</em></p>
<p>Plot and illustrate data with Claude Code, Codex, Cursor, Copilot, Gemini CLI, OpenCode and <a href="#agents">more</a>. Save your preferences with <a href="memory.html">Iris Memory</a>.</p>
<div class="actions"><a class="primary" href="#skills">Explore skills {ARROW}</a><a class="textlink" href="#install">How to install {ARROW}</a></div>
<a class="install-count" href="https://skills.sh/jlsteenwyk/iris" title="Counts individual skill installs. One person can install multiple skills."><span>View skill installs</span> on skills.sh {ARROW}</a>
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
{memory_feature()}
{cns_gallery.teaser(img, proof, ARROW)}
{studies_section(STUDY_PAGES, img)}
<section id="skills"><div class="catalog-title"><h2>Skill library<sup>{len(CASES)}</sup></h2>
<a class="textlink" href="ask-viz.html">Help me choose {ARROW}</a></div>
<div class="filters" hidden><div role="group" aria-label="Filter by task">{chips}</div>
<label class="search"><span class="sr">Search the skill gallery</span><svg viewBox="0 0 24 24" width="21" height="21" aria-hidden="true"><circle cx="10" cy="10" r="6.5" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M15 15 L21 21" stroke="currentColor" stroke-width="1.7"/></svg>
<input id="search" type="search" autocomplete="off" placeholder="Search skills or studies"></label></div>
<p id="empty" hidden>No matching skills. <button type="button" data-reset>Clear filters</button></p>
<ul class="catalog">{cards}</ul></section>
<section id="workbench" class="install notes">
<div><span class="eyebrow kicker">Templates and tools</span><h2>From data to print</h2>
<p>Start with a working project or check your own artwork in the browser.</p></div>
<nav class="workbench" aria-label="Figure tools">
<a href="atlas.html">Scientific figure templates {ARROW}<small>Search 22 editable projects and compare column widths.</small></a>
<a href="figure-size.html">Figure size calculator {ARROW}<small>Check label size and image resolution at print width.</small></a>
<a href="colorblind-friendly.html#simulator">Color vision simulator {ARROW}<small>Try your image in grayscale and three color vision simulations.</small></a>
</nav></section>
<section id="study" class="spotlight">
<div><span class="eyebrow kicker">Case study &nbsp; / &nbsp; Palmer penguins</span>
<h2>One dataset, <em>opposite trends.</em></h2>
<p>Longer bills look shallower when the species are pooled. Within each species, the trend reverses. Compare the three views, then trace an individual penguin across both plots.</p>
<a class="textlink" href="{c.slug}.html#trace">Explore the study {ARROW}</a></div>
{panel(c, 2, "Graphical abstract", True)}</section>
{install()}
{getting_started()}""",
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
    if case.slug in {"iris", "compose-figure", "journal-ready"}:
        resources = '<a href="cns.html">Compare Cell, Nature and Science panels</a>' + resources
    citations = " · ".join(
        f'<a href="{esc(url)}">{esc(name)}</a>' for name, url in SOURCES.get(case.slug, ())
    )
    if citations:
        citations = f'<p class="citations">Data from {citations}</p>'
    code = f"Use the {case.slug} skill with my files. {case.prompt}"
    raw = "skills/" + case.slug + "/SKILL.md"
    links = (
        '<a href="#trace" id="trace-link" hidden>Trace a record</a>'
        if case.slug == "graphical-abstract"
        else ""
    )
    return shell(
        SKILLS[case.slug],
        f"""
<nav class="neighbors" aria-label="Skill pages"><a href="./#skills">← All skills</a>
<span>{i + 1:02d} / {len(CASES)}</span><div><a href="{prev.slug}.html" aria-label="Previous skill, {esc(prev.title)}">Previous</a>
<a href="{nxt.slug}.html" aria-label="Next skill, {esc(nxt.title)}">Next →</a></div></nav>
<div class="heading"><span class="eyebrow">{case.section} &nbsp; / &nbsp; {case.slug}</span>
<h1>{esc(case.title)}</h1><p>{esc(case.brief)}</p></div>
<section class="study" id="example" aria-label="Worked example">
{worked_panel(case)}
<div class="reason"><span class="eyebrow">{esc(case.tag)}</span>
<h2>{esc(case.question)}</h2><p>{esc(case.finding)}</p>
<h3>Check it yourself</h3><p>{esc(case.verify)}</p>
<div class="resources">{links}{resources}{related(case.slug)}</div>{citations}</div></section>
{method(case.slug)}
{simulator() if case.slug == "colorblind-friendly" else ""}
<section class="try" id="prompt"><div><span class="eyebrow">In your project</span><h2>Try this prompt</h2>
<p>For Cursor, Copilot, Gemini CLI and <a href="./#agents">other clients</a>, ask for the skill by name. Supply the relevant files or use the linked study. Replace example terms and assumptions with your own.</p></div>
<div class="prompt" id="opencode-prompt"><div class="switch" role="group" aria-label="Prompt format" hidden>
<button data-mode="codex" type="button" aria-pressed="true">Codex</button>
<button type="button" id="claude-prompt" data-mode="claude" aria-pressed="false">Claude Code</button>
<button type="button" data-mode="opencode" aria-pressed="false">OpenCode &amp; others</button>
<button type="button" data-mode="plugin" aria-pressed="false">Claude plugin</button>
<button type="button" data-mode="plain" aria-pressed="false">Plain text</button></div>
<div data-skill="{case.slug}" data-command="{esc(case.prompt)}">{copybox(code, "example prompt", "wide")}</div>
<div class="resources">{source(raw, "Read SKILL.md")}<a href="./#install">Installation</a></div></div></section>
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
        review_dir = Path(temp) / "vision"
        subprocess.run(
            [
                sys.executable, ROOT / "skills/colorblind-friendly/scripts/figure_proof.py",
                study / "color-only.pdf", "--after", study / "with-cues.pdf",
                "--width-mm", "125", "--dpi", "240", "--out", review_dir,
                "--task", "Which two plants meet at 14 mm on day seven? Follow each to day twelve, then check your answer in grayscale.",
            ],
            check=True,
        )
        shutil.copytree(review_dir, OUT / "vision", dirs_exist_ok=True)
    shutil.copyfile(ROOT / IRIS, OUT / "iris.svg")
    cns_gallery.publish(OUT)
    comparisons = cns_gallery.gallery(img, proof, source, copybox, ARROW)
    (OUT / CNS.path).write_text(shell(CNS, comparisons), encoding="utf-8")
    publish_projects(OUT)
    publish_files(OUT)
    for slug, page in STUDY_PAGES.items():
        content = study_html(slug, page, img, source, BY_NAME)
        (OUT / page.path).write_text(shell(page, content), encoding="utf-8")
    titles = {c.slug: c.title for c in CASES}
    (OUT / ATLAS_PAGE.path).write_text(
        shell(ATLAS_PAGE, atlas_html(img, proof, source, titles)), encoding="utf-8"
    )
    (OUT / SIZE_PAGE.path).write_text(
        shell(SIZE_PAGE, calculator(img, source, BY_NAME["journal-ready"])), encoding="utf-8"
    )
    (OUT / MEMORY.path).write_text(
        shell(MEMORY, memory_page(copybox, source, MEMORY.views[0], img)), encoding="utf-8"
    )
    (OUT / TUTORIAL.path).write_text(tutorial(), encoding="utf-8")
    (OUT / "index.html").write_text(index(), encoding="utf-8")
    for i, c in enumerate(CASES):
        (OUT / f"{c.slug}.html").write_text(detail(c, i), encoding="utf-8")
    # The interactive readers also need narrow, script-free print views.
    proof("examples/cns/flowers-89.pdf", 1640)
    proof("examples/scientific-plotting/iris/joint/89/figure.pdf", 1640)
    joint = ROOT / "examples/scientific-plotting/iris/joint/index.html"
    vision = OUT / "vision/index.html"
    for url, original, output in (("joint.html", joint, OUT / "joint.html"), ("vision/", vision, vision)):
        output.write_text(publish_viewer(url, original.read_text(encoding="utf-8")), encoding="utf-8")
    viewer = (ROOT / "examples/cns/flowers.html").read_text(encoding="utf-8")
    (OUT / "flowers.html").write_text(publish_viewer("flowers.html", viewer), encoding="utf-8")
    shutil.copyfile(IRIS_CSV, OUT / "iris.csv")
    indexes(OUT, proof)
    print(f"{len(CASES)} cases and {len(USED)} previews written to docs/.")


if __name__ == "__main__":
    main()
