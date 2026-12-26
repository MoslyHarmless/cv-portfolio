"""Server-render both public routes from a shared template, localised copy and CV data.

No JS or third-party package is required for the generated page or its navigation.
All variable text is escaped. The only markup expression is the case-study check list.
"""
import json
import re
from html import escape
from pathlib import Path

from content import CONTACTS, CV_FILES, PROJECTS, TEXT

ROOT = Path(__file__).resolve().parent
SLOTS = re.compile(r"{{([a-zA-Z0-9_.-]+)}}")
LABELS = {
    "en": {
        "nav": "Main navigation", "menu": "Menu", "theme": "Switch colour theme",
        "index": "Case index", "lifecycle": "Illustration: create a temporary address, receive email, and expire after twenty minutes.",
        "alt": ["Published Offer AI export screen beside an illustrative QA checklist.",
                "Résumé preview from the Offer AI Google Play gallery.", "Template selection from the Offer AI Google Play gallery."],
    },
    "uk": {
        "nav": "Основна навігація", "menu": "Меню", "theme": "Змінити тему",
        "index": "Перелік кейсів", "lifecycle": "Схема: створення тимчасової адреси, отримання листів і завершення через двадцять хвилин.",
        "alt": ["Опублікований екран експорту Offer AI поряд з ілюстративним планом перевірки.",
                "Попередній перегляд резюме з галереї Offer AI у Google Play.", "Вибір шаблону в галереї Offer AI у Google Play."],
    },
}

def body(lang):
    if lang not in LABELS:
        raise ValueError(f"Unknown site locale: {lang}")
    template = (ROOT / "templates/portfolio.html").read_text("utf-8")
    strings = json.loads((ROOT / "portfolio-copy.json").read_text("utf-8"))
    rel = "../" if lang == "uk" else "./"
    projects = {p["id"]: p for p in PROJECTS}
    source_links = {key: dict(p["links"]) for key, p in projects.items()}
    params = {key: translations[lang] for key, translations in strings.items()}
    params.update({"asset": rel + "assets/", "route.en": rel, "route.uk": rel + "uk/",
                   "name": TEXT[lang]["name"], "phone": CONTACTS["phone"],
                   "url.cv": rel + "cv/" + CV_FILES[lang], "url.phone": CONTACTS["phone_href"],
                   "url.telegram": CONTACTS["telegram_url"], "url.email": "mailto:" + CONTACTS["email"],
                   "url.github": CONTACTS["github_url"], "url.linkedin": CONTACTS["linkedin_url"],
                   "url.offer_play": source_links["offer-ai"]["play"], "url.offer_site": source_links["offer-ai"]["site"],
                   "url.vpn_site": source_links["rushvpn"]["site"], "url.voice_site": source_links["voxflow"]["site"]})
    labels = LABELS[lang]
    params.update({"label." + k: value for k, value in labels.items() if k != "alt"})
    params.update({"alt." + str(i): alt for i, alt in enumerate(labels["alt"])})
    def replace(match):
        key = match.group(1)
        if key.startswith("checks."):
            checks = projects[key.split(".", 1)[1]][lang]["checks"]
            return "".join("<li>" + escape(line) + "</li>" for line in checks)
        return escape(str(params[key]), quote=True)
    result = SLOTS.sub(replace, template)
    for locale in LABELS:
        result = result.replace(f'data-locale-link="{locale}"', 'aria-current="page"' if locale == lang else "")
    return result
