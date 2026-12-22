"""Attributed panel comparisons, built from the same files as the offline examples."""

import html
import shutil
from dataclasses import dataclass
from pathlib import Path

from cases import View
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BASE = Path("examples/cns/papers")
LICENSE = "https://creativecommons.org/licenses/by/4.0/"
PMC = "https://pmc-oa-opendata.s3.amazonaws.com/"


@dataclass(frozen=True)
class Comparison:
    slug: str
    authors: str
    panel: str
    doi: str
    original: str
    question: str
    insight: str
    method: str
    data: str
    source: str
    width: int

    @property
    def citation(self):
        return (
            f"{self.authors}, {self.slug.title()}, {self.panel}",
            "https://doi.org/" + self.doi,
        )

    @property
    def view(self):
        prefix = BASE / "proof" / self.slug
        alt = (ROOT / prefix / "figure.alt.txt").read_text(encoding="utf-8").strip()
        return View(self.slug.title(), (prefix / "figure.pdf").as_posix(), alt)


PAPERS = (
    Comparison(
        "cell",
        "Hansen et al. (2026)",
        "Fig. 3C",
        "10.1016/j.cell.2026.06.016",
        "Grouped bars show insertion and deletion errors per megabase in five assemblies from 2020 to 2024.",
        "Which assembly reverses the pattern?",
        "Four genome assemblies have higher insertion than deletion error rates. ONT/LC24 flips the order, with 2.4 insertion and 3.5 deletion errors per megabase.",
        "Iris joins the two rates for each assembly on one scale. Look for the row where the triangle falls to the right of the circle. The ten values come from the printed bar labels, rounded to one decimal place.",
        "10 published rates",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC13456413/#F3",
        85,
    ),
    Comparison(
        "nature",
        "Kosakamoto et al. (2026)",
        "Fig. 1d,e",
        "10.1038/s41586-026-11031-3",
        "Bars and dots for female and male flies at three yeast concentrations. The vertical scales reach 2,000 and 1,000 micrograms respectively.",
        "How much lighter were the flies?",
        "Between 8% and 1% larval yeast, mean adult weight fell by 374.5 µg in females and 120.5 µg in males. The original panels use different scales for the two sexes.",
        "Iris puts all 180 flies on one weight scale. Dots move vertically to separate ties. Each row shows 30 day-one adults, the recalculated mean and its standard error. P values are the authors’ Dunnett comparisons against 8% yeast.",
        "180 fly weights",
        PMC + "PMC13645648.1/41586_2026_11031_MOESM10_ESM.xlsx",
        89,
    ),
    Comparison(
        "science",
        "Cook et al. (2025)",
        "Fig. 6D",
        "10.1126/science.adx2143",
        "Stacked bars count adjacent neuron pairs across one to eleven datasets, with species-specific segments at two and nine.",
        "How many neuron pairs recur in all 11 datasets?",
        "Of 2,219 neuron pairs, 786 were adjacent in all 11 datasets. Two smaller groups stand out. The authors classified 34 pairs as specific to <i>P. pacificus</i> and 109 to <i>C. elegans</i>.",
        "Iris counts the nonzero entries in each row of Data S7 and keeps the authors’ categories. Read each species-specific count beside its total. “Variable” counts pairs without a specificity assignment. Adjacency alone does not establish a synapse.",
        "2,219 neuron pairs",
        PMC + "PMC12330220.1/NIHMS2101571-supplement-Data_S7.csv",
        121,
    ),
)
FLOWER = View(
    "Paired measurements",
    "examples/cns/flowers.pdf",
    "A measured iris, paired length plots and 150 positive differences between sepal and petal length.",
)
PROMPT = (
    "Use Iris’s CNS workflow to replot the supplied panel from its source table. "
    "Identify the unit of observation, preserve the reported uncertainty and show the exception. "
    "Compare both figures at print size, check the plotted values against the table, "
    "and export an editable slide, a PDF and a caption with attribution."
)


def publish(out):
    target = out / "cns"
    target.mkdir(exist_ok=True)
    for paper in PAPERS:
        name = paper.slug
        for suffix in ("-original.png", ".csv"):
            shutil.copyfile(
                ROOT / BASE / "source" / (name + suffix), target / (name + suffix)
            )
        for ext in ("pdf", "svg", "pptx", "caption.txt"):
            shutil.copyfile(
                ROOT / BASE / "proof" / name / f"figure.{ext}", target / f"{name}.{ext}"
            )


