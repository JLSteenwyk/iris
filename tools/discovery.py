"""Index the same static pages and real proofs that visitors see in the gallery."""

import html
import json
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET

from cases import CASES, View
from methods import METHODS, SOURCES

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
    "Iris · Scientific visualization skills for Claude Code and Codex",
    f"Explore {len(CASES)} open-source AI agent skills for scientific plotting, illustration, graphical abstracts and figure review. Get Python and R code, data and editable examples.",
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
    return {"@context": "https://schema.org", "@graph": [main, software]}


def head(page, proof=None):
    images = []
    for view in reversed(page.views):
        src, w, h = proof(view.file, 1640)
        images.append(
            {
                "@type": "ImageObject",
                "contentUrl": BASE + src,
                "width": w,
                "height": h,
                "caption": view.alt,
            }
        )
    data = json.dumps(schema(page, images), ensure_ascii=False, separators=(",", ":"))
    return metadata(
        page,
        page.card,
        images[0]["caption"]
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
<meta name="twitter:image:alt" content="{alt}">"""


def viewer(path):
    slug, title, description = VIEWERS[path]
    return Page(path, title + " | Iris", description), SKILLS[slug]


def publish_viewer(path, original):
    """Augment only the hosted copies. Standalone exports stay self-contained."""
    page, parent = viewer(path)
    markup = metadata(page, parent.card, parent.views[-1].alt)
    start = original.index("<title>")
    end = original.index("</title>", start) + len("</title>")
    link = ("../" if path.endswith("/") else "") + parent.path
    back = f'<p><a href="{link}">Read the Iris study · {html.escape(parent.title.removesuffix(" | Iris"))}</a></p>'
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
    for page in [HOME, *SKILLS.values(), TUTORIAL, *(viewer(p)[0] for p in VIEWERS)]:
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
        f"- [Python and R tutorial]({TUTORIAL.url}): {TUTORIAL.description}",
        f"- [Source code]({GIT})",
        f"- [How to cite Iris]({GIT}/blob/main/CITATION.cff)",
        f"- [Dataset and licensing details]({GIT}/blob/main/CREDITS.md)",
    ]
    for section in dict.fromkeys(c.section for c in CASES):
        lines += ["", "## " + section, ""]
        for c in CASES:
            if c.section == section:
                lines.append(f"- [{c.title}]({SKILLS[c.slug].url}): {c.brief} {c.tag}.")
    lines += ["", "## Interactive examples", ""]
    for path, (_, title, _) in VIEWERS.items():
        lines.append(f"- [{title}]({BASE}{path})")
    (out / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
