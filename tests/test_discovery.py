"""Check what a crawler can read from the generated files without running JavaScript."""

import csv
import json
import re
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
sys.path.insert(0, str(ROOT / "tools"))
from agent_targets import COUNT, TARGETS, directory
from atlas_pages import ARCHIVE, LAYOUTS, WIDTHS, archive_name
from captions import CAPTIONS
from cases import CASES
from cns_gallery import PAPERS as COMPARISONS
from discovery import ATLAS_PAGE, CNS, SIZE_PAGE, STUDY_PAGES, TUTORIAL
from methods import METHODS, SOURCES
from studies import EXAMPLES, PAPERS
from viewer_pages import PLOTS, READERS

CITATION = yaml.safe_load((ROOT / "CITATION.cff").read_text())
BASE = CITATION["url"]
NS = {
    "s": "http://www.sitemaps.org/schemas/sitemap/0.9",
    "i": "http://www.google.com/schemas/sitemap-image/1.1",
}


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = {}
        self.hrefs = set()
        self.ids = set()
        self.images = {}
        self.takeaways = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if "id" in attr:
            self.ids.add(attr["id"])
        if tag == "span" and attr.get("class") == "takeaway":
            self.current = "takeaway"
        if tag == "meta" and "content" in attr:
            self.put(attr.get("property", attr.get("name")), attr["content"])
        if tag == "link" and attr["rel"] in ("canonical", "sitemap"):
            self.put(attr["rel"], attr["href"])
        if tag == "a" and "href" in attr:
            self.hrefs.add(attr["href"])
        if tag == "img" and attr.get("src"):
            self.images[attr["src"]] = attr.get("alt")
        if tag == "script" and attr.get("type") == "application/ld+json":
            self.current = "schema"
        if tag == "title" and not self.tags.get("title"):
            self.current = "title"

    current = None

    def handle_data(self, data):
        if self.current == "takeaway":
            self.takeaways.append(data)
            self.current = None
        if self.current:
            self.put(self.current, data)
            self.current = None

    def put(self, key, value):
        if key in self.tags:
            raise ValueError(f"Duplicate {key}")
        self.tags[key] = value


class DiscoveryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {
            BASE + str(p.relative_to(DOCS)).removesuffix("index.html"): Document(p)
            for p in DOCS.rglob("*.html")
        }
        cls.studies = {p.url for p in STUDY_PAGES.values()}
        cls.skills = {BASE + c.slug + ".html" for c in CASES}

    def test_memory_demo(self):
        doc = self.docs[BASE + "memory.html"]
        self.assertIn("memory.html", self.docs[BASE].hrefs)
        self.assertIn("atlas.html#memory", doc.hrefs)
        self.assertIn("memory", self.docs[ATLAS_PAGE.url].ids)
        video = json.loads(doc.tags["schema"])["@graph"][0]["video"]
        self.assertEqual(video["duration"], "PT48S")
        self.assertEqual(video["contentUrl"], BASE + "memory/demo.mp4")
        self.assertEqual(video["thumbnailUrl"], BASE + "memory/poster.jpg")
        self.assertEqual(video["transcript"], (DOCS / "memory/transcript.txt").read_text().strip())
        for name in ("index.html", "memory.html"):
            markup = (DOCS / name).read_text()
            for media in ("demo.mp4", "demo.vtt", "poster.jpg", "transcript.txt"):
                self.assertIn(f'"memory/{media}"', markup)
                self.assertTrue((DOCS / "memory" / media).stat().st_size)
            self.assertIn('<track kind="captions"', markup)

    def test_index(self):
        sitemap = ET.parse(DOCS / "sitemap.xml")
        urls = sitemap.findall("s:url", NS)
        self.assertCountEqual(
            [u.findtext("s:loc", namespaces=NS) for u in urls], self.docs
        )
        text = (DOCS / "llms.txt").read_text()
        links = re.findall(r"\]\((https://[^)]+)\)", text)
        self.assertEqual(
            set(self.docs), {u.split("#")[0] for u in links if u.startswith(BASE)}
        )
        for u in urls:
            doc = self.docs[u.findtext("s:loc", namespaces=NS)]
            expected = {
                BASE + path for path in doc.images if path.endswith("-1640.webp")
            }
            path = u.findtext("s:loc", namespaces=NS).removeprefix(BASE)
            if path in READERS:
                self.assertCountEqual(
                    [node.text for node in u.findall("i:image/i:loc", NS)],
                    [BASE + file for file, _ in PLOTS[path]],
                )
            if (
                "cell" in doc.ids
                or "example" in doc.ids
                or "layouts" in doc.ids
                or "study-data" in doc.ids
            ):
                self.assertCountEqual(
                    [node.text for node in u.findall("i:image/i:loc", NS)], expected
                )
                self.assertGreaterEqual(
                    len(expected), 1 if "study-data" in doc.ids else 2
                )

    def test_previews(self):
        for key in ("title", "description"):
            self.assertEqual(
                len({doc.tags[key] for doc in self.docs.values()}), len(self.docs)
            )
        cards = set()
        for url, doc in self.docs.items():
            with self.subTest(url=url):
                tags = doc.tags
                self.assertEqual(tags["canonical"], url)
                self.assertEqual(tags["sitemap"], BASE + "sitemap.xml")
                self.assertEqual(tags["og:url"], url)
                self.assertNotIn("noindex", tags["robots"])
                for field in ("title", "description"):
                    self.assertEqual(tags[field], tags["og:" + field])
                    self.assertEqual(tags[field], tags["twitter:" + field])
                card = tags["og:image"]
                self.assertTrue(card.startswith(BASE + "images/"))
                self.assertEqual(card, tags["twitter:image"])
                self.assertTrue(tags["og:image:alt"])
                with Image.open(DOCS / card.removeprefix(BASE)) as img:
                    self.assertEqual(img.size, (1200, 630))
                    img.verify()
                self.assertNotIn(card, cards)
                cards.add(card)

    def test_structured_data(self):
        listed = set()
        for url, doc in self.docs.items():
            path = url.removeprefix(BASE)
            data = json.loads(doc.tags["schema"])
            main, software = data["@graph"]
            self.assertEqual(main["url"], url)
            self.assertEqual(main["name"], doc.tags["title"])
            self.assertEqual(software["version"], CITATION["version"])
            self.assertEqual(software["codeRepository"], CITATION["repository-code"])
            self.assertEqual(main["about"]["@id"], software["@id"])
            if url == BASE:
                listed = {i["url"] for i in main["mainEntity"]["itemListElement"]}
                continue
            if path in READERS:
                self.assertEqual(main["@type"], "WebPage")
            elif url == ATLAS_PAGE.url:
                self.assertEqual(main["@type"], "CollectionPage")
                items = main["mainEntity"]["itemListElement"]
                self.assertEqual(
                    [i["url"] for i in items],
                    [url + "#" + item.slug for item in LAYOUTS],
                )
            else:
                self.assertEqual(main["@type"], "TechArticle")
            slug = url.removeprefix(BASE).removesuffix(".html")
            if url == SIZE_PAGE.url:
                slug = "journal-ready"
            references = main.get("citation", [])
            expected = (
                1
                if slug in PAPERS or path in ("joint.html", "flowers.html")
                else len(SOURCES.get(slug, ()))
            )
            self.assertEqual(len(references), expected)
            if url in self.skills:
                (element,) = main["hasPart"]
                self.assertEqual(element["url"], url + "#method")
                self.assertEqual(element["name"], METHODS[slug].question)
                self.assertEqual(element["text"], METHODS[slug].answer)
            for reference in references:
                self.assertIn(reference["url"], doc.hrefs)
                self.assertIn(reference["url"], (ROOT / "CREDITS.md").read_text())
            for item in main["image"]:
                src = item["contentUrl"].removeprefix(BASE)
                local = src.removeprefix("vision/") if path == "vision/" else src
                self.assertEqual(doc.images[local], item["description"])
                if doc.takeaways:
                    self.assertIn(item["caption"], doc.takeaways)
                with Image.open(DOCS / src) as img:
                    self.assertEqual(img.size, (item["width"], item["height"]))
        self.assertEqual(listed, self.skills)

    def test_paper_tables(self):
        doc = self.docs[CNS.url]
        main = json.loads(doc.tags["schema"])["@graph"][0]
        panels = main["isBasedOn"]
        self.assertEqual(len(panels), 3)
        for paper, table in zip(COMPARISONS, panels, strict=True):
            key = paper.slug
            self.assertIn(key + "-data", doc.ids)
            self.assertEqual(table["@type"], "Dataset")
            self.assertEqual(table["url"], CNS.url + "#" + key + "-data")
            self.assertEqual(table["citation"]["identifier"], paper.doi)
            self.assertIn(table["citation"], main["citation"])
            self.assertIn(table["license"], doc.hrefs)
            self.assertIn(table["isBasedOn"], doc.hrefs)
            self.assertEqual(
                table["distribution"]["contentUrl"], BASE + "cns/" + key + ".csv"
            )
            self.assertIn("cns/" + key + ".csv", doc.hrefs)
            (image,) = [
                img for img in main["image"] if img.get("url") == CNS.url + "#" + key
            ]
            self.assertEqual(image["isBasedOn"]["@id"], table["@id"])
            self.assertEqual(image["license"], table["license"])
            self.assertIn(paper.authors, image["creditText"])
        source = (DOCS / "cns.html").read_text()

        def body(name):
            fragment = source.split(f'id="{name}-data"', 1)[1].split("</table>", 1)[0]
            return [
                re.findall(r"<td>([^<]*)</td>", row)
                for row in re.findall(r"<tr>(.*?)</tr>", fragment)
                if "<td>" in row
            ]

        self.assertEqual(body("cell")[-1], ["2024", "2.4", "3.5"])
        self.assertEqual(
            [r[2] for r in body("nature")],
            ["1349.0", "1266.7", "974.5", "761.9", "740.9", "641.4"],
        )
        self.assertEqual(sum(int(r[1]) for r in body("nature")), 180)
        self.assertEqual(sum(int(r[0]) for r in body("science")), 2219)
        self.assertEqual(body("science")[-1], ["786", "0", "Shared", "786"])

    def test_plain_text_destinations(self):
        text = (DOCS / "llms.txt").read_text()
        for link in re.findall(r"\]\((https://[^)]+)\)", text):
            if link.startswith(BASE) and "#" in link:
                path, anchor = link.split("#", 1)
                self.assertIn(anchor, self.docs[path].ids, link)
        for url in self.skills:
            self.assertIn(url + "#method", text)
        for paper in COMPARISONS:
            self.assertIn(paper.doi, text)
            self.assertIn(CNS.url + "#" + paper.slug + "-data", text)

    def test_flower_readers(self):
        csv_bytes = (DOCS / "iris.csv").read_bytes()
        for file in [
            "skills/iris/templates/joint/iris.csv",
            "examples/scientific-plotting/iris/iris.csv",
        ]:
            self.assertEqual(csv_bytes, (ROOT / file).read_bytes())
        for key in ("joint", "flowers"):
            doc = self.docs[BASE + key + ".html"]
            self.assertIn("iris.csv", doc.hrefs)
            dataset = json.loads(doc.tags["schema"])["@graph"][0]["isBasedOn"]
            self.assertEqual(dataset["distribution"]["contentUrl"], BASE + "iris.csv")
            self.assertIn(dataset["isBasedOn"], doc.hrefs)
            self.assertIn(dataset["license"], doc.hrefs)
        page = (DOCS / "flowers.html").read_text().split('<script id="data"')[0]
        self.assertIn("Is the sepal longer in every flower?", page)
        self.assertIn("150 of 150 complete pairs", page)

    def test_published_studies(self):
        graph = json.loads(self.docs[BASE].tags["schema"])["@graph"][0]
        self.assertEqual(self.studies | {CNS.url}, {p["url"] for p in graph["hasPart"]})
        with ZipFile(DOCS / "studies/Iris-studies-source.zip") as kit:
            self.assertIsNone(kit.testzip())
            self.assertIn("Iris-studies-source/Iris-studies.html", kit.namelist())
            for slug, page in STUDY_PAGES.items():
                study = PAPERS[slug]
                key = study.key
                doc = self.docs[page.url]
                self.assertIn(page.path, self.docs[BASE].hrefs)
                self.assertEqual(doc.takeaways, [study.text("caption")])
                article = json.loads(doc.tags["schema"])["@graph"][0]
                dataset = article["isBasedOn"]
                self.assertEqual(dataset["@type"], "Dataset")
                self.assertIn(dataset["isBasedOn"], doc.hrefs)
                self.assertEqual(dataset["citation"], article["citation"][0])
                self.assertEqual(dataset["citation"]["identifier"], study.source["doi"])
                self.assertIn(dataset["citation"]["name"], study.source["credit"])
                self.assertEqual(dataset.get("license", ""), study.license)
                self.assertEqual(
                    dataset["distribution"]["contentUrl"], BASE + f"studies/{key}.csv"
                )
                for ext in ("csv", "pdf", "png", "svg"):
                    link = f"studies/{key}.{ext}"
                    self.assertIn(link, doc.hrefs)
                    project = (
                        EXAMPLES
                        / ("data" if ext == "csv" else "figures")
                        / f"{key}.{ext}"
                    )
                    self.assertEqual(project.read_bytes(), (DOCS / link).read_bytes())
                    entry = (
                        "Iris-studies-source/" + project.relative_to(ROOT).as_posix()
                    )
                    self.assertEqual(project.read_bytes(), kit.read(entry))
                rows = list(
                    csv.DictReader(
                        (DOCS / f"studies/{key}.csv").read_text().splitlines()
                    )
                )
                self.assertEqual(
                    len(rows), {"yeast": 853, "flight": 9, "transit": 7}[key]
                )

    def test_worked_examples(self):
        examples = {c.slug: c.views for c in CASES}
        examples["python-r"] = TUTORIAL.views
        for slug, views in examples.items():
            url = BASE + slug + ".html"
            page = self.docs[url]
            captions = [CAPTIONS[slug][v.label] for v in views]
            self.assertEqual(page.takeaways, captions)
            self.assertEqual(len(set(captions)), len(views))
            for v, caption in zip(views, captions):
                self.assertNotIn(caption, (v.alt, v.label, ""))
            if slug != "python-r":
                skill = (ROOT / "skills" / slug / "SKILL.md").read_text()
                self.assertIn("](" + url + "#example)", skill)
        self.assertEqual(
            self.docs[BASE].takeaways,
            self.docs[BASE + "graphical-abstract.html"].takeaways,
        )

    def test_atlas_downloads(self):
        atlas = self.docs[ATLAS_PAGE.url]
        self.assertEqual(
            (DOCS / "projects/iris-atlas.zip").read_bytes(), ARCHIVE.read_bytes()
        )
        self.assertIn("projects/iris-atlas.zip", atlas.hrefs)
        with ZipFile(ARCHIVE) as bundle:
            for layout in LAYOUTS:
                self.assertIn(layout.slug, atlas.ids)
                for width in WIDTHS:
                    name = archive_name(layout, width)
                    prefix = f"{layout.slug}-nature{width}/"
                    self.assertIn(name, atlas.hrefs)
                    with ZipFile(DOCS / name) as archive:
                        self.assertIsNone(archive.testzip())
                        self.assertIn("START-HERE.txt", archive.namelist())
                        self.assertCountEqual(
                            [prefix + f for f in archive.namelist()],
                            [f for f in bundle.namelist() if f.startswith(prefix)],
                        )
                        for f in archive.namelist():
                            self.assertEqual(
                                archive.read(f), bundle.read(prefix + f), name + "/" + f
                            )

    def test_badges(self):
        readme = (ROOT / "README.md").read_text()
        self.assertIn("https://skills.sh/jlsteenwyk/iris", self.docs[BASE].hrefs)
        for url in ("skills.sh/b/jlsteenwyk/iris", "img.shields.io/github/stars/JLSteenwyk/iris",
                    f"img.shields.io/badge/included_skills-{len(CASES)}-", f"img.shields.io/badge/AI_clients-{COUNT}-",
                    "img.shields.io/badge/license-MIT-"):
            self.assertIn("https://" + url, readme)

    def test_clients(self):
        self.assertIn("agents", self.docs[BASE].ids)
        self.assertIn(f"{COUNT} AI clients", self.docs[BASE].tags["title"])
        for file in ("README.md", "tools/skills-readme.md"):
            self.assertIn(directory(), (ROOT / file).read_text())
        index = (DOCS / "index.html").read_text()
        llms = (DOCS / "llms.txt").read_text()
        for name, key, folder in TARGETS:
            self.assertIn(f'value="{key}" data-folder="{folder}"', index)
            self.assertIn(f"{name} (`-a {key}`)", llms)

    def test_opencode_quick_start(self):
        command = "npx skills@latest add JLSteenwyk/iris -a opencode --skill '*' -y"
        self.assertIn(command, (ROOT / "README.md").read_text())
        self.assertIn("opencode", self.docs[BASE].ids)
        self.assertIn("OpenCode", self.docs[BASE].tags["description"])
        self.assertIn(BASE + "#opencode", (DOCS / "llms.txt").read_text())
        self.assertIn("iris.html#opencode-prompt", self.docs[BASE].hrefs)
        for url in self.skills:
            self.assertIn("opencode-prompt", self.docs[url].ids)

    def test_reader_paths(self):
        reached = {BASE}
        queue = [BASE]
        while queue:
            url = queue.pop()
            for href in self.docs[url].hrefs:
                self.assertFalse(href.split("#")[0].endswith("index.html"), (url, href))
                target = urljoin(url, href).split("#")[0].removesuffix("index.html")
                if target in self.docs and target not in reached:
                    reached.add(target)
                    queue.append(target)
        self.assertEqual(reached, set(self.docs))
        for case in CASES:
            page = self.docs[BASE + case.slug + ".html"]
            self.assertTrue({"method", "example", "prompt"} <= page.ids)
            related = METHODS[case.slug].related
            self.assertEqual(len(set(related)), 2)
            self.assertNotIn(case.slug, related)
            for slug in related:
                self.assertIn(slug + ".html", page.hrefs)
            self.assertIn(
                CITATION["repository-code"]
                + "/blob/main/skills/"
                + case.slug
                + "/SKILL.md",
                page.hrefs,
            )


if __name__ == "__main__":
    unittest.main()
