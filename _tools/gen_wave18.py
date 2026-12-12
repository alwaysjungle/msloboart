# -*- coding: utf-8 -*-
"""Wave 18 commercial / multi-print sales engines (deterministic, idempotent). Run after gen_wave17.py.
Builds: /rooms/ (8 Room Blueprints), /trade/ Client Spec Sheet Generator block, /embed/ + /embed/widget.html,
nav/footer/home wiring, sitemap, llms, products.json. Only verified prices from visualizer/prints.js (lowest checked USD)."""
import os,re,json,html,glob,math
HERE=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(HERE,'gen_wave16.py'),encoding='utf-8').read()
pre=src[:src.index('# ---------- 1. matcher ----------')]
g={'__file__':os.path.join(HERE,'gen_wave16.py'),'__name__':'w16pre'};exec(compile(pre,'gen_wave16_prefix','exec'),g)
for k in ['SITE','BP','E','S','ROOT','BY','P','camp','art_url','img','head','header','crumbs','bc_ld','FOOT','rd','wr','DISC','money','ldj']:globals()[k]=g[k]
TODAY='2026-12-12';EXCLUDE={'courage'}
PAL=json.load(open(os.path.join(S,'assets','palettes.json'),encoding='utf-8'))['prints']
def bdesc(p,u):
    for l in p['b']:
        if l['u']==u:return l.get('d','')
    return ''
def lowd(p,c):
    lo=p['low'];return dict(n=lo['shop'],p=lo['label'],v=lo['amount'],fr=lo['from_price'],u=camp(lo['url'],c),d=bdesc(p,lo['url']))
def maind(p,c):return dict(n=p['main']['n'],u=camp(p['main']['u'],c),d=p['main'].get('d',''))
PRICED=[p for p in P if p['low'] and p['s'] not in EXCLUDE]
PS={p['s'] for p in PRICED}
STOCK=[(12,16),(18,24),(24,32),(30,40),(36,48),(12,18),(16,24),(20,30),(24,36),(16,20),(24,30),(12,12),(20,20),(24,24),(30,30)]
def stock(r,H):
    c=[]
    for a,b in STOCK:
        for w,h in ((a,b),(b,a)):
            if (w>h)!=(r>1) and a!=b:continue
            c.append((abs(w/h-r)*10+abs(h-H)/H,w,h))
    c.sort();return '%d×%d in'%(c[0][1],c[0][2])
def r1(x):return ('%.1f'%x).rstrip('0').rstrip('.')
ROOMS=[
 dict(id='permian-executive-boardroom',name='Permian Executive Boardroom',slugs=['pumpjack-dawn','pumpjack-noon','pumpjack-night'],H=32,gap=4,vr='office',
  use='Energy-company boardrooms, C-suite corridors, oil &amp; gas reception walls',
  why='The Pumpjack Hours set: one pumpjack at dawn, noon and night in matching portrait frames, so the trio reads as a full workday from left to right. Shared plum, burnt orange and navy bands carry across all three.'),
 dict(id='modern-texas-ranch-living-room',name='Modern Texas Ranch Living Room',slugs=['longhorn-thunder','wild-horses-of-the-plains','roadrunner-sunrise'],H=24,gap=3,vr='living',
  use='Over an 84–108 in sofa or a ranch-house fireplace wall',
  why='A wide landscape hero (Wild Horses of the Plains) flanked by two portraits at the same height. The peach and sand of the horses repeat in Roadrunner Sunrise; Longhorn Thunder adds slate-blue weight on the other side.'),
 dict(id='hill-country-luxury-airbnb-suite',name='Hill Country Luxury Airbnb Suite',slugs=['lone-oak-at-dusk','cypress-creek','mockingbird-song'],H=24,gap=3,vr='bedroom',
  use='Above a king or queen headboard in a short-term rental, B&amp;B or boutique hotel room',
  why='Three quiet Hill Country scenes (live oak, bald cypress creek, mockingbird on mountain laurel) in soft graphite, stone grey and greige, with one warm peach note. Calm enough to sleep under.'),
 dict(id='minimalist-architects-study',name='Minimalist Architect’s Study',slugs=['lone-star-pumpjack','into-the-pines','armadillo-moon'],H=24,gap=2.5,vr='loft',
  use='A home office, studio or reading wall with a desk or low credenza',
  why='A low-color trio held to navy, near-black, cool grey and slate blue. Three single subjects under night skies, tight 2.5 in gaps, so the row reads as one calm, structured band.'),
 dict(id='bold-western-lounge-man-cave',name='Bold Western Lounge &amp; Man Cave',slugs=['brave','bold','free'],H=32,gap=3,vr='loft',
  use='Game rooms, bars, lounges, home theaters and garage hangouts',
  why='The Brave / Bold / Free word-poster set: a cowboy, a charging longhorn and running horses inside giant letters on deep navy. High contrast that reads from across the room.'),
 dict(id='coastal-gulf-retreat',name='Coastal Gulf Retreat',slugs=['gulf-sail','great-blue-heron'],H=24,gap=3,vr='living',
  use='Beach houses, Gulf Coast rentals, sunrooms and coastal offices',
  why='An airy pair: a landscape sailboat on pastel Gulf waves beside a portrait heron in a glassy sunrise marsh. Light greige, pale grey and slate blue shared between both.'),
 dict(id='prairie-heritage-dining-room',name='Prairie Heritage Dining Room',slugs=['wild-horses-run','porch-window-breeze','monarch-migration'],H=24,gap=3,vr='living',
  use='Above a sideboard or buffet in a farmhouse or ranch dining room',
  why='A breezy landscape porch window centered between galloping horses and the monarch migration. Warm whites, peach and terracotta keep the set light and welcoming around a table.'),
 dict(id='founders-focus-office',name='Founder’s Focus Office',slugs=['rise','grit','forward'],H=24,gap=3,vr='office',
  use='Founder, executive and sales offices, conference rooms and coworking walls',
  why='Three bold typography prints: RISE (Texas skyline at sunrise), GRIT (bronc rider) and FORWARD (Houston industry and sky). Navy and charcoal letterforms with architectural skyline fills make a statement behind a desk or on a video-call wall.'),
]
for R in ROOMS:
    assert 2<=len(R['slugs'])<=3 and all(s in PS for s in R['slugs']),R['id']
    items=[]
    for s in R['slugs']:
        p=BY[s];w=R['H']*p['r']
        items.append(dict(s=s,t=p['t'],se=p['se'],o=p['o'],r=p['r'],W=p['W'],Hpx=p['H'],w=w,h=R['H'],stock=stock(p['r'],R['H']),lo=lowd(p,'rooms'),mn=maind(p,'rooms')))
    R['items']=items
    R['group']=sum(i['w'] for i in items)+R['gap']*(len(items)-1)
    R['wall']=int(math.ceil(R['group']*1.5/6.0)*6)
    R['total']=sum(i['lo']['v'] for i in items);R['fr']=any(i['lo']['fr'] for i in items)
    R['viz']=BP+'visualizer/?art=%s&room=%s&frame=canvas'%(','.join(R['slugs']),R['vr'])
    cols=[]
    for s in R['slugs']:
        for c in PAL[s]['top4'][:2]:
            if c['n'] not in [x[1] for x in cols]:cols.append((c['h'],c['n']))
    R['pal']=cols[:6]
