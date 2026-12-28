"""Validate skill metadata, local resources, pages and project archives offline."""

import base64
import json
import re
import zipfile
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlparse

import yaml
from atlas_pages import LAYOUTS
from cases import CASES
from discovery import STUDY_PAGES, publish_viewer
from markdown_it import MarkdownIt
from memory_privacy import check_public_tree
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
DOCS = ROOT / "docs"
REPO = "JLSteenwyk/iris"
DOMAINS = ("jlsteenwyk.com", "www.jlsteenwyk.com", "jlsteenwyk.github.io")
PARSER = MarkdownIt("commonmark").enable("table")
PROBLEMS = []
TOTAL = Counter()


def check(condition, message):
    if not condition:
        PROBLEMS.append(str(message))


def metadata():
    names = {p.parent.name for p in SKILLS.glob("*/SKILL.md")}
    index = (ROOT / "README.md").read_text(encoding="utf-8")
    router = (SKILLS / "ask-viz/SKILL.md").read_text(encoding="utf-8")
    check(
        len(CASES) == len(names) and names == {c.slug for c in CASES}, "case and skill list differ"
    )
    for key in sorted(names):
        folder = SKILLS / key
        text = (folder / "SKILL.md").read_text(encoding="utf-8")
        check(text.startswith("---\n"), f"{key} needs YAML front matter")
        _, raw, body = text.split("---", 2)
        fields = yaml.safe_load(raw)
        check(
            fields["name"] == key
            and re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", key)
            and len(key) <= 64,
            f"{key} name",
        )
        check(
            0 < len(fields["description"]) <= 1024
            and not re.search(r"[<>]", fields["description"]),
            f"{key} trigger",
        )
        check(
            body.strip().startswith("# ") and len(body.splitlines()) < 500,
            f"Review {key} length or heading",
        )
        ui = yaml.safe_load((folder / "agents/openai.yaml").read_text(encoding="utf8"))["interface"]
        check(
            25 <= len(ui["short_description"]) <= 64 and ui["display_name"], f"{key} UI description"
        )
        check("$" + key in ui["default_prompt"], f"{key} invocation")
        for field, name in (("icon_small", "iris-small.svg"), ("icon_large", "iris.png")):
            icon = folder / "assets" / name
            check(
                ui.get(field) == f"./assets/{name}"
                and icon.is_file()
                and icon.read_bytes() == (SKILLS / "ask-viz/assets" / name).read_bytes(),
                f"{key} needs its own up-to-date {field} asset",
            )
        check(key == "ask-viz" or f"`{key}`" in router, f"{key} absent from router")
        check(f"skills/{key}/SKILL.md" in index, f"{key} absent from README")
        check((DOCS / f"{key}.html").is_file(), f"{key} has no page")
        TOTAL["skills"] += 1
    # Both install paths must work without the other skill or symlinks.
    check(
        (SKILLS / "colorblind-friendly/scripts/color_metrics.py").read_bytes()
        == (SKILLS / "iris/templates/plates/color_metrics.py").read_bytes(),
        "Sync the neutral color measurements in iris and colorblind-friendly.",
    )
    folder = ROOT / ".claude-plugin"
    plugin = json.loads((folder / "plugin.json").read_text())
    market = json.loads((folder / "marketplace.json").read_text())
    citation = yaml.safe_load((ROOT / "CITATION.cff").read_text())
    check(
        plugin["repository"] == citation["repository-code"] == f"https://github.com/{REPO}",
        "repository metadata mismatch",
    )
    check(
        plugin["version"] == citation["version"]
        and citation["license"] == plugin["license"] == "MIT",
        "version or license mismatch",
    )
    check((ROOT / "LICENSE").read_text().startswith("MIT License"), "MIT license missing")
    check(
        market["name"] == market["plugins"][0]["name"] == plugin["name"] == "iris"
        and citation["title"] == "Iris"
        and "iris" in names
        and market["plugins"][0]["source"] == "./",
        "plugin or marketplace mismatch",
    )
    check(
        (DOCS / "iris-logo.svg").read_bytes() == (ROOT / "brand/iris.svg").read_bytes(),
        "Rebuild the gallery logo.",
    )
    check(
        (DOCS / "emblem.svg").read_bytes()
        == (SKILLS / "ask-viz/assets/iris-small.svg").read_bytes(),
        "Rebuild the favicon.",
    )
    with Image.open(folder / "icon.png") as icon:
        check(
            512 <= icon.width == icon.height <= 2048 and icon.format == "PNG",
            "plugin icon dimensions",
        )
        icon.verify()
    for png in (ROOT / "examples").rglob("*.png"):
        with Image.open(png) as preview:
            check(
                preview.text.get("Creator") not in {"scientific-plotting", "Scientific Visualization Skills"},
                f"Outdated PNG creator in {png.relative_to(ROOT)}",
            )
    for c in CASES:
        check(len(c.views) >= 2 and len(c.resources) >= 2, f"Incomplete case {c.slug}")
        page = (DOCS / (c.slug + ".html")).read_text(encoding="utf-8")
        check(
            c.slug in page and f'data-view="{len(c.views) - 1}"' in page, f"{c.slug} page outdated"
        )
        for v in c.views:
            check((ROOT / v.file).is_file() and v.alt.strip(), f"Missing {v.file} or description")


