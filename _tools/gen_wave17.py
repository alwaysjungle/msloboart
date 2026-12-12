# -*- coding: utf-8 -*-
"""Wave 17 AI-native buyer magnets (deterministic, idempotent). Run after gen_wave16.py.
Builds: assets/palettes.json (real k-means Lab palettes of all 56 prints), /room-check/ (client-side Room Color Match),
/wallpapers/ (24 free wallpapers for 12 prints), Before/After card in the visualizer, nav + home CTA, sitemap, llms, products.json."""
import os,re,json,html,glob,sys
import numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(HERE,'gen_wave16.py'),encoding='utf-8').read()
pre=src[:src.index('# ---------- 1. matcher ----------')]
g={'__file__':os.path.join(HERE,'gen_wave16.py'),'__name__':'w16pre'};exec(compile(pre,'gen_wave16_prefix','exec'),g)
for k in ['SITE','BP','E','S','ROOT','BY','P','camp','art_url','img','head','header','crumbs','bc_ld','FOOT','nav_fix','rd','wr','DISC','money']:globals()[k]=g[k]
TODAY='2026-12-12'
EXCLUDE={'courage'}
# ---------- 1. palettes ----------
def srgb2lab(rgb):
    c=rgb/255.0;c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    M=np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]])
    xyz=c@M.T;xyz/=np.array([.95047,1.0,1.08883])
    f=np.where(xyz>.008856,np.cbrt(xyz),7.787*xyz+16/116)
    return np.stack([116*f[:,1]-16,500*(f[:,0]-f[:,1]),200*(f[:,1]-f[:,2])],1)
def kmeans(X,k,it=30,seed=7):
    rng=np.random.default_rng(seed);C=[X[rng.integers(len(X))]]
    for _ in range(1,k):
        d=np.min(((X[:,None,:]-np.array(C)[None])**2).sum(2),1);C.append(X[rng.choice(len(X),p=d/d.sum())])
    C=np.array(C)
    for _ in range(it):
        A=np.argmin(((X[:,None,:]-C[None])**2).sum(2),1)
        N=np.array([X[A==j].mean(0) if (A==j).any() else C[j] for j in range(k)])
        if np.allclose(N,C):break
        C=N
    return C,A
def hue(a,b):
    h=np.degrees(np.arctan2(b,a));return h+360 if h<0 else h
def cname(L,a,b):
    C=(a*a+b*b)**.5;h=hue(a,b)
    if C<9:
        if L>=90:return 'cream' if b>=4 else 'white'
        if L>=74:return 'sand beige' if b>=5 else ('pale grey' if b<=-2 else 'light greige')
        if L>=55:return 'warm taupe' if b>=5 else ('cool grey' if b<=-2 else 'stone grey')
        if L>=35:return 'taupe brown' if b>=4 else ('slate' if b<=-2 else 'graphite grey')
        if L>=18:return 'charcoal blue' if b<=-2 else 'charcoal'
        return 'near-black'
    if h<25 or h>=345:return 'oxblood' if L<40 else ('blush pink' if L>70 else 'crimson red')
    if h<50:return 'oxblood' if L<38 else ('salmon pink' if L>72 else ('brick brown' if C<35 and L<55 else 'brick red'))
    if h<72:return 'chestnut brown' if L<40 else ('peach' if L>75 else ('caramel brown' if C<30 and L<60 else ('burnt orange' if C>=45 else 'terracotta')))
    if h<92:return 'walnut brown' if L<40 else ('sand' if L>78 else (('tan brown' if L<60 else 'tan') if C<28 else 'ochre'))
    if h<112:return 'olive brown' if L<45 else ('butter yellow' if L>80 else ('khaki' if C<30 else 'golden yellow'))
    if h<150:return 'olive' if L<42 else ('sage' if C<28 else 'yellow-green')
    if h<195:return 'forest green' if L<40 else ('sage green' if C<25 else 'green')
    if h<245:return 'deep teal' if L<40 else ('aqua' if L>72 else 'teal')
    if h<300:return 'navy' if L<35 else ('sky blue' if L>72 else ('slate blue' if C<22 else 'steel blue'))
    if h<325:return 'navy' if L<40 else ('lavender' if L>70 else 'violet blue')
    return 'plum' if L<40 else ('pink' if L>70 else 'magenta rose')
def warmth(L,a,b):return max(-1.0,min(1.0,(b*.75+a*.25)/40))
def relum(rgb):
    c=np.array(rgb)/255.0;c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);return float(c@np.array([.2126,.7152,.0722]))
