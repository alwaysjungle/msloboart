#!/usr/bin/env python3
"""Idempotent post-build injector: adds GoatCounter + shared outbound tracker to every public
HTML page in site/. Skips site/hud/ (private HUD must never count itself) and site/_tools/.
Usage: python3 tools/inject_analytics.py [site_dir]   (re-run after any rebuild)"""
import os, re, sys
SITE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
SITE = os.path.normpath(SITE)
if os.path.basename(SITE) == '_tools':
    SITE = os.path.dirname(SITE)
import subprocess
_nc = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nav_cleanup.py')
if os.path.exists(_nc): subprocess.run([sys.executable, _nc, SITE], check=False)  # strip Substack + /trade/ nav links first
SNIPPET = ('<!-- mslobo-analytics -->'
           '<script data-goatcounter="https://msloboart.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'
           '<script defer src="/msloboart/assets/track.js"></script>'
           '<!-- /mslobo-analytics -->')
OLD = re.compile(r'<!-- mslobo-analytics -->.*?<!-- /mslobo-analytics -->', re.S)
SKIP_DIRS = {'.git', '_tools', 'hud'}
done = skipped = 0
for root, dirs, files in os.walk(SITE):
    rel = os.path.relpath(root, SITE)
    if rel.split(os.sep)[0] in SKIP_DIRS:
        dirs[:] = []; continue
    for f in files:
        if not f.endswith('.html'):
            continue
        p = os.path.join(root, f)
        t = open(p, encoding='utf-8').read()
        n = OLD.sub('', t)
        low = n.lower()
        i = low.rfind('</body>')
        if i < 0: i = low.rfind('</html>')
        n = n + SNIPPET if i < 0 else n[:i] + SNIPPET + n[i:]
        if n != t:
            open(p, 'w', encoding='utf-8').write(n); done += 1
        else:
            skipped += 1
# safety: HUD must stay clean
hud = os.path.join(SITE, 'hud', 'index.html')
if os.path.exists(hud):
    h = open(hud, encoding='utf-8').read()
    if 'gc.zgo.at' in h or 'mslobo-analytics' in h:
        h = OLD.sub('', h); open(hud, 'w', encoding='utf-8').write(h)
print(f'analytics injected/updated: {done}, already current: {skipped}')
