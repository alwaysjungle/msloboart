# -*- coding: utf-8 -*-
"""Wave 16 sales engines (deterministic, idempotent). Uses only verified data already on the site:
visualizer/prints.js (buy links + prices pulled from Product JSON-LD offers by gen_engines.py) and catalog.json.
Builds: /matcher/, 10 EN buyer-intent collection pages, llms.txt, llms-full.txt, products.json, feed.xml (RSS 2.0 + Google Merchant),
robots.txt, nav + home CTA + hub wiring, sitemap block. Run after gen_engines.py."""
import re,json,os,html,glob,sys
from urllib.parse import urljoin
from email.utils import format_datetime
from datetime import datetime,timezone,timedelta
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__))
from engines_i18n import UI
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));S=os.path.join(ROOT,'site')
SITE='https://alwaysjungle.github.io/msloboart/';BP='/msloboart/';E=html.escape;U=UI['en']
TODAY='2026-12-11'
def rd(p):return open(p,encoding='utf-8').read()
def wr(p,t):
    os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'w',encoding='utf-8').write(t)
DISC='Fine-art digital print, art-directed and signed by M. Slobo, with painterly drips and gold flecks. Printed to order.'
# ---------- verified data ----------
js=rd(os.path.join(S,'visualizer','prints.js'));VP=json.loads(js[js.index('['):js.rindex(']')+1])
CAT={c['slug']:c for c in json.load(open(os.path.join(ROOT,'catalog.json'),encoding='utf-8'))}
BY={}
def camp(u,c):
    if 'zazzle.com' in u:return u.split('?')[0]
    return re.sub(r'utm_campaign=[^&]*','utm_campaign='+c,u) if 'utm_campaign=' in u else u+('&' if '?' in u else '?')+'utm_source=msloboart&utm_medium=gallery&utm_campaign='+c
for p in VP:
    w,h=Image.open(os.path.join(S,'img','full',p['s']+'.jpg')).size
    tw,th=Image.open(os.path.join(S,'img','thumb',p['s']+'.jpg')).size
    r=w/h;o='square' if abs(r-1)<.03 else ('landscape' if r>1 else 'portrait')
    prices=[]
    for l in p['b']:
        m=re.match(r'^(from )?([$€])(\d+(?:\.\d+)?)$',l.get('pr','') or '')
        if m:prices.append(dict(shop=l['n'],label=l['pr'],currency='USD' if m.group(2)=='$' else 'EUR',amount=float(m.group(3)),from_price=bool(m.group(1)),url=l['u']))
    usd=[x for x in prices if x['currency']=='USD']
    low=min(usd,key=lambda x:x['amount']) if usd else None
    main=[l for l in p['b'] if l['main']] or p['b'][:1]
    BY[p['s']]=dict(p,W=w,H=h,TW=tw,TH=th,r=r,o=o,prices=prices,low=low,main=main[0],desc=CAT[p['s']]['desc'])
P=list(BY.values());assert len(P)==56
def art_url(s,absu=True):return (SITE if absu else BP)+'art/%s/'%s
def img(s,kind='full'):return SITE+'img/%s/%s.jpg'%(kind,s)
def viz(slugs,room=None):return BP+'visualizer/?art='+','.join(slugs)+('&room='+room if room else '')
def money(x):return ('$' if x['currency']=='USD' else '€')+('%d'%x['amount'] if x['amount']==int(x['amount']) else '%.2f'%x['amount'])
# ---------- matcher tags (hand-assigned from looking at every image; used for ranking only) ----------
MOOD={
 'texas':'longhorn-thunder pumpjack-strata the-gusher drill-bit-deep flare-stack refinery-lights lone-star-pumpjack offshore-rig-sunset wind-and-oil pumpjack-dawn pumpjack-noon pumpjack-night howdy lone-oak-at-dusk wild-horses-run wild-horses-of-the-plains roadrunner-sunrise armadillo-moon horned-toad-standoff prairie-storm harbor-at-dusk windswept-wheat bluebonnet-bunny',
 'dark':'courage rise forward grit brave bold free refinery-lights lone-star-pumpjack flare-stack pumpjack-night bat-flight-at-dusk owl-moon into-the-pines harbor-at-dusk drill-bit-deep the-lantern-mouse',
 'calm':'lone-oak-at-dusk great-blue-heron mockingbird-song cypress-creek windswept-wheat porch-window-breeze gulf-sail wild-horses-of-the-plains la-maree-basse la-grande-table armadillo-moon into-the-pines monarch-migration la-boule against-the-wind',
 'word':'courage rise forward grit brave bold free bloom howdy',
 'pop':'sunflower-rodeo prairie-storm longhorn-thunder pumpjack-noon pumpjack-dawn offshore-rig-sunset wind-and-oil firewheel-fox paintbrush-hummingbird monarch-migration roadrunner-sunrise the-wandering-mole the-wandering-mole-ii horned-toad-standoff le-four-a-pain bluebonnet-bunny prairie-dog-lookout bloom la-rabasse le-comptoir-de-zinc l-atelier la-cave-de-craie'}
ROOMT={
 'living':'wild-horses-of-the-plains windswept-wheat porch-window-breeze gulf-sail against-the-wind la-grande-table la-maree-basse lone-oak-at-dusk longhorn-thunder prairie-storm cypress-creek great-blue-heron monarch-migration harbor-at-dusk la-boule la-rabasse pumpjack-dawn pumpjack-noon pumpjack-night bluebonnet-bunny paintbrush-hummingbird firewheel-fox brave bold free',
 'office':'pumpjack-strata refinery-lights offshore-rig-sunset lone-star-pumpjack harbor-at-dusk grit rise forward courage the-gusher drill-bit-deep flare-stack wind-and-oil pumpjack-dawn pumpjack-noon pumpjack-night longhorn-thunder brave bold free',
 'bedroom':'lone-oak-at-dusk cypress-creek into-the-pines owl-moon windswept-wheat gulf-sail armadillo-moon mockingbird-song great-blue-heron bloom la-maree-basse bat-flight-at-dusk monarch-migration porch-window-breeze the-lantern-mouse',
 'gift':'howdy longhorn-thunder courage grit bloom pumpjack-strata lone-oak-at-dusk roadrunner-sunrise armadillo-moon firewheel-fox the-lantern-mouse sunflower-rodeo wild-horses-run horned-toad-standoff bluebonnet-bunny prairie-storm monarch-migration bat-flight-at-dusk',
 'entry':'howdy bloom brave bold free rise courage porch-window-breeze lone-oak-at-dusk roadrunner-sunrise monarch-migration sunflower-rodeo l-atelier le-comptoir-de-zinc against-the-wind gulf-sail'}
for d in (MOOD,ROOMT):
    for k in d:
        d[k]=d[k].split();bad=[s for s in d[k] if s not in BY];assert not bad,(k,bad)
