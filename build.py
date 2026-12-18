"""Generate static, crawlable pages from data.json.

Run after any change to data.json:  python3 build.py
Writes centre/<id>/index.html, state/<slug>/index.html, sitemap.xml, robots.txt,
and the static state links in index.html's footer.
"""
import json, re, html, shutil, datetime
from pathlib import Path

ROOT = Path(__file__).parent
BASE = 'https://labs.flugelsoft.com/india-atal-incubation-centres/'
TODAY = datetime.date.today().isoformat()
TYPES = {'AIC': 'Atal Incubation Centre', 'EIC': 'Established Incubation Centre', 'ACIC': 'Atal Community Innovation Centre'}
STAGES = {'idea': 'Idea', 'prototype': 'Prototype', 'early-revenue': 'Early revenue', 'growth': 'Growth'}
LOGO = ('<svg viewBox="0 0 64 64" width="40" height="40" aria-hidden="true"><rect width="64" height="64" rx="12" fill="#13242e"/>'
        '<rect x="8" y="9" width="14" height="14" rx="2" fill="#d6127e"/><rect x="25" y="9" width="14" height="14" rx="2" fill="#ff5fb0"/>'
        '<rect x="42" y="9" width="14" height="14" rx="2" fill="#d6127e"/><rect x="16.5" y="26" width="14" height="14" rx="2" fill="#ff5fb0"/>'
        '<rect x="33.5" y="26" width="14" height="14" rx="2" fill="#d6127e"/><rect x="25" y="43" width="14" height="14" rx="2" fill="#fbfbf2"/></svg>')

e = lambda v: html.escape(str(v or ''), quote=True)
slug = lambda t: re.sub(r'[^a-z0-9]+', '-', str(t).lower().replace('&', 'and')).strip('-')
url = lambda u: e(u) if re.match(r'https?://', u or '', re.I) else ''
plural = lambda n, w: f'{n} {w}' + ('' if n == 1 else 's')
def clip(t, n=155):
    t = re.sub(r'\s+', ' ', t or '').strip()
    return t if len(t) <= n else t[:n - 1].rsplit(' ', 1)[0] + '…'


