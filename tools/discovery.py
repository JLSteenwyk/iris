"""Index the same static pages and real proofs that visitors see in the gallery."""

import html
import json
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET

from atlas_pages import LAYOUTS
from captions import CAPTIONS
from cases import CASES, View
from cns_gallery import FLOWER
from cns_gallery import PAPERS as COMPARISONS
from methods import METHODS, SOURCES
from studies import PAPERS, evidence

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
GIT = PLUGIN["repository"]
BASE = "https://jlsteenwyk.com/iris/"
AUTHOR = PLUGIN["author"]["name"]
GUIDE = "python-r"
GUIDE_VIEWS = (
    View(
        "Python",
        "examples/scientific-plotting/rows_python.pdf",
        "Matplotlib bars and coating sketches. Wear in 2 of 18 continuous and 7 of 12 broken coatings.",
    ),
    View(
        "R",
        "examples/scientific-plotting/rows_r.pdf",
        "ggplot2 bars aligned with the same sketches. Wear in 11% and 58% of specimens, respectively.",
    ),
)
VIEWERS = {
    "flowers.html": (
        "iris",
        "Explore 150 iris flowers at two print widths",
        "Select a flower to compare its sepal and petal lengths, follow the paired difference and see measured outlines at 89 and 183 mm.",
    ),
    "joint.html": (
        "show-individuals",
        "Trace individual flowers in the UCI Iris dataset",
        "Select a flower and trace its petal and sepal measurements across two scatterplots. Check ties, marginal counts and individual record IDs.",
    ),
    "vision/": (
        "colorblind-friendly",
        "Color vision simulator examples for line charts",
        "Compare the same curves before and after adding symbols in five views, including grayscale and simulated color vision deficiencies. Follow two lines through a tie.",
    ),
}


@dataclass(frozen=True)
class Page:
    path: str
    title: str
    description: str
    views: tuple[View, ...] = ()
    section: str = ""

    @property
    def url(self):
        return BASE + self.path

    @property
    def card(self):
        return (
            BASE + "images/" + (self.path.removesuffix(".html") if self.path else "cover") + ".png"
        )


HOME = Page(
    "",
    "Iris · Scientific visualization for Claude Code, Codex and OpenCode",
    f"Explore {len(CASES)} open-source skills for Claude Code, Codex and OpenCode. Create scientific plots, illustrations and graphical abstracts with editable Python and R examples.",
)
CNS = Page(
    "cns.html",
    "Cell, Nature and Science figures side by side | Iris",
    "Compare original Cell, Nature and Science panels with Iris redraws. Inspect the source data and download editable figures, captions, PDFs and plotting code.",
    (FLOWER, *(paper.view for paper in reversed(COMPARISONS))),
    "CNS figures",
)
TUTORIAL = Page(
    GUIDE + ".html",
    "Scientific figures in Python and R | Iris",
    "Rebuild the same illustrated bar chart with Matplotlib or ggplot2. Compare downloadable PDFs, inspect the scripts and check the counts behind each percentage.",
    GUIDE_VIEWS,
    "Tutorial",
)
SKILLS = {
    c.slug: Page(
        c.slug + ".html",
        METHODS[c.slug].title + " | Iris",
        METHODS[c.slug].description,
        c.views,
        c.section,
    )
    for c in CASES
}


STUDY_PAGES = {
    slug: Page(
        slug + ".html",
        study.title + " | Iris",
        study.description,
        (View("Figure", f"examples/published-studies/figures/{study.key}.pdf", study.text("alt")),),
        "Published data",
    )
    for slug, study in PAPERS.items()
}


ATLAS_PAGE = Page(
    "atlas.html",
    "Editable scientific figure templates | Iris atlas",
    "Search 22 editable scientific figure projects. Compare 11 layouts at 89 and 183 mm, inspect PDFs and download the inputs, styles and rebuild instructions.",
    tuple(view for layout in LAYOUTS for view in layout.views),
    "Atlas",
)
SIZE_PAGE = Page(
    "figure-size.html",
    "Figure size and image resolution calculator | Iris",
    "Calculate printed font size, effective image resolution and required pixels for journal figures. Compare scaled and recomposed single-column figures.",
    SKILLS["journal-ready"].views,
    "Print tools",
)