def pair(paper, img, proof, *, teaser=False):
    key = paper.slug
    original = f"cns/{key}-original.png"
    with Image.open(ROOT / BASE / "source" / Path(original).name) as image:
        w, h = image.size
    lazy = teaser or key != "cell"
    loading = 'loading="lazy"' if lazy else 'fetchpriority="high"'
    left = f'<img {loading} src="{original}" width="{w}" height="{h}" alt="{html.escape(paper.original)}">'
    view = paper.view
    right = img(view, lazy=lazy)
    rendered = proof(view.file, 1640)[0]

    def pane(label, note, src, art):
        title = f"{key.title()} · {paper.panel} · {label}"
        return f"""<div class="cns-pane">
<div class="cns-label"><b>{label}</b><span>{note}</span></div>
<a class="enlarge" href="{src}" data-label="{title}" aria-label="Enlarge {title}">{art}<span aria-hidden="true">⤢</span></a></div>"""

    return f"""<div class="cns-pair">
{pane("Original", key.title() + " · " + paper.panel, original, left)}
{pane("Iris redraw", str(paper.width) + " mm", rendered, right)}</div>"""


def credit(paper):
    label, doi = paper.citation
    return (
        f'<a href="{doi}">{label}</a> · '
        f'PMC panel excerpt and adaptation · <a href="{LICENSE}">CC BY 4.0</a>'
    )


def teaser(img, proof, arrow):
    cell = PAPERS[0]
    return f"""<section id="cns" class="cns-feature" aria-labelledby="cns-title">
<div><span class="eyebrow kicker">The CNS collection</span>
<h2 id="cns-title">Three papers, <em>redrawn.</em></h2>
<p>See how Iris replots data from <i>Cell</i>, <i>Nature</i> and <i>Science</i>. Compare the original panels, follow the numbers and download the editable figures.</p>
<a class="textlink" href="cns.html">Compare all three {arrow}</a></div>
<div>{pair(cell, img, proof, teaser=True)}
<p class="cns-credit">{credit(cell)}</p></div></section>"""


def comparison(paper, i, img, proof):
    name = paper.slug
    links = "".join(
        f'<a download href="cns/{name}.{ext}">{label}</a>'
        for ext, label in [
            ("csv", "Data CSV"),
            ("pdf", "PDF"),
            ("svg", "SVG"),
            ("pptx", "PowerPoint"),
            ("caption.txt", "Caption"),
        ]
    )
    source = ("Source figure", "Source workbook", "Data S7")[i]
    return f"""<section class="cns-study" aria-labelledby="{name}-q" id="{name}">
<div class="cns-heading">
<span class="eyebrow">0{i + 1} &nbsp; / &nbsp; {name.title()} &nbsp; · &nbsp; {paper.panel}</span>
<h2 id="{name}-q">{paper.question}</h2></div>
{pair(paper, img, proof)}
<div class="cns-under">
<div><p>{paper.insight}</p><p class="cns-credit">{credit(paper)} · <a href="{paper.source}">{source}</a></p></div>
<div><p>{paper.method}</p><nav aria-label="{name.title()} files">{links}</nav></div>
</div></section>"""


def gallery(img, proof, source, copybox, arrow, papers=PAPERS):
    nav = "".join(
        f'<a href="#{p.slug}"><i>{p.slug.title()}</i><small>{p.data}</small></a>'
        for p in papers
    )
    studies = "".join(comparison(p, i, img, proof) for i, p in enumerate(papers))
    return f"""
<div class="cns-opening">
<div><span class="eyebrow kicker">Iris &nbsp; / &nbsp; CNS figures</span>
<h1>Three papers, <em>redrawn.</em></h1></div>
<p>What changes when you plot the same data a different way? Compare each published panel with an Iris redraw. Select either figure to enlarge it.</p></div>
<nav class="cns-jump" aria-label="Jump to a comparison">{nav}</nav>
{studies}
<section class="cns-feature" id="flowers" aria-labelledby="flower-q">
<div><span class="eyebrow kicker">Interactive &nbsp; / &nbsp; 150 flowers</span>
<h2 id="flower-q">Follow a single <em>iris.</em></h2>
<p>Choose a flower to see how its measured sepal and petal compare. Watch the outlines change and follow the same record across two print widths.</p>
<a class="textlink" href="flowers.html">Explore the paired measurements {arrow}</a>
<p class="cns-credit"><a href="https://doi.org/10.24432/C56C76">Fisher, UCI Iris (1936)</a> · <a href="{LICENSE}">CC BY 4.0</a></p></div>
<a class="cns-flowers" href="flowers.html">{img(FLOWER, lazy=True)}</a></section>
<section class="try" id="prompt"><div><span class="eyebrow">In your project</span>
<h2>Replot a panel</h2><p>Give Iris the original panel and its source data. Confirm permission before sharing a published image. These examples use AI-assisted plotting code and illustrate design choices. No endorsement by the journals or authors is implied.</p></div>
<div class="prompt">{copybox(PROMPT, "CNS prompt", "wide")}
<div class="resources"><a href="./#install">Install Iris</a>
{source("skills/iris/references/cns.md", "CNS guide")}{source("examples/cns/papers/README.md", "Sources and code")}{source("examples/cns/README.md", "Eight print examples")}</div></div></section>"""