def usd(v):return '$%d'%v if v==int(v) else '$%.2f'%v
def ft(i):return '%d ft %d in'%(i//12,i%12) if i%12 else '%d ft'%(i//12)
# ---------- 1. /rooms/ ----------
def rcard(n,R):
    strip=''.join('<figure style="flex:%.4f"><img src="%simg/thumb/%s.jpg" width="%d" height="%d" loading="lazy" decoding="async" alt="%s by M. Slobo"><figcaption>%s<br><span>%s×%s in</span></figcaption></figure>'%(i['r'],BP,i['s'],BY[i['s']]['TW'],BY[i['s']]['TH'],E(i['t']),E(i['t']),r1(i['w']),r1(i['h'])) for i in R['items'])
    rows=''
    for i in R['items']:
        lo=i['lo'];alt=''
        if i['mn']['u']!=lo['u']:alt=' <a class="alt" href="%s" target="_blank" rel="noopener">Canvas, metal &amp; framed at %s →</a>'%(E(i['mn']['u']),E(i['mn']['n']))
        rows+=('<tr><td><a href="%sart/%s/">%s</a><span class="o">%s · uncropped %s×%s in · nearest stock %s</span></td><td class="pr">%s<span class="o">%s%s</span></td>'
               '<td><a class="rb-buy" href="%s" target="_blank" rel="noopener">Buy at %s</a>%s</td></tr>')%(BP,i['s'],E(i['t']),i['o'].title(),r1(i['w']),r1(i['h']),i['stock'],E(lo['p']),E(lo['n']),(' · '+E(lo['d'])) if lo['d'] else '',E(lo['u']),E(lo['n']),alt)
    pal=''.join('<li><span style="background:%s"></span>%s</li>'%(h,E(nm)) for h,nm in R['pal'])
    return ('<article class="rb" id="%s"><header><p class="rb-n">Room Blueprint %d of 8 · %d prints</p><h2>%s</h2><p class="rb-use">%s</p></header>'
      '<div class="rb-wall"><div class="rb-strip" style="gap:%.2f%%">%s</div></div>'
      '<p class="rb-why">%s</p><ul class="rb-pal" aria-label="Shared palette (measured)">%s</ul>'
      '<dl class="rb-spec"><div><dt>Group width</dt><dd>%s in</dd></div><div><dt>Recommended wall / furniture run</dt><dd>%d in (%s) or wider</dd></div><div><dt>Spacing between frames</dt><dd>%s in</dd></div><div><dt>Hang height</dt><dd>Center 57–60 in from floor · 8–10 in above furniture</dd></div></dl>'
      '<table class="rb-tab"><thead><tr><th>Print · plan size</th><th>Verified starting price</th><th>Buy</th></tr></thead><tbody>%s</tbody>'
      '<tfoot><tr><td>Room Total</td><td class="pr">%s%s</td><td class="o">Sum of the verified starting prices above. Larger canvas, metal and framed sizes are priced on each shop page.</td></tr></tfoot></table>'
      '<p class="rb-cta"><a class="btn trywall" href="%s">Preview Full Set on Your Wall</a><a class="btn ghost" href="%strade/?room=%s#spec">Client spec sheet (PNG)</a></p></article>')%(
      R['id'],n,len(R['items']),R['name'],R['use'],R['gap']/R['group']*100,strip,R['why'],pal,r1(R['group']),R['wall'],ft(R['wall']),r1(R['gap']),rows,'from ' if R['fr'] else '',usd(R['total']),E(R['viz']),BP,R['id'])
FAQ=[('What is a Room Blueprint?','A ready-made set of 2 or 3 M. Slobo prints chosen to hang together on one wall, with plan sizes at true proportions, the spacing between frames, the wall width it suits and a one-click preview of the whole set on a wall.'),
 ('How is the Room Total calculated?','It is the plain sum of the lowest verified starting price for each print in the set, as last checked on each shop. Prices marked “from” are starting prices. Larger canvas, metal and framed sizes cost more and are priced on each shop page; the shop checkout shows the final price and delivery.'),
 ('Can I buy the whole set in one checkout?','Each print is printed to order by the shop linked beside it, so you check out print by print. Fine Art America carries large canvas, metal and framed sizes for most of the collection.'),
 ('How far apart should I hang the prints?','2.5 to 4 in between frames, as listed on each blueprint. Keep the group about two-thirds the width of the furniture below and hang the center 57–60 in from the floor, or 8–10 in above a sofa, bed or sideboard.'),
 ('Do the sizes crop the artwork?','The plan sizes are the uncropped proportions of each image at the stated height. The nearest stock size is listed too; shops may crop slightly to fit a stock size.'),
 ('Can a designer use these for a client?','Yes. The Trade page turns any blueprint, or a custom set of 1 to 3 prints, into a downloadable client spec sheet PNG with thumbnails, dimensions, finishes and verified prices.')]
items_ld=[{"@type":"ListItem","position":n+1,"url":SITE+'rooms/#'+R['id'],"item":{"@type":"CreativeWork","@id":SITE+'rooms/#'+R['id'],"name":html.unescape(R['name']),"url":SITE+'rooms/#'+R['id'],"description":html.unescape(R['why']),
  "creator":{"@id":SITE+'#artist'},"hasPart":[{"@type":"VisualArtwork","name":i['t'],"url":art_url(i['s']),"image":img(i['s']),"creator":{"@id":SITE+'#artist'},"width":{"@type":"QuantitativeValue","value":round(i['w'],1),"unitCode":"INH"},"height":{"@type":"QuantitativeValue","value":i['h'],"unitCode":"INH"}} for i in R['items']]}} for n,R in enumerate(ROOMS)]
rooms_title='Room Blueprints: 8 Complete Multi-Print Wall Sets by M. Slobo | MSloboArt'
rooms_desc='8 ready-to-hang wall art sets of 2–3 signed M. Slobo prints: Permian boardroom, Texas ranch living room, Hill Country Airbnb suite, coastal Gulf, founder office and more, with sizes, spacing, verified prices and a one-click wall preview.'
lds=[{"@context":"https://schema.org","@type":"CollectionPage","@id":SITE+'rooms/#page',"name":rooms_title,"url":SITE+'rooms/',"description":rooms_desc,"inLanguage":"en","isPartOf":{"@type":"WebSite","name":"MSloboArt","url":SITE},"about":{"@id":SITE+'#artist'},"mainEntity":{"@id":SITE+'rooms/#list'}},
     {"@context":"https://schema.org","@type":"ItemList","@id":SITE+'rooms/#list',"name":"M. Slobo Room Blueprints","numberOfItems":len(ROOMS),"itemListOrder":"https://schema.org/ItemListUnordered","itemListElement":items_ld},
     {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]},
     bc_ld([('MSloboArt',SITE),('Room Blueprints',SITE+'rooms/')])]
