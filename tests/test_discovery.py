"""Check what a crawler can read from the generated files without running JavaScript."""

import json
import re
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin
from xml.etree import ElementTree as ET

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
sys.path.insert(0, str(ROOT / "tools"))
from cases import CASES
from methods import METHODS, SOURCES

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
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if "id" in attr:
            self.ids.add(attr["id"])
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
            if "example" in doc.ids:
                self.assertCountEqual(
                    [node.text for node in u.findall("i:image/i:loc", NS)], expected
                )
                self.assertGreaterEqual(len(expected), 2)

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
                if url in self.skills:
                    self.assertNotIn(card, cards)
                    cards.add(card)

    def test_structured_data(self):
        listed = set()
        for url, doc in self.docs.items():
            if url not in self.skills | {BASE, BASE + "python-r.html"}:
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
            self.assertEqual(main["@type"], "TechArticle")
            slug = url.removeprefix(BASE).removesuffix(".html")
            references = main.get("citation", [])
            self.assertEqual(len(references), len(SOURCES.get(slug, ())))
            for reference in references:
                self.assertIn(reference["url"], doc.hrefs)
                self.assertIn(reference["url"], (ROOT / "CREDITS.md").read_text())
            for item in main["image"]:
                src = item["contentUrl"].removeprefix(BASE)
                self.assertEqual(doc.images[src], item["caption"])
                with Image.open(DOCS / src) as img:
                    self.assertEqual(img.size, (item["width"], item["height"]))
        self.assertEqual(listed, self.skills)

    def test_reader_paths(self):
        reached = {BASE}
        queue = [BASE]
        while queue:
            url = queue.pop()
            for href in self.docs[url].hrefs:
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
