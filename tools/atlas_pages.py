"""Publish the checked atlas proofs alongside the exact inputs used in the offline kit."""

import html
import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from cases import View
from memory_atlas import memory_html

ROOT = Path(__file__).resolve().parents[1]
ATLAS = "examples/scientific-plotting/atlas"
ARCHIVE = ROOT / ATLAS / "editable-projects.zip"
WIDTHS = (89, 183)


@dataclass(frozen=True)
class Layout:
    slug: str
    group: str
    title: str
    question: str
    check: str
    alt: str
    skill: str
    terms: str

    @property
    def views(self):
        return tuple(
            View(
                f"{width} mm",
                f"{ATLAS}/proofs/{self.slug}-{width}.pdf",
                f"{self.title} at {width} mm. {self.alt}",
            )
            for width in WIDTHS
        )


LAYOUTS = (
    Layout(
        "paired",
        "Observations",
        "Paired measurements",
        "How do I show a missing member of a pair?",
        "Keep P7 visible. Seven of eight plants have both visits and contribute to the mean increase of 2.81 mm.",
        "Five plants increase, P3 decreases, P5 is unchanged and P7 has only one measurement.",
        "show-individuals",
        "slope plot repeated measures before after incomplete pairs plants",
    ),
    Layout(
        "spatial",
        "Images",
        "Calibrated image",
        "What changes when I enlarge a crop?",
        "Trace R3 from the full field to its mean intensity. The two bars have the same printed length but represent 50 µm and 25 µm.",
        "A synthetic field and a crop show six numbered regions. R3 has the highest mean intensity.",
        "integrate-evidence",
        "microscopy image scale bar roi regions pixels calibration spatial",
    ),
    Layout(
        "time",
        "Observations",
        "Development over time",
        "How do I show a skipped visit?",
        "Keep a gap for L2 on day five. From day seven to ten, L3 falls from 14 to 11 mm while the median rises.",
        "Four trajectories account for 27 of 28 scheduled leaf measurements. L2 is missing on day five.",
        "compose-figure",
        "time series longitudinal line plot trajectory growth missing data small multiples",
    ),
    Layout(
        "distribution",
        "Observations",
        "Distributions",
        "Can I see the observations behind each median?",
        "Count 20 measurements per group. The median is highest for drug A and lowest for drug B.",
        "Growth rates for control, drug A and drug B have medians of 10.33, 13.12 and 7.83 per hour.",
        "stress-test-figure",
        "boxplot box plot points raw data spread individual observations growth",
    ),
    Layout(
        "library",
        "Images",
        "Drawing library",
        "Which parts of a scientific illustration can I edit?",
        "Open library.svg and match a named group to its landmarks in art.json. All the drawings are schematic.",
        "A cell, a mitochondrial detail, plant shoots, mushrooms, receptors, genome features and tree diagrams.",
        "illustrate-science",
        "vector svg editable components schematic cartoon plant anatomy diagrams",
    ),
    Layout(
        "traits",
        "Trees & tracks",
        "Traits across taxa",
        "How do I align a trait matrix with a tree?",
        "Follow the nine tips to their rows. Only seven have a known state for F3, and three of those seven have the trait.",
        "Nine tips align with four characters and leaf span measurements. One span is missing.",
        "show-individuals",
        "phylogeny phylogenetic tree heatmap matrix phenotype character data",
    ),
    Layout(
        "quartet",
        "Trees & tracks",
        "Competing trees",
        "Do the counts survive a change in reading order?",
        "The three alternatives move from rows to columns. The same 50 trees still split into groups of 21, 15 and 14.",
        "Each tree has one mark among three alternatives. Gene 26 belongs to the group with 250 sites.",
        "compose-figure",
        "phylogeny phylogenetics phylogenomic gene quartet splits comparison",
    ),
    Layout(
        "genome",
        "Trees & tracks",
        "Genomic tracks",
        "How do I align features with two signal traces?",
        "Match block IDs between the maps. The two traces peak at different positions, and one measurement is missing.",
        "Two maps show block orientation, transcript forms and signal peaks at positions 465 and 500.",
        "compose-figure",
        "gene diagram genomic tracks synteny signal coordinates",
    ),
    Layout(
        "mechanism-integrated",
        "Models",
        "Aligned states",
        "Which condition separates two models?",
        "The capped row places the competing 10% and 80% predictions beside seven observations averaging 16.86%.",
        "Each hypothetical receptor state shares a row with the two predictions and the observed responses.",
        "integrate-evidence",
        "comparison mechanism control integrated response diagram",
    ),
    Layout(
        "mechanism-mechanism",
        "Models",
        "Mechanism first",
        "What if the drawing introduces the question?",
        "Start with the three proposed states. Follow the capped condition to the results and find the missing eighth response.",
        "The schematic states precede responses for the same three conditions. The last group has seven measurements.",
        "prototype-figure",
        "mechanism cartoon receptor model hypothesis predictions states first",
    ),
    Layout(
        "mechanism-evidence",
        "Models",
        "Measurements first",
        "Can the data lead the explanation?",
        "Start with the measured responses. The first two conditions have identical predictions across models. Only the third separates them.",
        "Observed values and predictions come before the hypothetical states. The predictions diverge by 70 percentage points.",
        "prototype-figure",
        "evidence first data first mechanism control measurement predictions",
    ),
)


def archive_name(layout, width):
    return f"projects/{layout.slug}-{width}.zip"