RCSS=('<style>.rbw{max-width:1180px;margin:0 auto;padding:0 clamp(1rem,4vw,2.4rem) 3rem}.rb-toc{display:flex;flex-wrap:wrap;gap:.4rem;list-style:none;padding:0;margin:0 0 1.5rem}.rb-toc a{display:block;font:500 .8rem/1.2 var(--sans);text-decoration:none;border:1px solid var(--line);background:var(--paper);padding:.5rem .7rem;border-radius:3px;color:var(--ink)}.rb-toc a:hover{border-color:var(--gold)}'
 '.rb{background:var(--paper);border:1px solid var(--line);border-radius:8px;padding:clamp(1rem,3vw,2rem);margin:0 0 2rem;scroll-margin-top:1rem}.rb-n{font:600 .72rem/1 var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--gold);margin:0}.rb h2{margin:.4rem 0 .2rem;font-size:clamp(1.6rem,3vw,2.2rem)}.rb-use{color:var(--soft);margin:0 0 1rem;font-size:.92rem}'
 '.rb-wall{background:linear-gradient(#ece4d6,#e6dccb);border-radius:6px;padding:clamp(1rem,4vw,2.6rem) clamp(1rem,6vw,4rem) 1.2rem}.rb-strip{display:flex;align-items:flex-end}.rb-strip figure{margin:0;min-width:0}.rb-strip img{width:100%;height:auto;display:block;box-shadow:0 10px 22px rgba(31,29,26,.22),0 0 0 6px #fbf8f2}.rb-strip figcaption{font:500 .74rem/1.3 var(--sans);text-align:center;margin-top:.9rem;color:var(--ink)}.rb-strip figcaption span{color:var(--soft)}'
 '.rb-why{margin:1rem 0 .5rem}.rb-pal{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:.5rem;margin:0 0 1rem}.rb-pal li{font:.74rem/1 var(--sans);display:flex;align-items:center;gap:.35rem;color:var(--soft)}.rb-pal span{width:16px;height:16px;border-radius:50%;border:1px solid var(--line);display:inline-block}'
 '.rb-spec{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:.6rem;margin:0 0 1rem}.rb-spec div{border-left:2px solid var(--gold);padding:.2rem .7rem}.rb-spec dt{font:600 .7rem/1.2 var(--sans);letter-spacing:.1em;text-transform:uppercase;color:var(--soft)}.rb-spec dd{margin:.2rem 0 0;font-weight:600}'
 '.rb-tab{width:100%;border-collapse:collapse;font-size:.9rem}.rb-tab th{font:600 .7rem/1.2 var(--sans);letter-spacing:.1em;text-transform:uppercase;color:var(--soft);text-align:left;border-bottom:1px solid var(--line);padding:.5rem .4rem}.rb-tab td{border-bottom:1px solid var(--line);padding:.6rem .4rem;vertical-align:top}.rb-tab .o{display:block;font-size:.76rem;color:var(--soft);font-weight:400}.rb-tab .pr{font-weight:600;white-space:nowrap}'
 '.rb-tab tfoot td{border-bottom:0;font-weight:600;font-size:1.05rem}.rb-tab tfoot td.o{font-size:.76rem;display:table-cell}.rb-buy{display:inline-block;font:600 .76rem/1.2 var(--sans);text-decoration:none;padding:.5rem .75rem;border-radius:3px;background:var(--ink);color:var(--paper)}.rb-tab .alt{display:block;font-size:.74rem;margin-top:.35rem;color:var(--sig)}.rb-cta{margin:1.2rem 0 0;display:flex;flex-wrap:wrap;gap:.5rem}'
 '.rb-faq{max-width:820px}.rb-faq h3{font-size:1.25rem;margin:1.2rem 0 .3rem}@media(max-width:640px){.rb-tab thead{display:none}.rb-tab tr{display:grid;grid-template-columns:1fr auto;gap:.3rem}.rb-tab td:last-child{grid-column:1/-1}}</style>')
