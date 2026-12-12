# -*- coding: utf-8 -*-
"""MSloboArt AI-native sales engines (deterministic; re-runnable / idempotent).
 Engine 1: /visualizer/ wall visualizer data + page, nav link + Try-on-wall buttons on every print page.
 Engine 2: buyer-intent collections /collections/<slug>/ and /<lang>/collections/<slug>/ (8 languages).
Uses only verified data already in the site: EN print pages (buy links + Product JSON-LD offers) and catalog.json."""
import re,json,glob,os,html,sys
from urllib.parse import urljoin,urlsplit
sys.path.insert(0,os.path.dirname(__file__))
from engines_i18n import UI,LANGS,LOCALE
from engines_collections import C
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));S=os.path.join(ROOT,'site')
SITE='https://alwaysjungle.github.io/msloboart/';BP='/msloboart/'
E=html.escape
cat=json.load(open(os.path.join(ROOT,'catalog.json')));CAT={c['slug']:c for c in cat}
def rd(p):return open(p,encoding='utf-8').read()
def wr(p,t):
    os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'w',encoding='utf-8').write(t)
def host(u):return urlsplit(u).netloc.lower().replace('www.','')
def strip_q(u):return u.split('?')[0]
def camp(u,c):
    if 'zazzle.com' in u:return strip_q(u)
    if 'utm_campaign=' in u:return re.sub(r'utm_campaign=[^&]*','utm_campaign='+c,u)
    return u+('&' if '?' in u else '?')+'utm_source=msloboart&utm_medium=gallery&utm_campaign='+c
ORDER=['fineartamerica.com','msloboart.pixels.com','artheroes.com','msloboart.darkroom.com','msloboart.threadless.com','teepublic.com','artpal.com','zazzle.com']
def money(cur,v,agg):
    v=float(v);s=('€' if cur=='EUR' else '$' if cur=='USD' else cur+' ')+('%d'%v if v==int(v) else '%.2f'%v)
    return ('from '+s) if agg else s
# ---------- 1. extract verified per-print data ----------
PR=[]
for c in cat:
    t=rd(os.path.join(S,'art',c['slug'],'index.html'))
    offers=[]
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',t,re.S):
        j=json.loads(m)
        if j.get('@type')=='Product':
            o=j.get('offers',[]);offers=o if isinstance(o,list) else [o]
    bm=re.search(r'<div class="buy">(.*?)</div>',t,re.S);links=[]
    for h,l in re.findall(r'<a href="([^"]+)"[^>]*>(.*?)</a>',bm.group(1) if bm else ''):
        h=html.unescape(h);l=html.unescape(re.sub('<.*?>','',l))
        n,_,d=l.partition(' — ');links.append(dict(n=n.strip(),d=d.strip(),u=h,h=host(h)))
    for L in links:
        for o in offers:
            if not isinstance(o,dict) or not o.get('url'):continue
            if host(o['url'])==L['h']:
                agg=o.get('@type')=='AggregateOffer';v=o.get('price') or o.get('lowPrice')
                if v:
                    L['pr']=money(o.get('priceCurrency','USD'),v,agg);L['cur']=o.get('priceCurrency','USD');L['v']=float(v)
                if strip_q(o['url'])!=strip_q(L['u']) and 'zazzle.com' not in L['h']:
                    L['u']=o['url']  # exact product URL from verified Product offer
    def rank(L):
        for i,hh in enumerate(ORDER):
            if L['h'].endswith(hh):return i
        return 99
    links.sort(key=rank)
    for L in links:L['main']=L['h'].endswith('fineartamerica.com')
    usd=[L['v'] for L in links if L.get('cur')=='USD']
    PR.append(dict(s=c['slug'],t=c['title'],se=c['series'],set=c.get('set',''),tg=c['tags'],w=c['w'],h=c['h'],b=links,pr=bool(usd or any('pr' in L for L in links)),usd=min(usd) if usd else None))
BY={p['s']:p for p in PR}
# ---------- helpers: header/footer from the existing hub of each language ----------
def absolutize(fragment,page_url):
    def f(m):
        a,v=m.group(1),m.group(2)
        if v.startswith(('http','mailto:','#','//','data:')) or v.startswith(BP):return m.group(0)
        full=urljoin(page_url,html.unescape(v))
        if full.startswith(SITE):return '%s="%s"'%(a,E(BP+full[len(SITE):]))
        return m.group(0)
    return re.sub(r'(href|src)="([^"]*)"',f,fragment)
