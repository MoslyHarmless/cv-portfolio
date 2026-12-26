"""Render the approved bilingual Document edition for GitHub Pages."""
from base64 import b64encode
from html import escape as h
from hashlib import sha256
import json
import re
from pathlib import Path

SOURCE=Path(__file__).resolve().parent
ROOT=SOURCE.parent
OUT=ROOT
SLUG='Document-Portfolio-Motion'
def read(name):
    return (SOURCE/name).read_text(encoding='utf-8')
facts=json.loads(read('facts.json'))
seo_pages=json.loads(read('seo_pages.json'))
copy=json.loads(read('approved.json'))|json.loads(read('copy.json'))
copy['subscriptions']={'en':'Subscriptions','uk':'Підписки'}
assert all(set(v)=={'en','uk'} and all(v.values()) for v in copy.values())
template=read('page.html').replace('{{offer-content}}', read('offer.html'))
style=read('site.css')+read('spreads.css')+read('motion.css')+read('personal.css')
script=read('site.js')+'\n'+read('motion.js')
style_version=sha256(style.encode('utf-8')).hexdigest()[:12]
MIMES={'.woff':'font/woff','.mp4':'video/mp4','.webp':'image/webp','.pdf':'application/pdf','.svg':'image/svg+xml'}
def data(name):
    f=ROOT/(name if name.startswith('cv/') or name=='favicon.svg' else 'assets/'+name)
    return 'data:'+MIMES[f.suffix]+';base64,'+b64encode(f.read_bytes()).decode('ascii')
def save(path,text):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(text, encoding='utf-8',newline='\n')