def palette(path):
    im=Image.open(path).convert('RGB');im.thumbnail((200,200),Image.LANCZOS)
    rgb=np.asarray(im,dtype=np.float64).reshape(-1,3);lab=srgb2lab(rgb)
    C,A=kmeans(lab,6);out=[]
    for j in range(6):
        m=A==j
        if not m.any():continue
        r=rgb[m].mean(0);L,a,b=C[j];ch=(a*a+b*b)**.5
        mx,mn=r.max()/255,r.min()/255;sat=0 if mx==0 else (mx-mn)/mx
        out.append(dict(h='#%02x%02x%02x'%tuple(int(round(v)) for v in r),rgb=[int(round(v)) for v in r],lab=[round(float(L),2),round(float(a),2),round(float(b),2)],
          c=round(float(ch),2),hu=round(float(hue(a,b)),1),sh=round(float(m.mean()),4),n=cname(L,a,b),lum=round(relum(r),4),sat=round(float(sat),3),wm=round(warmth(L,a,b),3)))
    out.sort(key=lambda x:-x['sh'])
    mL=float(lab[:,0].mean());wm=float(sum(x['wm']*x['sh'] for x in out))
    return dict(top4=out[:4],all6=out,mL=round(mL,2),wm=round(wm,3),sat=round(float(sum(x['sat']*x['sh'] for x in out)),3))
PAL={}
for p in P:PAL[p['s']]=palette(os.path.join(S,'img','full',p['s']+'.jpg'))
pj=dict(generated=TODAY,method='k-means (k=6, k-means++ seed 7) in CIE Lab on each print image downscaled to 200 px; top 4 clusters by pixel share. Fields: h hex, rgb, lab, c chroma, hu Lab hue angle, sh pixel share, n color name, lum WCAG relative luminance, sat HSV saturation, wm warmth (-1 cool to +1 warm).',
  count=len(PAL),prints={s:dict(title=BY[s]['t'],top4=v['top4'],mean_L=v['mL'],warmth=v['wm'],saturation=v['sat']) for s,v in PAL.items()})
wr(os.path.join(S,'assets','palettes.json'),json.dumps(pj,ensure_ascii=False,separators=(',',':')))
# ---------- shared data ----------
def bdesc(p,u):
    for l in p['b']:
        if l['u']==u:return l.get('d','')
    return ''
def lowd(p,c):
    lo=p['low']
    return dict(n=lo['shop'],p=lo['label'],v=lo['amount'],u=camp(lo['url'],c),d=bdesc(p,lo['url'])) if lo else None
def bbd(p,c):
    if '/featured/' in p['main']['u'] or not p['low']:return dict(n=p['main']['n'],u=camp(p['main']['u'],c))
    return dict(n=p['low']['shop'],u=camp(p['low']['url'],c))
RC=[]
for p in P:
    if p['s'] in EXCLUDE:continue
    v=PAL[p['s']]
    RC.append(dict(s=p['s'],t=p['t'],se=p['se'],set=p['set'],o=p['o'],w=p['W'],h=p['H'],tw=p['TW'],th=p['TH'],mL=v['mL'],wm=v['wm'],
      pal=[dict(h=x['h'],lab=x['lab'],c=x['c'],hu=x['hu'],sh=round(x['sh']/sum(y['sh'] for y in v['top4']),4),n=x['n']) for x in v['top4']],
      low=lowd(p,'roomcheck'),bb=bbd(p,'roomcheck')))