for p in P:
    p['moods']=[k for k in MOOD if p['s'] in MOOD[k]];p['rooms']=[k for k in ROOMT if p['s'] in ROOMT[k]]
# ---------- shared page chrome (from the EN collections hub, like gen_engines.py) ----------
hub=rd(os.path.join(S,'collections','index.html'))
def absolutize(fr,page_url):
    def f(m):
        a,v=m.group(1),m.group(2)
        if v.startswith(('http','mailto:','#','//','data:')) or v.startswith(BP):return m.group(0)
        full=urljoin(page_url,html.unescape(v))
        return '%s="%s"'%(a,E(BP+full[len(SITE):])) if full.startswith(SITE) else m.group(0)
    return re.sub(r'(href|src)="([^"]*)"',f,fr)
MATCH_A='<a class="match" href="%smatcher/">Gift Matcher</a>'%BP
def nav_fix(nav):
    if 'class="match"' not in nav:nav=re.sub(r'(<a class="viz"[^>]*>[^<]*</a>)',r'\1'+MATCH_A,nav,count=1)
    return nav
MARK=absolutize(re.search(r'<a class="mark".*?</a>',hub,re.S).group(0),SITE+'collections/')
NAV=nav_fix(absolutize(re.search(r'<nav class="nav">.*?</nav>',hub,re.S).group(0),SITE+'collections/'))
FOOT=absolutize(re.search(r'<footer class="foot">.*?</footer>',hub,re.S).group(0),SITE+'collections/')
def ldj(j):return '<script type="application/ld+json">%s</script>'%json.dumps(j,ensure_ascii=False).replace('</','<\\/')
def head(title,desc,rest,image,lds,extra_css=''):
    can=SITE+rest
    h='<!doctype html><html lang="en" data-base="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'%BP
    h+='<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">'%(E(title),E(desc),can)
    h+='<meta name="author" content="M. Slobo (Michael Slobodzian)"><meta name="theme-color" content="#f4efe6"><meta name="robots" content="index,follow,max-image-preview:large">'
    h+='<meta property="og:type" content="website"><meta property="og:site_name" content="MSloboArt"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:image" content="%s"><meta property="og:image:alt" content="%s"><meta property="og:locale" content="en_US">'%(E(title),E(desc),can,image,E(title))
    h+='<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s"><meta name="twitter:image" content="%s">'%(E(title),E(desc),image)
    h+='<link rel="icon" type="image/png" href="%simg/favicon.png"><link rel="apple-touch-icon" href="%simg/apple-touch-icon.png"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&amp;family=Inter:wght@400;500;600&amp;display=swap" rel="stylesheet"><link rel="stylesheet" href="%sassets/site.css"><link rel="stylesheet" href="%sassets/visualizer.css">%s'%(BP,BP,BP,BP,extra_css)
    for j in lds:h+=ldj(j)
    h+='<link rel="alternate" type="application/rss+xml" title="MSloboArt — Prints feed" href="%sfeed.xml"></head>'%SITE
    return h
def header(cls=''):return '<body class="lang-en%s"><a class="skip" href="#main">Skip to content</a><header class="top">%s\n%s</header>'%(' '+cls if cls else '',MARK,NAV)
def crumbs(name,mid=None):
    m=' › <a href="%s">%s</a>'%mid if mid else ''
    return '<nav class="crumbs" aria-label="Breadcrumb"><a href="%s">MSloboArt</a>%s › <span aria-current="page">%s</span></nav>'%(BP,m,E(name))
def bc_ld(items):return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate(items)]}
# ---------- 1. matcher ----------
MDATA=[dict(s=p['s'],t=p['t'],se=p['se'],set=p['set'],o=p['o'],tw=p['TW'],th=p['TH'],m=p['moods'],r=p['rooms'],
  low=(dict(n=p['low']['shop'],p=p['low']['label'],v=p['low']['amount'],u=camp(p['low']['url'],'matcher')) if p['low'] else None),
  bb=(dict(n=p['main']['n'],u=camp(p['main']['u'],'matcher')) if ('/featured/' in p['main']['u'] or not p['low']) else dict(n=p['low']['shop'],u=camp(p['low']['url'],'matcher'))),
  b=[dict(n=l['n'],d=l['d'],u=camp(l['u'],'matcher'),pr=l.get('pr',''),main=l['main']) for l in p['b']][:8]) for p in P]
def tile(key,label,sub,slug):
    return '<button type="button" class="mt-tile" data-v="%s" aria-pressed="false"><img src="%simg/thumb/%s.jpg" alt="" width="%d" height="%d" loading="lazy" decoding="async"><span><strong>%s</strong><em>%s</em></span></button>'%(key,BP,slug,BY[slug]['TW'],BY[slug]['TH'],E(label),E(sub))
