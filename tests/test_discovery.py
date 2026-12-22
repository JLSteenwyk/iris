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
from atlas_pages import ARCHIVE, LAYOUTS, WIDTHS, archive_name
from captions import CAPTIONS
from cases import CASES
from discovery import ATLAS_PAGE, CNS, SIZE_PAGE, STUDY_PAGES, TUTORIAL
from methods import METHODS, SOURCES
from studies import EXAMPLES, PAPERS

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

    def test_index(self):
        sitemap = ET.parse(DOCS / "sitemap.xml")
        urls = sitemap.findall("s:url", NS)
        self.assertCountEqual([u.findtext("s:loc", namespaces=NS) for u in urls], self.docs)
        text = (DOCS / "llms.txt").read_text()
        links = re.findall(r"\]\((https://[^)]+)\)", text)
        self.assertEqual(set(self.docs), {u.split("#")[0] for u in links if u.startswith(BASE)})
        for u in urls:
            doc = self.docs[u.findtext("s:loc", namespaces=NS)]
            expected = {BASE + path for path in doc.images if path.endswith("-1640.webp")}
            if "cell" in doc.ids or "example" in doc.ids or "layouts" in doc.ids or "study-data" in doc.ids:
                self.assertCountEqual(
                    [node.text for node in u.findall("i:image/i:loc", NS)], expected
                )
                self.assertGreaterEqual(len(expected), 1 if "study-data" in doc.ids else 2)

    def test_previews(self):
        for key in ("title", "description"):
            self.assertEqual(len({doc.tags[key] for doc in self.docs.values()}), len(self.docs))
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
                if url in self.skills | self.studies:
                    self.assertNotIn(card, cards)
                    cards.add(card)

    def test_structured_data(self):
        listed = set()
        for url, doc in self.docs.items():
            if url not in self.skills | self.studies | {BASE, CNS.url, TUTORIAL.url, ATLAS_PAGE.url, SIZE_PAGE.url}:
                continue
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
            if url == ATLAS_PAGE.url:
                self.assertEqual(main["@type"], "CollectionPage")
                items = main["mainEntity"]["itemListElement"]
                self.assertEqual(
                    [i["url"] for i in items], [url + "#" + item.slug for item in LAYOUTS]
                )
            else:
                self.assertEqual(main["@type"], "TechArticle")
            slug = url.removeprefix(BASE).removesuffix(".html")
            if url == SIZE_PAGE.url:
                slug = "journal-ready"
            references = main.get("citation", [])
            self.assertEqual(len(references), 1 if slug in PAPERS else len(SOURCES.get(slug, ())))
            for reference in references:
                self.assertIn(reference["url"], doc.hrefs)
                self.assertIn(reference["url"], (ROOT / "CREDITS.md").read_text())
            for item in main["image"]:
                src = item["contentUrl"].removeprefix(BASE)
                self.assertEqual(doc.images[src], item["description"])
                if doc.takeaways:
                    self.assertIn(item["caption"], doc.takeaways)
                with Image.open(DOCS / src) as img:
                    self.assertEqual(img.size, (item["width"], item["height"]))
        self.assertEqual(listed, self.skills)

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
                self.assertEqual(dataset["distribution"]["contentUrl"], BASE + f"studies/{key}.csv")
                for ext in ("csv", "pdf", "png", "svg"):
                    link = f"studies/{key}.{ext}"
                    self.assertIn(link, doc.hrefs)
                    project = EXAMPLES / ("data" if ext == "csv" else "figures") / f"{key}.{ext}"
                    self.assertEqual(project.read_bytes(), (DOCS / link).read_bytes())
                    entry = "Iris-studies-source/" + project.relative_to(ROOT).as_posix()
                    self.assertEqual(project.read_bytes(), kit.read(entry))
                rows = list(csv.DictReader((DOCS / f"studies/{key}.csv").read_text().splitlines()))
                self.assertEqual(len(rows), {"yeast": 853, "flight": 9, "transit": 7}[key])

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
            self.docs[BASE].takeaways, self.docs[BASE + "graphical-abstract.html"].takeaways
        )

    def test_atlas_downloads(self):
        atlas = self.docs[ATLAS_PAGE.url]
        self.assertEqual((DOCS / "projects/iris-atlas.zip").read_bytes(), ARCHIVE.read_bytes())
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

    def test_opencode_quick_start(self):
        command = "npx skills@latest add JLSteenwyk/iris -a opencode --skill '*' -y"
        self.assertIn(command, (ROOT / "README.md").read_text())
        self.assertIn("opencode", self.docs[BASE].ids)
        self.assertIn("OpenCode", self.docs[BASE].tags["title"])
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
                CITATION["repository-code"] + "/blob/main/skills/" + case.slug + "/SKILL.md",
                page.hrefs,
            )


if __name__ == "__main__":
    unittest.main()
