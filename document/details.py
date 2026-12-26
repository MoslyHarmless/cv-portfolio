'''Bilingual, crawlable service and project study pages in the Document visual system.'''
from hashlib import sha256
from html import escape as h
import json

from document.renderer import read, seo_pages, facts, copy, style_version
from content import BASE_URL, CV_FILES

DETAIL_STYLE=read('details.css')
DETAIL_VERSION=sha256(DETAIL_STYLE.encode('utf-8')).hexdigest()[:12]
LANGS=('en','uk')
LOCALE={'en':'','uk':'uk/'}
NAMES={'en':'Maksym Kasianov','uk':'Максим Касьянов'}
LABELS={
'en':{'skip':'Skip to content','home':'Portfolio','services':'Service','cases':'Case study','work':'Projects','contact':'Contact','cv':'Download CV (PDF)','nav':'Main navigation','language':'Language','related':'Explore related work','reach':'Let’s talk about your project','back':'Back to portfolio','evidence':'Project evidence','project':'Project links','video':'Play the demonstration using the video controls.','offer-ai.play':'Offer AI on Google Play','bots.inbox':'VoxFlow web inbox','bots.bot':'Telegram bot','bots.firefox':'Firefox extension','rushvpn.site':'RushVPN website','by':'By','read':'Read more'},
'uk':{'skip':'До змісту','home':'Портфоліо','services':'Послуга','cases':'Кейс','work':'Проєкти','contact':'Контакти','cv':'Завантажити резюме (PDF)','nav':'Основна навігація','language':'Мова','related':'Детальніше про інші роботи','reach':'Обговорімо ваш проєкт','back':'До портфоліо','evidence':'Матеріали проєкту','project':'Посилання на проєкт','video':'Для відтворення використовуйте кнопки відеоплеєра.','offer-ai.play':'Offer AI у Google Play','bots.inbox':'Вебскринька VoxFlow','bots.bot':'Telegram-бот','bots.firefox':'Розширення Firefox','rushvpn.site':'Сайт RushVPN','by':'Автор','read':'Детальніше'}
}

def detail_path(key,lang):
    return LOCALE[lang]+seo_pages[key]['path']

def url(key,lang):
    return BASE_URL+detail_path(key,lang)

def route_root(path):
    return '../'*len(path.strip('/').split('/'))

def evidence(key,lang,root):
    item=seo_pages[key]
    if 'media' not in item:return ''
    media=item['media'];c=item['langs'][lang];t=LABELS[lang]
    asset=root+'assets/media/'+media['asset']
    caption=h(c['mediaCaption']);alt=h(c['mediaAlt'])
    if media['type']=='image':
        box=f'<img src="{asset}" width="{media["width"]}" height="{media["height"]}" loading="lazy" decoding="async" alt="{alt}">'
    else:
        poster=root+'assets/media/'+media['poster']
        box=f'<video src="{asset}" poster="{poster}" width="{media["width"]}" height="{media["height"]}" muted playsinline controls preload="none" aria-label="{alt}">{h(t["video"])}</video>'
    return f'<figure class="detail-evidence" aria-label="{h(t["evidence"])}">{box}<figcaption>{caption}</figcaption></figure>'

