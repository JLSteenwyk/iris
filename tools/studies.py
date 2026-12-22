"""Publish the paper figures, their accessible data and one shared record explorer."""

import importlib
import json
import shutil
import statistics
import sys
from dataclasses import dataclass
from decimal import Decimal
from functools import cache
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples/published-studies"


@cache
def reader():
    # Keep the paper's standalone build usable without the website tooling.
    sys.path.insert(0, str(EXAMPLES))
    try:
        return importlib.import_module("gallery")
    finally:
        sys.path.pop(0)


@dataclass(frozen=True)
class Study:
    key: str
    subject: str
    title: str
    description: str
    paper: str
    publication_title: str
    result: str
    fields: str
    method: str
    skills: tuple[str, ...]
    license: str = ""

    @property
    def source(self):
        return reader().STUDIES[self.key]

    def text(self, kind):
        return (EXAMPLES / f"figures/{self.key}.{kind}.txt").read_text().strip()


PAPERS = {
    "yeast-carbon-breadth": Study(
        "yeast",
        "Budding yeast",
        "Carbon niche breadth in 853 yeast records",
        "Explore 853 yeast growth records from Opulente, LaBella et al. (2024). Of 64 records at five carbon sources, only three were classified as specialists.",
        "Science · 2024",
        "Genomic factors shape carbon and nitrogen metabolic niche breadth across Saccharomycotina yeasts",
        "Of 64 records at five carbon sources, only three were classified as specialists.",
        "Carbon source use and assigned classes for 853 records from the original Figure 3 workbook.",
        "Iris stacked a symbol for each worksheet row and paired it with a strip showing the median for its class. Compare the diamonds and circles at five sources. Their shapes preserve the authors’ classifications even where the counts match.",
        ("show-individuals", "verify-evidence"),
        "https://creativecommons.org/publicdomain/zero/1.0/",
    ),
    "godwit-migration": Study(
        "flight",
        "Bar-tailed godwits",
        "Bar-tailed godwit migration across the Pacific",
        "Compare nine satellite tracks from Gill et al. (2009). Godwit E7 flew 11,680 km from Alaska to New Zealand in 8.1 days. E8 had the longest tracked duration.",
        "Proceedings of the Royal Society B · 2009",
        "Extreme endurance flights by landbirds crossing the Pacific Ocean: ecological corridor rather than barrier?",
        "E7 flew 11,680 km in 8.1 days. E8 was tracked for 9.4 days.",
        "Track distance, duration and endpoint for nine southbound bar-tailed godwits in 2006 and 2007.",
        "Iris drew a godwit in flight and aligned distance and duration on the same row for each bird. An open diamond marks a final transmission, which can come well before landfall. The globe locates the two ends of E7’s flight.",
        ("illustrate-science", "compose-figure"),
    ),
    "trappist-1-transits": Study(
        "transit",
        "TRAPPIST-1",
        "TRAPPIST-1 planet transits and densities",
        "Explore the seven TRAPPIST-1 planets using Agol et al. (2021). Density estimates for b and c overlap Earth’s density within the reported uncertainties.",
        "The Planetary Science Journal · 2021",
        "Refining the Transit-timing and Photometric Analysis of TRAPPIST-1: Masses, Radii, Densities, Dynamics, and Ephemerides",
        "All seven density estimates fall below Earth’s. Two uncertainty ranges include it.",
        "Fitted transit parameters, bulk densities and uncertainties for planets b through h from Tables 5 and 6.",
        "Iris used the fitted radius ratios and impact parameters to size and place the planet silhouettes. Read straight down from a disc to see the same planet’s density and its asymmetric uncertainty interval.",
        ("integrate-evidence", "figure-series"),
        "https://creativecommons.org/licenses/by/4.0/",
    ),
}


def evidence(study, url, base):
    source = study.source
    paper = {
        "@type": "ScholarlyArticle",
        "name": study.publication_title,
        "description": source["credit"],
        "url": "https://doi.org/" + source["doi"],
        "identifier": source["doi"],
    }
    dataset = {
        "@type": "Dataset",
        "@id": url + "#data",
        "url": url + "#data",
        "name": study.title + " — Iris data extract",
        "description": study.fields,
        "citation": paper,
        "isBasedOn": source["source"],
        "distribution": {
            "@type": "DataDownload",
            "encodingFormat": "text/csv",
            "contentUrl": base + "studies/" + study.key + ".csv",
        },
    }
    if study.license:
        dataset["license"] = study.license
    return {"citation": [paper], "isBasedOn": dataset}


def studies_section(pages, img):
    items = []
    for slug, study in PAPERS.items():
        page = pages[slug]
        items.append(f"""<a class="paper-card" href="{page.path}">
<div>{img(page.views[0], 680, lazy=True)}</div>
<span class="eyebrow">{escape(study.source["folio"])}</span>
<h3>{escape(study.subject)} <span aria-hidden="true">↗</span></h3>
<p>{escape(study.result)}</p><small>{escape(study.paper)}</small></a>""")
    return f"""<section id="studies" aria-labelledby="studies-title">
<span class="eyebrow kicker">Published data</span>
<h2 id="studies-title">Yeasts, godwits and distant planets</h2>
<p>Trace individual measurements, read the papers or <a href="cns.html">compare original panels with Iris redraws</a>.</p>
<div class="paper-grid">{"".join(items)}</div>
<div class="paper-links">{downloads()}</div></section>"""