toc=''.join('<li><a href="#%s">%s · %d prints · %s%s</a></li>'%(R['id'],R['name'],len(R['items']),'from ' if R['fr'] else '',usd(R['total'])) for R in ROOMS)
rbody=('<main id="main"><section class="hero slim"><div class="copy"><p class="kicker">Room Blueprints · complete wall sets</p><h1>Sell the room, not the print.</h1>'
 '<p class="lede">8 complete wall sets of 2 or 3 signed M. Slobo prints, chosen to hang together: true-proportion plan sizes, the spacing between frames, the wall width each set suits, verified starting prices with an itemized Room Total, and a one-click preview of the whole set on a wall.</p>'
 '<p class="ctas"><a class="btn gold" href="#%s">Start with the boardroom</a><a class="btn ghost" href="%strade/#spec">Designer spec sheets</a><a class="btn ghost" href="%sroom-check/">Match a set to your room’s colors</a></p></div></section><div class="rbw">%s<ul class="rb-toc">%s</ul>')%(ROOMS[0]['id'],BP,BP,crumbs('Room Blueprints'),toc)
rbody+=''.join(rcard(n+1,R) for n,R in enumerate(ROOMS))
rbody+='<section class="rb-faq"><h2>Room Blueprint questions</h2>'+''.join('<h3>%s</h3><p>%s</p>'%(E(q),E(a)) for q,a in FAQ)+'<p class="small">%s Prices last checked on each shop; the shop checkout shows the final price, sizes and delivery.</p></section></div></main>'%E(DISC)
wr(os.path.join(S,'rooms','index.html'),head(rooms_title,rooms_desc,'rooms/',img(ROOMS[0]['slugs'][0]),lds,RCSS)+header('rb-page')+rbody+FOOT+'</body></html>')
# ---------- shared JS data ----------
def pdata(p):
    lo=lowd(p,'trade');return dict(s=p['s'],t=p['t'],se=p['se'],w=p['W'],h=p['H'],o=p['o'],lo=dict(p=lo['p'],v=lo['v'],n=lo['n'],fr=lo['fr'],u=lo['u'],d=lo['d']),fa=maind(p,'trade')['u'],fan=p['main']['n'])