def hub_path(L):return os.path.join(S,'collections','index.html') if L=='en' else os.path.join(S,L,'collections','index.html')
def hub_url(L):return SITE+('collections/' if L=='en' else L+'/collections/')
HDR={};FTR={}
for L in LANGS:
    t=rd(hub_path(L))
    nav=re.search(r'<nav class="nav">.*?</nav>',t,re.S).group(0)
    mark=re.search(r'<a class="mark".*?</a>',t,re.S).group(0)
    HDR[L]=(absolutize(mark,hub_url(L)),absolutize(nav,hub_url(L)))
    FTR[L]=absolutize(re.search(r'<footer class="foot">.*?</footer>',t,re.S).group(0),hub_url(L))
LNAME={'en':'EN','de':'DE','fr':'FR','es':'ES','ja':'JA','it':'IT','ko':'KO','ar':'AR'}
def lpath(L,rest):return BP+('' if L=='en' else L+'/')+rest
def lurl(L,rest):return SITE+('' if L=='en' else L+'/')+rest
def print_url(L,s,absu=False):
    p=os.path.join(S,L,'art',s,'index.html') if L!='en' else os.path.join(S,'art',s,'index.html')
    rest=('art/%s/'%s) if (L=='en' or not os.path.exists(p)) else (L+'/art/%s/'%s)
    return (SITE if absu else BP)+rest
def viz(slugs):return BP+'visualizer/?art='+','.join(slugs)
def langs_nav(L,rest):
    return '<nav class="langs" aria-label="Language">'+' '.join('<a href="%s" lang="%s"%s>%s</a>'%(lpath(x,rest),x,' aria-current=page' if x==L else '',LNAME[x]) for x in LANGS)+'</nav>'
def head(L,title,desc,rest,img,extra_ld,alts=True,ogtype='website'):
    can=lurl(L,rest)
    h='<!doctype html><html lang="%s"%s><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'%(L,' dir="rtl"' if L=='ar' else '')
    h+='<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">'%(E(title),E(desc),can)
    if alts:
        h+=''.join('<link rel="alternate" hreflang="%s" href="%s">'%(x,lurl(x,rest)) for x in LANGS)+'<link rel="alternate" hreflang="x-default" href="%s">'%lurl('en',rest)
    h+='<meta name="author" content="M. Slobo (Michael Slobodzian)"><meta name="theme-color" content="#f4efe6"><meta name="robots" content="index,follow,max-image-preview:large">'
    h+='<meta property="og:type" content="%s"><meta property="og:site_name" content="MSloboArt"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:image" content="%s"><meta property="og:image:alt" content="%s"><meta property="og:locale" content="%s">'%(ogtype,E(title),E(desc),can,img,E(title),LOCALE[L])
    h+='<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s"><meta name="twitter:image" content="%s">'%(E(title),E(desc),img)
    h+='<link rel="icon" type="image/png" href="%simg/favicon.png"><link rel="apple-touch-icon" href="%simg/apple-touch-icon.png"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&amp;family=Inter:wght@400;500;600&amp;display=swap" rel="stylesheet"><link rel="stylesheet" href="%sassets/site.css"><link rel="stylesheet" href="%sassets/visualizer.css">'%(BP,BP,BP,BP)
    for j in extra_ld:h+='<script type="application/ld+json">%s</script>'%json.dumps(j,ensure_ascii=False).replace('</','<\\/')
    h+='<link rel="alternate" type="application/rss+xml" title="MSloboArt — New Prints" href="%sfeed.xml"></head>'%SITE
    return h
def header(L,rest):
    mark,nav=HDR[L];return '<body class="lang-%s"><a class="skip" href="#main">Skip to content</a><header class="top">%s\n%s\n%s</header>'%(L,mark,nav,langs_nav(L,rest))
# ---------- 2. Engine 2: collections ----------
def resolve(c):
    p=c['prints']
    if p=='AUTO_WORLD':
        dk=[x['s'] for x in PR if any(l['h'].endswith('darkroom.com') for l in x['b'])]
        px=[x['s'] for x in PR if any(l['h'].endswith('pixels.com') for l in x['b']) and x['s'] not in dk]
        return (dk+px)[:8]
    if p=='AUTO_UNDER60':
        c2=[x for x in PR if x['usd'] is not None and x['usd']<60]
        seen=set();out=[]
        for se in ['Prairie Fables','Oil and Industry','Word Posters','Art de Vivre']*4:
            for x in c2:
                if x['se']==se and x['s'] not in seen:seen.add(x['s']);out.append(x['s']);break
        return out[:8]
    return p
