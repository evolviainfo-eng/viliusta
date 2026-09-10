#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Viliusta MSD: subpuslapiu generatorius.

Skaito content/*.json ir raso:
  technikos/index.html
  technikos/<slug>/index.html   (tik gilieji puslapiai)
  medziagos/index.html
  kainos/index.html
  sitemap.xml

Visas matomas tekstas ateina is content/*.json. Idempotentiskas.
Tik standartine biblioteka.
"""

import hashlib
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, 'content')
LASTMOD = '2026-09-08'
YEAR = '2026'


def load(name):
    with open(os.path.join(CONTENT, name), encoding='utf-8') as f:
        return json.load(f)


SITE = load('site.json')
TECH = load('technikos.json')
MAT = load('medziagos.json')
KAINOS = load('kainos.json')
PHOTOS = load('photos.json')

HOST = SITE['canonical_host']

# ---------------------------------------------------------------- tekstas ----

NBSP_PAIRS = [
    ('Mr. Clay', 'Mr. Clay'),
    ('€/m²', ' €/m²'),
]


def t(node):
    """Paima {"text": ...} arba paprasta string'a."""
    if node is None:
        return ''
    if isinstance(node, dict):
        return node.get('text', '')
    return node


def esc(s):
    s = html.escape(s or '', quote=True)
    s = s.replace('Mr. Clay', 'Mr.&nbsp;Clay')
    return s


def nbsp_price(s):
    """85 € -> 85&nbsp;€"""
    return esc(s).replace(' €', '&nbsp;€')


SENT_END = re.compile(r'(?<=[.!?])\s+')


def cap_first(s):
    return s[:1].upper() + s[1:] if s else s


def short_caption(text, limit=80):
    """Pirmas jos sakinys; jei per ilgas, kerpama ties kableliu."""
    text = (text or '').strip()
    if not text:
        return ''
    first = SENT_END.split(text)[0].strip()
    if len(first) > limit:
        cut = first.rfind(',', 0, limit)
        if cut < 30 and len(first) > 130:
            cut = first.rfind(' ', 0, limit)
        if cut > 30:
            first = first[:cut]
    return first.rstrip(' ,.;:!?')


_SEEN_CAPS = set()


def reset_caps():
    """Kiekvienas puslapis pradeda nuo svaraus lapo."""
    _SEEN_CAPS.clear()


def cap_line(ph):
    """caption · metai; tas pats sakinys puslapyje kartojasi tik viena karta"""
    c = short_caption(ph.get('caption'))
    y = ph.get('year')
    if c:
        k = c.lower()
        if k in _SEEN_CAPS:
            return ''
        _SEEN_CAPS.add(k)
    if c and y:
        return '%s · %s' % (c, y)
    return c or (y or '')


# --------------------------------------------------------------- nuotraukos --

# Kuratoriaus sprendimai (po perziuros lapu data/sheets2/final-<slug>.jpg).
PHOTO_RULES = {
    'uolu-imitacija': {
        'lead': '03', 'detail': '02', 'exclude': [], 'first': ['01', '04'],
    },
    'molio-tinkas': {
        'lead': '01', 'detail': '06', 'exclude': ['02', '12'], 'first': [],
    },
    'dekoratyvinis-tinkas': {
        'lead': '01', 'detail': '02', 'exclude': ['09', '10'], 'first': [],
    },
    'betono-imitacija': {
        'lead': '01', 'detail': '02', 'exclude': ['03'], 'first': [],
    },
    'teksturiniai-paveikslai': {
        'lead': '01', 'detail': '02', 'exclude': [], 'first': [],
    },
    'mikrocementas': {
        'lead': '04', 'detail': '02', 'exclude': ['01', '03', '05'], 'first': [],
    },
    'dekoratyvinis-dazymas': {
        'lead': '02', 'detail': '04', 'exclude': ['01', '05'], 'first': [],
    },
    'zidiniu-apdaila': {
        'lead': '01', 'detail': '02', 'exclude': [], 'first': [],
    },
}

# Priezastys (i ataskaita, ne i HTML).
EXCLUDE_WHY = {
    ('molio-tinkas', '02'): 'stiprus zalias atspalvis, iskrenta is popieriaus/molio paletes',
    ('molio-tinkas', '12'): 'story eksportas suapvalintais kampais',
    ('dekoratyvinis-tinkas', '09'): 'nebaigtas darbas ant molberto',
    ('dekoratyvinis-tinkas', '10'): 'saltinis tik 1057 px',
    ('betono-imitacija', '03'): 'fotografuojancio zmogaus seselis kadro apacioje ir siule',
    ('betono-imitacija', '04'): 'cut:true photos.json',
    ('mikrocementas', '01'): 'kairiajame krašte kabanti elektros lizdo dezute ir irankiai',
    ('mikrocementas', '03'): 'statybos aikstele: nebaigtos grindys, pastoliai, raudonas irankis',
    ('mikrocementas', '05'): 'kabanti elektros lizdo dezute kadro kampe',
    ('dekoratyvinis-dazymas', '01'): 'siena uzstoja pakabintas televizorius; 16:9 saltinis netinka portretiniam lead slotui',
    ('dekoratyvinis-dazymas', '05'): 'saltinis 768 px, nebaigta patalpa su kibiru ant grindu',
}

HOME_IMG = {
    'm-uola': ('/img/m-uola', 'Uolų imitacijos faktūra iš arti'),
    'm-molis': ('/img/m-molis', 'Molio tinko paviršius iš arti'),
    'm-tinkas': ('/img/m-tinkas', 'Dekoratyvinio tinko faktūra iš arti'),
    'm-dazai': ('/img/m-dazai', 'Dekoratyvinio dažymo paviršius iš arti'),
    'm-zidinys': ('/img/m-zidinys', 'Židinio apdaila su uolos imitacija'),
    'm-paveikslai': ('/img/m-paveikslai', 'Reljefinis tekstūrinis paveikslas ant sienos'),
}


HOME_BG = {'d-juodavonia': '#54524d', 'd-laiptai': '#70655b', 'd-miegamasis': '#a8a298', 'd-praustuvas': '#70685d', 'd-tvzona': '#726964', 'd-veidrodziai': '#3d474a', 'd-vonia': '#7a7365', 'd-zidinys': '#867865', 'hero-vonia': '#4c4942', 'm-betonas': '#787975', 'm-dazai': '#5c5853', 'm-molis': '#726c65', 'm-paveikslai': '#917a5c', 'm-tinkas': '#a7a6a1', 'm-uola': '#66615a', 'm-zidinys': '#5f4132'}


def home_photo(key):
    base, alt = HOME_IMG[key]
    return {
        'base': base, 'widths': [480, 768, 1080, 1440],
        'jpg': base + '-1200.jpg', 'w': 1200, 'h': 1600,
        'orientation': 'portrait', 'alt': alt, 'caption': '', 'year': '',
        'bg': HOME_BG.get(base.split('/')[-1], ''),
    }


def by_nn(slug):
    return {p['nn']: p for p in PHOTOS['techniques'].get(slug, [])}


def kept(slug):
    """Grazina (lead, detail, gallery[]) po kuratoriaus taisykliu."""
    rules = PHOTO_RULES[slug]
    idx = by_nn(slug)
    drop = set(rules['exclude']) | {n for n, p in idx.items() if p.get('cut')}
    live = [n for n in sorted(idx) if n not in drop]
    lead = rules['lead'] if rules['lead'] in live else (live[0] if live else None)
    rest = [n for n in live if n != lead]
    detail = rules['detail'] if rules['detail'] in rest else (rest[0] if rest else None)
    gal = [n for n in rest if n != detail]
    order = [n for n in rules['first'] if n in gal] + \
            [n for n in gal if n not in rules['first']]
    return (idx.get(lead), idx.get(detail), [idx[n] for n in order])


def kept_count(slug):
    lead, detail, gal = kept(slug)
    return len([x for x in [lead, detail] if x]) + len(gal)


# ------------------------------------------------------------------ markup ---

def asset_v():
    """Trumpa asset'u versija: pakeitus CSS/JS, keiciasi ir URL."""
    h = hashlib.md5()
    for f in ('assets/site.css', 'assets/pages.css',
              'assets/site.js', 'assets/pages.js'):
        with open(os.path.join(ROOT, f), 'rb') as fh:
            h.update(fh.read())
    return h.hexdigest()[:8]


ASSET_V = None


def av(path):
    return '%s?v=%s' % (path, ASSET_V)


def bg_style(ph):
    """Vidutine nuotraukos spalva, kad kroviantis nebutu tuscios dezes."""
    c = ph.get('bg')
    return (' style="background-color:%s"' % c) if c else ''


def srcset(base, widths, ext):
    return ', '.join('%s-%d.%s %dw' % (base, w, ext, w) for w in widths)


def picture(ph, sizes, eager=False, cls='', pcls=''):
    ws = ph['widths']
    loading = '' if eager else ' loading="lazy"'
    if 'large' in ph:
        return (
            '<picture%s>'
            '<source type="image/webp" srcset="%s" sizes="%s">'
            '<img src="%s" width="%d" height="%d" alt="%s"%s%s decoding="async"%s>'
            '</picture>'
        ) % (
            (' class="%s"' % pcls) if pcls else '',
            srcset(ph['base'], ws, 'webp'), sizes,
            ph['large'], ph['w'], ph['h'], esc(ph['alt']),
            bg_style(ph), loading,
            (' class="%s"' % cls) if cls else '',
        )
    return (
        '<picture%s>'
        '<source type="image/avif" srcset="%s" sizes="%s">'
        '<source type="image/webp" srcset="%s" sizes="%s">'
        '<img src="%s" width="%d" height="%d" alt="%s"%s%s decoding="async"%s>'
        '</picture>'
    ) % (
        (' class="%s"' % pcls) if pcls else '',
        srcset(ph['base'], ws, 'avif'), sizes,
        srcset(ph['base'], ws, 'webp'), sizes,
        ph['jpg'], ph['w'], ph['h'], esc(ph['alt']),
        bg_style(ph), loading,
        (' class="%s"' % cls) if cls else '',
    )


def frame(ph, sizes, eager=False, cls='', caption=None, dark=False):
    """Figura su lightbox mygtuku (site.js kabinasi uz .frame-btn)."""
    cap = caption if caption is not None else cap_line(ph)
    capcls = 'cap cap-dark' if dark else 'cap'
    out = ['<figure class="frame %s">' % cls if cls else '<figure class="frame">']
    out.append('<button class="frame-btn" type="button" aria-label="Padidinti: %s">'
               % esc(ph['alt']))
    out.append(picture(ph, sizes, eager))
    out.append('</button>')
    if cap:
        out.append('<figcaption class="%s">%s</figcaption>' % (capcls, esc(cap)))
    out.append('</figure>')
    return ''.join(out)


def plain_figure(ph, sizes, eager=False, cls='', caption=None, dark=False):
    """Be lightbox mygtuko (pvz. full-bleed juosta)."""
    cap = caption if caption is not None else cap_line(ph)
    capcls = 'cap cap-dark' if dark else 'cap'
    out = ['<figure class="%s">' % (cls or 'pfig')]
    out.append(picture(ph, sizes, eager))
    if cap:
        out.append('<figcaption class="%s">%s</figcaption>' % (capcls, esc(cap)))
    out.append('</figure>')
    return ''.join(out)


def lines(parts, cls):
    inner = ' '.join('<span class="ln"><span>%s</span></span>' % esc(p) for p in parts)
    return '<h%s>%s</h%s>' % (cls, inner, cls[0])


def h1(parts):
    return lines(parts, '1 class="hl hl2 pt-h1"')


def h2(parts, dark=False):
    cls = '2 class="hl2 hl2-dark"' if dark else '2 class="hl2"'
    return lines(parts, cls)


def h2_id(parts, ident, dark=False):
    cls = '2 id="%s" class="hl2 hl2-dark"' % ident if dark else '2 id="%s" class="hl2"' % ident
    return lines(parts, cls)


# ------------------------------------------------------------------- shell ---

NAV_CURRENT = {
    '/technikos/': '/technikos/',
    '/medziagos/': '/medziagos/',
    '/kainos/': '/kainos/',
}


def nav_html(path):
    cur = NAV_CURRENT.get(path)
    if path.startswith('/technikos/'):
        cur = '/technikos/'
    links = []
    panel = []
    for it in SITE['nav']:
        mark = ' aria-current="page"' if it['href'] == cur else ''
        links.append('<a href="%s"%s>%s</a>' % (it['href'], mark, esc(it['label'])))
        panel.append('<a href="%s"%s>%s</a>' % (it['href'], mark, esc(it['label'])))
    return """<header class="nav" id="nav">
  <a class="nav-brand" href="/" aria-label="Viliusta MSD, į pradžią">
    <span class="nav-mark">
      <img class="lm-d" src="/logo-mark.png" alt="MSD monograma" width="44" height="44">
      <img class="lm-l" src="/logo-mark-light.png" alt="" width="44" height="44" aria-hidden="true">
    </span>
    <span>Viliusta <em>MSD</em></span>
  </a>
  <nav class="nav-links" aria-label="Pagrindinė navigacija">
    %s
    <a class="nav-tel" href="%s">%s</a>
    <button class="nav-menu" id="navmenu" type="button" aria-expanded="false" aria-controls="navpanel">Meniu</button>
  </nav>
  <div class="nav-panel" id="navpanel" hidden>
    %s
    <a class="np-tel" href="%s">%s</a>
  </div>
</header>""" % ('\n    '.join(links), SITE['tel_href'], esc(SITE['tel_display']),
                '\n    '.join(panel), SITE['tel_href'], esc(SITE['tel_display']))


def footer_html(path):
    cur = NAV_CURRENT.get(path)
    if path.startswith('/technikos/'):
        cur = '/technikos/'
    links = ''.join('<a href="%s"%s>%s</a>' % (
        it['href'], ' aria-current="page"' if it['href'] == cur else '', esc(it['label']))
        for it in SITE['nav'])
    return """<footer class="foot">
  <nav class="foot-nav" aria-label="Puslapiai">%s</nav>
  <img src="/logo-mark.png" alt="MSD monograma" width="30" height="30">
  <p>© %s MB Viliusta MSD · Meninis sienų dekoravimas · Kaunas</p>
  <a href="%s">%s</a>
</footer>""" % (links, YEAR, SITE['tel_href'], esc(SITE['tel_display']))


LIGHTBOX = """<dialog class="lb" id="lb" aria-label="Nuotraukos peržiūra">
  <button class="lb-x" id="lbx" aria-label="Uždaryti">Uždaryti</button>
  <img id="lbimg" src="" alt="Darbo nuotrauka padidinta" width="1440" height="1920">
  <p class="cap" id="lbcap"></p>
</dialog>"""


def breadcrumbs(items):
    els = []
    for i, (name, url) in enumerate(items, start=1):
        els.append({
            "@type": "ListItem", "position": i, "name": name, "item": HOST + url,
        })
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": els}
    return ('<script type="application/ld+json">\n%s\n</script>'
            % json.dumps(data, ensure_ascii=False, indent=1))


def shell(path, title, desc, body, crumbs, og_desc=None):
    url = HOST + path
    return """<!DOCTYPE html>
<html lang="lt">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta name="theme-color" content="#F2EEE6">
<meta property="og:type" content="article">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(ogdesc)s">
<meta property="og:image" content="%(host)s/og.jpg">
<meta property="og:url" content="%(url)s">
<meta property="og:locale" content="lt_LT">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" type="image/png" sizes="512x512" href="/favicon-512.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/playfair-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/playfair-latin-ext.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v=%(v)s">
<link rel="stylesheet" href="/assets/pages.css?v=%(v)s">
%(crumbs)s
</head>
<body class="pg">
<a class="skip" href="#turinys">Pereiti prie turinio</a>

%(nav)s

<main id="turinys">
%(body)s
</main>

%(foot)s

%(lb)s

<script src="/assets/lenis.min.js?v=%(v)s" defer></script>
<script src="/assets/site.js?v=%(v)s" defer></script>
<script src="/assets/pages.js?v=%(v)s" defer></script>
</body>
</html>
""" % dict(title=esc(title), desc=esc(desc), ogdesc=esc(og_desc or desc),
           url=url, host=HOST, crumbs=crumbs, nav=nav_html(path),
           body=body, foot=footer_html(path), lb=LIGHTBOX, v=ASSET_V)


# ----------------------------------------------------------------- blokai ----

def contact_block():
    return """<section class="pcontact" id="kontaktai" aria-label="Kontaktai">
  <div class="pc-in">
    %s
    <a class="tel-big pc-tel" href="%s">%s</a>
    <ul class="c-links pc-links">
      <li><a href="mailto:%s">%s</a></li>
      <li><a href="/#kontaktai">Rašyti užklausą</a></li>
      <li><a href="%s" rel="noopener" target="_blank">WhatsApp</a></li>
      <li><a href="%s" rel="noopener" target="_blank">Instagram</a></li>
      <li><a href="%s" rel="noopener" target="_blank">Facebook</a></li>
    </ul>
    <p class="c-area">%s · %s<br>%s</p>
  </div>
</section>""" % (h2(['Aptarkime', 'jūsų sieną']), SITE['tel_href'],
                 esc(SITE['tel_display']), SITE['email'], SITE['email'],
                 SITE['whatsapp'], SITE['instagram'], SITE['facebook'],
                 esc(SITE['person']), esc(SITE['area']),
                 esc(SITE['area_note']))


def facts_dl(facts, rename=None):
    rows = []
    for f in facts:
        k = f['k']
        if rename and k in rename:
            k = rename[k]
        rows.append('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(k), esc(f['v'])))
    if not rows:
        return ''
    return '<dl class="facts">%s</dl>' % ''.join(rows)


def price_note(d):
    n = (d or {}).get('note')
    return ('<small class="price-note">%s</small>' % esc(n)) if n else ''


def price_line(price, cls='tech-price'):
    if not price:
        return ''
    num = t(price).replace('nuo ', '')
    unit = price.get('unit', '') or ''
    return '<p class="%s">Kaina nuo <b>%s</b>%s</p>' % (
        cls, nbsp_price(num + unit), price_note(price))


DEEP_LINK_LABEL = {
    'uolu-imitacija': 'Daugiau apie uolų imitaciją',
    'molio-tinkas': 'Daugiau apie molio tinką',
    'dekoratyvinis-tinkas': 'Daugiau apie dekoratyvinį tinką',
    'teksturiniai-paveikslai': 'Daugiau apie tekstūrinius paveikslus',
}

H1_LINES = {
    '/technikos/': ['Sienų dekoravimo', 'technikos'],
    '/medziagos/': ['Medžiagos,', 'su kuriomis dirbame'],
    '/kainos/': ['Orientacinės', 'kainos'],
    'uolu-imitacija': ['Uolų imitacija', 'Kaune ir visoje', 'Lietuvoje'],
    'molio-tinkas': ['Molio tinkas sienoms', 'Kaune ir visoje', 'Lietuvoje'],
    'dekoratyvinis-tinkas': ['Dekoratyvinis', 'tinkavimas Kaune', 'ir visoje Lietuvoje'],
    'teksturiniai-paveikslai': ['Tekstūriniai', 'paveikslai pagal', 'užsakymą'],
}

H2_LINES = {
    'uolu-imitacija': ['Uolų imitacija'],
    'molio-tinkas': ['Molio tinkas'],
    'dekoratyvinis-tinkas': ['Dekoratyvinis tinkas'],
    'betono-imitacija': ['Betono imitacija'],
    'teksturiniai-paveikslai': ['Tekstūriniai', 'paveikslai'],
    'mikrocementas': ['Mikrocementas'],
    'dekoratyvinis-dazymas': ['Dekoratyvinis', 'dažymas'],
    'zidiniu-apdaila': ['Židinių apdaila'],
}

FACT_RENAME = {'teksturiniai-paveikslai': {'Dydžiai': 'Pavyzdžių dydžiai'}}


def deep_slugs():
    out = []
    for tech in TECH['techniques']:
        if tech.get('deep_page') and kept_count(tech['slug']) >= 8:
            out.append(tech['slug'])
    return out


# ------------------------------------------------------------ /technikos/ ----

LEAD_SIZES = '(min-width:1024px) 52vw, 100vw'
DETAIL_SIZES = '(min-width:1024px) 17vw, 34vw'
ROW_SIZES = '(min-width:1024px) 22vw, 78vw'


def chapter(tech, i, deep):
    slug = tech['slug']
    dark = i in (3, 6)
    mirror = (i % 2 == 0)
    lead, detail, gal = kept(slug)
    cls = 'tech ' + ('tech-b' if mirror else 'tech-a')
    if dark:
        cls += ' tech-dark'

    media = ['<div class="tech-media rv">']
    if lead:
        media.append(frame(lead, LEAD_SIZES, eager=(i == 1), cls='tech-lead', dark=dark))
    if detail:
        media.append(frame(detail, DETAIL_SIZES, cls='tech-detail', caption='', dark=dark))
    media.append('</div>')

    copy = ['<div class="tech-copy">']
    copy.append(h2_id(H2_LINES[slug], slug, dark=dark))
    copy.append('<p class="tech-sum">%s</p>' % esc(t(tech['summary'])))
    for p in tech['paragraphs'][:2]:
        copy.append('<p>%s</p>' % esc(t(p)))
    copy.append(facts_dl(tech['facts'], FACT_RENAME.get(slug)))
    copy.append(price_line(tech.get('price')))
    if slug in deep:
        copy.append('<a class="tlink" href="/technikos/%s/">%s</a>'
                    % (slug, esc(DEEP_LINK_LABEL[slug])))
    copy.append('</div>')

    row = ''
    if gal:
        allport = all(g['orientation'] == 'portrait' for g in gal[:4])
        n = 3 if allport else 4
        pick = gal[:n]
        row = '<div class="tech-row cols-%d rv">%s</div>' % (
            len(pick), ''.join(frame(g, ROW_SIZES, dark=dark) for g in pick))

    return '<section class="%s" aria-labelledby="%s">%s%s%s</section>' % (
        cls, slug, ''.join(media), ''.join(copy), row)


def build_hub():
    page = TECH['page']
    deep = deep_slugs()

    rows = []
    plates = []
    for j, tech in enumerate(TECH['techniques']):
        slug = tech['slug']
        href = '/technikos/%s/' % slug if slug in deep else '#%s' % slug
        pr = tech.get('price')
        pr_html = ('<span class="tix-price">%s%s</span>'
                   % (nbsp_price(t(pr) + (pr.get('unit') or '')),
                      price_note(pr))) if pr else ''
        rows.append(
            '<li class="tix-row"><a href="%s" data-slug="%s">'
            '<span class="tix-name">%s</span>%s</a></li>'
            % (href, slug, esc(tech['name']), pr_html))
        _l, det, _g = kept(slug)
        if det:
            plates.append('<div class="tix-img%s" data-slug="%s">%s</div>' % (
                ' on' if j == 0 else '', slug,
                picture(det, '(min-width:1024px) 34vw, 1px')))

    opener = """<section class="popen">
  <div class="popen-head">
    %s
    <div class="popen-lead">
      <p class="pt-lead">%s</p>
      <p class="pt-intro rv">%s</p>
    </div>
  </div>
  <div class="tix-wrap">
    <ul class="tix" id="tix">%s</ul>
    <div class="tix-plate" id="tixplate" aria-hidden="true">%s</div>
  </div>
</section>""" % (
        h1(H1_LINES['/technikos/']),
        esc(t(page['lead'])),
        ' '.join(esc(t(x)) for x in page['intro']),
        ''.join(rows), ''.join(plates))

    chapters = ''.join(chapter(tech, i, deep)
                       for i, tech in enumerate(TECH['techniques'], start=1))

    body = opener + chapters + contact_block()
    crumbs = breadcrumbs([('Pradžia', '/'), ('Technikos', '/technikos/')])
    return shell('/technikos/', page['title'], page['meta_description'], body, crumbs,
                 og_desc=t(page['lead']))


# ------------------------------------------------------- /technikos/<slug>/ --

DEEP_LEAD_SIZES = '(min-width:1024px) 44vw, 100vw'
DEEP_DETAIL_SIZES = '(min-width:1024px) 15vw, 34vw'
DEEP_GAL_SIZES = '(min-width:1024px) 27vw, (min-width:641px) 30vw, 44vw'


def build_deep(tech, deep):
    slug = tech['slug']
    d = tech['deep']
    lead, detail, gal = kept(slug)

    left = ['<div class="dopen-copy">']
    left.append(h1(H1_LINES[slug]))
    left.append('<p class="pt-lead">%s</p>' % esc(t(tech['summary'])))
    left.append(facts_dl(tech['facts'], FACT_RENAME.get(slug)))
    left.append(price_line(tech.get('price'), cls='tech-price'))
    left.append('<a class="btn" href="/#kontaktai">Aptarti projektą</a>')
    left.append('</div>')

    media = ['<div class="dopen-media rv">']
    if lead:
        media.append(frame(lead, DEEP_LEAD_SIZES, eager=True, cls='dopen-lead'))
    if detail:
        media.append(frame(detail, DEEP_DETAIL_SIZES, cls='dopen-detail', caption=''))
    media.append('</div>')

    parts = ['<section class="dopen">%s%s</section>' % (''.join(left), ''.join(media))]

    # tekstas: gilieji paragrafai
    paras = [t(p) for p in d.get('paragraphs', [])]
    if paras:
        col = ''.join('<p>%s</p>' % esc(p) for p in paras)
        parts.append('<section class="dtext rv"><div class="dtext-in">%s</div></section>' % col)

    proc = [t(p) for p in tech.get('process', [])]
    if len(proc) >= 2:
        items = ''.join('<li>%s</li>' % esc(p) for p in proc)
        parts.append('<section class="dproc rv" aria-labelledby="kaip-vyksta">'
                     '%s<ol class="hlist">%s</ol></section>'
                     % (h2_id(['Kaip vyksta'], 'kaip-vyksta'), items))

    if gal:
        figs = []
        for g in gal:
            cls = 'sq' if g['orientation'] == 'square' else ''
            figs.append(frame(g, DEEP_GAL_SIZES, cls=cls))
        parts.append('<section class="dgal-wrap" aria-labelledby="darbai-%s">'
                     '%s<div class="dgal">%s</div></section>'
                     % (slug, h2_id(['Darbai'], 'darbai-%s' % slug), ''.join(figs)))

    ex = [t(x) for x in tech.get('examples', [])]
    men = [(m['name'], t(m)) for m in TECH['mentions'] if m['attached_to'] == slug]
    if ex or men:
        items = ''.join('<li>%s</li>' % esc(x) for x in ex)
        items += ''.join('<li><span class="ex-name">%s</span>%s</li>' % (esc(n), esc(x))
                         for n, x in men)
        parts.append('<section class="dex rv" aria-labelledby="pvz-%s">'
                     '%s<ul class="hlist">%s</ul></section>'
                     % (slug, h2_id(['Pavyzdžiai'], 'pvz-%s' % slug), items))

    others = []
    for o in TECH['techniques']:
        if o['slug'] == slug:
            continue
        if o['slug'] in deep:
            others.append('<a href="/technikos/%s/">%s</a>' % (o['slug'], esc(o['name'])))
    others.append('<a href="/technikos/">Visos technikos</a>')
    parts.append('<section class="dnext rv" aria-labelledby="kitos-%s">'
                 '%s<div class="dnext-links">%s</div></section>'
                 % (slug, h2_id(['Kitos technikos'], 'kitos-%s' % slug), ''.join(others)))

    parts.append(contact_block())

    crumbs = breadcrumbs([('Pradžia', '/'), ('Technikos', '/technikos/'),
                          (tech['name'], '/technikos/%s/' % slug)])
    return shell('/technikos/%s/' % slug, d['title'], d['meta_description'],
                 ''.join(parts), crumbs, og_desc=t(tech['summary']))


# ------------------------------------------------------------ /medziagos/ ----

MAT_THUMB = {
    'mr-clay': ('home', 'm-molis'),
    'valpaint-meteor': ('home', 'm-zidinys'),
    'cimentart': ('tech', ('mikrocementas', '04')),
    'i-beton': None,
    'e-volution': None,
    'dekoratyviniai-dazai': ('home', 'm-dazai'),
    'dhibli': None,
    'fosil': ('mat', '03'),
    'kalkinis-tinkas': None,
    'travertino-tinkas': ('tech', ('dekoratyvinis-tinkas', '05')),
    'zerutis': ('mat', '07'),
    'kvarcinis-smelis': None,
}

TECH_NAME = {tt['slug']: tt['name'] for tt in TECH['techniques']}


def mat_photo(nn):
    for p in PHOTOS['materials']:
        if p['nn'] == nn:
            return p
    raise KeyError(nn)


def thumb_photo(slug):
    ent = MAT_THUMB.get(slug)
    if not ent:
        return None
    kind, key = ent
    if kind == 'home':
        return home_photo(key)
    if kind == 'mat':
        return mat_photo(key)
    return by_nn(key[0])[key[1]]


def tech_href(slug, deep):
    return '/technikos/%s/' % slug if slug in deep else '/technikos/#%s' % slug


def build_medziagos(deep):
    page = MAT['page']
    parts = []

    parts.append("""<section class="popen popen-tight">
  <div class="popen-head">
    %s
    <div class="popen-lead">
      <p class="pt-lead">%s</p>
      <p class="pt-intro rv">%s</p>
    </div>
  </div>
</section>""" % (h1(H1_LINES['/medziagos/']), esc(t(page['lead'])),
                 ' '.join(esc(t(x)) for x in page['intro'])))

    blocks = []
    for m in MAT['materials']:
        slug = m['slug']
        ph = thumb_photo(slug)
        head = ['<div class="mb-head">']
        head.append('<h3 class="mb-name">%s</h3>' % esc(m['name']))
        head.append('<p class="mb-kind">%s</p>' % esc(m['kind']))
        if m.get('used_for'):
            head.append('<p class="mb-use">Naudojama: <a href="%s">%s</a></p>'
                        % (tech_href(m['used_for'], deep), esc(TECH_NAME[m['used_for']])))
        head.append('</div>')
        body = ['<div class="mb-body">']
        for p in m['paragraphs']:
            body.append('<p>%s</p>' % esc(t(p)))
        if slug == 'dekoratyviniai-dazai':
            notes = ''.join(
                '<li><span class="ex-name">%s</span>%s</li>' % (esc(b['name']), esc(t(b)))
                for b in m.get('brand_notes', []))
            if notes:
                body.append('<ul class="hlist mb-brands">%s</ul>' % notes)
        elif slug != 'mr-clay' and m.get('properties'):
            props = ''.join('<li>%s</li>' % esc(t(p)) for p in m['properties'])
            body.append('<ul class="hlist mb-props">%s</ul>' % props)
        if m.get('colors') and slug != 'mr-clay':
            body.append('<p class="mb-col">Spalvos: %s</p>'
                        % esc(', '.join(t(c) for c in m['colors'])))
        body.append('</div>')
        if ph:
            blocks.append('<li class="mb rv"><div class="mb-th">%s</div>%s%s</li>'
                          % (picture(ph, '160px'), ''.join(head), ''.join(body)))
        else:
            blocks.append('<li class="mb mb-nothumb rv">%s%s</li>'
                          % (''.join(head), ''.join(body)))
    parts.append('<section class="mlist-wrap"><ul class="mlist">%s</ul></section>'
                 % ''.join(blocks))

    dazai = next(m for m in MAT['materials'] if m['slug'] == 'dekoratyviniai-dazai')
    props = ''.join('<li>%s</li>' % esc(t(p)) for p in dazai['properties'])
    parts.append("""<section class="mdark" aria-labelledby="dazu-savybes">
  <div class="mdark-copy">
    %s
    <ul class="hlist hlist-dark mdark-cols">%s</ul>
  </div>
  %s
</section>""" % (h2_id(['Dekoratyvinių dažų', 'savybės'], 'dazu-savybes', dark=True),
                 props,
                 plain_figure(home_photo('m-dazai'), '(min-width:1024px) 32vw, 100vw',
                              cls='mdark-fig', caption='', dark=True)))

    clay = next(m for m in MAT['materials'] if m['slug'] == 'mr-clay')
    cprops = ''.join('<li>%s</li>' % esc(t(p)) for p in clay['properties'])
    ccols = ', '.join(t(c) for c in clay.get('colors', []))
    clay_photo = by_nn('molio-tinkas')['06']
    parts.append("""<section class="mclay" aria-labelledby="molio-tinkas-med">
  <div class="mclay-copy">
    %s
    <ul class="hlist">%s</ul>
    %s
    <p class="mb-use">Naudojama: <a href="%s">Molio tinkas</a></p>
  </div>
  %s
</section>""" % (h2_id(['Molio tinkas'], 'molio-tinkas-med'), cprops,
                 ('<p class="mb-col">Spalvos: %s</p>' % esc(ccols)) if ccols else '',
                 tech_href('molio-tinkas', deep),
                 frame(clay_photo, '(min-width:1024px) 36vw, 100vw', cls='mclay-fig')))

    parts.append('<section class="mquote rv"><blockquote class="pquote"><p>%s</p>'
                 '<cite>%s</cite></blockquote></section>'
                 % (esc('„%s“' % t(MAT['quote']).rstrip('.')), esc(SITE['brand'])))

    care = ' '.join(t(c) for c in MAT['care'])
    parts.append('<section class="mcare rv" aria-labelledby="prieziura">'
                 '%s<p>%s</p></section>'
                 % (h2_id(['Priežiūra'], 'prieziura'), esc(care)))

    parts.append(contact_block())
    crumbs = breadcrumbs([('Pradžia', '/'), ('Medžiagos', '/medziagos/')])
    return shell('/medziagos/', page['title'], page['meta_description'],
                 ''.join(parts), crumbs, og_desc=t(page['lead']))


# --------------------------------------------------------------- /kainos/ ----

KAINOS_THUMB = {
    'uolu-imitacija': ('uolu-imitacija', '02'),
    'molio-tinkas': ('molio-tinkas', '06'),
    'dekoratyvinis-tinkas': ('dekoratyvinis-tinkas', '02'),
    'dekoratyvinis-dazymas': ('dekoratyvinis-dazymas', '02'),
    'zidiniu-apdaila': ('zidiniu-apdaila', '02'),
}


def build_kainos(deep):
    page = KAINOS['page']
    parts = []
    parts.append("""<section class="popen popen-tight">
  <div class="popen-head">
    %s
    <div class="popen-lead">
      <p class="pt-lead">%s</p>
    </div>
  </div>
</section>""" % (h1(H1_LINES['/kainos/']), esc(t(page['lead']))))

    rows = []
    for r in KAINOS['rows']:
        tk = r.get('technique')
        if tk and tk in KAINOS_THUMB:
            ph = by_nn(KAINOS_THUMB[tk][0])[KAINOS_THUMB[tk][1]]
        else:
            ph = home_photo('m-paveikslai')
        body = ('<div class="mat-body"><h3>%s</h3><p>%s</p></div>'
                % (esc(r['service']), esc(t(r['description']))))
        price = ('<p class="mat-price">nuo <b>%s</b>%s</p>'
                 % (nbsp_price(t(r['price']).replace('nuo ', '') + (r.get('unit') or '')),
                    price_note(r)))
        th = '<div class="mat-th">%s</div>' % picture(ph, '160px')
        if tk:
            rows.append('<li class="k-row"><a class="mat-row" href="%s">%s%s%s</a></li>'
                        % (tech_href(tk, deep), th, body, price))
        else:
            rows.append('<li class="k-row"><div class="mat-row">%s%s%s</div></li>'
                        % (th, body, price))
    parts.append('<section class="klist-wrap"><ul class="mat-list klist">%s</ul>'
                 '<p class="k-note-line">%s</p></section>'
                 % (''.join(rows), esc(t(page['intro'][0]))))

    proc = KAINOS['process']
    cols = ''.join('<div class="kp-col"><p>%s</p></div>' % esc(cap_first(t(p)))
                   for p in proc[:3])
    tail = t(proc[3]) if len(proc) > 3 else ''
    parts.append('<section class="kproc rv" aria-labelledby="kaip-vyksta">'
                 '%s<div class="kp-cols">%s</div>%s</section>'
                 % (h2_id(['Kaip vyksta'], 'kaip-vyksta'), cols,
                    ('<p class="kp-tail">%s</p>' % esc(tail)) if tail else ''))

    rev = KAINOS['review']
    note = t(KAINOS.get('note'))
    parts.append('<section class="krev rv"><blockquote class="pquote">'
                 '<p>%s</p><cite>%s · %s</cite></blockquote>%s</section>'
                 % (esc('„%s“' % t(rev)), esc(rev['author']), esc(rev['year']),
                    ('<p class="k-note">%s</p>' % esc(note)) if note else ''))

    parts.append(contact_block())
    crumbs = breadcrumbs([('Pradžia', '/'), ('Kainos', '/kainos/')])
    return shell('/kainos/', page['title'], page['meta_description'],
                 ''.join(parts), crumbs, og_desc=t(page['lead']))


# --------------------------------------------------------------- sitemap -----

def build_sitemap(deep):
    urls = ['/'] + ['/technikos/'] + ['/technikos/%s/' % s for s in deep] + \
           ['/medziagos/', '/kainos/']
    items = ''.join(
        '  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n  </url>\n'
        % (HOST, u, LASTMOD) for u in urls)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            '%s</urlset>\n' % items)


# ------------------------------------------------------------------ write ----

def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    old = None
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            old = f.read()
    if old == text:
        print('  =  %s' % rel)
        return
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    print('  ->  %s' % rel)


def stamp_index():
    """index.html asset nuorodos gauna ta pacia versija kaip generuoti puslapiai."""
    p = os.path.join(ROOT, 'index.html')
    with open(p, encoding='utf-8') as f:
        s = f.read()
    new = re.sub(r'(/assets/(?:site\.css|pages\.css|lenis\.min\.js|site\.js|pages\.js))(\?v=[0-9a-f]+)?',
                 lambda m: '%s?v=%s' % (m.group(1), ASSET_V), s)
    if new != s:
        with open(p, 'w', encoding='utf-8') as f:
            f.write(new)
        print('  ->  index.html (asset v=%s)' % ASSET_V)
    else:
        print('   =  index.html')


def main():
    global ASSET_V
    ASSET_V = asset_v()
    deep = deep_slugs()
    print('Gilieji puslapiai (deep_page true IR >=8 paliktos nuotraukos):')
    for tech in TECH['techniques']:
        s = tech['slug']
        n = kept_count(s)
        ok = tech.get('deep_page') and n >= 8
        print('  %-24s deep_page=%-5s nuotraukos=%2d  -> %s'
              % (s, tech.get('deep_page'), n, 'GILUS PUSLAPIS' if ok else 'tik hub sekcija'))
    print('Isbrauktos nuotraukos:')
    for (s, nn), why in sorted(EXCLUDE_WHY.items()):
        print('  %s-%s: %s' % (s, nn, why))
    print('Failai:')

    reset_caps()
    write('technikos/index.html', build_hub())
    for tech in TECH['techniques']:
        if tech['slug'] in deep:
            reset_caps()
            write('technikos/%s/index.html' % tech['slug'], build_deep(tech, deep))
    reset_caps()
    write('medziagos/index.html', build_medziagos(deep))
    reset_caps()
    write('kainos/index.html', build_kainos(deep))
    write('sitemap.xml', build_sitemap(deep))
    stamp_index()


if __name__ == '__main__':
    main()
