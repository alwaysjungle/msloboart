#!/usr/bin/env python3
"""Idempotent site-wide cleanup: removes Substack (suspended) links/sections and /trade/ text links from
primary nav + footers. Run after any generator rebuild. Usage: nav_cleanup.py [site_dir]"""
import re, os, sys, glob
SITE = sys.argv[1] if len(sys.argv) > 1 else '/workspace/pod_art/road_to_100_fame/site'
SEP = r'(?: ?(?:·|&middot;|\|) ?)?'
RULES = [
  ('substack', re.compile(r'<section id="dispatch"[^>]*>.*?</section>\n?', re.S)),
  ('substack', re.compile(r'<a class="disp"[^>]*substack[^>]*>[^<]*</a>')),
  ('substack', re.compile(r' ?· ?<a [^>]*href="https://msloboart\.substack\.com[^"]*"[^>]*>[^<]*</a>')),
  ('substack', re.compile(r'<a [^>]*href="https://msloboart\.substack\.com[^"]*"[^>]*>[^<]*</a> ?· ?')),
  ('substack', re.compile(r'<a [^>]*href="https://msloboart\.substack\.com[^"]*"[^>]*>[^<]*</a>')),
  ('trade', re.compile(r' ?· ?<a href="[^"]*trade/">Trade</a>')),
  ('trade', re.compile(r'<a href="[^"]*trade/">Trade</a>')),
  ('trade', re.compile(r' ?· ?<a href="[^"]*trade/#spec">Designer Spec Sheets</a>')),
  ('trade_text', re.compile(r'(?<=Questions, commissions) or trade orders(?=:)')),
]
def run():
    counts = {'substack': 0, 'trade': 0, 'trade_text': 0}; files = 0
    for f in glob.glob(SITE + '/**/*.html', recursive=True):
        if '/hud/' in f or '/.git/' in f: continue
        s = open(f, encoding='utf8').read(); o = s
        for kind, rx in RULES:
            s, n = rx.subn('', s); counts[kind] += n
        if s != o:
            open(f, 'w', encoding='utf8').write(s); files += 1
    print('files changed', files, counts)
if __name__ == '__main__': run()