def publish_projects(out):
    """Split the canonical ZIP without resolving or extracting member paths."""
    (out / "projects").mkdir(exist_ok=True)
    shutil.copyfile(ARCHIVE, out / "projects/iris-atlas.zip")
    with ZipFile(ARCHIVE) as bundle:
        folders = {name.partition("/")[0] for name in bundle.namelist()}
        if folders != {f"{item.slug}-nature{w}" for item in LAYOUTS for w in WIDTHS}:
            raise ValueError("Atlas project folders differ from the published layouts")
        for item in LAYOUTS:
            for width in WIDTHS:
                prefix = f"{item.slug}-nature{width}/"
                spec = json.loads(bundle.read(prefix + "paper.json"))["figures"][0]
                slug = "-".join(filter(None, [spec["family"], spec.get("design")]))
                if slug != item.slug or spec["width_mm"] != width:
                    raise ValueError(f"Wrong layout or width in {prefix}")
                with ZipFile(out / archive_name(item, width), "w") as project:
                    for name in sorted(bundle.namelist()):
                        if name.startswith(prefix):
                            leaf = name.removeprefix(prefix)
                            if leaf in ("", ".", "..") or "/" in leaf or "\\" in leaf:
                                raise ValueError(f"Unexpected project file {leaf}")
                            project.writestr(
                                ZipInfo(leaf), bundle.read(name), compress_type=ZIP_DEFLATED
                            )


def atlas_html(img, proof, source, titles):
    groups = dict.fromkeys(layout.group for layout in LAYOUTS)
    chips = "".join(
        f'<button type="button" data-filter="{html.escape(group)}" aria-pressed="{str(group == "All").lower()}">{html.escape(group)}</button>'
        for group in ("All", *groups)
    )
    cards = []
    for i, item in enumerate(LAYOUTS, 1):
        tabs, views, downloads = [], [], []
        for width, view in zip(WIDTHS, item.views):
            key = f"{item.slug}-{width}"
            wide = width == 183
            tabs.append(
                f'<button type="button" data-view="{width}" aria-controls="{key}" aria-pressed="{str(wide).lower()}">{width} mm</button>'
            )
            downloads.append(f'<a download href="{archive_name(item, width)}">{width} mm ZIP</a>')
            preview = img(view, 1640, True)
            original = source(view.file, f"{width} mm PDF")
            views.append(f"""<figure class="view" id="{key}" {"" if wide else "hidden"}>
<a class="enlarge" href="{proof(view.file, 1640)[0]}" data-label="{item.title} · {width} mm" aria-label="Enlarge {item.title} at {width} mm">{preview}<span aria-hidden="true">⤢</span></a>
<figcaption>{original}<span>{"Schematic" if item.slug == "library" else "Simulated"} · {"Two columns" if wide else "One column"}</span></figcaption></figure>""")
        keys = f"{item.title} {item.terms} {item.question} {item.check} {item.group} {item.alt} 89 183 mm"
        cards.append(f"""<li id="{item.slug}" data-section="{html.escape(item.group)}" data-search="{html.escape(keys)}">
<article aria-labelledby="title-{item.slug}">
<div class="panel" data-panel>
<div class="paneltop"><span class="eyebrow">{i:02d} / {html.escape(item.group)}</span>
<div class="switch" role="group" aria-label="{item.title} placement" hidden>{"".join(tabs)}</div></div>
{"".join(views)}<noscript>{source(item.views[0].file, "One-column PDF")}</noscript></div>
<h2 id="title-{item.slug}"><a href="#{item.slug}">{item.title}</a></h2>
<h3>{item.question}</h3><p>{item.check}</p>
<nav class="resources" aria-label="{item.title} downloads and skill">{"".join(downloads)}<a href="{item.skill}.html">{titles[item.skill]} ↗</a></nav>
</article></li>""")
    return f"""
<div class="heading atlas-heading"><span class="eyebrow">Figure atlas &nbsp; / &nbsp; 22 editable projects</span>
<h1>Scientific figure templates</h1>
<p>Choose a research question. Compare 11 layouts at one and two columns, then download the inputs and settings for either width. Each example is simulated or schematic.</p>
<div class="resources"><a download class="primary" href="projects/iris-atlas.zip">Download all 22 projects ↓</a><a href="#memory">Try Iris Memory</a><a href="#rebuild">How to rebuild</a><a href="figure-size.html">Check print size</a></div></div>
<section aria-label="Browse editable layouts" id="layouts">
<div class="filters" hidden><div role="group" aria-label="Filter by subject">{chips}</div>
<label class="search"><span class="sr">Search the figure atlas</span><input id="search" type="search" autocomplete="off" placeholder="Search by topic or layout"></label></div>
<p id="empty" hidden>No matching layouts. <button type="button" data-reset>Clear filters</button></p>
<ul class="atlas-grid">{"".join(cards)}</ul></section>
{memory_html(img, proof, source)}
<section class="install notes" id="rebuild"><div><span class="eyebrow kicker">From proof to project</span>
<h2>How to rebuild a figure</h2></div><div>
<p>Unzip a project and open <code>START-HERE.txt</code>. It contains a prompt and the Python commands to rebuild and check the PDF. The project specifies the placement in <code>paper.json</code>. Install the <a href="./#install">Iris renderer</a> separately.</p>
<p>Read the CSV and settings together. Replace simulated data and check units, missing values and labels before adapting a figure. The drawing library includes an editable SVG and landmarks. Use a new output directory for each proof.</p>
<div class="resources">{source(ATLAS + "/README.md", "Atlas documentation")}<a href="journal-ready.html">Check the final export</a></div></div>
</section>"""
