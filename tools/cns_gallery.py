"""Attributed panel comparisons, built from the same files as the offline examples."""

import csv
import html
import math
import shutil
import statistics
from collections import Counter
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
    title: str
    measure: str
    definition: str
    variables: tuple[str, ...]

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
        "Which genome assembly has more deletion errors than insertions?",
        "Four genome assemblies have higher insertion than deletion error rates. ONT/LC24 flips the order, with 2.4 insertion and 3.5 deletion errors per megabase.",
        "Iris joins the two rates for each assembly on one scale. Look for the row where the triangle falls to the right of the circle. The ten values come from the printed bar labels, rounded to one decimal place.",
        "10 published rates",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC13456413/#F3",
        85,
        "A complete diploid human genome benchmark for personalized genomics",
        "Insertion and deletion errors per megabase in five genome assemblies",
        "Each pair of rates compares one assembly with HG002v1.1. These ten values were transcribed from Figure 3C to one decimal place. The published labels give rates, so individual error counts cannot be recovered from this table.",
        ("Insertion errors per megabase", "Deletion errors per megabase"),
    ),
    Comparison(
        "nature",
        "Kosakamoto et al. (2026)",
        "Fig. 1d,e",
        "10.1038/s41586-026-11031-3",
        "Bars and dots for female and male flies at three yeast concentrations. The vertical scales reach 2,000 and 1,000 micrograms respectively.",
        "How did larval diet affect adult fly weight?",
        "Between 8% and 1% larval yeast, mean adult weight fell by 374.5 µg in females and 120.5 µg in males. The original panels use different scales for the two sexes.",
        "Iris puts all 180 flies on one weight scale. Dots move vertically to separate ties. Each row shows 30 day-one adults, the recalculated mean and its standard error. P values are the authors’ Dunnett comparisons against 8% yeast.",
        "180 fly weights",
        PMC + "PMC13645648.1/41586_2026_11031_MOESM10_ESM.xlsx",
        89,
        "Lsp2 links early-life diet to adult translation and lifespan in Drosophila",
        "Day-one adult fruit fly weight by sex and larval yeast concentration",
        "Each CSV row records one Canton-S fly. The six groups contain 30 flies each. Iris calculated the means and standard errors of the mean (SEM) in micrograms from sheets Fig.1d and Fig.1e. Rows in separate groups do not identify paired flies.",
        (
            "Adult body weight in micrograms",
            "Larval yeast concentration in percent",
            "Sex",
        ),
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
        "Comparative connectomics of two distantly related nematode species reveals patterns of nervous system evolution",
        "Neuron pair adjacency across 11 nematode datasets",
        "Each Data S7 record contributes to one row according to the number of datasets in which the pair was adjacent. The total number of pairs is the sum of the variable and subset counts. A species name denotes specificity to that species. Shared pairs occur in all 11 datasets.",
        ("Number of datasets with adjacency", "Adjacency specificity"),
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


def tabulate(paper):
    """Read the plotted quantities directly from the extracts shipped with the page."""
    with (ROOT / BASE / "source" / f"{paper.slug}.csv").open(
        encoding="utf-8"
    ) as stream:
        rows = list(csv.DictReader(stream))
    if paper.slug == "cell":
        headers = ["Assembly", "Year", "Insertions", "Deletions"]
        body = [[r[k] for k in ("Assembly", "Year", "Ins", "Del")] for r in rows]

        represented = len(body)
    elif paper.slug == "nature":
        headers = ["Sex", "Yeast", "Flies", "Mean (µg)", "SEM (µg)"]
        body = []
        for sex in ("Female", "Male"):
            for pct in ("8", "2", "1"):
                weights = [
                    int(r["weight_ug"])
                    for r in rows
                    if r["sex"] == sex and r["larval_yeast_pct"] == pct
                ]
                mean = statistics.mean(weights)
                sem = statistics.stdev(weights) / math.sqrt(len(weights))
                body.append([sex, pct + "%", len(weights), f"{mean:.1f}", f"{sem:.1f}"])
        represented = sum(r[2] for r in body)
    elif paper.slug == "science":
        headers = ["Datasets", "Pairs", "Variable", "Subset", "Count"]
        counts = Counter((int(r["conserved"]), r["specific_adj"]) for r in rows)
        body = []
        for n in range(1, 12):
            variable = counts[n, "not specific"]
            labels = {
                "pristi_specific": "P. pacificus",
                "cel_specific": "C. elegans",
                "core": "Shared",
            }
            subsets = [
                (label, counts[n, k]) for k, label in labels.items() if counts[n, k]
            ]
            if len(subsets) > 1:
                raise ValueError(
                    "Check the specificity assignments before grouping these rows."
                )
            label, count = subsets[0] if subsets else ("—", 0)
            body.append([n, variable + count, variable, label, count])
        represented = sum(r[1] for r in body)
    else:
        raise ValueError(paper.slug)
    if represented != len(rows):
        raise ValueError(f"Unaccounted rows in {paper.slug}")
    return headers, body


def evidence_table(paper, source):
    headers, rows = tabulate(paper)
    thead = "".join(f'<th scope="col">{h}</th>' for h in headers)
    body = []
    for label, *values in rows:
        cells = "".join(f"<td>{html.escape(str(v))}</td>" for v in values)
        body.append(f'<tr><th scope="row">{html.escape(str(label))}</th>{cells}</tr>')
    name = paper.slug
    return f"""<details class="cns-data">
<summary>Check the numbers <span>{paper.data}</span></summary>
<div id="{name}-data"><div class="cns-values"><table>
<caption>{paper.measure}</caption><thead><tr>{thead}</tr></thead>
<tbody>{"".join(body)}</tbody></table></div>
<div><h3>How to read these values</h3>
<p>{paper.definition}</p><p>Source · {paper.authors}. <cite><a href="{paper.citation[1]}">{paper.title}</a></cite>. {name.title()}, {paper.panel}.</p>
{source("examples/cns/papers/render.py", "Inspect the Python plotting code")}</div></div></details>"""


def panel_evidence(page, base, images):
    """Keep the paper, derived table and Iris image distinct and linked by panel."""
    datasets, articles = [], []
    by_image = {img["contentUrl"]: img for img in images}
    for paper in PAPERS:
        name = paper.slug
        article = {
            "@type": "ScholarlyArticle",
            "name": paper.title,
            "identifier": paper.doi,
            "url": paper.citation[1],
            "description": paper.citation[0],
        }
        articles.append(article)
        url = page.url + "#" + name + "-data"
        dataset = {
            "@type": "Dataset",
            "@id": url,
            "url": url,
            "name": paper.measure,
            "description": paper.definition,
            "license": LICENSE,
            "citation": article,
            "isBasedOn": paper.source,
            "variableMeasured": list(paper.variables),
            "distribution": {
                "@type": "DataDownload",
                "encodingFormat": "text/csv",
                "contentUrl": base + f"cns/{name}.csv",
            },
        }
        datasets.append(dataset)
        image = by_image[base + f"images/{name}-figure-1640.webp"]
        image.update(
            name=paper.measure,
            caption=paper.method,
            license=LICENSE,
            creditText="Iris redraw based on " + paper.citation[0],
            isBasedOn={"@id": url},
            url=page.url + "#" + name,
        )
    return datasets, articles


def comparison(paper, i, img, proof, source):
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
    label = ("Source figure", "Source workbook", "Data S7")[i]
    return f"""<section class="cns-study" aria-labelledby="{name}-q" id="{name}">
<div class="cns-heading">
<span class="eyebrow">0{i + 1} &nbsp; / &nbsp; {name.title()} &nbsp; · &nbsp; {paper.panel}</span>
<h2 id="{name}-q">{paper.question}</h2></div>
{pair(paper, img, proof)}
<div class="cns-under">
<div><p>{paper.insight}</p><p class="cns-credit">{credit(paper)} · <a href="{paper.source}">{label}</a></p></div>
<div><p>{paper.method}</p><nav aria-label="{name.title()} files">{links}</nav></div>
</div>{evidence_table(paper, source)}</section>"""


def gallery(img, proof, source, copybox, arrow, papers=PAPERS):
    nav = "".join(
        f'<a href="#{p.slug}"><i>{p.slug.title()}</i><small>{p.data}</small></a>'
        for p in papers
    )
    studies = "".join(
        comparison(p, i, img, proof, source) for i, p in enumerate(papers)
    )
    return f"""
<div class="cns-opening">
<div><span class="eyebrow kicker">Iris &nbsp; / &nbsp; CNS figures</span>
<h1>Three papers, <em>redrawn.</em></h1></div>
<p>Compare figures from <i>Cell</i>, <i>Nature</i> and <i>Science</i> with Iris redraws. Enlarge a panel, check its numbers or <a href="#replot">learn how to replot a paper</a>.</p></div>
<nav class="cns-jump" aria-label="Jump to a comparison">{nav}</nav>
{studies}
<section class="cns-feature" id="flowers" aria-labelledby="flower-q">
<div><span class="eyebrow kicker">Interactive &nbsp; / &nbsp; 150 flowers</span>
<h2 id="flower-q">Follow a single <em>iris.</em></h2>
<p>Choose a flower to see how its measured sepal and petal compare. Watch the outlines change and follow the same record across two print widths.</p>
<a class="textlink" href="flowers.html">Explore the paired measurements {arrow}</a>
<p class="cns-credit"><a href="https://doi.org/10.24432/C56C76">Fisher, UCI Iris (1936)</a> · <a href="{LICENSE}">CC BY 4.0</a></p></div>
<a class="cns-flowers" href="flowers.html">{img(FLOWER, lazy=True)}</a></section>
<section class="install notes" id="replot"><div><span class="eyebrow kicker">From a paper to a plot</span>
<h2>How do I replot a published figure?</h2></div>
<div><p>Start with the caption and methods. Identify the unit of observation, the denominator and the comparison. Then match your plot to what the paper actually provides.</p>
<h3>Only printed values</h3><p>Transcribe each label at its published precision. In the <a href="#cell">genome comparison</a>, paired rates support a comparison of error types. They cannot tell us which individual errors occurred.</p>
<h3>Individual measurements</h3><p>Keep identifiers and units. In the <a href="#nature">fruit fly example</a>, each point is one animal. <a href="show-individuals.html#method">Separate overlapping observations</a> without shifting their measured weights.</p>
<h3>Records that need grouping</h3><p>Write down the inclusion rule. In the <a href="#science">neuron example</a>, adding all 11 row totals must recover 2,219 pairs. <a href="verify-evidence.html">Check the exported figure against the table</a> and cite the panel and data source.</p>
<p>The CNS workflow is part of the <a href="iris.html">Iris plotting skill</a>. For submission, check the target journal’s <a href="journal-ready.html">artwork requirements</a> and <a href="figure-size.html">final print size</a>.</p></div></section>
<section class="try" id="prompt"><div><span class="eyebrow">In your project</span>
<h2>Replot a panel</h2><p>Give Iris the original panel and its source data. Confirm permission before sharing a published image. These examples use AI-assisted plotting code and illustrate design choices. No endorsement by the journals or authors is implied.</p></div>
<div class="prompt">{copybox(PROMPT, "CNS prompt", "wide")}
<div class="resources"><a href="./#install">Install Iris</a>
{source("skills/iris/references/cns.md", "CNS guide")}{source("examples/cns/papers/README.md", "Sources and code")}{source("examples/cns/README.md", "Eight print examples")}</div></div></section>"""
