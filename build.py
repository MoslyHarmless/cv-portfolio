"""Build the static site and CV from content.py, portfolio-copy.json and templates/portfolio.html.

    python build.py          # HTML pages, Markdown CVs, sitemap
    python build.py --pdf    # the same, plus PDF CVs and og.png (needs Playwright and Microsoft Edge)
"""

import json
import os
import sys
from html import escape
from pathlib import Path

from portfolio_view import body as portfolio_body
from content import BASE_URL, CONTACTS, CV_FILES, EDUCATION, JOBS, LINK_LABELS, PROJECTS, SKILLS, TEXT

ROOT = Path(__file__).parent
LANGS = ("en", "uk")
PAGE_PATH = {"en": "", "uk": "uk/"}


def e(text):
    return escape(str(text), quote=True)


def json_ld(lang):
    t = TEXT[lang]
    url = BASE_URL + PAGE_PATH[lang]
    person = {
        "@type": "Person",
        "@id": BASE_URL + "#person",
        "name": TEXT["en"]["name"],
        "alternateName": [TEXT["uk"]["name"], "Mosly"],
        "jobTitle": "Manual QA Engineer",
        "description": t["description"],
        "url": BASE_URL,
        "email": "mailto:" + CONTACTS["email"],
        "telephone": CONTACTS["phone_href"][4:],
        "address": {"@type": "PostalAddress", "addressLocality": "Zhytomyr", "addressCountry": "UA"},
        "knowsAbout": ["Manual testing", "Mobile testing", "Web testing", "API testing", "Regression testing",
                       "Test design", "Test automation", "Selenium", "Playwright", "iOS testing", "Jira", "TestRail", "Postman", "Chrome DevTools", "SQL", "Python", "Flutter"],
        "knowsLanguage": ["uk", "en"],
        "alumniOf": {"@type": "CollegeOrUniversity", "name": EDUCATION[0]["en"]["org"]},
        "sameAs": [CONTACTS["github_url"], CONTACTS["linkedin_url"], CONTACTS["telegram_url"]],
    }
    page = {
        "@type": "ProfilePage",
        "@id": url + "#page",
        "url": url,
        "name": t["title"],
        "inLanguage": lang,
        "mainEntity": {"@id": BASE_URL + "#person"},
    }
    return json.dumps({"@context": "https://schema.org", "@graph": [person, page]}, ensure_ascii=False)