class Resources(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = []
        self.views = []
        self.memory = []
        self.selected = []
        self.buttons = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if "data-view" in attrs:
            self.buttons.append(attrs.get("aria-controls"))
            if attrs.get("aria-pressed") == "true":
                self.selected.append(attrs["aria-controls"])
        if tag == "figure" and "data-memory" in attrs:
            self.memory.append(attrs["data-memory"])
            check("hidden" not in attrs, "Keep every Memory proof visible without scripting.")
        elif tag == "figure" and "hidden" not in attrs:
            self.views.append(attrs.get("id"))
        for key in ("href", "src", "srcset", "data-local", "poster"):
            if attrs.get(key):
                self.links.append(attrs[key])
        if tag == "img":
            check("alt" in attrs, f"Missing alt text for {attrs.get('src')}")


def tokens(items):
    for token in items:
        yield token
        if token.children:
            yield from tokens(token.children)


def markdown(file):
    doc = PARSER.parse(file.read_text(encoding="utf-8"))
    refs = Resources()
    for i, item in enumerate(doc):
        if item.type == "heading_open":
            heading = "".join(
                t.content for t in doc[i + 1].children if t.type in ("text", "code_inline")
            )
            refs.ids.append(re.sub(r"[^\w\s-]", "", heading.lower()).replace(" ", "-"))
    for t in tokens(doc):
        if t.type == "image":
            refs.links.append(t.attrGet("src"))
        if t.type == "link_open":
            refs.links.append(t.attrGet("href"))
        if t.type in ("html_inline", "html_block"):
            refs.feed(t.content)
    return refs


def links():
    pages = {}
    md = []
    for folder in (ROOT / "brand", ROOT / "skills", ROOT / "examples", ROOT / "tests"):
        md.extend(folder.rglob("*.md"))
    md.extend(ROOT.glob("*.md"))
    for path in md:
        pages[path] = markdown(path)
    for path in DOCS.rglob("*.html"):
        page = Resources()
        page.feed(path.read_text(encoding="utf-8"))
        check(len(page.ids) == len(set(page.ids)), f"Duplicate IDs on {path.name}")
        if path == DOCS / "vision/index.html":
            check({"revision"} <= set(page.ids), "Missing color vision comparison.")
        elif path.name == "flowers.html":
            reader = (ROOT / "examples/cns/flowers.html").read_text(encoding="utf-8")
            check(
                {"record", "follow", "widths", "plot", "values", "next"} <= set(page.ids)
                and path.read_text(encoding="utf-8") == publish_viewer("flowers.html", reader),
                "Refresh the paired flower reader.",
            )
        elif path.name == "cns.html":
            check({"cell", "nature", "science", "flowers", "prompt"} <= set(page.ids),
                  "Missing CNS comparison or prompt.")
        elif path.name == "joint.html":
            study = ROOT / "examples/scientific-plotting/iris/joint"
            check(
                path.read_text(encoding="utf-8") == publish_viewer(
                    "joint.html", (study / "index.html").read_text(encoding="utf-8")
                ),
                "Rebuild the record explorer.",
            )
            check(
                {"plots", "record", "mode", "focus", "next", "vision", "palette", "status"}
                <= set(page.ids),
                "Missing record controls.",
            )
            for width in ("89", "183"):
                for ext in ("svg", "pdf"):
                    check((study / width / f"figure.{ext}").is_file(), f"Missing {width} mm {ext}.")
        elif path.name in {p.path for p in STUDY_PAGES.values()}:
            check(
                page.views == ["figure"]
                and {"study-data", "record", "data", "sources", "img"} <= set(page.ids),
                f"{path.name} published study",
            )
        elif path.name == "memory.html":
            check({"iris-memory", "try-memory", "paired", "controls"} <= set(page.ids)
                  and {"memory/demo.mp4", "memory/demo.vtt", "memory/poster.jpg", "atlas.html#memory"} <= set(page.links),
                  "Missing memory film, captions, controls or Atlas comparison.")
        elif path.name == "figure-size.html":
            check({"type-size", "resolution", "example"} <= set(page.ids) and len(page.views) == 2,
                  "Check both calculators and print proofs.")
        else:
            check(
                page.selected == page.views
                and len(page.views) == (len(LAYOUTS) if path.name == "atlas.html" else 1)
                and set(page.buttons) <= set(page.ids),
                f"{path.name} comparison switch",
            )
        if path.name == "atlas.html":
            check(
                page.memory == ["lesson", "labels", "baseline", "remembered"],
                "Check all four Iris Memory proofs in the Atlas.",
            )
            for name in page.memory:
                for ext in ("pdf", "svg"):
                    check(
                        f"memory/iris-{name}.{ext}" in page.links, f"Missing {name} {ext} download"
                    )
        pages[path] = page
    embedded_icon = "data:image/svg+xml;base64," + base64.b64encode(
        (DOCS / "emblem.svg").read_bytes()
    ).decode("ascii")
    check(pages[DOCS / "joint.html"].links.count(embedded_icon) == 2, "Refresh the explorer logo.")
    TOTAL["documents"] = len(pages)
    for path, info in pages.items():
        for ref in info.links:
            if path == DOCS / "joint.html" and ref == embedded_icon:
                continue
            url = urlparse(ref)
            link = unquote(url.path)
            anchor = unquote(url.fragment)
            if url.netloc in DOMAINS and link.startswith("/iris/"):
                target = DOCS / (link.split("/", 2)[2] or "index.html")
            elif url.netloc == "github.com" and link.startswith(f"/{REPO}/"):
                local = re.fullmatch(f"/{REPO}/(?:blob|tree|raw)/(?:refs/heads/)?main/(.+)", link)
                if not local:
                    continue
                target = ROOT / local[1]
            elif url.netloc or url.scheme:
                check(
                    url.scheme in ("http", "https", "mailto"),
                    f"Unexpected URL in {path.name}: {ref}",
                )
                continue
            else:
                target = path.parent / link if link else path
            target = target.resolve()
            origin = path.relative_to(ROOT)
            if not target.is_relative_to(ROOT):
                check(False, f"Outside the repository in {origin}: {ref}")
                continue
            check(target.exists(), f"Missing in {origin}: {ref}")
            if target.is_dir():
                target = target / ("index.html" if target.is_relative_to(DOCS) else "README.md")
            if anchor and target in pages:
                check(anchor in pages[target].ids, f"Unknown anchor in {origin}: {ref}")
            TOTAL["local links"] += 1


def archives():
    check_public_tree(DOCS)
    files = [
        ROOT / "examples/scientific-plotting/atlas/editable-projects.zip",
        SKILLS / "iris/templates/leaf-series/input/masks.zip",
    ]
    for archive in files:
        with zipfile.ZipFile(archive) as z:
            names = z.namelist()
            check(
                z.testzip() is None and len(set(names)) == len(names), f"Corrupt zip {archive.name}"
            )
            for key in names:
                part = PurePosixPath(key)
                check(
                    not part.is_absolute() and ".." not in part.parts and "\\" not in key,
                    f"Bad zip member {key}",
                )
                if key.endswith((".txt", ".json", ".csv")):
                    check(
                        not re.search(rb"(?:/Users/|/home/|[A-Za-z]:\\Users\\)", z.read(key)),
                        f"Local path in {key}",
                    )
            if archive.name == "masks.zip":
                check(
                    "CREDIT.txt" in names and sum(f.endswith(".tiff") for f in names) == 70,
                    "Mask contents",
                )
            else:
                starts = [k for k in names if k.endswith("/START-HERE.txt")]
                check(len(starts) == 22, "Expected 22 starter projects")
                styles = {}
                for guide in starts:
                    directory = guide.rsplit("/", 1)[0]
                    design = directory.rsplit("-nature", 1)[0]
                    paper = json.loads(z.read(directory + "/paper.json"))
                    style = json.loads(z.read(f"{directory}/{paper['style']}"))
                    roles = style.get("roles", {})
                    check(
                        roles and all({"palette", "index", "symbol"} <= r.keys() for r in roles.values()),
                        f"Missing color or symbol assignments in {directory}",
                    )
                    check(
                        styles.setdefault(design, roles) == roles,
                        f"Color or symbol assignments differ by width in {design}",
                    )
                    if not directory.startswith("library-"):
                        check(REPO in z.read(guide).decode("utf-8"), f"Old instructions in {guide}")
                        for f in paper["figures"]:
                            for key in ("settings", "data"):
                                check(
                                    f"{directory}/{f[key]}" in names,
                                    f"Missing project {key} in {guide}",
                                )
                TOTAL["projects"] = len(starts)


if __name__ == "__main__":
    metadata()
    links()
    archives()
    if PROBLEMS:
        raise SystemExit("\n".join(PROBLEMS))
    print("Verified " + ", ".join(f"{v} {k}" for k, v in TOTAL.items()) + ".")
