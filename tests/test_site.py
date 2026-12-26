"""Offline checks for the generated EN/UK site. Run: python -m unittest discover -s tests."""
import json
import unittest
from html.parser import HTMLParser
from hashlib import sha256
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
    def test_search_console_verification(self):
        expected="google-site-verification: googledb36915a2a38ae25.html"
        self.assertEqual((ROOT/"googledb36915a2a38ae25.html").read_bytes(),expected.encode("ascii"))
        metas=Elements(page("en")).attrs("meta")
        self.assertEqual([a.get("content") for a in metas if a.get("name")=="google-site-verification"],
                         ["Ze5hualLxpNl7kJtGa7P-U2ciAqW7i-XWByDMtr2btA"])

    def test_personal_first_and_portrait(self):
        for lang, suffix in PAGE_PATH.items():
            with self.subTest(lang=lang):
                source=page(lang); d=Elements(source)
                main_index=next(i for i,(t,a) in enumerate(d.nodes) if t=="main")
                self.assertEqual(d.nodes[main_index+1][1].get("id"), "about")
                self.assertEqual(len(d.attrs("h1")),1)
                css=next(a["href"] for a in d.attrs("link") if a.get("rel")=="stylesheet")
                self.assertTrue(css.endswith("site.css?v="+sha256((ROOT/"assets/site.css").read_bytes()).hexdigest()[:12]))
                self.assertEqual(d.attrs("h1")[0].get("id"),"name")
                indices={a.get("id"):i for i,(_,a) in enumerate(d.nodes) if a.get("id")}
                self.assertLess(indices["about"],indices["work"])
                self.assertLess(indices["work"],indices["offer-ai"])
                image=next(a for a in d.attrs("img") if "maksym-portrait" in a["src"])
                self.assertEqual(image.get("fetchpriority"),"high")
                self.assertEqual(image.get("width"),"960")
                self.assertEqual(image.get("height"),"960")
                self.assertTrue(image["alt"])
                for candidate in image["srcset"].split(","):
                    self.assertTrue((ROOT/suffix/candidate.strip().split()[0]).is_file())
                self.assertEqual(len([a for a in d.attrs("a") if a.get("download")==CV_FILES[lang]]),4)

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
                    self.assertIn("alt", a)
                    # The Offer export image has an equivalent adjacent figcaption.
                    if not a["alt"]: self.assertTrue(a["src"].endswith("offer-export.webp"))
                    self.assertTrue((ROOT/suffix/a["src"]).is_file())
                clips = {a["id"]: a for a in d.attrs("video")}
                self.assertEqual(set(clips), {"film", "mail-film", "nutri-film"})
                for a in clips.values():
                    self.assertIn("muted", a); self.assertIn("controls", a)
                    self.assertNotIn("autoplay", a)
                    self.assertTrue((ROOT/suffix/a["poster"]).is_file())
                    if "src" in a: self.assertTrue((ROOT/suffix/a["src"]).is_file())
                for a in d.attrs("source"):
                    self.assertTrue((ROOT/suffix/a["src"]).is_file())
                for a in d.attrs("a"):
                    href = a["href"]
                    if href.startswith(("./", "../")): self.assertTrue((ROOT/suffix/href).is_file())
                for key in ("mail-film", "nutri-film"):
                    self.assertIn("loop", clips[key]); self.assertIn("data-motion", clips[key])
                self.assertTrue((ROOT/"cv"/CV_FILES[lang]).read_bytes().startswith(b"%PDF-"))
                self.assertFalse(any(a.get("name")=="robots" and "noindex" in a.get("content","") for a in d.attrs("meta")))

if __name__ == "__main__": unittest.main()