def head(lang):
    t = TEXT[lang]
    r = "../" if lang == "uk" else "./"
    url = BASE_URL + PAGE_PATH[lang]
    alt_locale = TEXT["uk" if lang == "en" else "en"]["og_locale"]
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["description"])}">
<meta name="author" content="{e(t["name"])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{BASE_URL}">
<link rel="alternate" hreflang="uk" href="{BASE_URL}uk/">
<link rel="alternate" hreflang="x-default" href="{BASE_URL}">
<meta name="theme-color" content="#f4f2ec" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#121211" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="profile">
<meta property="og:site_name" content="{e(t["name"])}">
<meta property="og:locale" content="{t["og_locale"]}">
<meta property="og:locale:alternate" content="{alt_locale}">
<meta property="og:title" content="{e(t["title"])}">
<meta property="og:description" content="{e(t["description"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE_URL}og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(t["name"])} — {e(t["role"])}">
<meta property="profile:first_name" content="Maksym">
<meta property="profile:last_name" content="Kasianov">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(t["title"])}">
<meta name="twitter:description" content="{e(t["description"])}">
<meta name="twitter:image" content="{BASE_URL}og.png">
<link rel="icon" href="{r}favicon.svg" type="image/svg+xml">
<link rel="preload" href="{r}assets/fonts/sans.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="{r}assets/site.css">
<script>try{{var s=localStorage.getItem("theme");if(s==="light"||s==="dark")document.documentElement.dataset.theme=s;else if(matchMedia("(prefers-color-scheme: dark)").matches)document.documentElement.dataset.theme="dark"}}catch(_){{}}document.documentElement.classList.add("js")</script>
<script src="{r}assets/site.js" defer></script>
<script type="application/ld+json">{json_ld(lang)}</script>
</head>"""


def all_jobs(lang):
    return [TEXT[lang]["exp_current"]] + [j[lang] for j in JOBS]


def page(lang):
    return head(lang) + "\n" + portfolio_body(lang) + "</html>\n"


# ---------- CV ----------

def cv_contact_line(lang):
    c = CONTACTS
    return [TEXT[lang]["cv_location"], c["phone"], c["email"], c["linkedin"], "t.me/moslyharmless", c["github"],
            f'{TEXT[lang]["cv_portfolio"]}: {c["portfolio"]}']


def cv_html(lang):
    t = TEXT[lang]
    c = CONTACTS
    hrefs = {c["phone"]: c["phone_href"], c["email"]: "mailto:" + c["email"], c["linkedin"]: c["linkedin_url"],
             "t.me/moslyharmless": c["telegram_url"], c["github"]: c["github_url"]}
    # Plain visible text keeps ATS parsing simple; links make the PDF clickable for recruiters.
    contact = " | ".join(f'<a href="{e(hrefs[x])}">{e(x)}</a>' if x in hrefs else e(x) for x in cv_contact_line(lang))
    contact = contact.replace(e(c["portfolio"]), f'<a href="{BASE_URL}">{e(c["portfolio"])}</a>')
    skills_rows = "".join(f"<li><b>{e(k)}:</b> {e(v)}</li>" for k, v in SKILLS[lang])
    jobs = ""
    for j in all_jobs(lang):
        pts = "".join(f"<li>{e(x)}</li>" for x in j["points"])
        jobs += f'<div class="item"><h3>{e(j["title"])} — {e(j["org"])}</h3><p class="meta">{e(j["period"])}</p><ul>{pts}</ul></div>'
    edu = ""
    for x in EDUCATION:
        d = x[lang]
        pts = "".join(f"<li>{e(p)}</li>" for p in d["points"])
        edu += f'<div class="item"><h3>{e(d["title"])} — {e(d["org"])}</h3><p class="meta">{e(d["period"])}</p>{f"<ul>{pts}</ul>" if pts else ""}</div>'
    projs = ""
    for p in PROJECTS:
        c = p[lang]
        urls = ", ".join("Google Play" if k == "play" else u.replace("https://", "").rstrip("/") for k, u in p["links"])
        meta =e(c["kind"]) + " | " + e(", ".join(p["stack"])) + (f" | {e(urls)}" if urls else "")
        pts = "".join(f"<li>{e(x)}</li>" for x in c["checks"][:3])  # keeps the PDF to two pages
        projs += f'<div class="item"><h3>{e(c.get("name", p["name"]))}</h3><p class="meta">{meta}</p><p>{e(c["summary"])}</p><ul>{pts}</ul></div>'
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<title>{e(t["name"])} — CV</title>
<style>
@page {{ size: A4; margin: 10mm 14mm; }}
body {{ font-family: Arial, Helvetica, sans-serif; font-size: 9.6pt; line-height: 1.33; color: #111; margin: 0; }}
h1 {{ font-size: 20pt; margin: 0; }}
.title {{ font-size: 11.5pt; font-weight: bold; margin: 2pt 0 4pt; }}
.contact {{ font-size: 9pt; margin: 0 0 6pt; }}
h2 {{ font-size: 11pt; text-transform: uppercase; letter-spacing: .04em; border-bottom: 1px solid #111; padding-bottom: 2pt; margin: 9pt 0 4pt; }}
h3 {{ font-size: 10.5pt; margin: 0; }}
.meta {{ font-size: 9pt; color: #333; margin: 1pt 0 2pt; }}
p {{ margin: 0 0 3pt; }}
ul {{ margin: 0; padding-left: 14pt; }}
li {{ margin: 0 0 1.5pt; }}
a {{ color: inherit; text-decoration: none; }}
.item {{ margin-bottom: 5pt; break-inside: avoid; }}
.skills li {{ margin-bottom: 2pt; }}
</style></head>
<body>
<h1>{e(t["name"])}</h1>
<p class="title">{e(t["cv_title"])}</p>
<p class="contact">{contact}</p>
<h2>{e(t["cv_summary_h"])}</h2>
<p>{e(t["cv_summary"])}</p>
<h2>{e(t["cv_skills_h"])}</h2>
<ul class="skills">{skills_rows}</ul>
<h2>{e(t["cv_exp_h"])}</h2>
{jobs}
<h2>{e(t["cv_projects_h"])}</h2>
{projs}
<h2>{e(t["edu_title"])}</h2>
{edu}
</body></html>
"""