for c in C:
    c['P']=resolve(c)
    bad=[s for s in c['P'] if s not in BY];assert not bad,(c['slug'],bad)
    assert 3<=len(c['P'])<=8,(c['slug'],len(c['P']))
    if c['slug'].startswith('eu-uk'):assert all(any(l['h'].endswith('artheroes.com') for l in BY[s]['b']) for s in c['P'])
    if c['slug']=='gift-prints-under-60':assert all(BY[s]['usd']<60 for s in c['P'])
def card(L,s,cmp):
    p=BY[s];u=UI[L];th=round(520*p['h']/p['w'])
    shops=''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a>%s</li>'%(E(camp(l['u'],cmp)),E(l['n']),(' · '+E(l['pr'])) if l.get('pr') else '') for l in p['b'][:4])
    return ('<li class="bg-card"><a href="%s"><img src="%simg/thumb/%s.jpg" width="520" height="%d" loading="lazy" decoding="async" alt="%s — M. Slobo"></a>'
      '<p class="ser">%s</p><h3><a href="%s">%s</a></h3><p class="px">%s</p><ul class="bg-shops">%s</ul>'
      '<div class="acts"><a class="try" href="%s">%s</a><a href="%s">%s</a></div></li>')%(print_url(L,s),BP,s,th,E(p['t']),E(p['se']),print_url(L,s),E(p['t']),E(u['shop']),shops,viz([s]),E(u['try_btn']),print_url(L,s),E(u['view']))
GROUPS=['room','gift','format','set']
def hub_block(L,exclude=None,heading=True):
    u=UI[L];o='<!--bg-hub--><section class="bg-wrap" id="buyer-guides">'
    if heading:o+='<h2>%s</h2><p class="lede">%s</p>'%(E(u['hub_h']),E(u['hub_lede'].format(n=len(C))))
    else:o+='<h2>%s</h2>'%E(u['more'])
    for g in GROUPS:
        items=[c for c in C if c['group']==g and c['slug']!=exclude]
        if not items:continue
        o+='<h3>%s</h3><ul class="bg-hub">'%E(u['groups'][g])
        for c in items:
            o+='<li><a href="%s"><img src="%simg/thumb/%s.jpg" width="58" height="72" loading="lazy" decoding="async" alt=""><span><strong>%s</strong><span>%s</span></span></a></li>'%(lpath(L,'collections/%s/'%c['slug']),BP,c['P'][0],E(c['t'][L][0]),E(u['prints_n'].format(n=len(c['P']))))
        o+='</ul>'
    o+='<p><a class="btn gold" href="%svisualizer/">%s →</a></p></section><!--/bg-hub-->'%(BP,E(u['nav_viz']))
    return o
