(()=>{const A=window.ART,L=window.L,P=window.P,d=document,lb=d.getElementById('lb');if(!lb)return;let cur=0;
const $=id=>d.getElementById(id);const LG=(d.documentElement.lang||'en').slice(0,2);const U=x=>(x.includes('utm_')||x.includes('zazzle.com'))?x:x+(x.includes('?')?'&':'?')+'utm_source=msloboart&utm_medium=gallery&utm_campaign=lightbox_'+LG;{const bb=$('lbbuy'),ls=$('lbs');if(bb&&ls){const fc=ls.parentNode;fc.insertBefore(bb.closest('div'),ls.nextSibling)}}
function show(i){cur=(i+A.length)%A.length;const a=A[cur];const im=$('lbimg');im.src=P+'img/full/'+a.s+'.jpg';im.width=a.w;im.height=a.h;im.alt=a.t+' — M. Slobo';
$('lbt').textContent=a.t;$('lbs').textContent=a.se+(a.st?' · '+a.st:'');$('lbl').textContent=a.ln||'';$('lbd').textContent=a.d.replace(/\s*Signed by the artist M\. Slobo and finished with painterly drips and gold flecks\.\s*/,' ').trim();$('lbai').textContent=L.ai;
const b=$('lbbuy');b.innerHTML='';const B=(window.BUY||{})[a.s];{const pr=d.createElement('a');pr.className='shopnow';pr.href=B?U(B):P+'art/'+a.s+'/';if(B){pr.rel='noopener';pr.target='_blank'}pr.textContent=L.buy+' →';b.appendChild(pr)}
{const pg=d.createElement('a');pg.href=P+'art/'+a.s+'/';pg.textContent=(L.page||'Full print page');b.appendChild(pg)}L.shops.forEach(([n,u])=>{const x=d.createElement('a');x.href=U(u);x.rel='noopener';x.target='_blank';x.textContent=n;b.appendChild(x)});$('lbav').textContent=L.avail;
if(!lb.open)lb.showModal();history.replaceState(null,'','#p/'+a.s);[cur+1,cur-1].forEach(j=>{const k=A[(j+A.length)%A.length];new Image().src=P+'img/full/'+k.s+'.jpg'})}
function close(){lb.close();history.replaceState(null,'',location.pathname+location.search)}
d.addEventListener('click',e=>{const o=e.target.closest('.open');if(o){e.preventDefault();show(+o.dataset.i)}});
lb.querySelector('.x').onclick=close;lb.querySelector('.pv').onclick=()=>show(cur-1);lb.querySelector('.nx').onclick=()=>show(cur+1);
lb.addEventListener('click',e=>{if(e.target===lb)close()});lb.addEventListener('cancel',e=>{e.preventDefault();close()});
d.addEventListener('keydown',e=>{if(!lb.open)return;if(e.key==='ArrowRight')show(cur+1);if(e.key==='ArrowLeft')show(cur-1)});
let sx=0;lb.addEventListener('touchstart',e=>sx=e.touches[0].clientX,{passive:true});lb.addEventListener('touchend',e=>{const dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>50)show(cur+(dx<0?1:-1))});
d.querySelectorAll('.filters button').forEach(btn=>btn.onclick=()=>{d.querySelectorAll('.filters button').forEach(x=>x.classList.toggle('on',x===btn));const f=btn.dataset.f;
d.querySelectorAll('#grid .card').forEach(c=>c.classList.toggle('hide',!(f==='all'||c.dataset.s.split(' ').includes(f))))});
const m=location.hash.match(/^#p\/(.+)$/);if(m){const i=A.findIndex(a=>a.s===m[1]);if(i>=0)show(i)}})();
(()=>{const d=document,st=d.getElementById('vstage');if(!st)return;const A=window.ART,P=window.P,S=window.VS,Z=window.VZ;
let r=0,z=1,f='framed',i=Math.max(0,A.findIndex(a=>a.s==='lone-oak-at-dusk'));const wm=location.hash.match(/^#wall\/([a-z0-9-]+)$/);if(wm){const j=A.findIndex(a=>a.s===wm[1]);if(j>=0)i=j}
const art=d.getElementById('vart'),mat=art.querySelector('.vmat'),img=d.getElementById('vimg'),sel=d.getElementById('vsel'),dim=d.getElementById('vdim'),sc=[...st.querySelectorAll('.vscene')];
function draw(){const s=S[r],a=A[i];let[pw,ph]=Z[z];if(a.w>a.h)[pw,ph]=[ph,pw];/*RATIOFIT*/{const q=a.w/a.h;if(Math.abs(q-.7468)>.03){const L=Math.max(pw,ph);if(q>=1){pw=L;ph=Math.round(L/q*10)/10}else{ph=L;pw=Math.round(L*q*10)/10}}}
const fr=f==='framed'?1.25:0,mt=f==='framed'?2:0,ow=pw+2*(fr+mt),oh=ph+2*(fr+mt);
const c=Math.max(58,s.T+s.G+oh/2),x=(s.W-ow)/2,y=s.F-c-oh/2;
st.style.aspectRatio=s.W+'/'+s.H;sc.forEach((e,j)=>{if(j===r)e.removeAttribute("hidden");else e.setAttribute("hidden","")});const k=st.clientWidth/s.W;
Object.assign(art.style,{left:x*k+'px',top:y*k+'px',width:ow*k+'px',height:oh*k+'px',padding:fr*k+'px'});mat.style.padding=mt*k+'px';
art.className='vart '+f;art.style.boxShadow=f==='framed'?`0 ${.7*k}px ${2.4*k}px rgba(0,0,0,.38)`:`${.6*k}px ${1*k}px ${2.2*k}px rgba(0,0,0,.42),inset -${.4*k}px 0 0 rgba(0,0,0,.22)`;
const src=P+'img/full/'+a.s+'.jpg';if(img.getAttribute('src')!==src)img.src=src;img.alt=a.t+' — '+pw+' × '+ph+' in';
dim.textContent=a.t+' · '+pw+'″ × '+ph+'″ ('+Math.round(pw*2.54)+' × '+Math.round(ph*2.54)+' cm)';sel.value=i}
function grp(cls,fn){const bs=[...d.querySelectorAll(cls)];bs.forEach(b=>b.onclick=()=>{bs.forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b)});fn(b);draw()})}
grp('.vr',b=>r=+b.dataset.r);grp('.vs',b=>z=+b.dataset.z);grp('.vf',b=>f=b.dataset.f);
sel.onchange=()=>{i=+sel.value;draw()};
if(window.ResizeObserver)new ResizeObserver(draw).observe(st);else addEventListener('resize',draw);
const lb=d.getElementById('lb'),lw=d.getElementById('lbwall');if(lw)lw.onclick=()=>{const m=(d.getElementById('lbimg').getAttribute('src')||'').match(/full\/(.+)\.jpg/);if(m){const j=A.findIndex(a=>a.s===m[1]);if(j>=0)i=j}
if(lb&&lb.open)lb.close();history.replaceState(null,'',location.pathname+'#wall');draw();d.getElementById('wall').scrollIntoView({behavior:'smooth'})};
draw();if(wm)setTimeout(()=>d.getElementById('wall').scrollIntoView(),60)})();