def cv_md(lang):
    t = TEXT[lang]
    out = [f"# {t['name']}", f"**{t['cv_title']}**", "", " | ".join(cv_contact_line(lang)), "",
           f"## {t['cv_summary_h']}", t["cv_summary"], "", f"## {t['cv_skills_h']}"]
    out += [f"- **{k}:** {v}" for k, v in SKILLS[lang]]
    out += ["", f"## {t['cv_exp_h']}"]
    for j in all_jobs(lang):
        out += ["", f"### {j['title']} — {j['org']}", f"*{j['period']}*"] + [f"- {x}" for x in j["points"]]
    out += ["", f"## {t['cv_projects_h']}"]
    for p in PROJECTS:
        c = p[lang]
        urls = ", ".join(u for _, u in p["links"])
        out += ["", f"### {c.get('name', p['name'])}", f"*{c['kind']} | {', '.join(p['stack'])}*" + (f" | {urls}" if urls else ""),
                c["summary"]] + [f"- {x}" for x in c["checks"]]
    out += ["", f"## {t['edu_title']}"]
    for x in EDUCATION:
        d = x[lang]
        out += ["", f"### {d['title']} — {d['org']}", f"*{d['period']}*"] + [f"- {p}" for p in d["points"]]
    out += ["", f"**{t['cv_footer']}**", ""]
    return "\n".join(out)


def sitemap():
    urls = ""
    for lang in LANGS:
        alts = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{BASE_URL}{PAGE_PATH[l]}"/>' for l in LANGS)
        alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE_URL}"/>'
        urls += f"  <url>\n    <loc>{BASE_URL}{PAGE_PATH[lang]}</loc>{alts}\n  </url>\n"
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            f"{urls}</urlset>\n")


def write(path, text):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print("wrote", path.relative_to(ROOT))


def main():
    write("index.html", page("en"))
    write("uk/index.html", page("uk"))
    write("sitemap.xml", sitemap())
    write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /cv/print/\n\nSitemap: {BASE_URL}sitemap.xml\n")
    md_names = {"en": "CV_Maksym_Kasianov_QA_EN.md", "uk": "CV_Maksym_Kasianov_QA_UK.md"}
    for lang in LANGS:
        write(f"cv/print/{lang}.html", cv_html(lang))
        write(md_names[lang], cv_md(lang))
    if "--pdf" in sys.argv:
        render_files()


def render_files():
    # Use Edge by default or a local Chromium binary set in PORTFOLIO_BROWSER.
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        exe = os.environ.get("PORTFOLIO_BROWSER")
        browser = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width": 1200, "height": 630})
        for lang in LANGS:
            pdf = ROOT / "cv" / CV_FILES[lang]
            page.goto((ROOT / "cv/print" / f"{lang}.html").as_uri())
            page.pdf(path=str(pdf), format="A4", prefer_css_page_size=True, print_background=True, tagged=True)
            print("wrote", pdf.relative_to(ROOT))
        page.goto((ROOT / "og.html").as_uri(), wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        page.screenshot(path=str(ROOT / "og.png"))
        print("wrote og.png")
        browser.close()


if __name__ == "__main__":
    main()