STEP1=[('living','Living Room','Over the sofa or mantel','wild-horses-of-the-plains'),('office','Office / Study','Desk wall, credenza, study','pumpjack-strata'),('bedroom','Bedroom','Calm over the headboard','lone-oak-at-dusk'),('gift','Gift for Someone','Birthday, holiday, thank-you','howdy'),('entry','Entryway / Hall','First thing guests see','bloom')]
STEP2=[('texas','Texas & Oilfield Heritage','Pumpjacks, longhorns, big sky','lone-star-pumpjack'),('dark','Bold Monochrome / Dark','Deep tones, strong shapes','grit'),('calm','Calm Minimalist / Nature','Quiet landscapes, birds, water','great-blue-heron'),('word','Motivational Word Art','One word, big letters','courage'),('pop','Vibrant / Pop','Bright color, big energy','sunflower-rodeo')]
STEP3=[('tall','Tall / Vertical','Narrow walls, beside doors','longhorn-thunder'),('wide','Wide / Over-the-Sofa','Horizontal prints','windswept-wheat'),('set','Statement Pair / Trio','Prints that hang together','pumpjack-dawn'),('under40','Under $40 Gift','Verified shop price under $40','the-lantern-mouse')]
n40=sum(1 for p in P if p['low'] and p['low']['amount']<40);nwide=sum(1 for p in P if p['o']!='portrait')
CSS_M='''<style>.mt{max-width:1180px;margin:0 auto;padding:0 clamp(1rem,4vw,2.4rem) 3rem}.mt-steps{display:flex;gap:.5rem;margin:0 0 1rem;list-style:none;padding:0;font:600 .74rem/1 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--soft)}.mt-steps li{padding:.45rem .7rem;border:1px solid var(--line);border-radius:999px}.mt-steps li.on{background:var(--ink);color:var(--paper);border-color:var(--ink)}.mt-steps li.done{border-color:var(--gold);color:var(--gold)}
.mt-q{display:none}.mt-q.on{display:block}.mt-q h2{margin:.2rem 0 .8rem}.mt-grid{display:grid;gap:.8rem;grid-template-columns:repeat(auto-fill,minmax(170px,1fr))}
.mt-tile{display:flex;flex-direction:column;text-align:start;border:1px solid var(--line);background:var(--paper);border-radius:8px;padding:0;cursor:pointer;overflow:hidden;font:inherit;color:var(--ink);transition:transform .15s,box-shadow .15s}.mt-tile:hover,.mt-tile:focus-visible{transform:translateY(-2px);box-shadow:0 8px 22px rgba(31,29,26,.12)}.mt-tile[aria-pressed=true]{outline:3px solid var(--sig);outline-offset:-3px}
.mt-tile img{width:100%;height:150px;object-fit:cover;background:#ece4d3}.mt-tile span{padding:.6rem .7rem .75rem}.mt-tile strong{display:block;font-family:var(--serif);font-size:1.25rem;line-height:1.1}.mt-tile em{display:block;font-style:normal;font-size:.78rem;color:var(--soft);margin-top:.2rem}
.mt-back{margin-top:.9rem;background:none;border:0;color:var(--soft);font:500 .85rem var(--sans);cursor:pointer;text-decoration:underline}
#mt-res{display:none;scroll-margin-top:80px}#mt-steps{scroll-margin-top:80px}#mt-res.on{display:block}.mt-why{color:var(--soft)}.mt-cards{list-style:none;padding:0;display:grid;gap:1.2rem;grid-template-columns:repeat(auto-fill,minmax(260px,1fr))}
.mt-card{background:var(--paper);border:1px solid var(--line);border-radius:8px;padding:.8rem;display:flex;flex-direction:column}.mt-card img{width:100%;height:auto;aspect-ratio:4/5;object-fit:contain;background:#ece4d3}.mt-card h3{margin:.6rem 0 .1rem;font-size:1.4rem}.mt-card h3 a{text-decoration:none}.mt-card .ser{font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:var(--gold);margin:0}.mt-card .tags{font-size:.78rem;color:var(--soft);margin:.2rem 0 .5rem}
.mt-card .pr{font-size:.9rem;margin:.1rem 0 .6rem}.mt-card .acts{margin-top:auto;display:flex;flex-wrap:wrap;gap:.45rem}.mt-card .acts a{font:600 .78rem/1.2 var(--sans);text-decoration:none;padding:.6rem .8rem;border-radius:3px;border:1px solid var(--gold);color:var(--ink)}.mt-card .acts a.try{background:var(--sig);border-color:var(--sig);color:#fff}.mt-card .acts a.buy{background:var(--ink);border-color:var(--ink);color:var(--paper)}
.mt-set{margin:1rem 0}.mt-again{margin-top:1rem}.nav a.match{color:var(--sig);font-weight:600}@media(max-width:520px){.mt-grid{grid-template-columns:1fr 1fr}.mt-tile img{height:110px}.mt-tile strong{font-size:1.05rem}}</style>'''
MJS=r'''(function(){'use strict';var D=document,B=D.documentElement.getAttribute('data-base')||'/msloboart/',P=window.MT_PRINTS,st={room:null,mood:null,shape:null},step=0;
var RN={living:'living',office:'office',bedroom:'bedroom',gift:'living',entry:'entry'};
var LAB={living:'living room',office:'office or study',bedroom:'bedroom',gift:'gift',entry:'entryway',texas:'Texas & oilfield',dark:'bold & dark',calm:'calm & nature',word:'word art',pop:'vibrant',tall:'tall wall',wide:'wide wall',set:'pair or trio',under40:'under $40'};
function el(t,c,x){var e=D.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function show(i){step=i;[].forEach.call(D.querySelectorAll('.mt-q'),function(q,j){q.classList.toggle('on',j===i)});D.getElementById('mt-res').classList.toggle('on',i===3);[].forEach.call(D.querySelectorAll('.mt-steps li'),function(l,j){l.className=j===i?'on':(j<i?'done':'')})}
function score(p){var s=0;if(p.r.indexOf(st.room)>=0)s+=3;if(p.m.indexOf(st.mood)>=0)s+=4;if(st.shape==='set'&&p.set)s+=2;if(p.low)s+=1;if(p.b.length>4)s+=.5;return s}
function okShape(p){if(st.shape==='tall')return p.o==='portrait';if(st.shape==='wide')return p.o!=='portrait';if(st.shape==='under40')return !!(p.low&&p.low.v<40);return true}
function rank(){var pool=P.filter(okShape),idx={};P.forEach(function(p,i){idx[p.s]=i});pool.sort(function(a,b){return score(b)-score(a)||idx[a.s]-idx[b.s]});
 if(st.shape==='set'){var top=pool[0],out=[top];var mates=P.filter(function(q){return top.set&&q.set===top.set&&q.s!==top.s});if(mates.length)out=out.concat(mates);pool.forEach(function(q){if(out.length<3&&out.indexOf(q)<0&&q.se===top.se&&q.o===top.o&&q.m.indexOf(st.mood)>=0)out.push(q)});pool.forEach(function(q){if(out.length<3&&out.indexOf(q)<0&&q.o===top.o)out.push(q)});return out.slice(0,3)}
 return pool.slice(0,3)}
function why(p){var w=[];if(p.r.indexOf(st.room)>=0)w.push(LAB[st.room]);if(p.m.indexOf(st.mood)>=0)w.push(LAB[st.mood]);w.push(p.o);if(st.shape==='under40'&&p.low)w.push(p.low.p+' at '+p.low.n);return 'Matches: '+w.join(' · ')}
function results(){var r=rank(),box=D.getElementById('mt-cards'),room=RN[st.room]||'living';box.innerHTML='';
 D.getElementById('mt-sum').textContent='Your picks: '+LAB[st.room]+' · '+LAB[st.mood]+' · '+LAB[st.shape]+'. Here are the 3 best matches from all '+P.length+' signed prints.';
 r.forEach(function(p){var li=el('li','mt-card'),a=el('a');a.href=B+'art/'+p.s+'/';var im=el('img');im.src=B+'img/thumb/'+p.s+'.jpg';im.alt=p.t+' by M. Slobo';im.width=p.tw;im.height=p.th;im.loading='lazy';a.appendChild(im);li.appendChild(a);
  li.appendChild(el('p','ser',p.se+(p.set?' · '+p.set:'')));var h=el('h3'),ha=el('a',null,p.t);ha.href=B+'art/'+p.s+'/';h.appendChild(ha);li.appendChild(h);li.appendChild(el('p','tags',why(p)));
  var prs=p.b.filter(function(x){return x.pr}).slice(0,3).map(function(x){return x.n+' '+x.pr});li.appendChild(el('p','pr',prs.length?'Latest checked prices: '+prs.join(' · '):'Price shown at the shop’s checkout'));
  var acts=el('div','acts'),t=el('a','try','Try on your wall');t.href=B+'visualizer/?art='+p.s+'&room='+room;acts.appendChild(t);
  var main=(st.shape==='under40'&&p.low)?{n:p.low.n,u:p.low.u}:p.bb;var bu=el('a','buy','Buy at '+main.n+' →');bu.href=main.u;bu.target='_blank';bu.rel='noopener';acts.appendChild(bu);
  p.b.filter(function(x){return x.u!==main.u&&x.pr}).slice(0,1).forEach(function(x){var o=el('a',null,x.n+' '+x.pr);o.href=x.u;o.target='_blank';o.rel='noopener';acts.appendChild(o)});li.appendChild(acts);box.appendChild(li)});
 var all=D.getElementById('mt-all');all.href=B+'visualizer/?art='+r.map(function(p){return p.s}).join(',')+'&room='+room;all.textContent=r.length>1?'Try all '+r.length+' together on your wall':'Try it on your wall';
 try{history.replaceState(null,'','?room='+st.room+'&mood='+st.mood+'&shape='+st.shape)}catch(e){}window.MT_LAST=r.map(function(p){return p.s})}
[].forEach.call(D.querySelectorAll('.mt-q'),function(q,i){var k=q.getAttribute('data-k');[].forEach.call(q.querySelectorAll('.mt-tile'),function(b){b.addEventListener('click',function(){st[k]=b.getAttribute('data-v');[].forEach.call(q.querySelectorAll('.mt-tile'),function(x){x.setAttribute('aria-pressed',String(x===b))});if(i<2)show(i+1);else{results();show(3)}var t=D.getElementById(i<2?'mt-steps':'mt-res');if(t&&(i===2||t.getBoundingClientRect().top<0))t.scrollIntoView({behavior:'smooth',block:'start'})})});var bk=q.querySelector('.mt-back');if(bk)bk.addEventListener('click',function(){show(i-1)})});
D.getElementById('mt-restart').addEventListener('click',function(){st={room:null,mood:null,shape:null};[].forEach.call(D.querySelectorAll('.mt-tile'),function(x){x.setAttribute('aria-pressed','false')});try{history.replaceState(null,'',location.pathname)}catch(e){}show(0)});
var q=new URLSearchParams(location.search),ok=function(k,v){return !!D.querySelector('.mt-q[data-k='+k+'] .mt-tile[data-v="'+v+'"]')};
if(ok('room',q.get('room'))&&ok('mood',q.get('mood'))&&ok('shape',q.get('shape'))){st={room:q.get('room'),mood:q.get('mood'),shape:q.get('shape')};['room','mood','shape'].forEach(function(k){D.querySelector('.mt-q[data-k='+k+'] .mt-tile[data-v="'+st[k]+'"]').setAttribute('aria-pressed','true')});results();show(3)}else show(0);
window.MT={state:function(){return st},rank:rank};D.documentElement.classList.add('mt-ready')})();'''
mt_desc='Answer 3 quick picks (room, mood, wall shape or budget) and get the 3 best-matching signed M. Slobo prints, with verified prices, a free wall preview and direct shop links.'
lds=[{"@context":"https://schema.org","@type":"WebApplication","name":"Find Your Wall Print — Room & Gift Matcher","url":SITE+'matcher/',"applicationCategory":"LifestyleApplication","operatingSystem":"Any (web browser)","isAccessibleForFree":True,"description":mt_desc,"publisher":{"@type":"Organization","name":"MSloboArt","url":SITE}},
     bc_ld([('MSloboArt',SITE),('Gift Matcher',SITE+'matcher/')])]