def schema(page, images):
    """The collection, software and individual articles have distinct identities."""
    software = {
        "@type": "SoftwareSourceCode",
        "@id": BASE + "#software",
        "name": "Iris",
        "description": HOME.description,
        "codeRepository": GIT,
        "url": BASE,
        "version": PLUGIN["version"],
        "license": GIT + "/blob/main/LICENSE",
        "programmingLanguage": ["Python", "R"],
        "author": {"@type": "Person", "name": AUTHOR},
    }
    main = {
        "@type": "TechArticle" if page.path else "CollectionPage",
        "@id": page.url + "#page",
        "url": page.url,
        "name": page.title,
        "description": page.description,
        "inLanguage": "en",
        "author": software["author"],
        "about": {"@id": software["@id"]},
        "image": images or [HOME.card],
    }
    if page.path:
        main.update(
            headline=page.title.removesuffix(" | Iris"),
            isPartOf={"@id": BASE + "#page"},
            articleSection=page.section,
        )
        references = SOURCES.get(page.path.removesuffix(".html"))
        if references:
            main["citation"] = [
                {"@type": "CreativeWork", "url": url, "name": name} for name, url in references
            ]
    else:
        main["mainEntity"] = {
            "@type": "ItemList",
            "name": "Iris skill library",
            "itemListElement": [
                {"@type": "ListItem", "position": i, "name": c.title, "url": SKILLS[c.slug].url}
                for i, c in enumerate(CASES, 1)
            ],
        }
    if page == HOME:
        main["hasPart"] = [
            {"@type": "TechArticle", "@id": p.url + "#page", "name": p.title, "url": p.url}
            for p in (CNS, *STUDY_PAGES.values())
        ]
    study = PAPERS.get(page.path.removesuffix(".html"))
    if study:
        main.update(evidence(study, page.url, BASE))
    if page == ATLAS_PAGE:
        main["@type"] = "CollectionPage"
        main["mainEntity"] = {
            "@type": "ItemList",
            "name": "Scientific figure layouts",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": i,
                    "name": item.title,
                    "url": page.url + "#" + item.slug,
                }
                for i, item in enumerate(LAYOUTS, 1)
            ],
        }
    if page == SIZE_PAGE:
        main["citation"] = [
            {"@type": "CreativeWork", "url": url, "name": name}
            for name, url in SOURCES["journal-ready"]
        ]
    return {"@context": "https://schema.org", "@graph": [main, software]}


def head(page, proof=None):
    images = []
    takeaways = CAPTIONS.get(page.path.removesuffix(".html"), {})
    study = PAPERS.get(page.path.removesuffix(".html"))
    if study:
        takeaways = {"Figure": study.text("caption")}
    for view in reversed(page.views):
        src, w, h = proof(view.file, 1640)
        images.append(
            {
                "@type": "ImageObject",
                "contentUrl": BASE + src,
                "width": w,
                "height": h,
                "description": view.alt,
                "caption": takeaways.get(view.label, view.alt),
            }
        )
    data = json.dumps(schema(page, images), ensure_ascii=False, separators=(",", ":"))
    return metadata(
        page,
        page.card,
        "Scientific figure templates and an example paired measurement plot."
        if page == ATLAS_PAGE
        else images[0]["description"]
        if images
        else "Iris. A blue iris beside a plot of petal and sepal lengths.",
    ) + ('\n<script type="application/ld+json">' + data.replace("<", "\\u003c") + "</script>")


def metadata(page, card, alt):
    title, description, alt = map(html.escape, (page.title, page.description, alt))
    return f"""<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{page.url}">
<link rel="sitemap" type="application/xml" href="{BASE}sitemap.xml">
<meta name="robots" content="max-image-preview:large">
<meta property="og:site_name" content="Iris">
<meta property="og:type" content="{"article" if page.views else "website"}">
<meta property="og:url" content="{page.url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:image" content="{card}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}">
<meta name="twitter:image" content="{card}">
<meta name="twitter:image:alt" content="{alt}">
<script>
if (location.hostname === 'jlsteenwyk.com') {{
  const tag = document.createElement('script');
  tag.src = 'https://jlsteenwyk.com/assets/js/analytics.js';
  document.head.appendChild(tag);
}}
</script>"""


def viewer(path):
    slug, title, description = VIEWERS[path]
    return Page(path, title + " | Iris", description), SKILLS[slug]