CSS17='<style>.rcw{max-width:1180px;margin:0 auto;padding:0 clamp(1rem,4vw,2.4rem) 3rem}.rc-in{display:grid;gap:1.4rem;grid-template-columns:minmax(0,1fr) minmax(0,1.3fr);align-items:start}@media(max-width:820px){.rc-in{grid-template-columns:1fr}}'\
 '.rc-drop{display:block;border:2px dashed var(--gold);border-radius:10px;padding:1.6rem 1.2rem;text-align:center;background:var(--paper);cursor:pointer}.rc-drop.over{background:#efe6d3}.rc-drop strong{display:block;font-family:var(--serif);font-size:1.5rem}.rc-drop input{display:block;margin:.8rem auto 0}'\
 '.rc-samples{display:grid;gap:.7rem;grid-template-columns:1fr 1fr}.rc-sample{border:1px solid var(--line);background:var(--paper);border-radius:8px;padding:0;cursor:pointer;overflow:hidden;font:inherit;color:var(--ink);text-align:start}.rc-sample canvas{display:block;width:100%;height:auto}.rc-sample span{display:block;padding:.5rem .7rem;font:600 .85rem var(--sans)}.rc-sample[aria-pressed=true]{outline:3px solid var(--sig);outline-offset:-3px}'\
 '#rc-pw canvas{max-width:100%;height:auto;border-radius:6px;cursor:crosshair;display:block}#rc-pw p{margin:.3rem 0 0}.rc-chips{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:.5rem}.rc-chips li{border:1px solid var(--line);border-radius:999px;padding:.35rem .8rem .35rem .4rem;background:var(--paper);font-size:.85rem;display:flex;align-items:center;gap:.4rem}.rc-chips .dot{width:22px;height:22px;border-radius:50%;border:1px solid rgba(0,0,0,.15)}.rc-chips code{color:var(--soft);font-size:.75rem}'\
 '.rc-cards{list-style:none;padding:0;display:grid;gap:1.2rem;grid-template-columns:repeat(auto-fill,minmax(280px,1fr))}.rc-card{background:var(--paper);border:1px solid var(--line);border-radius:8px;padding:.9rem;display:flex;flex-direction:column}.rc-card .rc-img img{width:100%;height:auto;aspect-ratio:4/5;object-fit:contain;background:#ece4d3;display:block}'\
 '.rc-card h3{margin:.3rem 0 0;font-size:1.45rem}.rc-card h3 a{text-decoration:none}.rc-rank{margin:.6rem 0 0;font:600 .72rem/1 var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--sig)}.rc-card .ser{font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:var(--gold);margin:.15rem 0 .5rem}'\
 '.rc-bar{margin:.25rem 0}.rc-bl{display:block;font:600 .68rem var(--sans);letter-spacing:.1em;text-transform:uppercase;color:var(--soft);margin-bottom:.15rem}.rc-sw{display:flex;height:26px;border-radius:5px;overflow:hidden;border:1px solid rgba(0,0,0,.12)}.rc-sw span{display:block}'\
 '.rc-why{font-size:.92rem;margin:.6rem 0 .3rem}.rc-sz,.rc-pr{font-size:.85rem;margin:.15rem 0}.rc-pr{font-weight:600}.rc-card .acts{margin-top:auto;padding-top:.7rem;display:flex;flex-wrap:wrap;gap:.45rem;align-items:center}.rc-card .acts a,.rc-card .acts button{font:600 .78rem/1.2 var(--sans);text-decoration:none;padding:.6rem .8rem;border-radius:3px;border:1px solid var(--gold);color:var(--ink);background:none;cursor:pointer}.rc-card .acts a.try{background:var(--sig);border-color:var(--sig);color:#fff}.rc-card .acts a.buy{background:var(--ink);border-color:var(--ink);color:var(--paper)}'\
 '.rc-stats{color:var(--soft);font-size:.9rem}#rc-msg{display:block;min-height:1.4em;color:var(--soft);font-size:.9rem;margin:.6rem 0}.rc-share{margin:1.2rem 0;display:flex;flex-wrap:wrap;gap:.6rem}</style>'
SAMP=[('living','Warm Oak Living Room'),('office','Dark Executive Office'),('bedroom','Bright Minimalist Bedroom'),('study','Stone &amp; Leather Study')]
rc_title='Room Color Match: Find Art That Fits Your Room’s Colors | MSloboArt'
rc_desc='Upload a photo of your room (it never leaves your browser) or try a sample room. Real color-harmony math picks the 3 signed M. Slobo prints that best fit your wall and accent colors, with checked prices and a free wall preview.'
lds=[{"@context":"https://schema.org","@type":"WebApplication","name":"Room Color Match — MSloboArt","url":SITE+'room-check/',"applicationCategory":"LifestyleApplication","operatingSystem":"Any (web browser)","isAccessibleForFree":True,"description":rc_desc,
      "featureList":["Private, in-browser photo analysis (no upload)","Wall and accent color extraction (k-means in CIE Lab)","Color-harmony scoring of %d prints"%len(RC),"Shareable PNG match card"],"publisher":{"@type":"Organization","name":"MSloboArt","url":SITE}},
     bc_ld([('MSloboArt',SITE),('Room Color Match',SITE+'room-check/')])]