NEW=[]
for c in C:
    for L in LANGS:
        u=UI[L];title_t,pitch=c['t'][L];n=len(c['P']);rest='collections/%s/'%c['slug']
        title=u['meta_title'].format(t=title_t);desc=pitch+' '+u['desc_tail'].format(n=n)
        img=SITE+'img/full/%s.jpg'%c['P'][0]
        il={"@type":"ItemList","name":title_t,"numberOfItems":n,"itemListElement":[{"@type":"ListItem","position":i+1,"url":print_url(L,s,True),"name":BY[s]['t'],"image":SITE+'img/full/%s.jpg'%s} for i,s in enumerate(c['P'])]}
        cp={"@context":"https://schema.org","@type":"CollectionPage","@id":lurl(L,rest)+'#page',"name":title_t,"description":desc,"url":lurl(L,rest),"inLanguage":L,"image":img,
            "isPartOf":{"@type":"WebSite","name":"MSloboArt","url":SITE},"author":{"@type":"Person","@id":SITE+'#artist',"name":"M. Slobo"},"mainEntity":il}
        bc={"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"MSloboArt","item":lurl(L,'')},{"@type":"ListItem","position":2,"name":u['coll'],"item":lurl(L,'collections/')},{"@type":"ListItem","position":3,"name":title_t,"item":lurl(L,rest)}]}
        h=head(L,title,desc,rest,img,[cp,bc])+header(L,rest)
        cmp='buyer_guide_'+L
        h+='<nav class="crumbs" aria-label="Breadcrumb"><a href="%s">MSloboArt</a> › <a href="%s">%s</a> › <span aria-current="page">%s</span></nav>'%(lpath(L,''),lpath(L,'collections/'),E(u['coll']),E(title_t))
        h+='<main id="main"><section class="hero slim"><div class="copy"><p class="kicker">%s</p><h1>%s</h1><p class="lede">%s</p><p>%s</p><p><a class="btn gold trywall" href="%s">%s</a><a class="btn ghost" href="%strade/">%s</a></p></div></section>'%(E(u['kicker'].format(n=n)),E(title_t),E(pitch),E(u['intro2']),viz(c['P'][:3]),E(u['tryset'] if c['group']=='set' or n<=3 else u['try_btn']+' (3)'),BP,E(u['trade']))
        h+='<section class="bg-wrap"><h2>%s</h2><ul class="bg-grid">%s</ul><p class="small">%s</p></section>'%(E(u['h_prints']),''.join(card(L,s,cmp) for s in c['P']),E(u['price_note']))
        h+='<section class="bg-wrap bg-guide"><div><h2>%s</h2><ul>%s</ul></div><div><h2>%s</h2><ul>%s</ul></div></section>'%(E(u['h_guide']),''.join('<li>%s</li>'%E(x) for x in u['guide']),E(u['h_formats']),''.join('<li>%s</li>'%E(x) for x in u['formats']))
        h+='<section class="bg-wrap bg-faq"><h2>%s</h2>%s</section>'%(E(u['h_faq']),''.join('<details><summary>%s</summary><p>%s</p></details>'%(E(q),E(a)) for q,a in u['faq']))
        h+=hub_block(L,exclude=c['slug'],heading=False).replace('id="buyer-guides"','id="more-guides"')
        h+='</main>'+FTR[L]+'</body></html>\n'
        out=os.path.join(S,rest,'index.html') if L=='en' else os.path.join(S,L,rest,'index.html')
        wr(out,h);NEW.append(lurl(L,rest))
# hubs: inject/replace block in existing collection hubs
for L in LANGS:
    p=hub_path(L);t=rd(p);t=re.sub(r'<!--bg-hub-->.*?<!--/bg-hub-->','',t,flags=re.S)
    blk=hub_block(L).replace('<a href="'+BP,'<a href="'+BP)
    t=t.replace('</main>',blk+'</main>',1)
    if 'visualizer.css' not in t:t=t.replace('</head>','<link rel="stylesheet" href="%sassets/visualizer.css"></head>'%BP,1)
    wr(p,t)
# ---------- 3. Engine 1: visualizer data + page ----------
VP=[dict(s=p['s'],t=p['t'],se=p['se'],set=p['set'],tg=p['tg'],w=p['w'],h=p['h'],pr=p['pr'],b=[dict(n=l['n'],d=l['d'],u=camp(l['u'],'visualizer'),pr=l.get('pr',''),main=l['main']) for l in p['b']]) for p in PR]
wr(os.path.join(S,'visualizer','prints.js'),'/* generated by tools/gen_engines.py from verified print pages */\nwindow.VPRINTS='+json.dumps(VP,ensure_ascii=False,separators=(',',':'))+';\n')
u=UI['en'];rest='visualizer/'
title='See It On Your Wall — Wall Art Visualizer | MSloboArt';desc='Upload a photo of your wall or pick a room, then try any of the %d signed M. Slobo prints at real sizes with frames, light and shadow. Your photo never leaves your browser. Save a PNG and buy framed or canvas.'%len(PR)
ld=[{"@context":"https://schema.org","@type":"WebPage","name":"Wall Art Visualizer","url":SITE+rest,"description":desc,"inLanguage":"en","isPartOf":{"@type":"WebSite","name":"MSloboArt","url":SITE}},
    {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"MSloboArt","item":SITE},{"@type":"ListItem","position":2,"name":"Wall Visualizer","item":SITE+rest}]}]
