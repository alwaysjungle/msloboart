/* MSloboArt Room Color Match: 100% client-side. Your room photo is read by this browser tab only and is never uploaded. */
(function(){'use strict';
var D=document,W=window,$=function(s){return D.querySelector(s)},$$=function(s){return Array.prototype.slice.call(D.querySelectorAll(s))};
var PR=W.RC_PRINTS||[],BASE=D.documentElement.getAttribute('data-base')||'/msloboart/',HOST='alwaysjungle.github.io/msloboart';
/* ---------- color science (sRGB D65 -> CIE Lab) ---------- */
function lin(v){v/=255;return v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4)}
function f3(t){return t>.008856?Math.cbrt(t):7.787*t+16/116}
function toLab(r,g,b){var R=lin(r),G=lin(g),B=lin(b),x=(R*.4124+G*.3576+B*.1805)/.95047,y=R*.2126+G*.7152+B*.0722,z=(R*.0193+G*.1192+B*.9505)/1.08883,fx=f3(x),fy=f3(y),fz=f3(z);return[116*fy-16,500*(fx-fy),200*(fy-fz)]}
function hx(v){v=Math.max(0,Math.min(255,Math.round(v)));return(v<16?'0':'')+v.toString(16)}
function hex(c){return'#'+hx(c[0])+hx(c[1])+hx(c[2])}
function chroma(l){return Math.sqrt(l[1]*l[1]+l[2]*l[2])}
function hue(l){var h=Math.atan2(l[2],l[1])*180/Math.PI;return h<0?h+360:h}
function dE(p,q){var a=p[0]-q[0],b=p[1]-q[1],c=p[2]-q[2];return Math.sqrt(a*a+b*b+c*c)}
function warm(l){return Math.max(-1,Math.min(1,(l[2]*.75+l[1]*.25)/40))}
/* same naming rules as _tools/gen_wave17.py */
function cname(l){var L=l[0],a=l[1],b=l[2],C=Math.sqrt(a*a+b*b),h=hue(l);
 if(C<9){if(L>=90)return b>=4?'cream':'white';if(L>=74)return b>=5?'sand beige':(b<=-2?'pale grey':'light greige');if(L>=55)return b>=5?'warm taupe':(b<=-2?'cool grey':'stone grey');if(L>=35)return b>=4?'taupe brown':(b<=-2?'slate':'graphite grey');if(L>=18)return b<=-2?'charcoal blue':'charcoal';return'near-black'}
 if(h<25||h>=345)return L<40?'oxblood':(L>70?'blush pink':'crimson red');
 if(h<50)return L<38?'oxblood':(L>72?'salmon pink':(C<35&&L<55?'brick brown':'brick red'));
 if(h<72)return L<40?'chestnut brown':(L>75?'peach':(C<30&&L<60?'caramel brown':(C>=45?'burnt orange':'terracotta')));
 if(h<92)return L<40?'walnut brown':(L>78?'sand':(C<28?(L<60?'tan brown':'tan'):'ochre'));
 if(h<112)return L<45?'olive brown':(L>80?'butter yellow':(C<30?'khaki':'golden yellow'));
 if(h<150)return L<42?'olive':(C<28?'sage':'yellow-green');
 if(h<195)return L<40?'forest green':(C<25?'sage green':'green');
 if(h<245)return L<40?'deep teal':(L>72?'aqua':'teal');
 if(h<300)return L<35?'navy':(L>72?'sky blue':(C<22?'slate blue':'steel blue'));
 if(h<325)return L<40?'navy':(L>70?'lavender':'violet blue');
 return L<40?'plum':(L>70?'pink':'magenta rose')}
/* ---------- deterministic k-means++ in Lab ---------- */
function rng(seed){var s=seed>>>0;return function(){s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296}}
function kmeans(P,n,k,it){var R=rng(7),C=[],i,j,d,best,bi,D2=new Float64Array(n);
 function sq(i,c){var x=P[i*3]-c[0],y=P[i*3+1]-c[1],z=P[i*3+2]-c[2];return x*x+y*y+z*z}
 var f=Math.floor(R()*n);C.push([P[f*3],P[f*3+1],P[f*3+2]]);
 while(C.length<k){var sum=0;for(i=0;i<n;i++){best=1e12;for(j=0;j<C.length;j++){d=sq(i,C[j]);if(d<best)best=d}D2[i]=best;sum+=best}if(!sum)break;var t=R()*sum,acc=0,pick=n-1;for(i=0;i<n;i++){acc+=D2[i];if(acc>=t){pick=i;break}}C.push([P[pick*3],P[pick*3+1],P[pick*3+2]])}
 k=C.length;var A=new Int32Array(n).fill(-1);
 for(var r=0;r<it;r++){var S=C.map(function(){return[0,0,0,0]}),moved=0;for(i=0;i<n;i++){best=1e12;bi=0;for(j=0;j<k;j++){d=sq(i,C[j]);if(d<best){best=d;bi=j}}if(A[i]!==bi){A[i]=bi;moved++}var s=S[bi];s[0]+=P[i*3];s[1]+=P[i*3+1];s[2]+=P[i*3+2];s[3]++}for(j=0;j<k;j++)if(S[j][3])C[j]=[S[j][0]/S[j][3],S[j][1]/S[j][3],S[j][2]/S[j][3]];if(!moved)break}
 return{C:C,A:A,k:k}}
/* ---------- room analysis (canvas pixel sampling) ---------- */
var UPPER=.62;
function analyze(src){var sw=src.naturalWidth||src.width,sh=src.naturalHeight||src.height,sc=Math.min(1,160/Math.max(sw,sh)),w=Math.max(1,Math.round(sw*sc)),h=Math.max(1,Math.round(sh*sc));
 var cv=D.createElement('canvas');cv.width=w;cv.height=h;var c=cv.getContext('2d',{willReadFrequently:true});c.drawImage(src,0,0,w,h);
 var px=c.getImageData(0,0,w,h).data,n=w*h,P=new Float64Array(n*3),RGB=new Float64Array(n*3),Y=new Uint8Array(n),m=0,sumL=0,i;
 for(i=0;i<n;i++){if(px[i*4+3]<128)continue;var l=toLab(px[i*4],px[i*4+1],px[i*4+2]);P[m*3]=l[0];P[m*3+1]=l[1];P[m*3+2]=l[2];RGB[m*3]=px[i*4];RGB[m*3+1]=px[i*4+1];RGB[m*3+2]=px[i*4+2];Y[m]=Math.floor(i/w)<h*UPPER?1:0;sumL+=l[0];m++}
 if(!m)return null;
 var res=kmeans(P,m,5,24),cl=[];for(i=0;i<res.k;i++)cl.push({n:0,up:0,r:0,g:0,b:0});
 for(i=0;i<m;i++){var o=cl[res.A[i]];o.n++;o.up+=Y[i];o.r+=RGB[i*3];o.g+=RGB[i*3+1];o.b+=RGB[i*3+2]}
 var out=[];cl.forEach(function(o,j){if(!o.n)return;var lab=res.C[j],rgb=[o.r/o.n,o.g/o.n,o.b/o.n];out.push({lab:lab,rgb:rgb,hex:hex(rgb),name:cname(lab),sh:o.n/m,up:o.up,c:chroma(lab)})});
 function wk(o){return o.up*(o.c<30?1:.6)}
 var wall=out.slice().sort(function(a,b){return wk(b)-wk(a)})[0];
 var wm=0;out.forEach(function(o){wm+=warm(o.lab)*o.sh});
 return finish({wall:wall,all:out.sort(function(a,b){return b.sh-a.sh}),L:sumL/m,warm:wm,auto:true})}
function finish(room){var wall=room.wall;room.acc=room.all.filter(function(o){return o!==wall&&o.sh>=.03&&dE(o.lab,wall.lab)>8}).sort(function(a,b){return(b.c+10)*Math.sqrt(b.sh)-(a.c+10)*Math.sqrt(a.sh)}).slice(0,3);return room}
/* ---------- harmony scoring ---------- */
function scoreP(p,room){var wl=room.wall.lab,dL=Math.abs(p.mL-wl[0]),cS=Math.min(1,dL/35),wc=chroma(wl),comp,
 pc=p.pal.filter(function(c){return c.c>=15&&c.sh>=.08}).sort(function(x,y){return y.c*y.sh-x.c*x.sh})[0];
 if(pc&&wc>=8){var hd=Math.abs(pc.hu-hue(wl));if(hd>180)hd=360-hd;comp=hd/180}else comp=pc?Math.min(1,pc.c/40):.35;
 var contrast=.7*cS+.3*comp,echo=0,ws=0,pair=null,pv=-1;
 room.acc.forEach(function(a){var best=0,bc=null;p.pal.forEach(function(c){var v=Math.exp(-dE(a.lab,c.lab)/22)*(.55+.45*Math.min(1,c.sh*3));if(v>best){best=v;bc=c}});echo+=best*a.sh;ws+=a.sh;if(best>pv){pv=best;pair={room:a,print:bc,v:best,d:dE(a.lab,bc.lab)}}});
 echo=ws?echo/ws:0;
 var bal=1-Math.min(1,Math.abs(p.mL-room.L)/70),tone=1-Math.abs(p.wm-room.warm)/2,total=.34*contrast+.38*echo+.14*bal+.14*tone;
 return{p:p,score:total,contrast:contrast,echo:echo,bal:bal,tone:tone,pair:pair,dL:dL,pc:pc}}
function rank(room){var all=PR.map(function(p){return scoreP(p,room)}).sort(function(a,b){return b.score-a.score}),top=[],sets={};
 all.forEach(function(r){if(top.length>=3||!r.p.low)return;if(r.p.set&&sets[r.p.set])return;top.push(r);if(r.p.set)sets[r.p.set]=1});return{top:top,all:all}}
function tonal(L){return L>=72?'light':(L>=45?'mid-tone':'dark')}
function tword(v){return v>.12?'warm':(v<-.08?'cool':'neutral')}
function explain(r,room){var p=r.p,w=room.wall,s=[];
 if(r.pair&&r.pair.d<=22)s.push('the print’s '+r.pair.print.n+(r.pair.print.n===r.pair.room.name?' matches the ':(r.pair.d<=12?' closely echoes the ':' echoes the '))+r.pair.room.name+' in your room');
 else if(r.pc)s.push('its '+r.pc.n+' brings in an accent your room does not have yet');
 if(r.dL>=25)s.push('its '+tonal(p.mL)+' palette contrasts cleanly against your '+w.name+' wall');
 else if(r.dL>=12)s.push('it sits a step '+(p.mL<w.lab[0]?'darker':'lighter')+' than your '+w.name+' wall for a soft, layered look');
 else s.push('it reads tone-on-tone with your '+w.name+' wall, so a black frame or white mat will give it an edge');
 var t=tword(room.warm),pt=tword(p.wm),str=s.join(', and ');
 return str.charAt(0).toUpperCase()+str.slice(1)+'. '+(t===pt?'Both read '+t+', so it feels like it belongs.':'A '+pt+' print balances your '+t+' room.')}
/* ---------- sizes & links ---------- */
var SIZEK={living:'24x36',office:'24x36',bedroom:'18x24',study:'18x24',upload:'24x36'},VROOM={living:'living',office:'office',bedroom:'bedroom',study:'office'};
function r1(x){return Math.round(x*10)/10}
function sizeFor(p,ctx){var k=SIZEK[ctx]||'24x36',ab=k.split('x').map(Number),a=ab[0],b=ab[1],r=p.w/p.h;
 if(p.o==='square'){var q=a===18?20:30;return{k:k,label:q+'×'+q+' in',tw:q,th:q}}
 return p.o==='landscape'?{k:k,label:b+'×'+a+' in',tw:b,th:r1(b/r)}:{k:k,label:a+'×'+b+' in',tw:r1(b*r),th:b}}
function vizUrl(p,ctx){var z=sizeFor(p,ctx);return BASE+'visualizer/?art='+p.s+'&size='+z.k+'&frame=canvas'+(VROOM[ctx]?'&room='+VROOM[ctx]:'')}
function priceLine(p){return p.low?('Checked price: '+p.low.p+' at '+p.low.n+(p.low.d?' ('+p.low.d+')':'')):'Price: see the shop listing'}
/* ---------- DOM ---------- */
function el(t,c,x){var e=D.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function bar(cols,lab){var w=el('div','rc-bar');var l=el('span','rc-bl',lab);w.appendChild(l);var b=el('div','rc-sw');cols.forEach(function(c){var s=el('span');s.style.background=c.hex;s.style.flexGrow=String(Math.max(.08,c.sh||.25));s.title=c.name+' '+c.hex;b.appendChild(s)});w.appendChild(b);return w}
function roomCols(room){var a=[{hex:room.wall.hex,name:room.wall.name,sh:.5}];room.acc.forEach(function(c){a.push({hex:c.hex,name:c.name,sh:.5/Math.max(1,room.acc.length)})});return a}
function printCols(p){return p.pal.map(function(c){return{hex:c.h,name:c.n,sh:c.sh}})}
var CUR={room:null,ctx:'upload',res:null};
function showRoom(room){var b=$('#rc-room');b.innerHTML='';b.hidden=false;var h=el('h2',null,'Your room, read by your browser');b.appendChild(h);
 var ul=el('ul','rc-chips');function chip(c,role){var li=el('li'),s=el('span','dot');s.style.background=c.hex;li.appendChild(s);li.appendChild(el('strong',null,role));li.appendChild(D.createTextNode(' '+c.name+' '));li.appendChild(el('code',null,c.hex));ul.appendChild(li)}
 chip(room.wall,'Wall');room.acc.forEach(function(c,i){chip(c,'Accent '+(i+1))});b.appendChild(ul);
 var t=tword(room.warm);b.appendChild(el('p','rc-stats','Brightness: '+tonal(room.L)+' (L* '+Math.round(room.L)+' of 100) · Tone: '+t+' · Wall coverage: '+Math.round(room.wall.sh*100)+'% of the photo'+(room.auto?'':' · wall color picked by you')))}
function results(){var room=CUR.room,R=rank(room);CUR.res=R;var box=$('#rc-cards');box.innerHTML='';
 R.top.forEach(function(r,i){var p=r.p,z=sizeFor(p,CUR.ctx),li=el('li','rc-card');
  var a=el('a','rc-img');a.href=BASE+'art/'+p.s+'/';var im=el('img');im.src=BASE+'img/thumb/'+p.s+'.jpg';im.alt=p.t+' by M. Slobo';im.width=p.tw;im.height=p.th;im.loading='lazy';a.appendChild(im);li.appendChild(a);
  li.appendChild(el('p','rc-rank','#'+(i+1)+' match · '+Math.round(r.score*100)+'/100'));
  var h=el('h3');var ha=el('a',null,p.t);ha.href=BASE+'art/'+p.s+'/';h.appendChild(ha);li.appendChild(h);li.appendChild(el('p','ser',p.se));
  li.appendChild(bar(roomCols(room),'Your room'));li.appendChild(bar(printCols(p),'Matched print'));
  li.appendChild(el('p','rc-why',explain(r,room)));
  li.appendChild(el('p','rc-sz','Suggested size: '+z.label+' canvas (true proportions about '+z.tw+' × '+z.th+' in; exact sizes vary by shop)'));
  li.appendChild(el('p','rc-pr',priceLine(p)));
  var acts=el('div','acts'),v=el('a','try','See on your wall');v.href=vizUrl(p,CUR.ctx);acts.appendChild(v);
  var bu=el('a','buy','Buy at '+p.bb.n+' →');bu.href=p.bb.u;bu.target='_blank';bu.rel='noopener';acts.appendChild(bu);
  if(p.low&&p.low.u!==p.bb.u){var lo=el('a','low',p.low.p+' at '+p.low.n+' →');lo.href=p.low.u;lo.target='_blank';lo.rel='noopener';acts.appendChild(lo)}
  var sc=el('button','card-dl','Share card (PNG)');sc.type='button';sc.onclick=function(){shareCard(i)};acts.appendChild(sc);li.appendChild(acts);box.appendChild(li)});
 $('#rc-res').hidden=false;$('#rc-sum').textContent='Scored '+R.all.length+' prints against your '+room.wall.name+' wall and '+room.acc.length+' accent color'+(room.acc.length===1?'':'s')+'. Showing the top 3 that have a checked shop price (one per matching set).';
 var all=R.top.map(function(r){return r.p.s}).join(',');$('#rc-all').href=BASE+'visualizer/?art='+all+'&frame=canvas'+(VROOM[CUR.ctx]?'&room='+VROOM[CUR.ctx]:'');
 W.RC.last=R}
function run(src,ctx){var room=analyze(src);if(!room){msg('That image had no readable pixels. Try another photo.');return}CUR.room=room;CUR.ctx=ctx;showRoom(room);results();msg(ctx==='upload'?'Done. Your photo stayed in this browser tab; nothing was uploaded.':'Sample room analyzed. Upload your own photo for a real match.');var r=$('#rc-room');if(r.scrollIntoView)r.scrollIntoView({behavior:'smooth',block:'start'})}
function msg(t){$('#rc-msg').textContent=t}
/* ---------- upload + manual wall pick ---------- */
var prev=$('#rc-prev'),SRC=null;
function preview(src){SRC=src;var sw=src.naturalWidth||src.width,sh=src.naturalHeight||src.height,w=Math.min(900,sw),h=Math.round(w*sh/sw);prev.width=w;prev.height=h;prev.getContext('2d').drawImage(src,0,0,w,h);$('#rc-pw').hidden=false}
function loadFile(f){if(!f||!/^image\//.test(f.type)){msg('Please choose an image file (JPG, PNG or WebP).');return}var u=URL.createObjectURL(f),im=new Image();im.onload=function(){preview(im);$$('.rc-sample').forEach(function(b){b.setAttribute('aria-pressed','false')});run(im,'upload')};im.onerror=function(){msg('That image could not be opened. Try a JPG or PNG.')};im.src=u}
$('#rc-file').addEventListener('change',function(e){loadFile(e.target.files[0])});
var dz=$('#rc-drop');['dragenter','dragover'].forEach(function(t){dz.addEventListener(t,function(e){e.preventDefault();dz.classList.add('over')})});['dragleave','drop'].forEach(function(t){dz.addEventListener(t,function(e){e.preventDefault();dz.classList.remove('over')})});dz.addEventListener('drop',function(e){if(e.dataTransfer&&e.dataTransfer.files[0])loadFile(e.dataTransfer.files[0])});
prev.addEventListener('click',function(e){if(!CUR.room)return;var b=prev.getBoundingClientRect(),x=Math.round((e.clientX-b.left)*prev.width/b.width),y=Math.round((e.clientY-b.top)*prev.height/b.height),c=prev.getContext('2d'),r=4,d=c.getImageData(Math.max(0,x-r),Math.max(0,y-r),2*r+1,2*r+1).data,s=[0,0,0],n=0;for(var i=0;i<d.length;i+=4){s[0]+=d[i];s[1]+=d[i+1];s[2]+=d[i+2];n++}var rgb=[s[0]/n,s[1]/n,s[2]/n],lab=toLab(rgb[0],rgb[1],rgb[2]);
 var near=CUR.room.all.slice().sort(function(a,b){return dE(a.lab,lab)-dE(b.lab,lab)})[0];CUR.room.wall={lab:lab,rgb:rgb,hex:hex(rgb),name:cname(lab),sh:near?near.sh:.3,up:0,c:chroma(lab)};CUR.room.auto=false;finish(CUR.room);showRoom(CUR.room);results();msg('Wall color set to '+CUR.room.wall.name+' '+CUR.room.wall.hex+'. Matches updated.')});
/* ---------- 4 illustrated sample rooms (drawn in the browser, then analyzed like a photo) ---------- */
function box(c,x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
function grad(c,x,y,w,h,a,b){var g=c.createLinearGradient(0,y,0,y+h);g.addColorStop(0,a);g.addColorStop(1,b);c.fillStyle=g;c.fillRect(x,y,w,h)}
function grain(c,w,h,amt,seed){var d=c.getImageData(0,0,w,h),R=rng(seed);for(var i=0;i<d.data.length;i+=4){var n=(R()-.5)*amt;d.data[i]+=n;d.data[i+1]+=n;d.data[i+2]+=n}c.putImageData(d,0,0)}
function ell(c,x,y,rx,ry,col){c.fillStyle=col;c.beginPath();c.ellipse(x,y,rx,ry,0,0,Math.PI*2);c.fill()}
var SAMPLES={
 living:function(c,w,h){var fy=h*.7;grad(c,0,0,w,fy,'#e9ddc9','#dacbb3');grad(c,0,fy,w,h-fy,'#a8774c','#7a5434');c.strokeStyle='rgba(60,35,15,.25)';for(var x=0;x<w+60;x+=46){c.beginPath();c.moveTo(x,fy);c.lineTo(x-34,h);c.stroke()}
  box(c,w*.15,fy-h*.29,w*.7,h*.11,'#9b6a40');box(c,w*.17,fy-h*.2,w*.66,h*.2,'#8a5a34');box(c,w*.25,fy-h*.27,w*.1,h*.09,'#2f4a6b');box(c,w*.65,fy-h*.27,w*.1,h*.09,'#c9a24a');box(c,w*.1,fy+h*.08,w*.8,h*.12,'#b9a58a');box(c,w*.88,fy-h*.13,w*.05,h*.13,'#c8b49a');ell(c,w*.905,fy-h*.22,w*.05,h*.1,'#4f6b45')},
 office:function(c,w,h){var fy=h*.72;grad(c,0,0,w,fy,'#36443d','#26302b');c.strokeStyle='rgba(255,255,255,.07)';c.lineWidth=2;for(var x=w*.04;x<w;x+=w*.16)c.strokeRect(x,h*.08,w*.13,h*.42);grad(c,0,fy,w,h-fy,'#4a3222','#2e1f15');
  box(c,w*.12,fy-h*.2,w*.76,h*.05,'#5b3b25');box(c,w*.14,fy-h*.15,w*.06,h*.15,'#4c3120');box(c,w*.8,fy-h*.15,w*.06,h*.15,'#4c3120');box(c,w*.42,fy-h*.3,w*.16,h*.24,'#6b2b27');box(c,w*.2,fy-h*.33,w*.012,h*.13,'#c39443');ell(c,w*.206,fy-h*.35,w*.04,h*.03,'#d8a94f');box(c,w*.62,fy-h*.24,w*.1,h*.04,'#c39443')},
 bedroom:function(c,w,h){var fy=h*.7;grad(c,0,0,w,fy,'#f4f2ed','#e6e3dc');grad(c,0,fy,w,h-fy,'#dccaab','#c4b08f');
  box(c,w*.25,fy-h*.33,w*.5,h*.15,'#d3cabd');box(c,w*.22,fy-h*.18,w*.56,h*.2,'#ece6db');box(c,w*.22,fy-h*.06,w*.56,h*.07,'#9db093');box(c,w*.3,fy-h*.24,w*.14,h*.07,'#f7f4ee');box(c,w*.56,fy-h*.24,w*.14,h*.07,'#f7f4ee');box(c,w*.12,fy-h*.12,w*.07,h*.12,'#2a2826');box(c,w*.14,fy-h*.3,w*.008,h*.18,'#222');ell(c,w*.144,fy-h*.31,w*.035,h*.03,'#efe9de')},
 study:function(c,w,h){var fy=h*.72;grad(c,0,0,w,fy,'#d4c7af','#c1b297');c.strokeStyle='rgba(90,70,40,.18)';c.lineWidth=1.5;for(var y=h*.09,r=0;y<fy;y+=h*.09,r++){c.beginPath();c.moveTo(0,y);c.lineTo(w,y);c.stroke();for(var x=(r%2?w*.06:0);x<w;x+=w*.12){c.beginPath();c.moveTo(x,y-h*.09);c.lineTo(x,y);c.stroke()}}grad(c,0,fy,w,h-fy,'#5d6670','#454c54');
  box(c,w*.04,h*.1,w*.22,fy-h*.1,'#3d2f25');var bk=['#6e2a26','#2f4060','#5d6a3a','#a8834a','#6e2a26','#2f4060'];for(var s=0;s<4;s++)for(var i=0;i<6;i++)box(c,w*.05+i*w*.034,h*.13+s*h*.14,w*.026,h*.11,bk[(i+s)%6]);
  box(c,w*.5,fy-h*.26,w*.26,h*.2,'#8e4b25');box(c,w*.47,fy-h*.2,w*.05,h*.2,'#7d401f');box(c,w*.74,fy-h*.2,w*.05,h*.2,'#7d401f');box(c,w*.35,fy+h*.06,w*.55,h*.14,'#6f5a46')}};
function drawSample(id,cv){var c=cv.getContext('2d'),w=cv.width,h=cv.height;c.clearRect(0,0,w,h);SAMPLES[id](c,w,h);grain(c,w,h,10,id.length*31+7)}
$$('.rc-sample').forEach(function(b){var cv=b.querySelector('canvas');drawSample(b.dataset.room,cv);b.addEventListener('click',function(){$$('.rc-sample').forEach(function(x){x.setAttribute('aria-pressed',String(x===b))});preview(cv);run(cv,b.dataset.room)})});
/* ---------- share card (PNG, drawn locally) ---------- */
function rr(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath()}
function fit(c,t,max,font,px){var s=px;c.font=font.replace('#',s);while(c.measureText(t).width>max&&s>12){s-=1;c.font=font.replace('#',s)}return s}
function swBar(c,x,y,w,h,cols){var tot=0;cols.forEach(function(k){tot+=Math.max(.08,k.sh||.25)});var cx=x;c.save();rr(c,x,y,w,h,10);c.clip();cols.forEach(function(k){var ww=w*Math.max(.08,k.sh||.25)/tot;c.fillStyle=k.hex;c.fillRect(cx,y,ww+1,h);cx+=ww});c.restore();c.strokeStyle='rgba(31,29,26,.18)';c.lineWidth=2;rr(c,x,y,w,h,10);c.stroke()}
function loadImg(u){return new Promise(function(ok,no){var im=new Image();im.onload=function(){ok(im)};im.onerror=no;im.src=u})}
function save(cv,name){return new Promise(function(done){cv.toBlob(function(b){if(!b){msg('Could not create the image.');done(false);return}var f=null;try{f=new File([b],name,{type:'image/png'})}catch(e){}
 if(f&&navigator.canShare&&W.matchMedia&&W.matchMedia('(pointer:coarse)').matches&&navigator.canShare({files:[f]})){navigator.share({files:[f],title:'MSloboArt room match'}).then(function(){done(true)},function(){dl(b)})}else dl(b);
 function dl(b){var u=URL.createObjectURL(b),a=D.createElement('a');a.href=u;a.download=name;D.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(u)},4000);msg('Saved '+name);done(true)}},'image/png')})}
function shareCard(i){var R=CUR.res;if(!R||!R.top[i])return Promise.resolve(false);var r=R.top[i],p=r.p,room=CUR.room,z=sizeFor(p,CUR.ctx);
 var fonts=D.fonts&&D.fonts.load?Promise.all([D.fonts.load('600 40px "Cormorant Garamond"'),D.fonts.load('italic 600 40px "Cormorant Garamond"'),D.fonts.load('500 20px Inter'),D.fonts.load('600 20px Inter')]).catch(function(){}):Promise.resolve();
 return Promise.all([loadImg(BASE+'img/full/'+p.s+'.jpg'),fonts]).then(function(v){var im=v[0],Wc=1080,Hc=1350,cv=D.createElement('canvas');cv.width=Wc;cv.height=Hc;var c=cv.getContext('2d');
  c.fillStyle='#f4efe6';c.fillRect(0,0,Wc,Hc);c.textAlign='left';
  c.fillStyle='#a8834a';c.font='600 22px Inter,system-ui,sans-serif';c.fillText('ROOM COLOR MATCH  ·  '+Math.round(r.score*100)+'/100',60,74);
  c.fillStyle='#1f1d1a';c.font='600 54px "Cormorant Garamond",Georgia,serif';c.fillText('Matched to my room',60,132);
  c.fillStyle='#5b554c';c.font='500 21px Inter,system-ui,sans-serif';c.fillText('My room: '+room.wall.name+' wall'+(room.acc.length?' · '+room.acc.map(function(a){return a.name}).join(', '):''),60,184);swBar(c,60,198,960,56,roomCols(room));
  c.fillStyle='#5b554c';c.fillText('The print: '+p.pal.map(function(k){return k.n}).join(', '),60,294);swBar(c,60,308,960,56,printCols(p));
  var mx=60,my=396,mw=960,mh=680,s=Math.min((mw-60)/im.naturalWidth,(mh-60)/im.naturalHeight),iw=im.naturalWidth*s,ih=im.naturalHeight*s,ix=(Wc-iw)/2,iy=my+(mh-ih)/2,mat=22;
  c.save();c.shadowColor='rgba(31,29,26,.28)';c.shadowBlur=30;c.shadowOffsetY=10;c.fillStyle='#fbf8f2';c.fillRect(ix-mat,iy-mat,iw+2*mat,ih+2*mat);c.restore();c.drawImage(im,ix,iy,iw,ih);
  c.textAlign='center';c.fillStyle='#1f1d1a';fit(c,p.t,960,'600 #px "Cormorant Garamond",Georgia,serif',54);c.fillText(p.t,Wc/2,1140);
  c.fillStyle='#5b554c';fit(c,p.se+' · suggested '+z.label+' canvas',960,'500 #px Inter,system-ui,sans-serif',24);c.fillText(p.se+' · suggested '+z.label+' canvas',Wc/2,1182);
  c.fillStyle='#1f1d1a';var pl=priceLine(p);fit(c,pl,960,'600 #px Inter,system-ui,sans-serif',24);c.fillText(pl,Wc/2,1220);
  c.fillStyle='#1f1d1a';c.fillRect(0,1260,Wc,90);c.textAlign='left';c.fillStyle='#e9a25f';c.font='italic 600 36px "Cormorant Garamond",Georgia,serif';c.fillText('M. Slobo · MSloboArt',60,1316);
  c.textAlign='right';c.fillStyle='#f4efe6';var url=HOST+'/art/'+p.s+'/';fit(c,url,560,'500 #px Inter,system-ui,sans-serif',22);c.fillText(url,Wc-60,1314);
  return save(cv,'msloboart-room-match-'+p.s+'.png')}).catch(function(){msg('Could not load the print image. Check your connection and try again.');return false})}
$('#rc-card').addEventListener('click',function(){shareCard(0)});
W.RC={analyze:analyze,rank:rank,scoreP:scoreP,cname:cname,toLab:toLab,shareCard:shareCard,run:run,last:null,prints:PR.length};
D.documentElement.classList.add('rc-ready');
})();