h=head('Find Your Wall Print in 3 Clicks — Room & Gift Matcher | MSloboArt',mt_desc,'matcher/',img('wild-horses-of-the-plains'),lds,CSS_M)+header('mt-page')
h+='<main id="main"><section class="hero slim" id="mt-top"><div class="copy"><p class="kicker">Room &amp; gift matcher · 3 clicks · free</p><h1>Find your wall print</h1><p class="lede">Pick the room, the mood and the wall shape (or a gift budget). You get the 3 best matches from all %d signed prints, each with a one-click preview on your wall and direct links to the shops that print it.</p></div></section><div class="mt">'%len(P)
h+='<ol class="mt-steps" id="mt-steps" aria-hidden="true"><li class="on">1 Room</li><li>2 Mood</li><li>3 Shape / budget</li><li>Your matches</li></ol>'
for i,(k,q,opts) in enumerate([('room','Where is it going?',STEP1),('mood','What mood do you want?',STEP2),('shape','What shape is the wall, or what is the budget?',STEP3)]):
    h+='<section class="mt-q%s" data-k="%s"><h2>%d. %s</h2><div class="mt-grid">%s</div>%s</section>'%(' on' if i==0 else '',k,i+1,E(q),''.join(tile(*o) for o in opts),'<button type="button" class="mt-back">← Back</button>' if i else '')