def detail_html(key,lang):
    item=seo_pages[key];c=item['langs'][lang];t=LABELS[lang]
    path=detail_path(key,lang);root=route_root(path);home=root+LOCALE[lang]
    page_url=url(key,lang);title=h(c['title']);desc=h(c['description'])
    # A self-canonical version, and an exact reciprocal alternate for the same intent.
    alternates=''.join(f'<link rel="alternate" hreflang="{l}" href="{url(key,l)}">\n' for l in LANGS)
    alternates+=f'<link rel="alternate" hreflang="x-default" href="{url(key,"en")}">'
    other='uk' if lang=='en' else 'en'
    language=''.join(f'<a href="{root+detail_path(key,l)}" hreflang="{l}" lang="{l}" aria-label="{label}"'+(' aria-current="page"' if l==lang else '')+f'>{text}</a>' for l,label,text in [('en','English','EN'),('uk','Українська','Українська')])
    schema={"@context":"https://schema.org","@graph":[
      {"@type":"WebPage","@id":page_url+"#page","url":page_url,"name":c['title'],"description":c['description'],"inLanguage":lang,"author":{"@type":"Person","@id":BASE_URL+"#person","name":NAMES[lang],"url":BASE_URL+LOCALE[lang]},"breadcrumb":{"@id":page_url+"#breadcrumb"}},
      {"@type":"BreadcrumbList","@id":page_url+"#breadcrumb","itemListElement":[
          {"@type":"ListItem","position":1,"name":t['home'],"item":BASE_URL+LOCALE[lang]},
          {"@type":"ListItem","position":2,"name":c['h1'],"item":page_url}
      ]}
    ]}
    schema_text=json.dumps(schema,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    links=''
    if item.get('external'):
        links='<div class="proof detail-external" aria-label="'+h(t['project'])+'">'+''.join(f'<a href="{h(facts["links"][p][k])}">{h(t[p+"."+k])}</a>' for p,k in item['external'])+'</div>'
    if item.get('project'):
        links+=f'<p class="detail-return"><a href="{home}#{item["project"]}">{h(t["back"])}</a></p>'
    report=''
    if 'report' in c:
        r=c['report']
        report=f'<section class="detail-report" aria-labelledby="example-report"><h2 id="example-report">{h(r["h"])}</h2><dl class="ledger">'+''.join(f'<div><dt>{h(a)}</dt><dd>{h(b)}</dd></div>' for a,b in r['rows'])+'</dl></section>'
    sections=''
    for i,section in enumerate(c['sections'],1):
        body=''.join(f'<p>{h(p)}</p>' for p in section.get('p',[]))
        if section.get('bullets'):
            body+='<ul>'+''.join(f'<li>{h(b)}</li>' for b in section['bullets'])+'</ul>'
        sections+=f'<section class="detail-section" aria-labelledby="section-{i}"><h2 id="section-{i}">{h(section["h"])}</h2>{body}</section>\n'
    cards=''
    for related in item['related']:
        q=seo_pages[related];d=q['langs'][lang]
        cards+=f'<li><a href="{root+detail_path(related,lang)}">{h(d["h1"])} <span aria-hidden="true">↗</span></a><p>{h(d["description"].split(" | ")[0])}</p></li>'
    tech=f'<p class="detail-stack">{h(c["tech"])}</p>' if 'tech' in c else ''
    group=h(t[item['group']])
    image=BASE_URL+'og.png'
    return f'''<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="author" content="{h(NAMES[lang])}">
<link rel="canonical" href="{page_url}">
{alternates}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{h(NAMES[lang])}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{page_url}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{h(NAMES[lang])} — {h(copy['intro.role'][lang])}">
<meta property="og:locale" content="{'en_US' if lang=='en' else 'uk_UA'}">
<meta property="og:locale:alternate" content="{'uk_UA' if lang=='en' else 'en_US'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{image}">
<meta name="theme-color" content="#faf9f5">
<script type="application/ld+json">{schema_text}</script>
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="preload" href="{root}assets/fonts/inter-regular.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="{root}assets/site.css?v={style_version}">
<link rel="stylesheet" href="{root}assets/details.css?v={DETAIL_VERSION}">
</head><body id="top" class="detail-page">
<a href="#main" class="skip">{h(t["skip"])}</a>
<header class="mast">
  <div class="identity"><a class="brand" href="{home}"><span aria-hidden="true">MK</span><span class="sr">{h(NAMES[lang])}</span></a></div>
  <div class="tools">
    <nav id="nav" aria-label="{h(t["nav"])}"><a href="{home}">{h(t["home"])}</a><a href="{home}#work">{h(t["work"])}</a><a href="{home}#contact">{h(t["contact"])}</a></nav>
    <nav class="languages choices" aria-label="{h(t["language"])}">{language}</nav>
  </div>
</header>
<main id="main" tabindex="-1">
  <article class="detail-article" aria-labelledby="detail-title">
    <header class="detail-heading">
      <nav class="crumbs" aria-label="{h(t["home"])}"><a href="{home}">{h(t["home"])}</a><span aria-hidden="true">/</span><span>{group}</span></nav>
      <h1 id="detail-title">{h(c['h1'])}</h1>
      <p class="detail-intro">{h(c['intro'])}</p>
      <p class="detail-author">{h(t["by"])} <a href="{home}#about">{h(NAMES[lang])}</a></p>
      {tech}
    </header>
    <div class="detail-body">
      <div class="detail-story">
        {report}
        {sections}
        {links}
      </div>
      {evidence(key,lang,root)}
    </div>
  </article>
  <section class="detail-reach" aria-labelledby="detail-contact"><h2 id="detail-contact">{h(t["reach"])}</h2><p>{h(c['cta'])}</p><div class="intro-actions"><a href="{home}#contact" class="detail-contact-button">{h(t["contact"])}</a><a href="{root}cv/{CV_FILES[lang]}" download="{CV_FILES[lang]}">{h(t["cv"])}</a></div></section>
  <section class="detail-related" aria-labelledby="detail-related"><h2 id="detail-related">{h(t["related"])}</h2><ul>{cards}</ul></section>
</main>
<footer><span>© 2026 {h(NAMES[lang])}</span><a href="{home}">{h(t["back"])}</a></footer>
</body></html>
'''