SPEC=dict(d=TODAY,site=SITE,prints=[pdata(p) for p in PRICED],rooms=[dict(id=R['id'],name=html.unescape(R['name']),slugs=R['slugs'],H=R['H'],gap=R['gap'],vr=R['vr']) for R in ROOMS])
wr(os.path.join(S,'assets','spec-data.js'),'/* generated by tools/gen_wave18.py from verified catalog prices */\nwindow.MSPEC='+json.dumps(SPEC,ensure_ascii=False,separators=(',',':'))+';\n')
# ---------- 2. /trade/ spec generator block ----------
opts=''.join('<option value="%s">%s (%d prints)</option>'%(R['id'],R['name'],len(R['items'])) for R in ROOMS)
TB=('<!--w18-trade--><section class="band sg" id="spec"><h2>Instant Client Spec Sheet Generator</h2>'
 '<p>Pick a Room Blueprint or build a custom set of 1 to 3 prints, name the project, and download a presentation-ready spec sheet (PNG, 2400×1600) with real thumbnails, uncropped dimensions, finish, verified unit prices, the set total and a live wall-preview link. It runs entirely in your browser; nothing is uploaded.</p>'
 '<div class="sg-grid"><form class="sg-form" id="sg-form" onsubmit="return false"><label>Room Blueprint<select id="sg-room"><option value="custom">Custom set (pick 1–3 prints)</option>%s</select></label>'
 '<div id="sg-custom" class="sg-custom"><label>Print 1<select id="sg-p1"></select></label><label>Print 2 (optional)<select id="sg-p2"></select></label><label>Print 3 (optional)<select id="sg-p3"></select></label><label>Print height<select id="sg-h"><option value="16">16 in</option><option value="24" selected>24 in</option><option value="32">32 in</option><option value="40">40 in</option></select></label></div>'
 '<label>Project / room name (optional)<input id="sg-name" type="text" maxlength="70" placeholder="Austin Model Home — Great Room"></label>'
 '<label>Recommended finish<select id="sg-fin"><option>Gallery-wrapped canvas</option><option>Framed print</option><option>Metal print</option></select></label>'
 '<p class="sg-btns"><button type="button" class="btn trywall" id="sg-dl">Download Client Spec Sheet (PNG)</button><button type="button" class="btn ghost" id="sg-print">Print-friendly view</button></p><p class="small" id="sg-msg" role="status"></p></form>'
 '<div class="sg-prev"><canvas id="sg-canvas" width="2400" height="1600" aria-label="Spec sheet preview"></canvas></div></div>'
 '<p class="small">Prices on the sheet are the lowest verified starting price per print as last checked on each shop; larger sizes and finishes are priced on each shop page.</p></section>'
 '<section class="band"><h2>Room Blueprints for client projects</h2><p>8 ready-made multi-print sets with sizes, spacing and itemized totals. <a href="%srooms/">See all Room Blueprints →</a></p><ul class="sg-rooms">%s</ul></section>'
 '<section class="band"><h2>Fulfillment, honestly</h2><ul class="facts"><li><strong>Printed to order</strong> and shipped by each print partner: Fine Art America (canvas, metal, framed, large sizes; ships worldwide), Zazzle (stretched canvas and posters), Darkroom (fine-art prints) and Art Heroes (canvas and posters, ships in the EU).</li><li><strong>No wholesale or trade discount</strong> is offered here; you pay each shop’s listed price at its checkout.</li><li><strong>One checkout per print</strong>, at the shop linked on the sheet. Lead times and shipping are set by each shop.</li><li><strong>Embed the preview</strong> on a listing or blog with the <a href="%sembed/">free Wall-Art Widget</a>.</li></ul></section><!--/w18-trade-->')%(opts,BP,''.join('<li><a href="%srooms/#%s">%s</a></li>'%(BP,R['id'],R['name']) for R in ROOMS),BP)
TCSS=('<style id="w18-sg">.sg-grid{display:grid;grid-template-columns:minmax(260px,340px) 1fr;gap:1.4rem;align-items:start}.sg-form label{display:block;font:600 .74rem/1.3 var(--sans);letter-spacing:.06em;text-transform:uppercase;color:var(--soft);margin:0 0 .8rem}.sg-form select,.sg-form input{display:block;width:100%;margin-top:.3rem;font:400 .95rem/1.3 var(--sans);padding:.55rem .6rem;border:1px solid var(--line);border-radius:3px;background:#fff;color:var(--ink);text-transform:none;letter-spacing:0}'
 '.sg-custom{border-left:2px solid var(--gold);padding-left:.8rem;margin-bottom:.8rem}.sg-custom.off{display:none}.sg-btns{display:flex;flex-wrap:wrap;gap:.5rem}.sg-prev canvas{width:100%;height:auto;border:1px solid var(--line);border-radius:6px;background:#fbf8f2;box-shadow:0 8px 24px rgba(31,29,26,.08)}.sg-rooms{columns:2;padding-left:1.1rem}@media(max-width:820px){.sg-grid{grid-template-columns:1fr}.sg-rooms{columns:1}}'
 '@media print{header.top,footer.foot,.sg-form,section:not(#spec),.hero{display:none!important}#spec>p,#spec>h2{display:none}.sg-grid{display:block}.sg-prev canvas{border:0;box-shadow:none;width:100%}}</style>')