samples=''.join('<button type="button" class="rc-sample" data-room="%s" aria-pressed="false"><canvas width="480" height="320" aria-hidden="true"></canvas><span>%s</span></button>'%(i,n) for i,n in SAMP)
body=('<main id="main"><section class="hero slim"><div class="copy"><p class="kicker">Room color match · private · free</p><h1>Match art to your room’s colors</h1>'
 '<p class="lede">Snap your wall and furniture. Your browser reads the wall color, the accent colors, the brightness and the warm or cool tone, then scores %d signed prints with color-harmony math and shows the 3 that fit best. The photo is never uploaded: it stays on your device.</p></div></section>'
 '<div class="rcw"><div class="rc-in"><div><label class="rc-drop" id="rc-drop" for="rc-file"><strong>Upload a photo of your room</strong>Include the wall and a bit of furniture or decor. JPG, PNG or WebP.<input type="file" id="rc-file" accept="image/*"></label>'
 '<p class="small">Private by design: the analysis runs in this tab with HTML5 Canvas. No image, color or result is sent anywhere.</p></div>'
 '<div><p class="kicker" style="margin:0 0 .5rem">Or try an illustrated sample room</p><div class="rc-samples">%s</div></div></div>'
 '<span id="rc-msg" role="status" aria-live="polite"></span>'
 '<div id="rc-pw" hidden><canvas id="rc-prev" width="900" height="600" aria-label="Your room. Click the wall to set the wall color by hand."></canvas><p class="small">Wall color off? Click your wall in the picture to set it by hand.</p></div>'
 '<section id="rc-room" hidden aria-live="polite"></section>'
 '<section id="rc-res" hidden><h2>Your 3 best-matched prints</h2><p class="rc-stats" id="rc-sum"></p><ul class="rc-cards" id="rc-cards"></ul>'
 '<p class="rc-share"><button type="button" class="btn gold" id="rc-card">Download Share Card (PNG)</button><a class="btn trywall" id="rc-all" href="%svisualizer/">See all 3 on a wall</a></p>'
 '<p class="small">Prices are the latest the gallery checked on each shop; the shop’s checkout shows the final price, sizes, frames and delivery date. %s</p></section>'
 '<noscript><p>Room Color Match needs JavaScript. Try the <a href="%smatcher/">Gift Matcher</a> or browse the <a href="%scollections/">buyer guides</a>.</p></noscript>'
 '<section class="bg-wrap bg-guide" style="padding:2rem 0 0"><div><h2>How the match is scored</h2><ul>'
 '<li>Colors are grouped with k-means clustering in CIE Lab, a color space built around human vision. The biggest group in the top part of your photo is taken as the wall; the most colorful remaining groups are your accents.</li>'
 '<li>Each print’s 4 dominant colors were measured the same way from the actual print image (<a href="%sassets/palettes.json">open the palette index</a>).</li>'
 '<li>Score = 34%% contrast against your wall (lightness gap plus complementary hue) + 38%% accent echo (how closely a print color matches your accents) + 14%% overall brightness balance + 14%% warm/cool agreement.</li>'
 '<li>Top 3 are distinct (one print per matching set) and each has a checked shop price.</li></ul></div>'
 '<div><h2>Keep exploring</h2><ul><li><a href="%svisualizer/">Wall Visualizer</a>: try real sizes and frames, export a before/after card.</li><li><a href="%smatcher/">Gift Matcher</a>: 3 clicks by room, mood and budget.</li><li><a href="%swallpapers/">Free wallpapers</a> for desktop and phone.</li></ul></div></section></div></main>'
 )%(len(RC),samples,BP,E(DISC),BP,BP,BP,BP,BP,BP)