h=head('en',title,desc,rest,SITE+'img/rooms/longhorn-thunder.jpg',ld,alts=False).replace('<html lang="en">','<html lang="en" data-base="%s">'%BP)
mark,nav=HDR['en']
h+='<body class="lang-en vz-page"><a class="skip" href="#main">Skip to content</a><header class="top">%s\n%s</header>'%(mark,nav)
h+='''<main id="main"><section class="vz-hero"><p class="kicker">Wall Visualizer · free · private</p><h1>See it on your real wall</h1><p class="lede">Snap a photo of your wall (or pick a room), drop in any signed M. Slobo print, set a real size and frame, and drag it where it belongs. Try a single statement piece or a 2–3 print gallery wall, then save the preview or buy it framed.</p></section>
<div class="vz"><div class="vz-main"><div class="vz-stagewrap"><div id="vz-stage"><canvas id="vz-canvas" tabindex="0" aria-label="Wall preview. Drag a print to move it; arrow keys nudge the selected print." width="900" height="600"></canvas></div>
<div class="vz-bar"><span id="vz-msg" role="status" aria-live="polite">Drag the print to move it. Arrow keys nudge it.</span><span><button type="button" class="btn ghost" id="vz-center">Re-center</button> <button type="button" class="btn gold" id="vz-save">Save room preview (PNG)</button></span></div></div>
<noscript><p>The Wall Visualizer needs JavaScript. You can still browse every print in <a href="/msloboart/collections/">the collections</a>.</p></noscript></div>
<aside class="vz-side" aria-label="Visualizer controls">
<section class="vz-card"><h2><b>1</b> Your wall</h2><div class="chips" role="group" aria-label="Room presets">
<button type="button" class="vz-room" data-room="living" aria-pressed="true">Living room</button><button type="button" class="vz-room" data-room="office" aria-pressed="false">Executive office</button><button type="button" class="vz-room" data-room="bedroom" aria-pressed="false">Bedroom</button><button type="button" class="vz-room" data-room="entry" aria-pressed="false">Entryway</button><button type="button" class="vz-room" data-room="loft" aria-pressed="false">Industrial loft</button></div>
<div id="vz-drop">Drop a photo of your wall here<br><input type="file" id="vz-file" accept="image/*"><label for="vz-file">Upload your wall photo</label></div>
<p class="vz-private">🔒 100% private: your photo is opened inside this browser tab only. It is never uploaded, stored or sent anywhere.</p>
<label class="vz-range" id="vz-wallw" hidden>How wide is the wall in your photo? <strong id="vz-wallft-v">10 ft (3.05 m)</strong><input type="range" id="vz-wallft" min="4" max="30" step="1" value="10"></label></section>
<section class="vz-card"><h2><b>2</b> Prints</h2><div class="chips" role="group" aria-label="Layout"><button type="button" class="vz-opt" data-mode="1" aria-pressed="true">Single statement print</button><button type="button" class="vz-opt" data-mode="2" aria-pressed="false">Pair</button><button type="button" class="vz-opt" data-mode="3" aria-pressed="false">Trio / gallery wall</button></div>
<div class="chips" id="vz-slots" hidden></div><input type="search" id="vz-q" placeholder="Search prints: longhorn, pumpjack, bluebonnet…" aria-label="Search prints"><div class="chips" id="vz-series" role="group" aria-label="Collection filter"></div><p id="vz-count"></p><div id="vz-grid"></div></section>
<section class="vz-card"><h2><b>3</b> Size, frame &amp; light</h2><div class="chips" role="group" aria-label="Print size"><button type="button" class="vz-opt" data-size="0" aria-pressed="false">12×16″</button><button type="button" class="vz-opt" data-size="1" aria-pressed="true">18×24″</button><button type="button" class="vz-opt" data-size="2" aria-pressed="false">24×36″</button><button type="button" class="vz-opt" data-size="3" aria-pressed="false">30×40″</button></div><p class="small" id="vz-sizeinfo"></p>
<div class="chips" role="group" aria-label="Frame style"><button type="button" class="vz-opt" data-frame="canvas" aria-pressed="true">Gallery-wrapped canvas</button><button type="button" class="vz-opt" data-frame="black" aria-pressed="false">Black frame + white mat</button><button type="button" class="vz-opt" data-frame="oak" aria-pressed="false">Warm oak frame</button><button type="button" class="vz-opt" data-frame="metal" aria-pressed="false">Frameless metal / acrylic</button></div>
<label class="vz-range">Room light &amp; shadow<input type="range" id="vz-light" min="0" max="100" value="70"></label></section>
<section class="vz-card" id="vz-buy" aria-live="polite"></section>
</aside></div>
<section class="vz-how"><div><h2>Real sizes</h2><p>Preset rooms are drawn to scale (a standard sofa is about 84 in / 213 cm wide), so 18×24 and 30×40 look as big as they really are. For your own photo, tell the visualizer how wide the wall is.</p></div><div><h2>Gallery walls &amp; room sets</h2><p>Switch to Pair or Trio to plan a set for a living room, rental or hotel hallway. Click a print on the wall to select it, then pick a new print from the catalog.</p></div><div><h2>Made to order</h2><p>Every print is signed by M. Slobo and printed after you order by the shop you choose. Sizes, frames, prices and delivery dates are confirmed at each shop’s checkout.</p></div><div><h2>Share it</h2><p>Use “Save room preview” to download a PNG for your partner, client or designer. Links to this page keep your prints, size and frame.</p></div></section>
</main>'''
h+=FTR['en']+'<script src="%svisualizer/prints.js"></script><script src="%sassets/visualizer.js" defer></script></body></html>\n'%(BP,BP)
wr(os.path.join(S,'visualizer','index.html'),h)
# ---------- 4. site-wide wiring: nav link + try-on-wall buttons ----------
VIZ_RULE='/* vz-nav */.nav a.viz{color:var(--sig);font-weight:600}.btn.trywall{background:var(--sig);border-color:var(--sig);color:#fff}.btn.trywall:hover{background:var(--ink);border-color:var(--ink)}/* /vz-nav */'
css=rd(os.path.join(S,'assets','site.css'))
if '/* vz-nav */' not in css:wr(os.path.join(S,'assets','site.css'),css.rstrip('\n')+'\n'+VIZ_RULE+'\n')
nav_n=btn_n=0;nobtn=[]
for p in sorted(glob.glob(S+'/**/*.html',recursive=True)):
    t=rd(p);o=t
    m=re.search(r'<html lang="([a-z]{2})',t);L=m.group(1) if m and m.group(1) in UI else 'en'
    if '<nav class="nav">' in t and 'class="viz"' not in t:
        t=t.replace('<nav class="nav">','<nav class="nav"><a class="viz" href="%svisualizer/">%s</a>'%(BP,E(UI[L]['nav_viz'])),1)
    rel=os.path.relpath(p,S).split(os.sep)
    is_art=(len(rel)==3 and rel[0]=='art' and rel[2]=='index.html') or (len(rel)==4 and rel[0] in UI and rel[1]=='art' and rel[3]=='index.html')
    if is_art:
        slug=rel[-2]
        if 'class="btn trywall"' not in t:
            b='<a class="btn trywall" href="%s">%s</a>'%(viz([slug]),E(UI[L]['try_btn']))
            m2=re.search(r'<a class="btn ghost" href="[^"]*#wall/[^"]*">',t)
            if m2:t=t[:m2.start()]+b+t[m2.start():]
            else:
                m3=re.search(r'<div class="buy">.*?</div>',t,re.S)
                if m3:t=t[:m3.end()]+'<p>'+b+'</p>'+t[m3.end():]
                else:nobtn.append(p)
        if 'class="btn trywall"' in t:btn_n+=1
    if t!=o:wr(p,t)
    if 'class="viz"' in t:nav_n+=1
