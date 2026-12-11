(()=>{const A=window.ART,L=window.L,P=window.P,d=document,lb=d.getElementById('lb');if(!lb)return;let cur=0;
const $=id=>d.getElementById(id);
function show(i){cur=(i+A.length)%A.length;const a=A[cur];const im=$('lbimg');im.src=P+'img/full/'+a.s+'.jpg';im.width=a.w;im.height=a.h;im.alt=a.t+' — M. Slobo';
$('lbt').textContent=a.t;$('lbs').textContent=a.se+(a.st?' · '+a.st:'');$('lbl').textContent=a.ln||'';$('lbd').textContent=a.d;$('lbai').textContent=L.ai;
const b=$('lbbuy');b.innerHTML='';const h=d.createElement('p');h.className='small';h.style.margin='0 0 .3rem';h.style.width='100%';h.textContent=L.buy;b.appendChild(h);
L.shops.forEach(([n,u])=>{const x=d.createElement('a');x.href=u;x.rel='noopener';x.target='_blank';x.textContent=n;b.appendChild(x)});$('lbav').textContent=L.avail;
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