h+='<section id="mt-res" aria-live="polite"><h2>Your 3 matches</h2><p class="mt-why" id="mt-sum"></p><ul class="mt-cards" id="mt-cards"></ul><p class="mt-set"><a class="btn gold trywall" id="mt-all" href="%svisualizer/">Try them together on your wall</a> <button type="button" class="btn ghost" id="mt-restart">Start over</button></p><p class="small">Prices are the latest the gallery checked on each shop; the shop’s checkout shows the final price, sizes, frames and delivery date. %s</p></section>'%(BP,E(DISC))
h+='<noscript><p>The matcher needs JavaScript. Browse the <a href="%scollections/">buyer guides</a> or the <a href="%svisualizer/">wall visualizer</a> instead.</p></noscript>'%(BP,BP)
h+='<section class="bg-wrap bg-guide" style="padding:2rem 0 0"><div><h2>How the matches are picked</h2><ul><li>Every result is a real print from the %d-print catalog, with the prices and links the gallery verified on each shop.</li><li>“Wide / Over-the-Sofa” shows only horizontal or square prints (%d of them); “Tall” shows only vertical prints.</li><li>“Under $40 Gift” only shows prints with a checked shop price under $40 (%d prints), and links straight to that shop.</li></ul></div><div><h2>Keep exploring</h2><ul><li><a href="%svisualizer/">Wall Visualizer</a>: upload a photo of your wall, try real sizes.</li><li><a href="%scollections/">Buyer guides</a> by room, gift and budget.</li><li><a href="%scollections/budget-wall-art-under-40/">Wall art under $40</a> · <a href="%scollections/gallery-wall-sets-for-living-room/">Gallery wall sets</a></li></ul></div></section>'%(len(P),nwide,n40,BP,BP,BP,BP)
h+='</div></main>'+FOOT+'<script>window.MT_PRINTS=%s;</script><script>%s</script></body></html>\n'%(json.dumps(MDATA,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'),MJS)
wr(os.path.join(S,'matcher','index.html'),h)
# ---------- 2. ten EN buyer-intent pages ----------
under40=[p['s'] for p in sorted([p for p in P if p['low'] and p['low']['amount']<40],key=lambda p:(p['low']['amount'],0))]
def diverse(sl,n=8):
    out=[];seen=set()
    for _ in range(4):
        for se in ['Prairie Fables','Oil and Industry','Word Posters','Art de Vivre']:
            for s in sl:
                if BY[s]['se']==se and s not in out and (se,_) not in seen:out.append(s);seen.add((se,_));break
    return out[:n]
NP=[
 dict(slug='oilfield-retirement-gifts',t='Oilfield Retirement Gifts',room='office',prints='pumpjack-strata lone-star-pumpjack the-gusher offshore-rig-sunset pumpjack-dawn pumpjack-noon pumpjack-night wind-and-oil',
  pitch='A send-off for a career spent on rigs, leases and plants: signed pumpjack, gusher and offshore prints a retiring driller, engineer or landman will actually hang at home.',
  faq=[('What is a good retirement gift for someone who worked in oil and gas?','A signed print of the work they did, sized for a home office or den. Pumpjack Strata and Lone Star Pumpjack are the most popular here; the Pumpjack Hours trio (dawn, noon, night) makes a three-piece retirement wall.')]),
 dict(slug='permian-basin-office-decor',t='Permian Basin Office Decor',room='office',prints='pumpjack-strata lone-star-pumpjack pumpjack-dawn pumpjack-night drill-bit-deep flare-stack windswept-wheat longhorn-thunder',
  pitch='West Texas wall art for Midland–Odessa offices, field offices and lobbies: pumpjacks against big sky, drill bits cutting strata, and flare stacks after dark.',
  faq=[('Which prints suit a Permian Basin operator or service-company office?','Pumpjack Strata (the pumpjack above cut-away rock layers), Drill Bit Deep and Flare Stack read clearly from across a room. For a reception wall, hang the Pumpjack Hours trio side by side.')]),
 dict(slug='houston-energy-office-art',t='Houston Energy Office Art',room='office',prints='refinery-lights offshore-rig-sunset harbor-at-dusk flare-stack wind-and-oil gulf-sail pumpjack-strata grit',
  pitch='Gulf Coast energy art for Houston offices: refinery lights, an offshore rig at sunset, the ship channel at dusk, and wind turbines beside a pumpjack.',
  faq=[('What art fits an energy company office in Houston?','Refinery Lights, Offshore Rig Sunset and Harbor at Dusk show the Gulf Coast side of the industry. Wind and Oil puts a pumpjack and wind turbines in one frame, which suits companies working across both.')]),
 dict(slug='dark-minimalist-living-room-art',t='Dark Minimalist Living Room Art',room='living',prints='grit courage brave bold free refinery-lights lone-star-pumpjack pumpjack-night',
  pitch='Deep backgrounds, one strong shape: bold word posters and night-time industrial prints for a dark, minimal living room.',
  faq=[('What wall art works in a dark or moody living room?','Prints with dark backgrounds and one bold element hold up against charcoal, navy or black walls. The word posters (Grit, Courage, Brave, Bold, Free) and the night prints (Refinery Lights, Lone Star Pumpjack, Pumpjack Night) are the darkest in the catalog.')]),
 dict(slug='gallery-wall-sets-for-living-room',t='Gallery Wall Sets for the Living Room',room='living',prints='longhorn-thunder lone-oak-at-dusk wild-horses-run bluebonnet-bunny paintbrush-hummingbird firewheel-fox brave bold',
  sets=[('Texas Room trio','longhorn-thunder lone-oak-at-dusk wild-horses-run'),('Wildflower Friends trio','bluebonnet-bunny paintbrush-hummingbird firewheel-fox'),('Pumpjack Hours trio','pumpjack-dawn pumpjack-noon pumpjack-night'),('Brave Bold Free trio','brave bold free'),('Wide prairie pair','wild-horses-of-the-plains windswept-wheat'),('Gulf coast pair','gulf-sail porch-window-breeze')],
  pitch='Ready-made pairs and trios that share a palette, so a living-room gallery wall looks planned. Preview each set on your wall in one click.',
  faq=[('How do I plan a gallery wall of 3 prints?','Pick prints with the same orientation and palette, leave 2–3 in (5–8 cm) between frames, and keep the group about two-thirds the width of the sofa. Each set on this page opens in the wall visualizer already arranged.')]),
 dict(slug='budget-wall-art-under-40',t='Wall Art Under $40',room='living',prints=' '.join(diverse(under40)),
  pitch='Signed M. Slobo art prints with a checked shop price under $40, from Threadless and TeePublic: small, affordable gifts and starter pieces.',
  faq=[('Is there signed wall art under $40?','Yes. These prints have a checked price under $40 at Threadless or TeePublic (art prints, smallest sizes). Larger sizes and frames cost more; the shop’s checkout shows the final price.')]),
 dict(slug='new-job-and-graduation-word-art-gifts',t='New Job & Graduation Word Art Gifts',room='office',prints='rise forward courage grit brave bold free bloom',
  pitch='One word for a new chapter: Rise, Forward, Courage, Grit and more, as big-letter word posters for a graduate’s first apartment or a new office.',
  faq=[('Which word poster makes a good graduation or new-job gift?','Rise and Forward suit a graduate; Grit and Courage suit someone starting a hard new role; Bloom suits a fresh start. Brave, Bold and Free also come as a matching set of three.')]),
 dict(slug='western-man-cave-wall-art',t='Western Man Cave & Game Room Wall Art',room='living',prints='longhorn-thunder the-gusher pumpjack-strata wild-horses-run prairie-storm horned-toad-standoff refinery-lights grit',
  pitch='Longhorns, gushers, stampeding horses and prairie storms: loud, Texas-sized prints for a man cave, game room or bar.',
  faq=[('What wall art fits a western man cave or game room?','Big, high-contrast pieces: Longhorn Thunder, The Gusher and Prairie Storm read from across the room. Go large (24×36 in or bigger) over a bar or sectional.')]),
 dict(slug='christmas-wall-art-gifts',t='Christmas Wall Art Gifts',room='living',prints='howdy longhorn-thunder lone-oak-at-dusk courage armadillo-moon firewheel-fox pumpjack-strata the-lantern-mouse',
  pitch='Signed prints that make easy Christmas gifts: Texas favorites, word posters and storybook critters, each previewable on the recipient’s wall before you order.',
  faq=[('Will it arrive before Christmas?','Every print is made to order by the shop you choose, so each shop shows its own production and delivery date at checkout. Check that date before you order.')]),
 dict(slug='bird-lover-art-gifts',t='Bird Lover Art Gifts',room='bedroom',prints='great-blue-heron mockingbird-song paintbrush-hummingbird owl-moon roadrunner-sunrise',
  pitch='Herons, mockingbirds, hummingbirds, owls and a roadrunner: signed bird prints for birders, backyard watchers and nature lovers.',
  faq=[('Which birds are in the collection?','A great blue heron, a northern mockingbird (the Texas state bird), a hummingbird at Indian paintbrush, an owl against the moon, and a roadrunner at sunrise.')]),
]
ex=set(os.listdir(os.path.join(S,'collections')))
for c in NP:
    c['P']=c['prints'].split();assert all(s in BY for s in c['P']),c['slug'];assert 3<=len(c['P'])<=8
    assert c['slug'] not in ex or os.path.exists(os.path.join(S,'collections',c['slug'],'.w16')) or 'w16' in rd(os.path.join(S,'collections',c['slug'],'index.html')),('duplicate slug',c['slug'])
assert all(BY[s]['low']['amount']<40 for s in NP[5]['P'])
def gfaq(c):
    lows=[BY[s]['low'] for s in c['P'] if BY[s]['low']];m=min(lows,key=lambda x:x['amount']) if lows else None
    q=list(c['faq'])
    if m:q.append(('How much do these prints cost?','The lowest checked price on this page is %s at %s. Canvas, framed and metal versions cost more; Fine Art America and Pixels show every size and frame with its price at checkout.'%(m['label'],m['shop'])))
    q+=[('What exactly am I buying?',DISC+' The print is made by the shop you order from and shipped by that shop’s print partner.'),
        ('Can I see how it looks on my wall first?','Yes. Tap “Try on your wall” on any print to open the free Wall Visualizer: upload a photo of your wall (it never leaves your browser) or pick a room, then set a real size and frame. Not sure which print? The 3-click Gift Matcher picks for you.'),
        ('Are the prints signed?','Yes. Each print carries the M. Slobo signature in the artwork.')]
    return q
def card(s,cmp,room):
    p=BY[s];shops=''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a>%s</li>'%(E(camp(l['u'],cmp)),E(l['n']),(' · '+E(l['pr'])) if l.get('pr') else '') for l in p['b'][:4])
    lab={'portrait':'Vertical','landscape':'Horizontal','square':'Square'}[p['o']]
    return ('<li class="bg-card"><a href="%s"><img src="%simg/thumb/%s.jpg" width="%d" height="%d" loading="lazy" decoding="async" alt="%s — M. Slobo"></a>'
      '<p class="ser">%s · %s</p><h3><a href="%s">%s</a></h3><p class="px">%s</p><ul class="bg-shops">%s</ul>'
      '<div class="acts"><a class="try" href="%s">Try on your wall</a><a href="%s">View print</a></div></li>')%(art_url(s,False),BP,s,p['TW'],p['TH'],E(p['t']),E(p['se']),lab,art_url(s,False),E(p['t']),E(U['shop']),shops,E(viz([s],room)),art_url(s,False))
NEWURLS=[]
for c in NP:
    rest='collections/%s/'%c['slug'];n=len(c['P']);title=c['t']+' — Signed Fine Art Prints by M. Slobo | MSloboArt'
    desc=c['pitch']+' %d signed prints, printed to order. Free wall preview.'%n
    il={"@type":"ItemList","name":c['t'],"numberOfItems":n,"itemListElement":[{"@type":"ListItem","position":i+1,"url":art_url(s),"name":BY[s]['t'],"image":img(s)} for i,s in enumerate(c['P'])]}
    cp={"@context":"https://schema.org","@type":"CollectionPage","@id":SITE+rest+'#page',"name":c['t'],"description":desc,"url":SITE+rest,"inLanguage":"en","image":img(c['P'][0]),"isPartOf":{"@type":"WebSite","name":"MSloboArt","url":SITE},"author":{"@type":"Person","@id":SITE+'#artist',"name":"M. Slobo"},"mainEntity":il}
    fq=gfaq(c);faq={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in fq]}
    bc=bc_ld([('MSloboArt',SITE),('Collections',SITE+'collections/'),(c['t'],SITE+rest)])
    cmp='w16_'+c['slug'].replace('-','_')[:30]
    h=head(title,desc,rest,img(c['P'][0]),[cp,faq,bc])+header()+crumbs(c['t'],(BP+'collections/','Collections'))
    h+='<main id="main" data-w16="1"><section class="hero slim"><div class="copy"><p class="kicker">Buyer guide · %d signed prints</p><h1>%s</h1><p class="lede">%s</p><p>%s</p><p><a class="btn gold trywall" href="%s">%s</a><a class="btn ghost" href="%smatcher/">Find your print in 3 clicks</a></p></div></section>'%(n,E(c['t']),E(c['pitch']),E(U['intro2']),E(viz(c['P'][:3],c['room'])),'Try 3 on your wall',BP)
    h+='<section class="bg-wrap"><h2>The prints</h2><ul class="bg-grid">%s</ul><p class="small">%s</p></section>'%(''.join(card(s,cmp,c['room']) for s in c['P']),E(U['price_note']))
    if c.get('sets'):
        h+='<section class="bg-wrap"><h2>Ready-made pairs &amp; trios</h2><ul class="bg-hub">'
        for nm,sl in c['sets']:
            sl=sl.split();assert all(s in BY for s in sl)
            h+='<li><a href="%s">%s<span><strong>%s</strong><span>%s · try on your wall</span></span></a></li>'%(E(viz(sl,'living')),''.join('<img src="%simg/thumb/%s.jpg" width="40" height="54" loading="lazy" decoding="async" alt="" style="width:40px;height:54px">'%(BP,s) for s in sl),E(nm),E(' + '.join(BY[s]['t'] for s in sl)))
        h+='</ul></section>'
    h+='<section class="bg-wrap bg-guide"><div><h2>%s</h2><ul>%s</ul></div><div><h2>%s</h2><ul>%s</ul></div></section>'%(E(U['h_guide']),''.join('<li>%s</li>'%E(x) for x in U['guide']),E(U['h_formats']),''.join('<li>%s</li>'%E(x) for x in U['formats']))
    h+='<section class="bg-wrap bg-faq"><h2>Questions buyers ask</h2>%s</section>'%''.join('<details><summary>%s</summary><p>%s</p></details>'%(E(q),E(a)) for q,a in fq)
    others=[x for x in NP if x is not c]
    h+='<section class="bg-wrap"><h2>More buyer guides</h2><ul class="bg-hub">%s</ul><p><a class="btn gold" href="%svisualizer/">Wall Visualizer →</a> <a class="btn ghost" href="%scollections/">All collections</a></p></section>'%(''.join('<li><a href="%scollections/%s/"><img src="%simg/thumb/%s.jpg" width="58" height="72" loading="lazy" decoding="async" alt=""><span><strong>%s</strong><span>%d prints</span></span></a></li>'%(BP,x['slug'],BP,x['P'][0],E(x['t']),len(x['P'])) for x in others),BP,BP)
    h+='</main>'+FOOT+'</body></html>\n'
    wr(os.path.join(S,rest,'index.html'),h);NEWURLS.append(SITE+rest)
# EN hub block
t=rd(os.path.join(S,'collections','index.html'));t=re.sub(r'<!--w16-hub-->.*?<!--/w16-hub-->','',t,flags=re.S)
blk='<!--w16-hub--><section class="bg-wrap" id="more-buyer-guides"><h2>Gifts, offices &amp; budgets</h2><p class="lede">Not sure? <a href="%smatcher/">The 3-click Gift Matcher</a> picks 3 prints for your room.</p><ul class="bg-hub">%s</ul></section><!--/w16-hub-->'%(BP,''.join('<li><a href="%scollections/%s/"><img src="%simg/thumb/%s.jpg" width="58" height="72" loading="lazy" decoding="async" alt=""><span><strong>%s</strong><span>%d prints</span></span></a></li>'%(BP,x['slug'],BP,x['P'][0],E(x['t']),len(x['P'])) for x in NP))
t=t.replace('</main>',blk+'</main>',1);wr(os.path.join(S,'collections','index.html'),t)
# ---------- 3. nav + home CTA ----------
CSSR='/* w16-nav */.nav a.match{color:var(--sig);font-weight:600}/* /w16-nav */'
css=rd(os.path.join(S,'assets','site.css'))
if '/* w16-nav */' not in css:wr(os.path.join(S,'assets','site.css'),css.rstrip('\n')+'\n'+CSSR+'\n')
navn=0
for f in glob.glob(S+'/**/*.html',recursive=True):
    t=rd(f)
    if not re.match(r'<!doctype html><html lang="en"',t,re.I) or '<nav class="nav">' not in t:continue
    o=t;t=re.sub(r'<nav class="nav">.*?</nav>',lambda m:nav_fix(m.group(0)),t,count=1,flags=re.S)
    if 'class="match"' in t:navn+=1
    if t!=o:wr(f,t)
hp=os.path.join(S,'index.html');t=rd(hp)
if 'w16-match' not in t:
    t=t.replace('<p class="ctas"><a class="btn gold" href="#gallery">Explore the 56 prints</a>','<p class="ctas"><a class="btn gold" href="#gallery">Explore the 56 prints</a><a class="btn trywall w16-match" href="matcher/">Find your wall print in 3 clicks</a>',1)
    assert 'w16-match' in t;wr(hp,t)
# ---------- 4. machine-readable catalog ----------
SER={'Prairie Fables':'prairie-fables','Oil and Industry':'oil-and-industry','Word Posters':'word-posters','Art de Vivre':'art-de-vivre'}
def prod(p):
    return dict(id='msloboart-'+p['s'],slug=p['s'],title=p['t'],artist='M. Slobo',brand='MSloboArt',series=p['se'],series_url=SITE+'collections/%s/'%SER[p['se']],set=p['set'] or None,
      description=p['desc'],medium=DISC,tags=[x.strip() for x in p['tg'].split(',') if x.strip()],url=art_url(p['s']),image=img(p['s']),thumbnail=img(p['s'],'thumb'),
      image_width_px=p['W'],image_height_px=p['H'],aspect_ratio=round(p['r'],4),orientation=p['o'],
      visualizer_url=SITE+'visualizer/?art='+p['s'],lowest_checked_usd_price=(dict(amount=p['low']['amount'],shop=p['low']['shop'],label=p['low']['label'],url=p['low']['url']) if p['low'] else None),
      checked_prices=[dict(shop=x['shop'],label=x['label'],amount=x['amount'],currency=x['currency'],starting_price=x['from_price'],url=x['url']) for x in p['prices']],
      buy_links=[dict(shop=l['n'],what=l['d'],url=l['u'],price=l.get('pr') or None,primary=l['main']) for l in p['b']])
PJ=dict(name='MSloboArt',artist='M. Slobo (Michael Slobodzian)',url=SITE,generated=TODAY,count=len(P),
  about='Signed fine art prints by Texas artist M. Slobo: Prairie Fables, Oil and Industry, Word Posters and Art de Vivre. '+DISC,
  price_note='Prices are the latest the gallery checked on each shop; each shop prints to order and its checkout shows the final price, sizes, frames and delivery date.',
  tools=dict(wall_visualizer=SITE+'visualizer/',gift_matcher=SITE+'matcher/',collections=SITE+'collections/',feed=SITE+'feed.xml'),prints=[prod(p) for p in P])
wr(os.path.join(S,'products.json'),json.dumps(PJ,ensure_ascii=False,indent=1)+'\n')
# ---------- 5. llms.txt / llms-full.txt ----------
coll_dirs=sorted(d for d in os.listdir(os.path.join(S,'collections')) if os.path.isdir(os.path.join(S,'collections',d)))
def ctitle(d):
    m=re.search(r'<h1>(.*?)</h1>',rd(os.path.join(S,'collections',d,'index.html')),re.S);return html.unescape(re.sub('<.*?>','',m.group(1))).strip() if m else d
def pline(p,full=False):
    pr=', '.join('%s %s'%(x['shop'],x['label']) for x in p['prices']) or 'price shown at the shop checkout'
    s='- [%s](%s): %s, %s (%d×%d px). Checked prices: %s. [Try on your wall](%svisualizer/?art=%s)'%(p['t'],art_url(p['s']),p['se']+(' · '+p['set'] if p['set'] else ''),p['o'],p['W'],p['H'],pr,SITE,p['s'])
    if full:
        s+='\n  - %s\n  - Shops: %s'%(p['desc'],'; '.join('[%s](%s)%s'%(l['n'],l['u'],(' '+l['pr']) if l.get('pr') else '') for l in p['b']))
    return s
def llms(full):
    o=['# MSloboArt','','> Signed fine art prints by M. Slobo (Michael Slobodzian), a Texas artist who designs furniture showrooms. %d prints in four series: Prairie Fables (Texas storybook landscapes and critters), Oil and Industry (pumpjacks, refineries, offshore rigs), Word Posters (one-word typography) and Art de Vivre (French everyday life). %s'%(len(P),DISC),'',
       'Prints are sold and printed to order by third-party shops (Fine Art America, Pixels, Darkroom, Art Heroes, Threadless, TeePublic, ArtPal, Zazzle). Prices listed here are the latest checked on each shop; the shop checkout has the final price, sizes, frames and delivery date. Orientation counts: %d vertical, %d horizontal, %d square.'%(sum(p['o']=='portrait' for p in P),sum(p['o']=='landscape' for p in P),sum(p['o']=='square' for p in P)),'',
       '## Tools for buyers','- [Wall Visualizer](%svisualizer/): upload a wall photo or pick a room, try any print at real sizes and frames; filter by portrait or landscape. Deep link: %svisualizer/?art=<slug>&room=<living|office|bedroom|entry|loft>'%(SITE,SITE),
       '- [Gift Matcher](%smatcher/): 3 picks (room, mood, wall shape or budget) return the 3 best-matching prints with prices and shop links.'%SITE,
       '- [Machine-readable catalog](%sproducts.json) · [Product feed (RSS + Google Merchant)](%sfeed.xml) · [Sitemap](%ssitemap.xml)'%(SITE,SITE,SITE),'',
       '## Collections and buyer guides']
    o+=['- [%s](%scollections/%s/)'%(ctitle(d),SITE,d) for d in coll_dirs]
    o+=['','## Prints']
    for se in ['Prairie Fables','Oil and Industry','Word Posters','Art de Vivre']:
        o+=['','### '+se]+[pline(p,full) for p in P if p['se']==se]
    o+=['','## Shops','- [Fine Art America](https://fineartamerica.com/profiles/msloboart): canvas, framed, metal, acrylic','- [Pixels](https://msloboart.pixels.com): same products, international','- [Darkroom](https://msloboart.darkroom.com): fine-art paper prints','- [Art Heroes](https://www.artheroes.com/en/shop/MSloboArt/240489): printed in the EU','- [Threadless](https://msloboart.threadless.com) · [TeePublic](https://www.teepublic.com/user/msloboart) · [ArtPal](https://www.artpal.com/msloboart) · [Zazzle](https://www.zazzle.com/store/msloboart)','',
       '## About','- [Trade & designers](%strade/) · [Press](%spress/) · [Licensing](%slicensing/)'%(SITE,SITE,SITE),'- Languages: English, Deutsch, Français, Español, 日本語, Italiano, 한국어, العربية']
    return '\n'.join(o)+'\n'
wr(os.path.join(S,'llms.txt'),llms(False));wr(os.path.join(S,'llms-full.txt'),llms(True))
# ---------- 6. feed.xml: RSS 2.0 + Google Merchant ----------
X=lambda s:html.escape(s,quote=True)
now=datetime(2026,12,11,22,0,tzinfo=timezone(timedelta(hours=-6)))
items=[]
for p in P:
    if not p['low']:continue
    lo=p['low'];title='%s — Signed Art Print by M. Slobo'%p['t']
    d='%s %s Series: %s.'%(p['desc'],DISC,p['se'])
    items.append('<item><title>%s</title><link>%s</link><guid isPermaLink="false">msloboart-%s</guid><description>%s</description>'
      '<g:id>msloboart-%s</g:id><g:title>%s</g:title><g:description>%s</g:description><g:link>%s</g:link><g:image_link>%s</g:image_link>'
      '<g:price>%.2f USD</g:price><g:availability>in_stock</g:availability><g:brand>MSloboArt</g:brand><g:condition>new</g:condition><g:identifier_exists>no</g:identifier_exists>'
      '<g:google_product_category>Home &amp; Garden &gt; Decor &gt; Artwork &gt; Posters, Prints, &amp; Visual Artwork</g:google_product_category><g:product_type>Wall Art &gt; Art Prints &gt; %s</g:product_type><g:custom_label_0>%s</g:custom_label_0><g:custom_label_1>%s</g:custom_label_1></item>'%(
      X(title),X(art_url(p['s'])),p['s'],X(d),p['s'],X(title),X(d),X(lo['url']),X(img(p['s'])),lo['amount'],X(p['se']),p['o'],X(lo['shop'])))
feed=('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0" xmlns:atom="http://www.w3.org/2005/Atom">\n<channel><title>MSloboArt — Signed Art Prints by M. Slobo</title><link>%s</link><atom:link href="%sfeed.xml" rel="self" type="application/rss+xml"/>'
  '<description>%d signed M. Slobo prints with a checked US-dollar shop price. %s Each item links to the shop listing that price; the shop checkout shows the final price.</description><language>en-us</language><lastBuildDate>%s</lastBuildDate>\n%s\n</channel></rss>\n')%(SITE,SITE,len(items),X(DISC),format_datetime(now),'\n'.join(items))
wr(os.path.join(S,'feed.xml'),feed)
# ---------- 7. robots.txt ----------
bots=['GPTBot','OAI-SearchBot','ChatGPT-User','PerplexityBot','Perplexity-User','ClaudeBot','Claude-SearchBot','Claude-User','Google-Extended','Googlebot','Googlebot-Image','Storebot-Google','Bingbot','Applebot','Applebot-Extended','DuckDuckBot','YandexBot','xAI-Bot','CCBot','Amazonbot','meta-externalagent']
rb='# MSloboArt: search, shopping and AI-search crawlers are welcome.\n# Catalog for machines: %sproducts.json · %sllms.txt · %sfeed.xml\n\n'%(SITE,SITE,SITE)
rb+=''.join('User-agent: %s\nAllow: /\n\n'%b for b in bots)+'User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\nSitemap: %sfeed.xml\n'%(SITE,SITE)
wr(os.path.join(S,'robots.txt'),rb)
# ---------- 8. sitemap ----------
sm=rd(os.path.join(S,'sitemap.xml'));sm=re.sub(r'<!--w16-->.*?<!--/w16-->\n?','',sm,flags=re.S)
ents=['<url><loc>%smatcher/</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>'%(SITE,TODAY)]
for c in NP:ents.append('<url><loc>%scollections/%s/</loc><lastmod>%s</lastmod><image:image><image:loc>%s</image:loc><image:title>%s</image:title></image:image></url>'%(SITE,c['slug'],TODAY,img(c['P'][0]),E(c['t'])))
sm=re.sub(r'(<url><loc>%svisualizer/</loc><lastmod>)[^<]*'%re.escape(SITE),r'\g<1>'+TODAY,sm)
sm=sm.replace('</urlset>','<!--w16-->'+'\n'.join(ents)+'<!--/w16-->\n</urlset>');wr(os.path.join(S,'sitemap.xml'),sm)
json.dump(dict(new_urls=[SITE+'matcher/']+NEWURLS,updated=[SITE+x for x in ['visualizer/','','collections/','llms.txt','llms-full.txt','feed.xml','products.json','robots.txt','sitemap.xml']]),open(os.path.join(ROOT,'w16_manifest.json'),'w'),indent=1)
print('prints',len(P),'priced feed items',len(items),'under40',len(under40),'wide',nwide,'en navs with matcher',navn,'new pages',len(NEWURLS))
