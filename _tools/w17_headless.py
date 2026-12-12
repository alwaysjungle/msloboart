
import threading,http.server,functools,os,json,sys
from playwright.sync_api import sync_playwright
os.makedirs('/tmp/w17srv',exist_ok=True)
if not os.path.exists('/tmp/w17srv/msloboart'):os.symlink('/workspace/pod_art/road_to_100_fame/site','/tmp/w17srv/msloboart')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8817),functools.partial(Q,directory='/tmp/w17srv'));threading.Thread(target=srv.serve_forever,daemon=True).start()
B='http://127.0.0.1:8817/msloboart/';OUT='/workspace/pod_art/road_to_100_fame/qa/w17';os.makedirs(OUT,exist_ok=True)
R={}
with sync_playwright() as p:
    br=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def page(u):
        ctx=br.new_context(accept_downloads=True,viewport={'width':1280,'height':900});pg=ctx.new_page();errs=[]
        pg.on('pageerror',lambda e:errs.append('pageerror '+str(e)))
        pg.on('console',lambda m:errs.append('console '+m.text) if m.type=='error' else None)
        pg.on('requestfailed',lambda r:errs.append('reqfail '+r.url) if '127.0.0.1' in r.url else None)
        pg.on('response',lambda r:errs.append('http %d %s'%(r.status,r.url)) if r.status>=400 and '127.0.0.1' in r.url else None)
        pg.goto(B+u,wait_until='networkidle');return pg,errs
    # room check
    pg,errs=page('room-check/');rc={}
    rc['ready']=pg.evaluate("document.documentElement.classList.contains('rc-ready')");rc['n']=pg.evaluate('RC.prints')
    for sid in ['living','office','bedroom','study']:
        pg.click('.rc-sample[data-room=%s]'%sid);pg.wait_for_timeout(300)
        rc[sid]=pg.evaluate("""()=>({cards:document.querySelectorAll('#rc-cards .rc-card').length,top:RC.last.top.map(r=>[r.p.s,Math.round(r.score*100)]),wall:document.querySelector('#rc-room .rc-chips li').textContent,why:document.querySelector('.rc-why').textContent,size:document.querySelector('.rc-sz').textContent,price:document.querySelector('.rc-pr').textContent,links:[...document.querySelectorAll('#rc-cards .rc-card:first-child .acts a')].map(a=>a.href)})""")
    with pg.expect_download() as d:pg.click('#rc-card')
    dl=d.value;fp=os.path.join(OUT,dl.suggested_filename);dl.save_as(fp);rc['card']=dl.suggested_filename
    pg.set_input_files('#rc-file','/workspace/pod_art/road_to_100_fame/qa/w17/room_test.jpg');pg.wait_for_timeout(1500)
    rc['upload']=pg.evaluate("""()=>({cards:document.querySelectorAll('#rc-cards .rc-card').length,top:RC.last.top.map(r=>[r.p.s,Math.round(r.score*100)]),wall:document.querySelector('#rc-room .rc-chips li').textContent,msg:document.querySelector('#rc-msg').textContent,why:document.querySelector('.rc-why').textContent})""")
    with pg.expect_download() as d:pg.click('#rc-cards .rc-card:nth-child(2) .card-dl')
    d.value.save_as(os.path.join(OUT,'upload-'+d.value.suggested_filename))
    # manual wall pick
    bb=pg.query_selector('#rc-prev').bounding_box();pg.click('#rc-prev',position={'x':bb['width']*.5,'y':bb['height']*.15});pg.wait_for_timeout(300)
    rc['pick']=pg.evaluate("document.querySelector('#rc-msg').textContent")
    rc['errs']=errs;R['room-check']=rc;pg.screenshot(path=os.path.join(OUT,'rc.png'),full_page=False)
    # wallpapers
    pg,errs=page('wallpapers/')
    pg.evaluate("window.scrollTo(0,document.body.scrollHeight)");pg.wait_for_timeout(1500)
    R['wallpapers']=dict(dl=pg.evaluate("document.querySelectorAll('a[download]').length"),hang=pg.evaluate("document.querySelectorAll('.hang a').length"),buy=pg.evaluate("document.querySelectorAll('a.buy').length"),
       broken=pg.evaluate("[...document.images].filter(i=>i.complete&&!i.naturalWidth).map(i=>i.src)"),errs=errs)
    # visualizer single + trio
    for key,u in [('viz1','visualizer/?art=wild-horses-of-the-plains&size=24x36&frame=canvas'),('viz3','visualizer/?art=pumpjack-dawn,pumpjack-noon,pumpjack-night&room=office&frame=black')]:
        pg,errs=page(u);pg.wait_for_timeout(800)
        with pg.expect_download() as d:pg.click('#vz-ba')
        fn=d.value.suggested_filename;d.value.save_as(os.path.join(OUT,fn))
        with pg.expect_download() as d2:pg.click('#vz-save')
        R[key]=dict(ba=fn,save=d2.value.suggested_filename,msg=pg.evaluate("document.querySelector('#vz-msg').textContent"),errs=errs)
    br.close()
print(json.dumps(R,indent=1,ensure_ascii=False))