# ---------- 5. sitemap ----------
sm=rd(os.path.join(S,'sitemap.xml'));sm=re.sub(r'<!--engines-->.*?<!--/engines-->','',sm,flags=re.S)
ents=['<url><loc>%svisualizer/</loc><lastmod>2026-12-11</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>'%SITE]
for c in C:
    rest='collections/%s/'%c['slug'];alts=''.join('<xhtml:link rel="alternate" hreflang="%s" href="%s"/>'%(x,lurl(x,rest)) for x in LANGS)+'<xhtml:link rel="alternate" hreflang="x-default" href="%s"/>'%lurl('en',rest)
    for L in LANGS:
        ents.append('<url><loc>%s</loc><lastmod>2026-12-11</lastmod>%s<image:image><image:loc>%simg/full/%s.jpg</image:loc><image:title>%s</image:title></image:image></url>'%(lurl(L,rest),alts,SITE,c['P'][0],E(c['t'][L][0])))
sm=sm.replace('</urlset>','<!--engines-->'+'\n'.join(ents)+'<!--/engines-->\n</urlset>')
wr(os.path.join(S,'sitemap.xml'),sm)
json.dump(dict(new_urls=[SITE+'visualizer/']+NEW,collections=[dict(slug=c['slug'],prints=c['P']) for c in C]),open(os.path.join(ROOT,'engines_manifest.json'),'w'),indent=1)
print('prints',len(PR),'with prices',sum(p['pr'] for p in PR),'collections',len(C),'new collection pages',len(NEW),'nav links',nav_n,'try buttons',btn_n,'no-button pages',nobtn[:5])