tp=os.path.join(S,'trade','index.html');t=rd(tp)
t=re.sub(r'<!--w18-trade-->.*?<!--/w18-trade-->','',t,flags=re.S);t=re.sub(r'<style id="w18-sg">.*?</style>','',t,flags=re.S);t=re.sub(r'<script src="[^"]*assets/spec(-data)?\.js[^"]*" defer></script>','',t)
i=t.index('</section>',t.index('<section class="hero slim">'))+len('</section>');t=t[:i]+TB+t[i:]
t=t.replace('</head>',TCSS+'</head>',1)
t=t.replace('</body>','<script src="%sassets/spec-data.js?v=18" defer></script><script src="%sassets/spec.js?v=18" defer></script></body>'%(BP,BP),1)
if 'w18-cta' not in t:
    t=t.replace('<p class="ctas"><a class="btn gold" href="MSloboArt_Trade_Lookbook_2026.pdf" download>','<p class="ctas"><a class="btn trywall w18-cta" href="#spec">Make a client spec sheet (PNG)</a><a class="btn gold" href="MSloboArt_Trade_Lookbook_2026.pdf" download>',1)
assert 'w18-cta' in t
wr(tp,t)
# ---------- 3. /embed/ ----------
EMB=[dict(s=p['s'],t=p['t'],r=round(p['r'],4),lo=dict(p=p['low']['label'],n=p['low']['shop'],u=camp(p['low']['url'],'embed'))) for p in PRICED]
SETS=dict(featured=['longhorn-thunder','lone-star-pumpjack','wild-horses-of-the-plains','great-blue-heron','howdy','pumpjack-noon'],oilfield=['lone-star-pumpjack','pumpjack-dawn','pumpjack-noon','pumpjack-night','offshore-rig-sunset','refinery-lights','wind-and-oil'],
          prairie=['lone-oak-at-dusk','windswept-wheat','wild-horses-of-the-plains','cypress-creek','bluebonnet-bunny','roadrunner-sunrise'],coastal=['gulf-sail','great-blue-heron','harbor-at-dusk','offshore-rig-sunset'],words=['howdy','brave','bold','free','rise','grit','forward','bloom'])
for R in ROOMS:SETS['room-'+R['id']]=R['slugs']
for k,v in SETS.items():assert all(s in PS for s in v),k
wt=rd(os.path.join(HERE,'w18_widget.html'))
wt=wt.replace('/*DATA*/','window.WP='+json.dumps(EMB,ensure_ascii=False,separators=(',',':'))+';window.WS='+json.dumps(SETS,separators=(',',':'))+';')
assert 'window.WP=' in wt;wr(os.path.join(S,'embed','widget.html'),wt)
sel=''.join('<option value="set:%s">Rotating set: %s</option>'%(k,k.replace('room-','Room · ').replace('-',' ').title()) for k in SETS)+''.join('<option value="%s">%s</option>'%(p['s'],E(p['t'])) for p in sorted(PRICED,key=lambda x:x['t']))
em_title='Free Embeddable Wall-Art Preview Widget for Realtors, Stagers & Design Blogs | MSloboArt'
em_desc='Copy one line of code to put an interactive M. Slobo wall-art preview on your listing, design blog or energy-company site: pick a print or rotating set, light or dark theme, any size.'
ECSS=('<style>.emw{max-width:1180px;margin:0 auto;padding:0 clamp(1rem,4vw,2.4rem) 3rem}.em-grid{display:grid;grid-template-columns:minmax(260px,360px) 1fr;gap:1.6rem;align-items:start}.em-form label{display:block;font:600 .74rem/1.3 var(--sans);letter-spacing:.06em;text-transform:uppercase;color:var(--soft);margin:0 0 .8rem}.em-form select,.em-form input,.em-form textarea{display:block;width:100%;margin-top:.3rem;font:400 .92rem/1.35 var(--sans);padding:.55rem .6rem;border:1px solid var(--line);border-radius:3px;background:#fff;color:var(--ink);text-transform:none;letter-spacing:0;box-sizing:border-box}'
 '.em-form textarea{font:400 .78rem/1.45 ui-monospace,Menlo,Consolas,monospace;min-height:150px}.em-row{display:grid;grid-template-columns:1fr 1fr;gap:.6rem}.em-prev{background:linear-gradient(#ece4d6,#e6dccb);border-radius:8px;padding:1.2rem;display:flex;justify-content:center;overflow:auto}.em-prev iframe{border:0;background:transparent;max-width:100%}.em-uses{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1rem;list-style:none;padding:0}.em-uses li{background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:1rem}@media(max-width:820px){.em-grid{grid-template-columns:1fr}}</style>')