def page(path, title, desc, body, crumbs, ld):
    canon = BASE + path
    up = '../' * path.count('/')
    ld_all = [ld, {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': BASE + p} for i, (n, p) in enumerate(crumbs)]}]
    crumb_html = ' › '.join(f'<a href="{up}{p}">{e(n)}</a>' if i < len(crumbs) - 1 else f'<span aria-current="page">{e(n)}</span>'
                            for i, (n, p) in enumerate(crumbs))
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="author" content="Kalyanjit Hatibaruah, Ron Hatibaruah">
<link rel="canonical" href="{canon}">
<link rel="icon" href="{up}favicon.ico" sizes="any">
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png">
<link rel="manifest" href="{up}site.webmanifest">
<meta name="theme-color" content="#bfe3ee">
<meta property="og:type" content="website">
<meta property="og:site_name" content="AIC Directory">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{BASE}assets/og-image.png">
<meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Overpass:wght@400;600;800&display=swap">
<link rel="stylesheet" href="{up}assets/site.css">
<script type="application/ld+json">{json.dumps(ld_all, ensure_ascii=False)}</script>
</head>
<body>
<header class="band"><div class="wrap">
<div class="top"><a class="brand" href="{up}">{LOGO}<span><b>AIC Directory</b><small>India's Atal incubation centres</small></span></a>
<nav class="topnav" aria-label="Site"><a href="{up}">Centres</a><a href="{up}#finder">Program finder</a><a href="{up}flugelsoft-labs/">Flugelsoft Labs</a><a href="{up}flugelsoft-labs/#contact">Contact us</a></nav></div>
<nav class="crumbs" aria-label="Breadcrumb">{crumb_html}</nav>
{body[0]}
</div></header>
<main class="band"><div class="wrap">
{body[1]}
</div></main>
<footer class="band"><div class="wrap">
<p><b>Disclaimer.</b> An independent compilation for general information only. It is not an official website of, and is not endorsed by, the Atal Innovation Mission, NITI Aayog or any centre listed. Details change often: confirm with the official source before applying. Nothing here is legal, financial or investment advice.</p>
<p>Author: <a href="https://linkedin.com/in/kalyanjit" rel="noopener">Kalyanjit Hatibaruah</a> / <a href="https://linkedin.com/in/ronhatibaruah" rel="noopener">Ron Hatibaruah</a></p>
<p>© 2026 Flugelsoft Labs. All rights reserved.</p>
</div></footer>
</body>
</html>
'''


def centre_page(c, peers):
    st = slug(c['state'])
    loc = ', '.join(x for x in (c.get('city'), c['state']) if x)
    title = f"{c['name']}, {c.get('city') or c['state']}: programs, startups and how to apply"
    desc = clip(c.get('about') or f"{c['name']} is an {TYPES.get(c['type'], '')} in {loc}. See its programs, eligibility, incubated startups and how to apply.")
    tags = ''.join([f'<li class="tag t">{e(c["type"])}</li>', f'<li class="tag">{e(TYPES.get(c["type"], ""))}</li>']
                   + [f'<li class="tag">{e(s)}</li>' for s in c.get('sectors', [])]
                   + [f'<li class="tag">{e(STAGES.get(s, s))} stage</li>' for s in c.get('stages', [])])
    head = (f'<h1>{e(c["name"])}</h1><p class="lead">{e(" · ".join(x for x in (c.get("host"), loc) if x))}'
            f'{" · since " + e(c["year"]) if c.get("year") else ""}</p><ul class="tags">{tags}</ul>')
    out = [f'<p>{e(c["about"])}</p>'] if c.get('about') else []
    out.append('<h2>Programs</h2>')
    if c.get('programs'):
        for p in c['programs']:
            rows = [('Who can apply', p.get('eligibility')), ('Benefits', p.get('benefits')), ('Duration', p.get('duration')),
                    ('Equity / fees', ' · '.join(x for x in (p.get('equity'), p.get('fees')) if x)), ('Status', p.get('status'))]
            dl = ''.join(f'<dt>{k}</dt><dd>{e(v)}</dd>' for k, v in rows if v)
            link = f'<p><a href="{url(p.get("applyUrl"))}" rel="noopener">Program page or application</a></p>' if url(p.get('applyUrl')) else ''
            out.append(f'<div class="prog"><h3>{e(p["name"])}</h3>{"<dl>" + dl + "</dl>" if dl else ""}{link}</div>')
    else:
        out.append('<p>No program details are published online. Contact the centre directly.</p>')
    out.append('<h2>Notable incubated startups</h2>')
    if c.get('startups'):
        li = ''.join(f'<li><b>{f"<a href=\"{url(s.get("url"))}\" rel=\"noopener\">{e(s["name"])}</a>" if url(s.get("url")) else e(s["name"])}</b>'
                     f'{" · " + e(s["sector"]) if s.get("sector") else ""}{": " + e(s["desc"]) if s.get("desc") else ""}</li>' for s in c['startups'])
        out.append(f'<ul class="list">{li}</ul>')
    else:
        out.append('<p>No startup list found online.</p>')
    if url(c.get('portfolioUrl')):
        out.append(f'<p><a href="{url(c["portfolioUrl"])}" rel="noopener">Full portfolio on the centre\'s site</a></p>')
    out.append('<h2>Contact</h2>')
    if url(c.get('website')): out.append(f'<p>Website: <a href="{url(c["website"])}" rel="noopener">{e(c["website"])}</a></p>')
    if c.get('contact'): out.append(f'<p>{e(c["contact"])}</p>')
    if not url(c.get('website')) and not c.get('contact'): out.append('<p>No website found.</p>')
    if peers:
        li = ''.join(f'<li><a href="../{p["id"]}/">{e(p["name"])}</a><p>{e(TYPES.get(p["type"], ""))} · {e(p.get("city"))}</p></li>' for p in peers)
        out.append(f'<h2>Other centres in {e(c["state"])}</h2><ul class="cards">{li}</ul>')
    out.append(f'<a class="cta" href="../../#finder">Find programs that fit your startup</a>')
    if c.get('sources'):
        out.append('<h2>Sources</h2><p class="src">' + '<br>'.join(f'<a href="{url(s)}" rel="noopener nofollow">{e(s)}</a>' for s in c['sources'] if url(s))
                   + f'</p><p class="src">Checked {e(c.get("asOf"))}</p>')
    ld = {'@context': 'https://schema.org', '@type': 'Organization', 'name': c['name'], 'description': c.get('about') or desc,
          'url': c.get('website') or BASE + f'centre/{c["id"]}/', 'mainEntityOfPage': BASE + f'centre/{c["id"]}/',
          'address': {'@type': 'PostalAddress', 'addressLocality': c.get('city') or '', 'addressRegion': c['state'], 'addressCountry': 'IN'}}
    if c.get('host'): ld['parentOrganization'] = {'@type': 'Organization', 'name': c['host']}
    if c.get('year'): ld['foundingDate'] = str(c['year'])
    return page(f'centre/{c["id"]}/', title, desc, (head, '\n'.join(out)),
                [('Home', ''), (c['state'], f'state/{st}/'), (c['name'], f'centre/{c["id"]}/')], ld)


def state_page(state, cs):
    n = len(cs); counts = {t: sum(c['type'] == t for c in cs) for t in TYPES}
    mix = ', '.join(f'{v} {k}{"s" if v != 1 else ""}' for k, v in counts.items() if v)
    title = f'Atal incubation centres in {state}: {n} AIM-backed incubators and their programs'
    desc = clip(f'All {n} Atal Innovation Mission incubation centres in {state} ({mix}): programs, sectors, eligibility, incubated startups and how to apply.')
    head = f'<h1>Atal incubation centres in {e(state)}</h1><p class="lead">{n} centre{"s" if n != 1 else ""} backed by the Atal Innovation Mission: {e(mix)}.</p>'
    li = ''.join(f'<li><a href="../../centre/{c["id"]}/">{e(c["name"])}</a><p>{e(TYPES.get(c["type"], ""))} · {e(c.get("city"))}'
                 f'{" · " + e(", ".join(c["sectors"][:3])) if c.get("sectors") else ""}</p><p>{plural(len(c.get("programs", [])), "program")} · {plural(len(c.get("startups", [])), "startup")} listed</p></li>'
                 for c in cs)
    body = f'<ul class="cards">{li}</ul><a class="cta" href="../../#finder">Find programs that fit your startup</a>'
    ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': f'Atal incubation centres in {state}', 'numberOfItems': n,
          'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': BASE + f'centre/{c["id"]}/', 'name': c['name']} for i, c in enumerate(cs)]}
    return page(f'state/{slug(state)}/', title, desc, (head, body), [('Home', ''), (state, f'state/{slug(state)}/')], ld)


def main():
    d = json.loads((ROOT / 'data.json').read_text())
    C = sorted(d['centres'], key=lambda c: (c['state'], c['name']))
    states = sorted({c['state'] for c in C})
    for sub in ('centre', 'state'):
        shutil.rmtree(ROOT / sub, ignore_errors=True)
    urls = [BASE, BASE + 'flugelsoft-labs/']
    for s in states:
        cs = [c for c in C if c['state'] == s]
        out = ROOT / 'state' / slug(s) / 'index.html'; out.parent.mkdir(parents=True); out.write_text(state_page(s, cs)); urls.append(BASE + f'state/{slug(s)}/')
        for c in cs:
            peers = [p for p in cs if p['id'] != c['id']][:8]
            out = ROOT / 'centre' / c['id'] / 'index.html'; out.parent.mkdir(parents=True); out.write_text(centre_page(c, peers)); urls.append(BASE + f'centre/{c["id"]}/')
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + ''.join(f'  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod><priority>{"1.0" if u == BASE else "0.8" if "/state/" in u else "0.6"}</priority></url>\n' for u in urls)
        + '</urlset>\n')
    (ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n')
    # static footer state links in index.html, so crawlers find them without JavaScript
    idx = ROOT / 'index.html'; s = idx.read_text()
    links = ''.join(f'<li><a href="{BASE}state/{slug(x)}/">{e(x)}</a></li>' for x in states)
    s = re.sub(r'<ul class="states" id="stateLinks">.*?</ul>', f'<ul class="states" id="stateLinks">{links}</ul>', s, flags=re.S)
    idx.write_text(s)
    print(f'{len(states)} state pages, {len(C)} centre pages, {len(urls)} sitemap URLs')


if __name__ == '__main__':
    main()