def downloads():
    return """<a download href="studies/Iris-studies.pdf">All three figures (PDF)</a>
<a download href="studies/Iris-studies-source.zip">Offline reader, data &amp; code (ZIP)</a>"""


def records_table(key, rows):
    if key == "yeast":
        heads = ["Class", "Records", "Median sources", "At five sources"]
        data = []
        for label in ("Specialist", "Standard", "Generalist"):
            values = [int(r["breadth"]) for r in rows if r["class"] == label]
            data.append(
                [label, len(values), f"{statistics.median(values):g}", values.count(5)]
            )
    elif key == "flight":
        heads = ["Bird", "Track (km)", "Days", "End of track"]
        data = [
            [r["id"], f"{int(r['km']):,}", r["days"], r["report"].capitalize()]
            for r in rows
        ]
    else:
        heads = ["Planet", "Depth (%)", "Time (min)", "Density (Earth = 1)"]
        data = []
        for r in rows:
            mid = Decimal(r["rho_earth"])
            low = mid - Decimal(r["rho_minus"])
            high = mid + Decimal(r["rho_plus"])
            data.append(
                [
                    r["planet"],
                    r["depth_pct"],
                    r["duration_min"],
                    f"{mid} ({low}–{high})",
                ]
            )
    header = "".join(f'<th scope="col">{escape(h)}</th>' for h in heads)
    body = ""
    for label, *cells in data:
        row = "".join(f"<td>{escape(str(cell))}</td>" for cell in cells)
        body += f'<tr><th scope="row">{escape(label)}</th>{row}</tr>\n'
    return f"<table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table>"


def related(slug):
    return "".join(
        f'<a href="{path}.html">Explore {escape(study.subject)}</a>'
        for path, study in PAPERS.items()
        if slug in study.skills
    )


def pose_review():
    return """<details class="pose-check"><summary>How the godwit drawing changed</summary>
<p>Compare the tail with the feet in these two drawings. In the revised profile the feet extend just past a narrow, barred tail. The species illustration is independent of the track measurements.</p>
<div><div>First drawing<img loading="lazy" src="studies/before.png" width="1065" height="465" alt="Early drawing with a square tail and legs trailing far behind it."></div>
<div>Revised drawing<img loading="lazy" src="studies/after.png" width="1065" height="465" alt="Revised flight profile with tucked feet just past the folded tail."></div></div>
<p>See the flight photographs at <a href="https://www.nzbirdsonline.org.nz/species/bar-tailed-godwit">New Zealand Birds Online</a>. The source kit includes an interactive comparison with anatomical landmarks.</p></details>"""