ebody=('<main id="main"><section class="hero slim"><div class="copy"><p class="kicker">Free widget · one line of code</p><h1>Put a live wall-art preview on your site.</h1><p class="lede">An interactive M. Slobo wall preview for Texas realtors, home stagers, interior design blogs and energy-sector sites. Visitors switch wall colors and sizes, browse a rotating set, and click through to the print. Free to embed; no account, no tracking script, no cookies.</p></div></section>'
 '<div class="emw">%s<div class="em-grid"><form class="em-form" id="em-form" onsubmit="return false"><label>Print or rotating set<select id="em-art">%s</select></label><label>Theme<select id="em-theme"><option value="light">Light (cream)</option><option value="dark">Dark</option></select></label>'
 '<div class="em-row"><label>Width (px)<input id="em-w" type="number" min="240" max="1200" value="380"></label><label>Height (px)<input id="em-h" type="number" min="300" max="1200" value="520"></label></div>'
 '<label>Embed code<textarea id="em-code" readonly spellcheck="false"></textarea></label><p><button type="button" class="btn trywall" id="em-copy">Copy Embed Code</button> <span class="small" id="em-msg" role="status"></span></p></form>'
 '<div class="em-prev"><iframe id="em-frame" title="MSloboArt wall preview" src="widget.html?set=featured&amp;theme=light" width="380" height="520" loading="lazy"></iframe></div></div>'
 '<h2>Who it’s for</h2><ul class="em-uses"><li><strong>Realtors &amp; stagers</strong><br>Show buyers how a staged wall could look, with the Modern Texas Ranch or Hill Country set rotating in your listing page.</li><li><strong>Interior design blogs</strong><br>Drop a single print or a Room Blueprint into a post about Texas or Western interiors.</li><li><strong>Energy-sector sites</strong><br>The oilfield set (Pumpjack Hours, Lone Star Pumpjack, Refinery Lights) fits company culture and recruiting pages.</li><li><strong>Short-term rental hosts</strong><br>Embed your room’s art on your guidebook page so guests can find the print they loved.</li></ul>'
 '<h2>Embed terms</h2><ul><li>Free for any site. Please keep the “Preview more on MSloboArt” link in the widget.</li><li>Prices shown are the lowest verified starting price as last checked on each shop; the shop checkout shows the final price.</li><li>Only the artwork thumbnails load from alwaysjungle.github.io; the widget sets no cookies.</li><li>%s</li></ul></div></main>')%(crumbs('Embed widget'),sel,E(DISC))
eld=[{"@context":"https://schema.org","@type":"WebPage","name":em_title,"url":SITE+'embed/',"description":em_desc,"inLanguage":"en","about":{"@id":SITE+'#artist'},"isPartOf":{"@type":"WebSite","name":"MSloboArt","url":SITE}},
     {"@context":"https://schema.org","@type":"WebApplication","name":"MSloboArt Wall-Art Preview Widget","url":SITE+'embed/widget.html',"applicationCategory":"DesignApplication","operatingSystem":"Any (web browser)","isAccessibleForFree":True,"creator":{"@id":SITE+'#artist'}},
     bc_ld([('MSloboArt',SITE),('Embed widget',SITE+'embed/')])]
wr(os.path.join(S,'embed','index.html'),head(em_title,em_desc,'embed/',img('longhorn-thunder'),eld,ECSS)+header('em-page')+ebody+FOOT+'<script src="%sassets/embed-page.js?v=18" defer></script></body></html>'%BP)
# ---------- 4. nav, footer, home ----------
NAV18='<a class="rbn" href="%srooms/">Room Blueprints</a>'%BP
FOOT18=' · <a href="%srooms/">Room Blueprints</a> · <a href="%strade/#spec">Designer Spec Sheets</a> · <a href="%sembed/">Embed widget</a>'%(BP,BP,BP)
css=rd(os.path.join(S,'assets','site.css'))
if '/* w18-nav */' not in css:wr(os.path.join(S,'assets','site.css'),css.rstrip('\n')+'\n/* w18-nav */.nav a.rbn{color:var(--sig);font-weight:600}/* /w18-nav */\n')
navn=footn=0
for f in glob.glob(S+'/**/*.html',recursive=True):
    if '/_tools/' in f or f.endswith('embed/widget.html'):continue
    t=rd(f);o=t
    if re.match(r'<!doctype html><html lang="en"',t,re.I) and '<nav class="nav">' in t:
        def nf(m):
            n=m.group(0)
            if 'class="rbn"' in n:return n
            n2=re.sub(r'(<a class="wpl"[^>]*>[^<]*</a>)',lambda x:x.group(1)+NAV18,n,count=1)
            if n2==n:n2=n.replace('<nav class="nav">','<nav class="nav">'+NAV18,1)
            return n2
        t=re.sub(r'<nav class="nav">.*?</nav>',nf,t,count=1,flags=re.S)
        if 'class="rbn"' in t:navn+=1
        if '<footer class="foot">' in t and 'Designer Spec Sheets' not in t:
            t=re.sub(r'(<footer class="foot">.*?<a href="[^"]*trade/">Trade</a>)',lambda m:m.group(1)+FOOT18,t,count=1,flags=re.S)
        if 'Designer Spec Sheets' in t:footn+=1
    if t!=o:wr(f,t)
