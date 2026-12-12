
import threading,http.server,functools,os,json,sys
from playwright.sync_api import sync_playwright
from PIL import Image
LIVE=len(sys.argv)>1 and sys.argv[1]=='live'
OUT='/workspace/pod_art/road_to_100_fame/qa/w18'+('_live' if LIVE else '');os.makedirs(OUT,exist_ok=True)
if LIVE:B='https://alwaysjungle.github.io/msloboart/';HOST='alwaysjungle.github.io'
else:
    os.makedirs('/tmp/w18srv',exist_ok=True)
    if not os.path.exists('/tmp/w18srv/msloboart'):os.symlink('/workspace/pod_art/road_to_100_fame/site','/tmp/w18srv/msloboart')
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*a):pass
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',8818),functools.partial(Q,directory='/tmp/w18srv'));threading.Thread(target=srv.serve_forever,daemon=True).start()
    B='http://127.0.0.1:8818/msloboart/';HOST='127.0.0.1'
M=json.load(open('/workspace/pod_art/road_to_100_fame/w18_manifest.json'))
R={};TOT=0
with sync_playwright() as p:
    br=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def page(u,vp=(1280,900)):
        ctx=br.new_context(accept_downloads=True,viewport={'width':vp[0],'height':vp[1]});ctx.grant_permissions(['clipboard-read','clipboard-write'],origin=B.split('/msloboart')[0])
        pg=ctx.new_page();errs=[];imgs=[]
        pg.on('pageerror',lambda e:errs.append('pageerror '+str(e)))
        pg.on('console',lambda m:errs.append('console '+m.text) if m.type=='error' else None)
        pg.on('requestfailed',lambda r:errs.append('reqfail '+r.url) if HOST in r.url else None)
        pg.on('response',lambda r:(errs.append('http %d %s'%(r.status,r.url)) if r.status>=400 and HOST in r.url else (imgs.append(r.url) if '/img/' in r.url else None)))
        pg.goto(B+u,wait_until='networkidle');return pg,errs,imgs
    # rooms
    pg,errs,imgs=page('rooms/');pg.evaluate("window.scrollTo(0,document.body.scrollHeight)");pg.wait_for_timeout(1500)
    rr=pg.evaluate("""()=>({cards:document.querySelectorAll('.rb').length,thumbs:document.querySelectorAll('.rb-strip img').length,buys:document.querySelectorAll('.rb-buy').length,
      previews:[...document.querySelectorAll('.rb-cta a.trywall')].map(a=>a.getAttribute('href')),totals:[...document.querySelectorAll('.rb-tab tfoot .pr')].map(x=>x.textContent),
      broken:[...document.images].filter(i=>i.complete&&!i.naturalWidth).map(i=>i.src)})""")
    pg.screenshot(path=OUT+'/rooms.png');rr['errs']=errs;R['rooms']=rr
    vz=[]
    for href in rr['previews']:
        slugs=href.split('art=')[1].split('&')[0].split(',')
        pg2,e2,im2=page(href.replace('/msloboart/',''));pg2.wait_for_timeout(900)
        got=[s for s in slugs if any(('/'+s+'.jpg') in u for u in im2)]
        ready=pg2.evaluate("document.documentElement.classList.contains('vz-ready')")
        vz.append(dict(slugs=len(slugs),loaded=len(got),ready=ready,errs=e2))
        if len(vz)==1:pg2.screenshot(path=OUT+'/viz_boardroom.png')
        pg2.context.close()
    R['viz']=vz
    # trade spec
    pg,errs,imgs=page('trade/?room=coastal-gulf-retreat');pg.wait_for_function("document.documentElement.classList.contains('sg-ready')");pg.wait_for_timeout(800)
    tr={'pre':pg.evaluate("document.getElementById('sg-room').value"),'dl':[]}
    for rid in [r[4] and None or None for r in []]:pass
    rooms=pg.evaluate("[...document.querySelectorAll('#sg-room option')].map(o=>o.value).filter(v=>v!=='custom')")
    for rid in rooms:
        pg.select_option('#sg-room',rid);pg.wait_for_timeout(500)
        with pg.expect_download() as d:pg.click('#sg-dl')
        fp=os.path.join(OUT,d.value.suggested_filename);d.value.save_as(fp);im=Image.open(fp);tr['dl'].append((d.value.suggested_filename,im.size,os.path.getsize(fp)//1024))
    pg.select_option('#sg-room','custom');pg.select_option('#sg-p1','windswept-wheat');pg.select_option('#sg-p2','longhorn-thunder');pg.select_option('#sg-p3','howdy');pg.select_option('#sg-fin','Metal print')
    pg.fill('#sg-name','Austin Model Home — Great Room');pg.wait_for_timeout(900)
    with pg.expect_download() as d:pg.click('#sg-dl')
    fp=os.path.join(OUT,d.value.suggested_filename);d.value.save_as(fp);tr['custom']=(d.value.suggested_filename,Image.open(fp).size);tr['msg']=pg.evaluate("document.getElementById('sg-msg').textContent")
    tr['courage_offered']=pg.evaluate("[...document.querySelectorAll('#sg-p1 option')].some(o=>o.value==='courage')");tr['custom_opts']=pg.evaluate("document.querySelectorAll('#sg-p1 option').length")
    pg.evaluate("window.print=function(){window.__printed=1}");pg.click('#sg-print');pg.wait_for_timeout(700);tr['print']=pg.evaluate("window.__printed===1")
    pg.emulate_media(media='print');pg.screenshot(path=OUT+'/trade_print.png');pg.emulate_media(media='screen');pg.screenshot(path=OUT+'/trade.png',full_page=False)
    tr['errs']=errs;R['trade']=tr
    # embed
    pg,errs,imgs=page('embed/');pg.wait_for_function("document.documentElement.classList.contains('em-ready')")
    pg.select_option('#em-art','howdy');pg.fill('#em-w','420');pg.wait_for_timeout(1200)
    em={'src':pg.evaluate("document.getElementById('em-frame').getAttribute('src')"),'code':pg.evaluate("document.getElementById('em-code').value")[:160]}
    pg.click('#em-copy');pg.wait_for_timeout(500);em['copied']=pg.evaluate("document.documentElement.getAttribute('data-copied')")
    try:em['clip_match']=pg.evaluate("navigator.clipboard.readText()")==pg.evaluate("document.getElementById('em-code').value")
    except Exception as e:em['clip_match']='n/a '+str(e)[:80]
    fr=pg.frame_locator('#em-frame');em['frame_title']=fr.locator('#ti').text_content();pg.screenshot(path=OUT+'/embed.png');em['errs']=errs;R['embed']=em
    # widget
    wd={}
    for key,u in [('single','embed/widget.html?art=howdy&theme=light'),('set','embed/widget.html?set=oilfield&theme=dark'),('room','embed/widget.html?set=room-permian-executive-boardroom'),('bad','embed/widget.html?art=courage')]:
        pg,errs,imgs=page(u,(380,520));pg.wait_for_timeout(600)
        x=pg.evaluate("""()=>({n:+document.documentElement.getAttribute('data-ready'),t:document.getElementById('ti').textContent,img:document.getElementById('im').naturalWidth,buy:document.getElementById('buy').href,more:document.getElementById('more').href,pr:document.getElementById('pr').textContent})""")
        if x['n']>1:
            pg.click('#nx');pg.wait_for_timeout(300);x['next']=pg.evaluate("document.getElementById('ti').textContent")
        pg.click('#sz button:nth-child(3)');pg.click('#sw button:nth-child(2)');x['errs']=errs;wd[key]=x;pg.screenshot(path=OUT+'/widget_%s.png'%key)
    R['widget']=wd
    br.close()
def ec(o):
    n=0
    if isinstance(o,dict):
        for k,v in o.items():n+=len(v) if k in('errs','broken') else ec(v)
    elif isinstance(o,list):
        for v in o:n+=ec(v)
    return n
print(json.dumps(R,indent=0,ensure_ascii=False)[:9000]);print('TOTAL_ERRORS',ec(R))