def publish_viewer(path, original):
    """Augment only the hosted copies. Standalone exports stay self-contained."""
    page, parent = viewer(path)
    markup = metadata(page, parent.card, parent.views[-1].alt)
    if path == "flowers.html":
        # Keep the standalone export network-free. The hosted copy also loads the site's analytics.
        original = original.replace(
            "img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline';",
            "img-src data: https://*.google-analytics.com; style-src 'unsafe-inline'; "
            "script-src 'unsafe-inline' 'self' https://www.googletagmanager.com; "
            "connect-src https://*.google-analytics.com https://*.analytics.google.com https://*.googletagmanager.com;",
        ).replace("document.title='Iris · '+d.question;", "")
    start = original.index("<title>")
    end = original.index("</title>", start) + len("</title>")
    link = ("../" if path.endswith("/") else "") + parent.path
    back = f'<p><a href="{link}">Read the Iris study · {html.escape(parent.title.removesuffix(" | Iris"))}</a></p>'
    if path == "flowers.html":
        back = '<p><a href="cns.html#flowers">Back to the Iris CNS collection</a></p>'
    if path == "vision/":
        back += '<p><a href="../colorblind-friendly.html#simulator">Simulate color vision with your own image</a></p>'
    return (original[:start] + markup + original[end:]).replace("</footer>", back + "</footer>")


def indexes(out, proof):
    """Use canonical production URLs even when building the portable gallery."""
    if set(METHODS) != set(SKILLS):
        raise ValueError("Provide one method for each skill.")
    root = ET.Element(
        "urlset",
        xmlns="http://www.sitemaps.org/schemas/sitemap/0.9",
        attrib={"xmlns:image": "http://www.google.com/schemas/sitemap-image/1.1"},
    )
    for page in [
        HOME,
        *SKILLS.values(),
        *STUDY_PAGES.values(),
        CNS,
        TUTORIAL,
        ATLAS_PAGE,
        SIZE_PAGE,
        *(viewer(p)[0] for p in VIEWERS),
    ]:
        node = ET.SubElement(root, "url")
        ET.SubElement(node, "loc").text = page.url
        for view in page.views:
            image = ET.SubElement(node, "image:image")
            ET.SubElement(image, "image:loc").text = BASE + proof(view.file, 1640)[0]
    ET.indent(root)
    ET.ElementTree(root).write(out / "sitemap.xml", encoding="utf-8", xml_declaration=True)

    lines = [
        "# Iris",
        "",
        "> " + HOME.description,
        "",
        (
            "Each skill page includes a worked example, a check, source files and a prompt. "
            "Examples distinguish observed data, simulations and schematic drawings."
        ),
        "",
        "## Getting started",
        "",
        f"- [Install Iris]({BASE}#install)",
        f"- [Install all {len(CASES)} skills in OpenCode]({BASE}#opencode)",
        f"- [Python and R tutorial]({TUTORIAL.url}): {TUTORIAL.description}",
        f"- [Editable figure atlas]({ATLAS_PAGE.url}): {ATLAS_PAGE.description}",
        f"- [Figure size calculator]({SIZE_PAGE.url}): {SIZE_PAGE.description}",
        f"- [Image resolution calculator]({SIZE_PAGE.url}#resolution)",
        f"- [Color vision simulator]({SKILLS['colorblind-friendly'].url}#simulator)",
        f"- [Source code]({GIT})",
        f"- [How to cite Iris]({GIT}/blob/main/CITATION.cff)",
        f"- [Dataset and licensing details]({GIT}/blob/main/CREDITS.md)",
    ]
    lines += ["", "## Figures from published studies", ""]
    lines.append(f"- [Cell, Nature and Science figures]({CNS.url}) — {CNS.description}")
    for slug, page in STUDY_PAGES.items():
        study = PAPERS[slug]
        lines.append(
            f"- [{study.title}]({page.url}) — {page.description} "
            f"[Paper](https://doi.org/{study.source['doi']})"
        )
    for section in dict.fromkeys(c.section for c in CASES):
        lines += ["", "## " + section, ""]
        for c in CASES:
            if c.section == section:
                lines.append(f"- [{c.title}]({SKILLS[c.slug].url}): {c.brief} {c.tag}.")
    lines += ["", "## Interactive examples", ""]
    for path, (_, title, _) in VIEWERS.items():
        lines.append(f"- [{title}]({BASE}{path})")
    (out / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