hp=os.path.join(S,'index.html');t=rd(hp)
if 'w18-rooms' not in t:
    t=t.replace('<a class="btn ghost" href="trade/">For designers &amp; trade</a>','<a class="btn ghost w18-rooms" href="rooms/">Shop complete room sets</a><a class="btn ghost" href="trade/">For designers &amp; trade</a>',1)
    assert 'w18-rooms' in t;wr(hp,t)
# ---------- 5. sitemap, llms, products.json ----------
sm=rd(os.path.join(S,'sitemap.xml'));sm=re.sub(r'<!--w18-->.*?<!--/w18-->\n?','',sm,flags=re.S)
ents=['<url><loc>%srooms/</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.9</priority></url>'%(SITE,TODAY),
      '<url><loc>%sembed/</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.6</priority></url>'%(SITE,TODAY)]
sm=re.sub(r'(<url><loc>%strade/</loc><lastmod>)[^<]*'%re.escape(SITE),r'\g<1>'+TODAY,sm)
sm=sm.replace('</urlset>','<!--w18-->'+'\n'.join(ents)+'<!--/w18-->\n</urlset>');wr(os.path.join(S,'sitemap.xml'),sm)
L18=['- [Room Blueprints](%srooms/): 8 complete multi-print wall sets (2–3 prints each) with true-proportion plan sizes, spacing, recommended wall width, itemized verified starting prices and a summed Room Total, plus a one-click wall preview of the full set. Sets: %s.'%(SITE,'; '.join('%s (%d prints, %s%s)'%(html.unescape(R['name']),len(R['items']),'from ' if R['fr'] else '',usd(R['total'])) for R in ROOMS)),
     '- [Designer Spec Sheets](%strade/#spec): interior designers, stagers, office buyers and short-term rental hosts can turn any Room Blueprint or a custom 1–3 print set into a downloadable client spec sheet PNG (thumbnails, uncropped dimensions, finish, verified prices, set total, preview link). Fulfillment is print-to-order through Fine Art America, Zazzle, Darkroom and Art Heroes; no trade discount.'%SITE,
     '- [Embed widget](%sembed/): free one-line iframe wall-art preview for realtors, design blogs and energy-sector sites (single print or rotating set, light or dark theme).'%SITE]
for fn in ('llms.txt','llms-full.txt'):
    fp=os.path.join(S,fn);t=rd(fp);t='\n'.join(l for l in t.split('\n') if not l.startswith(('- [Room Blueprints]','- [Designer Spec Sheets]','- [Embed widget]')))
    t=re.sub(r'(- \[Free Wallpapers\][^\n]*\n)',lambda m:m.group(1)+'\n'.join(L18)+'\n',t,count=1);assert 'rooms/' in t;wr(fp,t)
pjf=os.path.join(S,'products.json');pj=json.load(open(pjf,encoding='utf-8'))
pj['tools'].update(room_blueprints=SITE+'rooms/',designer_spec_sheets=SITE+'trade/#spec',embed_widget=SITE+'embed/')
pj['room_blueprints']=[dict(id=R['id'],name=html.unescape(R['name']),url=SITE+'rooms/#'+R['id'],preview_url=SITE+R['viz'][len(BP):],prints=R['slugs'],group_width_in=round(R['group'],1),recommended_wall_in=R['wall'],spacing_in=R['gap'],
   room_total_usd=R['total'],total_note='Sum of the lowest verified starting price per print'+(' (includes "from" prices)' if R['fr'] else ''),items=[dict(slug=i['s'],plan_size_in=[round(i['w'],1),i['h']],price=i['lo']['p'],shop=i['lo']['n'],buy_url=i['lo']['u']) for i in R['items']]) for R in ROOMS]
json.dump(pj,open(pjf,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
json.dump(dict(new_urls=[SITE+'rooms/',SITE+'embed/',SITE+'embed/widget.html'],updated=[SITE+x for x in ['trade/','','llms.txt','llms-full.txt','products.json','sitemap.xml']],rooms=[(R['name'],len(R['items']),R['total'],R['fr'],R['slugs']) for R in ROOMS]),open(os.path.join(ROOT,'w18_manifest.json'),'w'),indent=1)
for R in ROOMS:print(html.unescape(R['name']),len(R['items']),('from ' if R['fr'] else '')+usd(R['total']),R['slugs'],'group',r1(R['group']),'wall',R['wall'])
print('priced',len(PRICED),'navs',navn,'foots',footn)