def study_html(slug, page, img, source, cases):
    study = PAPERS[slug]
    k = study.key
    d = reader().collect(k, embed=False)
    records = d["records"]
    payload = json.dumps(
        {"key": k, "records": records, "initial": d["initial"]},
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("<", r"\u003c")
    order = list(PAPERS)
    i = order.index(slug)
    prev, nxt = order[i - 1], order[(i + 1) % len(order)]
    exports = "".join(
        f'<a download href="studies/{k}.{ext}">{label}</a>'
        for ext, label in (
            ("pdf", "PDF"),
            ("svg", "SVG"),
            ("png", "PNG"),
            ("csv", "Data CSV"),
        )
    )
    links = "".join(
        f'<a href="{s}.html">{escape(cases[s].title)}</a>' for s in study.skills
    )
    terms = ""
    if study.license:
        label = "CC0" if k == "yeast" else "CC BY 4.0"
        terms = f'<a href="{study.license}">{label}</a>'
    figure = img(page.views[0]).replace("<img ", '<img id="img" ')
    name = {"yeast": "worksheet row", "flight": "bird", "transit": "planet"}[k]
    return f"""
<nav class="neighbors" aria-label="Study pages"><a href="./#studies">← All studies</a>
<span>{i + 1:02d} / {len(order):02d}</span><div><a href="{prev}.html">Previous</a><a href="{nxt}.html">Next →</a></div></nav>
<article class="paper-study">
<div class="paper-lead"><div class="paper-opening">
<span class="eyebrow kicker">{escape(d["folio"])}</span>
<h1>{escape(study.subject)}</h1>
<h2>{escape(d["question"])}</h2><p>{escape(d["lede"])}</p>
<a class="paper-ref" href="#sources">{escape(study.paper)} ↓</a></div>
<figure id="figure" aria-labelledby="paper-caption">
<div id="scroll"><div id="plate" data-key="{k}">{figure}<div id="rings" aria-hidden="true"></div></div></div>
<figcaption><span class="sr" id="paper-caption">{escape(study.title)}</span>
<div class="paper-links">{exports}</div>
<button class="zoom" data-explorer hidden aria-label="Enlarge figure" aria-pressed="false">
<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="10" cy="10" r="6.5"/><path d="M15 15l6 6M7 10h6"/><path id="plus" d="M10 7v6"/></svg></button></figcaption>
</figure>
<div class="paper-picker" data-explorer hidden>
<label for="record">Trace a {name}</label>
<p>Choose a record or select a mark in the figure.</p>
<div><select id="record"></select><button id="prev" aria-label="Previous record">←</button><button id="next" aria-label="Next record">→</button></div>
<div id="info" aria-live="polite" aria-atomic="true"></div><button id="compare"></button>
</div></div>
<section class="paper-notes"><div><span class="eyebrow">Reading the figure</span>
<h2>{escape(study.title)}</h2><span class="takeaway">{escape(d["caption"])}</span></div>
<div id="data"><h3>Data behind the figure</h3><p>{escape(study.fields)}</p>
{records_table(k, records)}<div class="paper-links"><a download href="studies/{k}.csv">Download {len(records)} records (CSV)</a>{terms}</div></div></section>
<section class="paper-notes"><div><span class="eyebrow">From the paper</span>
<h2 id="sources">Sources and limits</h2>
<p>{escape(d["credit"])}</p>
<div class="paper-links"><a href="https://doi.org/{d["doi"]}">Read the paper ↗</a><a href="{escape(d["source"])}">{escape(d["sourceName"])}</a></div>
<p>{escape(d["note"])}</p></div>
<div><h3>How Iris made this figure</h3><p>{escape(study.method)}</p>
<div class="paper-links">{links}</div>
{pose_review() if k == "flight" else ""}
<p>Rebuild these figures in Python. The kit includes the editable artwork, source notes and checks for each plotted value.</p>
<div class="paper-links">{downloads()}{source("examples/published-studies/README.md", "Rebuild instructions")}</div>
</div></section>
</article>
<nav class="following" aria-label="Continue"><a class="textlink" href="{prev}.html">← {escape(PAPERS[prev].subject)}</a><a class="textlink" href="{nxt}.html">{escape(PAPERS[nxt].subject)} →</a></nav>
<script id="study-data" type="application/json">{payload}</script>
<script src="studies/explore.js" defer></script>"""


def publish_files(out):
    target = out / "studies"
    target.mkdir(exist_ok=True)
    for study in PAPERS.values():
        for ext in ("pdf", "svg", "png", "csv"):
            group = "data" if ext == "csv" else "figures"
            shutil.copyfile(
                EXAMPLES / group / f"{study.key}.{ext}", target / f"{study.key}.{ext}"
            )
    for name in ("before.png", "after.png"):
        shutil.copyfile(EXAMPLES / "review" / name, target / name)
    shutil.copyfile(EXAMPLES / "explore.js", target / "explore.js")

    with TemporaryDirectory() as tmp:
        directory = Path(tmp)
        reader().build(directory)
        shutil.copyfile(directory / "Iris-studies.pdf", target / "Iris-studies.pdf")
        source_kit(target, directory / "Iris-studies.html")


def source_kit(target, offline):
    """Bundle the reader with its source files, reviewed inputs, licenses and render helpers."""
    paths = [
        "LICENSE",
        "brand/iris.svg",
        *(
            f"docs/fonts/{font}{suffix}"
            for font in ("dm-sans", "newsreader")
            for suffix in (".woff2", "-LICENSE.txt")
        ),
        *(
            f"skills/iris/{name}"
            for name in (
                "requirements.txt",
                "references/journal-profiles.csv",
                "scripts/figure_checks.py",
                "scripts/preflight.py",
                "templates/plates/canvas.py",
                "templates/plates/color_metrics.py",
            )
        ),
        *(
            f"skills/illustrate-science/{name}"
            for name in (
                "SKILL.md",
                "agents/openai.yaml",
                "assets/iris-small.svg",
                "assets/iris.png",
                "references/pose-review.md",
                "scripts/landmarks.py",
                "scripts/landmarks.html",
            )
        ),
    ]
    files = {name: ROOT / name for name in paths}
    for name in (
        "README.md",
        "render.py",
        "drawing.py",
        "verify.py",
        "gallery.py",
        "reader.html",
        "explore.js",
        "data/land.geojson",
        "review/before.png",
        "review/after.png",
        "review/godwit.json",
        "review/comparison.html",
    ):
        files["examples/published-studies/" + name] = EXAMPLES / name
    for study in PAPERS.values():
        for ext in ("png", "pdf", "svg", "alt.txt", "caption.txt", "csv"):
            group = "data" if ext == "csv" else "figures"
            path = EXAMPLES / group / f"{study.key}.{ext}"
            files[path.relative_to(ROOT).as_posix()] = path
    files["Iris-studies.html"] = offline
    files["START-HERE.md"] = ROOT / "tools/study-kit.md"
    with ZipFile(target / "Iris-studies-source.zip", "w") as kit:
        for name, path in sorted(files.items()):
            entry = ZipInfo("Iris-studies-source/" + name)
            entry.external_attr = 0o100644 << 16
            kit.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED)
