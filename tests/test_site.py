"""Offline checks for the generated EN/UK site. Run: python -m unittest discover -s tests."""
import json
import unittest
from html.parser import HTMLParser
from pathlib import Path

from build import PAGE_PATH, ROOT, page
from content import BASE_URL, CV_FILES, PROJECTS

class Elements(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.nodes = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        self.nodes.append((tag, dict(attrs)))

    def attrs(self, tag):
        return [a for t, a in self.nodes if t == tag]

class SiteRegression(unittest.TestCase):
    def test_routes_content_and_assets(self):
        for lang, suffix in PAGE_PATH.items():
            with self.subTest(lang=lang):
                source = page(lang)
                self.assertEqual(source, (ROOT / suffix / "index.html").read_text("utf-8"))
                d = Elements(source); ids = [a["id"] for _,a in d.nodes if "id" in a]
                self.assertEqual(len(ids), len(set(ids)))
                self.assertEqual(d.attrs("html")[0]["lang"], lang)
                self.assertEqual({a["id"] for a in d.attrs("article")},{p["id"] for p in PROJECTS})
                self.assertTrue({"work","approach","experience","skills","contact","top","main"}.issubset(ids))
                self.assertEqual(next(a["href"] for a in d.attrs("link") if a.get("rel") == "canonical"), BASE_URL+suffix)
                self.assertEqual({a["hreflang"] for a in d.attrs("link") if a.get("rel") == "alternate"}, {"en","uk","x-default"})
                self.assertEqual({a.get("hreflang") for a in d.attrs("a") if a.get("aria-current") == "page"}, {lang})
                self.assertTrue(next(a["href"] for a in d.attrs("a") if a.get("id") == "cv").endswith(CV_FILES[lang]))
                for a in d.attrs("a"):
                    link=a["href"]
                    if link.startswith("#"): self.assertIn(link[1:],ids)
                for a in d.attrs("img"):
                    self.assertTrue(a.get("alt")); self.assertTrue((ROOT/suffix/a["src"]).is_file())
                self.assertTrue((ROOT/"cv"/CV_FILES[lang]).read_bytes().startswith(b"%PDF-"))
                self.assertFalse(any(a.get("name")=="robots" and "noindex" in a.get("content","") for a in d.attrs("meta")))

if __name__ == "__main__": unittest.main()
