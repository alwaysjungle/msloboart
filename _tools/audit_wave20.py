#!/usr/bin/env python3
"""Full-site QA audit (wave 20). Usage: audit_wave20.py [site_dir]. Exit 1 on failure."""
import os, re, sys, json, glob, urllib.parse, xml.dom.minidom
S = sys.argv[1] if len(sys.argv) > 1 else '/workspace/pod_art/road_to_100_fame/site'
BANNED = ['hand-painted', 'hand painted', 'finished by hand', 'original painting', 'ai art', 'ai-assisted', 'ai assisted']
TXT = ('.html', '.txt', '.md', '.xml', '.json', '.js', '.css', '.svg')
files = []
for r, d, fs in os.walk(S):
    d[:] = [x for x in d if x not in ('.git', 'img')]
    for f in fs:
        if f.endswith(TXT): files.append(os.path.join(r, f))
fail = {}
def bad(k, m): fail.setdefault(k, []).append(m)
htmls = [f for f in files if f.endswith('.html')]
for f in files:
    s = open(f, encoding='utf8', errors='ignore').read(); rel = os.path.relpath(f, S); low = s.lower()
    if '/_tools/' in f or rel.startswith('_tools'): continue
    for b in BANNED:
        if re.search(r'(?<![a-z])' + re.escape(b) + r'(?![a-z])', low): bad('banned:' + b, rel)
    for m in re.finditer(r'https?://(?:www\.)?zazzle\.com[^\s"\'<>)]*', s):
        if '?' in m.group(0) or '&amp;' in m.group(0): bad('zazzle_query', rel + ' ' + m.group(0)[:100])
    if 'substack' in low and not rel.startswith('assets/site.css'): bad('substack', rel)
# internal links
exists_cache = {}
def resolves(path):
    if path in exists_cache: return exists_cache[path]
    p = os.path.join(S, path.lstrip('/'))
    ok = os.path.isfile(p) or (os.path.isdir(p) and os.path.isfile(os.path.join(p, 'index.html')))
    exists_cache[path] = ok; return ok
nlinks = 0
for f in htmls:
    rel = os.path.relpath(f, S); s = open(f, encoding='utf8').read()
    base = '/msloboart/' + os.path.dirname(rel) + '/'
    for m in re.finditer(r'(?:href|src)="([^"]*)"', s):
        u = m.group(1).replace('&amp;', '&')
        if not u or re.search(r"[\'\$\{\+]", u) or u.startswith(('http', 'mailto:', 'tel:', '#', 'data:', 'javascript:', '//')): continue
        u = u.split('#')[0].split('?')[0]
        if not u: continue
        full = urllib.parse.urljoin('https://x' + base, u); path = urllib.parse.urlparse(full).path
        if not path.startswith('/msloboart/'): bad('link_outside_base', rel + ' ' + u); continue
        nlinks += 1
        if not resolves(path[len('/msloboart/'):]): bad('broken_link', rel + ' -> ' + u)
# xml / json
for x in ('sitemap.xml', 'feed.xml'):
    try: xml.dom.minidom.parse(os.path.join(S, x))
    except Exception as e: bad('xml_invalid', x + ' ' + str(e))
try: json.load(open(os.path.join(S, 'products.json'), encoding='utf8'))
except Exception as e: bad('json_invalid', 'products.json ' + str(e))
# JSON-LD on all html
nld = 0
for f in htmls:
    s = open(f, encoding='utf8').read()
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)<\/script>', s, re.S):
        nld += 1
        try: json.loads(m.group(1))
        except Exception as e: bad('jsonld_invalid', os.path.relpath(f, S) + ' ' + str(e)[:60])
# analytics + hud
for f in htmls:
    rel = os.path.relpath(f, S); s = open(f, encoding='utf8').read()
    if rel.startswith(('hud/', '_tools/')):
        if rel.startswith('hud/') and ('gc.zgo.at' in s or 'mslobo-analytics' in s): bad('hud_tracked', rel)
        continue
    if 'mslobo-analytics' not in s or s.count('gc.zgo.at') != 1: bad('analytics_missing', rel)
if not os.path.exists(os.path.join(S, 'hud/index.html')): bad('hud_missing', 'hud/index.html')
# nav trade links
for f in htmls:
    rel = os.path.relpath(f, S); s = open(f, encoding='utf8').read()
    if re.search(r'<a href="[^"]*trade/">Trade</a>', s) and not rel.startswith('hud/'): bad('trade_nav', rel)
# new pages
NEW = json.load(open('/tmp/w20_slugs.json')) if os.path.exists('/tmp/w20_slugs.json') else []
prods = {p['slug']: p for p in json.load(open(os.path.join(S, 'products.json')))['prints']}
sm = open(os.path.join(S, 'sitemap.xml'), encoding='utf8').read(); l1 = open(os.path.join(S, 'llms.txt'), encoding='utf8').read(); l2 = open(os.path.join(S, 'llms-full.txt'), encoding='utf8').read()
ci = open(os.path.join(S, 'collections/index.html'), encoding='utf8').read()
for sl in NEW:
    p = os.path.join(S, 'collections', sl, 'index.html')
    if not os.path.exists(p): bad('new_missing', sl); continue
    s = open(p, encoding='utf8').read()
    if '/msloboart/art/courage/' in s or 'visualizer/?art=courage' in s or 'COURAGE' in s: bad('courage_in_new', sl)
    for k in ('"@type": "CollectionPage"', '"@type": "BreadcrumbList"', '"@type": "ItemList"', '"@type": "Product"'):
        if k not in s: bad('jsonld_missing', sl + ' ' + k)
    if '/msloboart/visualizer/"' not in s or '/msloboart/room-check/"' not in s: bad('cta_missing', sl)
    if 'redbubble' in s.lower() or 'HB-193' in s: bad('redbubble', sl)
    for art in set(re.findall(r'/msloboart/art/([a-z0-9-]+)/', s)):
        if art not in prods: bad('unknown_art', sl + ' ' + art)
        elif not prods[art].get('lowest_checked_usd_price'): bad('unpriced_art', sl + ' ' + art)
    for chk, name in ((sm, 'sitemap'), (l1, 'llms.txt'), (l2, 'llms-full.txt')):
        if '/collections/%s/' % sl not in chk: bad('not_in_' + name, sl)
    if 'collections/%s/' % sl not in ci: bad('not_in_hub', sl)
# courage in featured packs: any collection page other than word-posters*/index? (report only: pages linking courage)
print('files scanned', len(files), '| html', len(htmls), '| internal links checked', nlinks, '| json-ld blocks', nld)
if fail:
    for k, v in fail.items(): print('FAIL', k, len(v), v[:6])
    sys.exit(1)
print('AUDIT PASS: 0 banned phrases, 0 zazzle query params, 0 broken internal links, 0 substack refs, valid XML/JSON/JSON-LD, analytics on all public pages, hud untracked')