data='<script>window.RC_PRINTS=%s;</script><script src="%sassets/roomcheck.js?v=17b" defer></script>'%(json.dumps(RC,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'),BP)
page=head(rc_title,rc_desc,'room-check/',img('lone-star-pumpjack'),lds,CSS17)+header('rc-page')+body+FOOT+data+'</body></html>'
wr(os.path.join(S,'room-check','index.html'),page)
# ---------- 2. wallpapers ----------
WP=['lone-star-pumpjack','pumpjack-dawn','offshore-rig-sunset','refinery-lights','longhorn-thunder','wild-horses-of-the-plains','lone-oak-at-dusk','windswept-wheat','great-blue-heron','bluebonnet-bunny','howdy','grit']
assert not (set(WP)&EXCLUDE) and all(s in BY for s in WP)
FD=os.path.join(S,'wallpapers','files');PV=os.path.join(S,'wallpapers','previews');os.makedirs(FD,exist_ok=True);os.makedirs(PV,exist_ok=True)
FONT='/usr/share/fonts/truetype/sand-box/google/Cormorant Garamond/CormorantGaramond-Italic-VariableFont_wght.ttf'
def font(sz):
    f=ImageFont.truetype(FONT,sz)
    try:f.set_variation_by_name('SemiBold Italic')
    except Exception:
        try:f.set_variation_by_axes([600])
        except Exception:pass
    return f
def wallpaper(s,W,H,phone):
    art=Image.open(os.path.join(S,'img','full',s+'.jpg')).convert('RGB');aw,ah=art.size
    sc=max(W/aw,H/ah);bg=art.resize((int(aw*sc)+2,int(ah*sc)+2),Image.LANCZOS)
    bx,by=(bg.width-W)//2,(bg.height-H)//2;bg=bg.crop((bx,by,bx+W,by+H)).filter(ImageFilter.GaussianBlur(W/24))
    bg=Image.blend(bg,Image.new('RGB',(W,H),(18,16,14)),.38)
    # vignette
    yy,xx=np.mgrid[0:H,0:W];d=np.sqrt(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2);v=np.clip(1-.28*np.clip(d-.35,0,None),0,1)
    bg=Image.fromarray((np.asarray(bg,dtype=np.float32)*v[...,None]).astype(np.uint8))
    if phone:maxw,maxh,cy=W*.78,H*.60,H*.55
    else:maxw,maxh,cy=W*.62,H*.78,H*.47
    k=min(maxw/aw,maxh/ah);iw,ih=int(aw*k),int(ah*k);a2=art.resize((iw,ih),Image.LANCZOS)
    mat=max(14,int(min(iw,ih)*.035));fx=(W-iw)//2-mat;fy=int(cy-ih/2)-mat;fw,fh=iw+2*mat,ih+2*mat
    sh=Image.new('L',(W,H),0);ImageDraw.Draw(sh).rectangle([fx+6,fy+14,fx+fw+6,fy+fh+14],fill=150);sh=sh.filter(ImageFilter.GaussianBlur(22))
    bg=Image.composite(Image.new('RGB',(W,H),(0,0,0)),bg,sh)
    dr=ImageDraw.Draw(bg);dr.rectangle([fx,fy,fx+fw-1,fy+fh-1],fill=(244,239,230));bg.paste(a2,(fx+mat,fy+mat))
    dr.rectangle([fx+mat-1,fy+mat-1,fx+mat+iw,fy+mat+ih],outline=(214,204,186))
    t='M. Slobo · MSloboArt';f=font(int(H*(0.022 if phone else 0.026)));tw=dr.textlength(t,font=f)
    ty=(H-int(H*.075)) if phone else min(H-int(H*.045),fy+fh+int((H-fy-fh)*.5))
    dr.text(((W-tw)/2,ty),t,font=f,fill=(236,228,214),anchor='lm' if False else None)
    return bg
FILES=[]
for s in WP:
    for kind,(W,H) in (('desktop',(1920,1080)),('phone',(1080,1920))):
        im=wallpaper(s,W,H,kind=='phone');fn='%s-%s-%dx%d.jpg'%(s,kind,W,H);fp=os.path.join(FD,fn)
        im.save(fp,'JPEG',quality=88,optimize=True,progressive=True)
        if os.path.getsize(fp)>350_000:im.save(fp,'JPEG',quality=85,optimize=True,progressive=True)
        pv=im.copy();pv.thumbnail((480,480) if kind=='desktop' else (270,480),Image.LANCZOS);pn='%s-%s.jpg'%(s,kind);pv.save(os.path.join(PV,pn),'JPEG',quality=80,optimize=True,progressive=True)
        FILES.append(dict(s=s,kind=kind,W=W,H=H,fn=fn,kb=round(os.path.getsize(fp)/1024),pv=pn,pw=pv.width,ph=pv.height))
def kb(x):return '%d KB'%x
FB={(f['s'],f['kind']):f for f in FILES}
GROUP=[('Texas oilfield',['lone-star-pumpjack','pumpjack-dawn','offshore-rig-sunset','refinery-lights']),('Landscape &amp; longhorn',['longhorn-thunder','wild-horses-of-the-plains','lone-oak-at-dusk']),('Prairie &amp; nature',['windswept-wheat','great-blue-heron','bluebonnet-bunny']),('Bold word art',['howdy','grit'])]
def wcard(s):
    p=BY[s];d=FB[(s,'desktop')];ph=FB[(s,'phone')];lo=lowd(p,'wallpapers');bb=bbd(p,'wallpapers')
    pr=('Checked price: %s at %s'%(E(lo['p']),E(lo['n']))) if lo else 'See the shop for price'
    low=('<a class="low" href="%s" target="_blank" rel="noopener">%s at %s →</a>'%(E(lo['u']),E(lo['p']),E(lo['n'])) if lo and lo['u']!=bb['u'] else '')
    return ('<li class="wp-card" id="%s"><figure><img src="%swallpapers/previews/%s" width="%d" height="%d" loading="lazy" decoding="async" alt="%s free desktop wallpaper by M. Slobo"><img class="ph" src="%swallpapers/previews/%s" width="%d" height="%d" loading="lazy" decoding="async" alt="%s free phone wallpaper by M. Slobo"></figure>'
      '<p class="ser">%s</p><h3><a href="%sart/%s/">%s</a></h3>'
      '<p class="dl"><a class="btn gold" href="%swallpapers/files/%s" download>Desktop 1920×1080 · %s</a> <a class="btn ghost" href="%swallpapers/files/%s" download>Phone 1080×1920 · %s</a></p>'
      '<p class="hang"><a class="try" href="%svisualizer/?art=%s&amp;frame=canvas">Love it on your screen? Hang the real canvas →</a></p>'
      '<p class="pr">%s</p><p class="acts"><a class="buy" href="%s" target="_blank" rel="noopener">Buy at %s →</a>%s</p></li>')%(
      s,BP,d['pv'],d['pw'],d['ph'],E(p['t']),BP,ph['pv'],ph['pw'],ph['ph'],E(p['t']),E(p['se']),BP,s,E(p['t']),BP,d['fn'],kb(d['kb']),BP,ph['fn'],kb(ph['kb']),BP,s,pr,E(bb['u']),E(bb['n']),low)
tot=sum(f['kb'] for f in FILES)
wp_title='Free Texas Wallpapers for Desktop & Phone by M. Slobo | MSloboArt'
wp_desc='12 free wallpapers (1920×1080 desktop and 1080×1920 phone) of signed M. Slobo prints: Texas oilfield pumpjacks, longhorns, prairie and bold word art. Love one? Hang the real canvas.'
gal={"@context":"https://schema.org","@type":"ImageGallery","@id":SITE+'wallpapers/#gallery',"name":"Free M. Slobo Wallpapers","url":SITE+'wallpapers/',"description":wp_desc,"isAccessibleForFree":True,
     "author":{"@type":"Person","@id":SITE+'#artist',"name":"M. Slobo","alternateName":"Michael Slobodzian"},"publisher":{"@type":"Organization","name":"MSloboArt","url":SITE},
     "associatedMedia":[{"@type":"ImageObject","contentUrl":SITE+'wallpapers/files/'+f['fn'],"url":SITE+'wallpapers/#'+f['s'],"name":'%s — free %s wallpaper (%d×%d)'%(BY[f['s']]['t'],f['kind'],f['W'],f['H']),
       "width":f['W'],"height":f['H'],"encodingFormat":"image/jpeg","thumbnailUrl":SITE+'wallpapers/previews/'+f['pv'],"creator":{"@type":"Person","name":"M. Slobo"},"creditText":"M. Slobo · MSloboArt",
       "copyrightNotice":"© 2026 M. Slobo","license":SITE+'licensing/',"acquireLicensePage":SITE+'licensing/',"isAccessibleForFree":True,
       "about":{"@type":"CreativeWork","name":BY[f['s']]['t'],"url":art_url(f['s']),"image":img(f['s']),"creator":{"@type":"Person","name":"M. Slobo"}}} for f in FILES]}
cw=[{"@context":"https://schema.org","@type":"CreativeWork","name":BY[s]['t'],"url":art_url(s),"image":img(s),"creator":{"@type":"Person","name":"M. Slobo"},"genre":BY[s]['se'],
     "workExample":[{"@type":"ImageObject","contentUrl":SITE+'wallpapers/files/'+FB[(s,k)]['fn'],"width":FB[(s,k)]['W'],"height":FB[(s,k)]['H']} for k in ('desktop','phone')]} for s in WP]
WCSS='<style>.wp{max-width:1180px;margin:0 auto;padding:0 clamp(1rem,4vw,2.4rem) 3rem}.wp-grid{list-style:none;padding:0;display:grid;gap:1.3rem;grid-template-columns:repeat(auto-fill,minmax(320px,1fr))}.wp-card{background:var(--paper);border:1px solid var(--line);border-radius:8px;padding:.9rem;display:flex;flex-direction:column}'\
 '.wp-card figure{margin:0;display:flex;gap:.5rem;align-items:flex-end}.wp-card figure img{width:72%;height:auto;border-radius:4px;display:block}.wp-card figure img.ph{width:calc(28% - .5rem)}.wp-card h3{margin:.1rem 0 .5rem;font-size:1.4rem}.wp-card h3 a{text-decoration:none}.wp-card .ser{font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:var(--gold);margin:.7rem 0 0}'\
 '.wp-card .dl{display:flex;flex-wrap:wrap;gap:.45rem;margin:.2rem 0}.wp-card .dl .btn{font-size:.78rem;padding:.6rem .8rem}.wp-card .hang a{font-weight:600;color:var(--sig)}.wp-card .pr{font-size:.85rem;margin:.2rem 0}.wp-card .acts{margin-top:auto;display:flex;flex-wrap:wrap;gap:.45rem}.wp-card .acts a{font:600 .78rem/1.2 var(--sans);text-decoration:none;padding:.6rem .8rem;border-radius:3px;border:1px solid var(--gold);color:var(--ink)}.wp-card .acts a.buy{background:var(--ink);border-color:var(--ink);color:var(--paper)}.wp-grp{margin:2rem 0 .8rem}</style>'
wbody='<main id="main"><section class="hero slim"><div class="copy"><p class="kicker">Free wallpapers · desktop &amp; phone</p><h1>Free M. Slobo wallpapers</h1><p class="lede">12 signed prints, each as a 1920×1080 desktop and a 1080×1920 phone wallpaper, matted on a backdrop blurred from the print itself. Free for your own screens. Love one? Hang the real canvas.</p></div></section><div class="wp">'
for gname,sl in GROUP:wbody+='<h2 class="wp-grp">%s</h2><ul class="wp-grid">%s</ul>'%(gname,''.join(wcard(s) for s in sl))
wbody+=('<section class="bg-wrap bg-guide" style="padding:2rem 0 0"><div><h2>Using the wallpapers</h2><ul><li>Free for personal use on your own phone, tablet or computer.</li><li>Please don’t resell, reprint or repost them as your own; for business use see <a href="%slicensing/">licensing</a>.</li><li>%d files, %.1f MB total, JPEG.</li></ul></div>'
 '<div><h2>Want it on the wall?</h2><ul><li><a href="%sroom-check/">Room Color Match</a>: upload your room, get the 3 prints that fit its colors.</li><li><a href="%svisualizer/">Wall Visualizer</a>: real sizes and frames, plus a before/after card to text.</li><li><a href="%scollections/">Buyer guides</a> by room, gift and budget.</li></ul></div></section></div></main>')%(BP,len(FILES),tot/1024,BP,BP,BP)
wp=head(wp_title,wp_desc,'wallpapers/',SITE+'wallpapers/files/'+FB[('lone-star-pumpjack','desktop')]['fn'],[gal]+cw+[bc_ld([('MSloboArt',SITE),('Free Wallpapers',SITE+'wallpapers/')])],WCSS)+header('wp-page')+wbody+FOOT+'</body></html>'
wr(os.path.join(S,'wallpapers','index.html'),wp)
# ---------- 3. visualizer before/after ----------
vi=os.path.join(S,'visualizer','index.html');t=rd(vi)
if 'id="vz-ba"' not in t:
    t=t.replace('<button type="button" class="btn gold" id="vz-save">Save room preview (PNG)</button>','<button type="button" class="btn gold" id="vz-save">Save room preview (PNG)</button> <button type="button" class="btn trywall" id="vz-ba">Share Before / After Card</button>',1)
    assert 'id="vz-ba"' in t
t=re.sub(r'assets/visualizer\.js(\?v=\d+)?"','assets/visualizer.js?v=17b"',t);wr(vi,t)
vj=os.path.join(S,'assets','visualizer.js');t=rd(vj);BA=rd(os.path.join(HERE,'w17_ba.js'))
t=re.sub(r'/\* w17-ba.*?/\* /w17-ba \*/\n\n','',t,flags=re.S);t=t.replace('/* ---------- URL deep links ---------- */',BA+'/* ---------- URL deep links ---------- */',1);assert 'w17-ba' in t;wr(vj,t)
# ---------- 4. nav, home CTA ----------
NAV17='<a class="rc" href="%sroom-check/">Color Match</a><a class="wpl" href="%swallpapers/">Free Wallpapers</a>'%(BP,BP)
CSSR='/* w17-nav */.nav a.rc{color:var(--sig);font-weight:600}/* /w17-nav */'
css=rd(os.path.join(S,'assets','site.css'))
if '/* w17-nav */' not in css:wr(os.path.join(S,'assets','site.css'),css.rstrip('\n')+'\n'+CSSR+'\n')
navn=0
for f in glob.glob(S+'/**/*.html',recursive=True):
    t=rd(f)
    if not re.match(r'<!doctype html><html lang="en"',t,re.I) or '<nav class="nav">' not in t:continue
    o=t
    def nf(m):
        n=m.group(0)
        if 'class="rc"' in n:return n
        n2=re.sub(r'(<a class="match"[^>]*>[^<]*</a>)',lambda x:x.group(1)+NAV17,n,count=1)
        return n2
    t=re.sub(r'<nav class="nav">.*?</nav>',nf,t,count=1,flags=re.S)
    if 'class="rc"' in t:navn+=1
    if t!=o:wr(f,t)
hp=os.path.join(S,'index.html');t=rd(hp)
if 'w17-rc' not in t:
    t=t.replace('<a class="btn trywall w16-match" href="matcher/">Find your wall print in 3 clicks</a>','<a class="btn trywall w16-match" href="matcher/">Find your wall print in 3 clicks</a><a class="btn ghost w17-rc" href="room-check/">Match art to your room’s colors</a><a class="btn ghost w17-wp" href="wallpapers/">Free wallpapers</a>',1)
    assert 'w17-rc' in t;wr(hp,t)
# ---------- 5. sitemap, llms, products.json ----------
sm=rd(os.path.join(S,'sitemap.xml'));sm=re.sub(r'<!--w17-->.*?<!--/w17-->\n?','',sm,flags=re.S)
ents=['<url><loc>%sroom-check/</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>'%(SITE,TODAY),
      '<url><loc>%swallpapers/</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.8</priority>%s</url>'%(SITE,TODAY,''.join('<image:image><image:loc>%swallpapers/files/%s</image:loc><image:title>%s</image:title></image:image>'%(SITE,f['fn'],E('%s — free %s wallpaper'%(BY[f['s']]['t'],f['kind']))) for f in FILES))]
sm=re.sub(r'(<url><loc>%svisualizer/</loc><lastmod>)[^<]*'%re.escape(SITE),r'\g<1>'+TODAY,sm)
sm=sm.replace('</urlset>','<!--w17-->'+'\n'.join(ents)+'<!--/w17-->\n</urlset>');wr(os.path.join(S,'sitemap.xml'),sm)
L17=['- [Room Color Match](%sroom-check/): upload a room photo (analyzed only in the browser, never uploaded) or pick a sample room; k-means color extraction and color-harmony scoring return the 3 best-matching prints with checked prices and a shareable PNG card. Palette data: %sassets/palettes.json'%(SITE,SITE),
     '- [Free Wallpapers](%swallpapers/): %d free wallpapers (1920×1080 desktop and 1080×1920 phone) for 12 prints, each linked to the real canvas.'%(SITE,len(FILES))]
for fn in ('llms.txt','llms-full.txt'):
    fp=os.path.join(S,fn);t=rd(fp);t='\n'.join(l for l in t.split('\n') if not l.startswith(('- [Room Color Match]','- [Free Wallpapers]')))
    t=re.sub(r'(- \[Gift Matcher\][^\n]*\n)',lambda m:m.group(1)+'\n'.join(L17)+'\n',t,count=1);assert 'room-check/' in t
    t=t.replace('- [Wall Visualizer](%svisualizer/): upload a wall photo or pick a room, try any print at real sizes and frames;'%SITE,'- [Wall Visualizer](%svisualizer/): upload a wall photo or pick a room, try any print at real sizes and frames, export a Before / After PNG card;'%SITE)
    wr(fp,t)
pjf=os.path.join(S,'products.json');pj2=json.load(open(pjf,encoding='utf-8'))
pj2['tools'].update(room_color_match=SITE+'room-check/',free_wallpapers=SITE+'wallpapers/',palettes=SITE+'assets/palettes.json')
for pr in pj2['prints']:
    v=PAL[pr['slug']];pr['palette']=[dict(hex=x['h'],name=x['n'],share=x['sh']) for x in v['top4']]
json.dump(pj2,open(pjf,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
json.dump(dict(new_urls=[SITE+'room-check/',SITE+'wallpapers/',SITE+'assets/palettes.json'],updated=[SITE+x for x in ['visualizer/','','llms.txt','llms-full.txt','products.json','sitemap.xml']],files=FILES),open(os.path.join(ROOT,'w17_manifest.json'),'w'),indent=1)
print('palettes',len(PAL),'rc prints',len(RC),'wallpapers',len(FILES),'total KB',tot,'min/max KB',min(f['kb'] for f in FILES),max(f['kb'] for f in FILES),'navs',navn)
