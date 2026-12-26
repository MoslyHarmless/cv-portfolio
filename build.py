"""Build the Document portfolio and CVs from document/ and content.py.

    python build.py          # HTML pages, Markdown CVs, sitemap
    python build.py --pdf    # the same, plus PDF CVs (needs Playwright and Microsoft Edge)
"""

import json
import os
import sys
from html import escape
from pathlib import Path

from document.renderer import Edition, style as document_style, script as document_script, seo_pages
from document.details import DETAIL_STYLE, detail_html, detail_path
from content import BASE_URL, CONTACTS, CV_FILES, EDUCATION, JOBS, LINK_LABELS, PROJECTS, SKILLS, TEXT

ROOT = Path(__file__).parent
LANGS = ("en", "uk")
PAGE_PATH = {"en": "", "uk": "uk/"}


def e(text):
    return escape(str(text), quote=True)


def all_jobs(lang):
    return [TEXT[lang]["exp_current"]] + [j[lang] for j in JOBS]


def page(lang):
    return Edition(lang).render()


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
    for route in ("", *(record["path"] for record in seo_pages.values())):
        for lang in LANGS:
            alts = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{BASE_URL}{PAGE_PATH[l]}{route}"/>' for l in LANGS)
            alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE_URL}{route}"/>'
            urls += f"  <url>\n    <loc>{BASE_URL}{PAGE_PATH[lang]}{route}</loc>{alts}\n  </url>\n"
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            f"{urls}</urlset>\n")


def write(path, text):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print("wrote", path.relative_to(ROOT))


def main():
    write("assets/site.css", document_style)
    write("assets/site.js", document_script)
    write("index.html", page("en"))
    write("uk/index.html", page("uk"))
    write("assets/details.css", DETAIL_STYLE)
    for key in seo_pages:
        for lang in LANGS:
            write(detail_path(key, lang)+"index.html", detail_html(key,lang))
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
        browser.close()


if __name__ == "__main__":
    main()
