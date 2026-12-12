
import re,os,glob,json,html,sys
import xml.etree.ElementTree as ET
from urllib.parse import urljoin,urlparse,unquote
S='/workspace/pod_art/road_to_100_fame/site';BP='/msloboart/'
BAN=re.compile(r'hand[- ]painted|finished by hand|original painting|\bai[- ]art\b|ai[- ]assisted',re.I)
ZQ=re.compile(r'zazzle\.com[^"\'\s<>)]*\?',re.I)
files=[f for f in glob.glob(S+'/**/*',recursive=True) if os.path.isfile(f) and f.endswith(('.html','.js','.json','.txt','.xml','.css','.md')) and '/_tools/' not in f]
ban=[];zq=[];ld=0;ldbad=[];miss=set();pages=0;checked=0
for f in files:
    t=open(f,encoding='utf-8',errors='replace').read()
    for m in BAN.finditer(t):ban.append((f[len(S):],t[max(0,m.start()-40):m.end()+40]))
    for m in ZQ.finditer(t):zq.append((f[len(S):],t[m.start():m.end()+30]))
    if not f.endswith('.html'):continue
    pages+=1
    for m in re.findall(r'<script type="application/ld\+json">(.*?)<\/script>',t,re.S):
        ld+=1
        try:json.loads(m)
        except Exception as e:ldbad.append((f,str(e)))
    rel=f[len(S):];pu='https://x'+BP+rel.lstrip('/')
    for a in re.findall(r'(?:src|href)="([^"]+)"',t):
        a=html.unescape(a)
        if a.startswith(('http:','https:','mailto:','#','data:','javascript:','//')):continue
        u=urlparse(urljoin(pu,a));p=unquote(u.path)
        if not p.startswith(BP):miss.add((rel,a));continue
        fp=os.path.join(S,p[len(BP):]);checked+=1
        if p.endswith('/') or os.path.isdir(fp):fp=os.path.join(fp,'index.html')
        if not os.path.exists(fp):miss.add((rel,a))
xmlok={}
for x in ['sitemap.xml','feed.xml']:
    try:r=ET.parse(os.path.join(S,x)).getroot();xmlok[x]='ok %d children'%len(list(r.iter('{http://www.sitemaps.org/schemas/sitemap/0.9}url'))or len(list(r.iter('item'))))
    except Exception as e:xmlok[x]='BAD '+str(e)
for j in ['assets/palettes.json','products.json']:
    json.load(open(os.path.join(S,j)));xmlok[j]='ok'
# sitemap loc files exist
sm=open(os.path.join(S,'sitemap.xml')).read();smiss=[]
for u in re.findall(r'<(?:loc|image:loc)>([^<]+)<',sm):
    p=u.replace('https://alwaysjungle.github.io/msloboart/','');fp=os.path.join(S,p)
    if p=='' or p.endswith('/'):fp=os.path.join(fp,'index.html')
    if not os.path.exists(fp):smiss.append(u)
print('files',len(files),'html pages',pages,'internal refs checked',checked)
print('banned',len(ban),ban[:8]);print('zazzle query',len(zq),zq[:5]);print('jsonld',ld,'bad',ldbad[:5]);print('missing',len(miss),sorted(miss)[:15]);print(xmlok);print('sitemap urls',sm.count('<url>'),'missing',smiss[:5])