class Edition:
    def __init__(self,lang):
        self.lang=lang
        self.single=lang=='both'
        self.prefix='../' if lang=='uk' else './'
    def pair(self,values):
        if not self.single:
            return h(values[self.lang])
        if values['en']==values['uk']:return h(values['en'])
        return ''.join(f'<span class="{l}" lang="{l}">{h(values[l])}</span>' for l in ('en','uk'))
    def t(self,key):
        return self.pair(copy[key])
    def field(self,rows,name):
        return self.pair({l:rows[l][name] for l in ('en','uk')})
    def resource(self,key):
        return data(key) if self.single else self.prefix+('' if key.startswith('cv/') or key=='favicon.svg' else 'assets/')+key
    def seo_link(self,key):
        record=seo_pages[key]
        def anchor(lang):
            if self.single:
                prefix='https://moslyharmless.github.io/cv-portfolio/'+('uk/' if lang=='uk' else '')
                extra=f' class="{lang}" lang="{lang}"'
            else:
                prefix='./'
                extra=''
            return f'<a{extra} href="{prefix}{record["path"]}">{h(record["homeLabel"][lang])}</a>'
        return anchor('en')+anchor('uk') if self.single else anchor(self.lang)
    def portrait(self):
        large=self.resource('images/maksym-portrait-960.webp')
        responsive='' if self.single else (
            f' srcset="{self.resource("images/maksym-portrait-480.webp")} 480w, {large} 960w"'
            ' sizes="(max-width: 46rem) 30vw, (max-width: 75rem) 40vw, 31rem"')
        alt=h(copy['personal.portrait']['en' if self.single else self.lang])
        return (f'<figure class="intro-portrait"><img src="{large}"{responsive} width="960" height="960"'
                f' alt="{alt}" decoding="async" fetchpriority="high"></figure>')
    def film(self,kind):
        assert kind=='offer'
        key,name,box='film','Offer AI','plate player'
        cover,narrow='offer-cover.webp','offer-mobile.webp'
        wh=(1440,1152)
        movie=f'src="{self.resource("media/offer-ai.mp4")}"'
        files=''
        description=self.t('intro.sr')
        return f'''<div class="{box}">
          <span class="sr" id="{key}-name">{name}. {self.t('silent')}</span>
          <video id="{key}" controls playsinline muted preload="none" width="{wh[0]}" height="{wh[1]}" poster="{self.resource('media/'+cover)}" data-small="{self.resource('media/'+narrow)}" aria-labelledby="{key}-name" aria-describedby="{key}-description" {movie}>{files}{self.t('failure')}</video>
          <p hidden role="status" class="sr-note">{self.t('failure')}</p>
          <p class="sr" id="{key}-description">{description}</p>
        </div>'''
    def button(self,kind):
        assert kind=='offer'
        key,name='film','Offer AI'
        spans=''.join('<span data-action="'+word+'"'+(' hidden' if word!='play' else '')+'>'+self.t(word)+'</span>' for word in ['play','pause','resume','replay'])
        return f'''<button type="button" class="play" hidden aria-controls="{key}">
        <svg aria-hidden="true" focusable="false" viewBox="0 0 16 16"><path d="M2 1.3Q2 .15 3.25.82L14.4 7.15Q15.65 8 14.4 8.85L3.25 15.18Q2 15.85 2 14.7Z"/></svg>
        {spans}<span class="sr">{name}</span><span class="time" aria-hidden="true">0:12</span></button>
        <noscript><span>{self.t("native")}</span></noscript>'''
    def motion_view(self,kind):
        mail=kind=='mail'
        label='VoxFlow Temp Mail' if mail else 'NutriScan AI'
        base='voxflow-inbox' if mail else 'nutriscan-emulator'
        stem='mail' if mail else 'nutri'
        key='mail-film' if mail else 'nutri-film'
        w,hg=(760,1000) if mail else (720,1600)
        return f'''<figure class="motion-view {stem}-view">
          <div class="motion-meta"><span>{self.t(stem+'.media')}</span>
            <button type="button" class="motion-toggle" hidden aria-controls="{key}" data-motion-control="{key}"><svg class="motion-icon" aria-hidden="true" focusable="false" viewBox="0 0 16 16"><path d="M3 2l10 6-10 6z"/></svg><span data-word="play">{self.t('motion.play')}</span><span hidden data-word="pause">{self.t('motion.pause')}</span><span class="sr"> {label}</span></button>
          </div>
          <div class="motion-screen"><video id="{key}" data-motion muted loop playsinline controls preload="none" width="{w}" height="{hg}" poster="{self.resource('media/'+base+'-poster.webp')}" aria-label="{label}" aria-describedby="{key}-description"><source src="{self.resource('media/'+base+'-loop.mp4')}" type="video/mp4">{self.t('failure')}</video></div>
          <p class="sr" id="{key}-description">{self.t(stem+'.desc')}</p>
          <figcaption><strong>{self.t(stem+'.caption')}</strong><span>{self.t(stem+'.tech')}</span></figcaption>
        </figure>'''
    def stills(self):
        links=[]
        for tag in ('today','diary','history'):
            ref=self.resource('media/nutriscan-'+tag+'.webp')
            links.append(f'<figure><img src="{ref}" width="1080" height="2400" loading="lazy" alt="{tag if self.single else h(copy["nutri."+tag][self.lang])}"><figcaption>{self.t("nutri."+tag)}</figcaption><a class="still-download" href="{ref}" download="NutriScan-{tag}.webp">{self.t("motion.save")}<span class="sr"> — {self.t("nutri."+tag)}</span></a></figure>')
        return '<div class="source-stills">' + ''.join(links)+'</div>'
    def cv(self,role):
        def link(l):
            file=facts['CV_FILES'][l]
            path=self.resource('cv/'+file)
            label=h(copy['cv' if role=='head' else 'contact.cv'][l])
            marker=' id="cv"' if role=='head' and (not self.single or l=='en') else ''
            cl=l if self.single else 'cv-link'
            return f'<a class="{cl}"{marker} lang="{l}" hreflang="{l}" href="{path}" type="application/pdf" download="{file}">{label} <span class="type">(PDF)</span></a>'
        if self.single:
            if role=='head':
                return '<span class="cv-pair" id="cv">'+link('en').replace(' id="cv"','')+link('uk')+'</span>'
            return link('en')+link('uk')
        return link(self.lang)
    def languages(self):
        if self.single:
            return f'''<fieldset class="languages"><legend class="sr">{self.t("language")}</legend><div class="choices">
              <label lang="en"><input id="en" type="radio" name="language" value="en" checked><span aria-hidden="true">EN</span><span class="sr">English</span></label>
              <label lang="uk"><input id="uk" type="radio" name="language" value="uk">Українська</label>
            </div></fieldset>'''
        items=''
        for l,label,title in [('en','EN','English'),('uk','Українська','Українська')]:
            attrs=' aria-current="page"' if self.lang==l else ''
            address=self.prefix+('uk/' if l=='uk' else '')+'index.html'
            items+=f'<a href="{address}" hreflang="{l}" lang="{l}" aria-label="{title}"{attrs}>{label}</a>'
        return f'<nav class="languages choices" aria-label="{self.t("language")}">{items}</nav>'
    def ledger(self,rows):
        return '<dl class="ledger">'+''.join(f'<div><dt>{term}</dt><dd>{desc}</dd></div>' for term,desc in rows)+'</dl>'
    def skills(self):
        def item(index):
            return [self.pair({lang:facts['tools'][lang][index][col] for lang in ['en','uk']}) for col in [0,1]]
        return (self.ledger([item(i) for i in (0,3,4,5,7)])+
                '<details><summary>'+self.t('tools.more')+'</summary>'+self.ledger([item(i) for i in (1,2,6)])+'</details>')
    def jobs(self):
        return ''.join(f'''<div><p class="period">{self.field(job,"period")}</p>
        <h3>{self.field(job,"title")}</h3><p class="org">{self.field(job,"org")}</p><p>{self.t("employment."+str(idx))}</p></div>''' for idx,job in enumerate(facts['jobs']))
    def school(self):
        rows=[]
        for i,school in enumerate(facts['education']):
            desc=self.field(school,'org')
            if i==0:desc+=' · '+self.field(school,'period')
            else:desc+='. '+self.pair({l:school[l]['points'][0] for l in ['en','uk']})
            rows.append((self.field(school,'title'),desc))
        rows.append(tuple(self.pair({l:facts['tools'][l][-1][n] for l in ['en','uk']}) for n in range(2)))
        return self.ledger(rows)
    def slot(self,m):
        key=m[1]
        if key in copy:return self.t(key)
        if key=='language-control':return self.languages()
        if key=='portrait':return self.portrait()
        if key=='guide':
            def anchor(l):
                cls=l if self.single else 'guide-link'
                return f'<a class="{cls}" lang="{l}" href="https://temp-mail.voxflow.uk/{l}/telegram/">{h(copy["mail.guide"][l])}</a>'
            return anchor('en')+anchor('uk') if self.single else anchor(self.lang)
        if key=='jobs':return self.jobs()
        if key=='skills-content':return self.skills()
        if key=='education-content':return self.school()
        kind,sub=key.split('.',1)
        if kind=='seo':return self.seo_link(sub)
        if kind=='asset':return self.resource('media/'+sub)
        if kind=='motion':return self.motion_view(sub)
        if kind=='stills':return self.stills()
        if kind=='button':return self.button(sub)
        if kind=='stage':return self.film(sub)
        if kind=='contact':return h(facts['CONTACTS'][sub])
        if kind=='pdf':return self.cv(sub)
        if kind=='url':
            p,label=sub.split('.')
            return h(facts['links'][p][label])
        if kind=='checks':
            checks=facts['checks'][sub]
            assert len(checks['en'])==len(checks['uk'])
            items=''.join('<li>'+self.pair({l:checks[l][i] for l in ['en','uk']})+'</li>' for i in range(len(checks['en'])))
            return '<ul>'+items+'</ul>'
        raise ValueError(key)
    def render(self):
        body=re.sub(r'\{\{([a-z0-9_.-]+)\}\}',self.slot,template)
        assert '{{' not in body
        if self.single:
            css=style.replace('/* Inter. License in fonts/OFL.txt */','/* '+read('fonts/OFL.txt')+' */')
            for weight in ('regular','bold'):
                font='fonts/inter-'+weight+'.woff'
                css=css.replace('url('+font+')','url('+data(font)+')')
            head=read('head-en.html').split('<link rel="canonical"')[0]
            head+='<meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#faf9f5">'
            head+='<link rel="icon" href="'+data('favicon.svg')+'"><style>'+css+'</style>\n'
            tail='<script>'+script+'</script>'
            out=ROOT/(SLUG+'.html')
        else:
            head=read('head-'+self.lang+'.html')
            head+=f'''<link rel="icon" href="{self.prefix}favicon.svg" type="image/svg+xml">
<link rel="preload" href="{self.prefix}assets/fonts/inter-regular.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="{self.prefix}assets/site.css?v={style_version}">
<script defer src="{self.prefix}assets/site.js"></script>
'''
            out=OUT/('uk/index.html' if self.lang=='uk' else 'index.html')
            tail=''
        return head+'</head>\n'+body+'\n'+tail+'\n</body>\n</html>\n'
