/* MSloboArt Client Spec Sheet Generator (wave 18). 100% client-side; data from assets/spec-data.js (verified catalog prices). */
(function(){'use strict';
var D=document,M=window.MSPEC;if(!M)return;var BP='/msloboart/';
var BY={};M.prints.forEach(function(p){BY[p.s]=p});var RM={};M.rooms.forEach(function(r){RM[r.id]=r});
var $=function(id){return D.getElementById(id)};
var cv=$('sg-canvas'),room=$('sg-room'),cust=$('sg-custom'),msg=$('sg-msg');if(!cv||!room)return;
var STOCK=[[12,16],[18,24],[24,32],[30,40],[36,48],[12,18],[16,24],[20,30],[24,36],[16,20],[24,30],[12,12],[20,20],[24,24],[30,30]];
function stock(r,H){var best=null;STOCK.forEach(function(ab){[[ab[0],ab[1]],[ab[1],ab[0]]].forEach(function(wh){var w=wh[0],h=wh[1];if(ab[0]!==ab[1]&&((w>h)!==(r>1)))return;var sc=Math.abs(w/h-r)*10+Math.abs(h-H)/H;if(!best||sc<best[0])best=[sc,w,h]})});return best[1]+'\u00d7'+best[2]+' in'}
function r1(x){return (Math.round(x*10)/10).toString()}
function usd(v){return '$'+(v%1?v.toFixed(2):String(v))}
function ratioLabel(w,h){var r=w/h,c=[[1,1],[3,4],[4,3],[2,3],[3,2],[4,5],[5,4],[16,9],[9,16]],b=null;c.forEach(function(x){var d=Math.abs(x[0]/x[1]-r);if(!b||d<b[0])b=[d,x]});return b[0]<.03?b[1][0]+':'+b[1][1]:r.toFixed(2)+':1'}
function fill(sel,none){var h=none?'<option value="">\u2014 none \u2014</option>':'';var ps=M.prints.slice().sort(function(a,b){return a.t<b.t?-1:1});ps.forEach(function(p){h+='<option value="'+p.s+'">'+p.t.replace(/</g,'&lt;')+' \u00b7 '+p.lo.p+'</option>'});sel.innerHTML=h}
fill($('sg-p1'),false);fill($('sg-p2'),true);fill($('sg-p3'),true);$('sg-p1').value='lone-star-pumpjack';
var q=new URLSearchParams(location.search),qr=q.get('room');if(qr&&RM[qr])room.value=qr;else room.value=M.rooms[0].id;
function sel(){var r=RM[room.value];if(r)return{slugs:r.slugs.slice(),H:r.H,gap:r.gap,vr:r.vr,name:r.name};
 var s=[$('sg-p1').value,$('sg-p2').value,$('sg-p3').value].filter(function(x,i,a){return x&&BY[x]&&a.indexOf(x)===i});
 return{slugs:s,H:+$('sg-h').value||24,gap:3,vr:'living',name:'Custom set'}}
var IM={};function load(s){if(IM[s])return IM[s];IM[s]=new Promise(function(res,rej){var i=new Image();i.onload=function(){res(i)};i.onerror=function(){rej(new Error('image '+s))};i.src=BP+'img/full/'+s+'.jpg'});return IM[s]}
function vizUrl(c){return M.site+'visualizer/?art='+c.slugs.join(',')+'&room='+c.vr+'&frame=canvas'}
function wrap(x,t,X,Y,maxW,lh){var w=t.split(' '),line='',y=Y;for(var i=0;i<w.length;i++){var tt=line?line+' '+w[i]:w[i];if(x.measureText(tt).width>maxW&&line){x.fillText(line,X,y);line=w[i];y+=lh}else line=tt}if(line)x.fillText(line,X,y);return y+lh}
var SER='"Cormorant Garamond",Georgia,serif',SAN='Inter,system-ui,-apple-system,"Segoe UI",sans-serif';
var busy=0;
function draw(){var c=sel(),my=++busy;if(!c.slugs.length){msg.textContent='Pick at least one print.';return Promise.resolve(null)}
 return Promise.all(c.slugs.map(load)).then(function(ims){if(my!==busy)return null;
  var x=cv.getContext('2d'),W=cv.width,H=cv.height,fin=$('sg-fin').value,proj=($('sg-name').value||'').trim();
  x.fillStyle='#fbf8f2';x.fillRect(0,0,W,H);x.strokeStyle='#e2d8c6';x.lineWidth=3;x.strokeRect(50,50,W-100,H-100);x.strokeStyle='#a8834a';x.lineWidth=2;x.beginPath();x.moveTo(100,232);x.lineTo(W-100,232);x.stroke();
  x.fillStyle='#1f1d1a';x.textBaseline='alphabetic';x.font='italic 600 60px '+SER;x.fillText('M. Slobo',100,140);
  x.font='600 22px '+SAN;x.fillStyle='#a8834a';var hd='MSLOBOART \u00b7 CLIENT SPEC SHEET';x.fillText(hd,W-100-x.measureText(hd).width,128);
  x.font='400 22px '+SAN;x.fillStyle='#5b554c';var dt='Prepared '+new Date().toISOString().slice(0,10)+' \u00b7 prices checked '+M.d;x.fillText(dt,W-100-x.measureText(dt).width,168);
  x.fillStyle='#1f1d1a';x.font='600 52px '+SER;x.fillText((proj||c.name).slice(0,70),100,206);
  x.font='400 24px '+SAN;x.fillStyle='#5b554c';var sub=(proj?c.name+' \u00b7 ':'')+c.slugs.length+(c.slugs.length>1?' prints':' print')+' \u00b7 finish: '+fin;x.fillText(sub,100,276);
  // wall band
  var bx=100,by=305,bw=W-200,bh=700;var g=x.createLinearGradient(0,by,0,by+bh);g.addColorStop(0,'#ece4d6');g.addColorStop(1,'#e4d9c6');x.fillStyle=g;x.fillRect(bx,by,bw,bh);
  var ps=c.slugs.map(function(s){return BY[s]}),wi=ps.map(function(p){return c.H*p.w/p.h}),gin=wi.reduce(function(a,b){return a+b},0)+c.gap*(ps.length-1);
  var sc=Math.min((bw-260)/gin,(bh-210)/c.H),gx=bx+(bw-gin*sc)/2,top=by+70,xx=gx;
  ps.forEach(function(p,i){var w=wi[i]*sc,h=c.H*sc;x.save();x.shadowColor='rgba(31,29,26,.28)';x.shadowBlur=30;x.shadowOffsetY=14;x.fillStyle='#fbf8f2';
   var m=fin.indexOf('Framed')===0?16:(fin.indexOf('Metal')===0?0:4);x.fillRect(xx-m,top-m,w+2*m,h+2*m);x.restore();if(m===16){x.fillStyle='#1f1d1a';x.fillRect(xx-16,top-16,w+32,h+32);x.fillStyle='#fbf8f2';x.fillRect(xx-6,top-6,w+12,h+12)}
   x.drawImage(ims[i],xx,top,w,h);xx+=w+c.gap*sc});
  // dimension line
  var ly=top+c.H*sc+52;x.strokeStyle='#5b554c';x.lineWidth=2;x.beginPath();x.moveTo(gx,ly);x.lineTo(gx+gin*sc,ly);x.moveTo(gx,ly-14);x.lineTo(gx,ly+14);x.moveTo(gx+gin*sc,ly-14);x.lineTo(gx+gin*sc,ly+14);x.stroke();
  x.fillStyle='#fbf8f2';var dl='Group width '+r1(gin)+' in ('+Math.round(gin*2.54)+' cm)'+(ps.length>1?' \u00b7 '+r1(c.gap)+' in between frames':'');x.font='600 24px '+SAN;var dw=x.measureText(dl).width;x.fillRect(gx+gin*sc/2-dw/2-14,ly-18,dw+28,36);x.fillStyle='#1f1d1a';x.fillText(dl,gx+gin*sc/2-dw/2,ly+8);
  var hx=gx-60;x.beginPath();x.moveTo(hx,top);x.lineTo(hx,top+c.H*sc);x.moveTo(hx-12,top);x.lineTo(hx+12,top);x.moveTo(hx-12,top+c.H*sc);x.lineTo(hx+12,top+c.H*sc);x.stroke();
  x.save();x.translate(hx-14,top+c.H*sc/2);x.rotate(-Math.PI/2);x.font='600 22px '+SAN;var hl=c.H+' in';x.fillText(hl,-x.measureText(hl).width/2,0);x.restore();
  var wall=Math.ceil(gin*1.5/6)*6;x.font='400 22px '+SAN;x.fillStyle='#5b554c';var wl='Recommended wall or furniture run: '+wall+' in or wider \u00b7 hang center 57\u201360 in from floor, or 8\u201310 in above furniture';x.fillText(wl,bx+(bw-x.measureText(wl).width)/2,by+bh-24);
  // columns
  var cy=1050,cw=(W-200-40*(ps.length-1))/ps.length,tot=0,fr=false;
  ps.forEach(function(p,i){var X=100+i*(cw+40),y=cy;x.fillStyle='#a8834a';x.fillRect(X,y,4,315);X+=22;var mw=cw-30;
   x.fillStyle='#1f1d1a';x.font='600 40px '+SER;y=wrap(x,p.t,X,y+34,mw,42);
   x.font='400 21px '+SAN;x.fillStyle='#5b554c';
   var o=p.o.charAt(0).toUpperCase()+p.o.slice(1),lines=[p.se+' \u00b7 '+o+' \u00b7 image ratio '+ratioLabel(p.w,p.h),'Uncropped: '+r1(wi[i])+' \u00d7 '+c.H+' in ('+Math.round(wi[i]*2.54)+' \u00d7 '+Math.round(c.H*2.54)+' cm)','Nearest stock size: '+stock(p.w/p.h,c.H),'Finish: '+fin];
   lines.forEach(function(l){y=wrap(x,l,X,y+4,mw,28)});
   x.fillStyle='#1f1d1a';x.font='600 26px '+SAN;y=wrap(x,'Verified starting price: '+p.lo.p+' at '+p.lo.n,X,y+10,mw,32);
   x.font='400 20px '+SAN;x.fillStyle='#5b554c';if(p.fan&&p.fan!==p.lo.n)y=wrap(x,'Large canvas, metal & framed: '+p.fan,X,y,mw,26);
   tot+=p.lo.v;if(p.lo.fr)fr=true});
  // total + footer
  x.fillStyle='#1f1d1a';x.fillRect(100,1385,W-200,90);x.fillStyle='#fbf8f2';x.font='600 34px '+SAN;var tl=(ps.length>1?'Set total: ':'Unit price: ')+(fr?'from ':'')+usd(tot);x.fillText(tl,130,1442);
  var tlw=x.measureText(tl).width;x.font='400 20px '+SAN;x.fillStyle='#e2d8c6';var tn='Sum of the verified starting price of each print as last checked on each shop. Larger sizes and finishes are priced on each shop page; checkout shows final price and delivery.';wrap(x,tn,130+tlw+50,1422,W-100-30-(130+tlw+50),28);
  x.fillStyle='#1f1d1a';x.font='600 22px '+SAN;x.fillText('Preview on a wall: '+vizUrl(c).replace('https://',''),100,1512);
  x.font='400 17px '+SAN;x.fillStyle='#5b554c';x.fillText('Fine-art digital prints, art-directed and signed by M. Slobo. Printed to order by Fine Art America, Zazzle, Darkroom, Art Heroes and other partner shops.',100,1538);
  msg.textContent='';return c})}
function slug(s){return (s||'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'').slice(0,50)}
function dl(){draw().then(function(c){if(!c)return;var nm='msloboart-spec-'+(slug($('sg-name').value)||slug(c.name))+'.png';
 cv.toBlob(function(b){var u=URL.createObjectURL(b),a=D.createElement('a');a.href=u;a.download=nm;D.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(u);a.remove()},4000);msg.textContent='Saved '+nm+' ('+Math.round(b.size/1024)+' KB).'},'image/png')})
 .catch(function(e){msg.textContent='Could not build the sheet: '+e.message})}
function ui(){cust.classList.toggle('off',room.value!=='custom');draw().catch(function(e){msg.textContent=e.message})}
['sg-room','sg-p1','sg-p2','sg-p3','sg-h','sg-fin'].forEach(function(id){$(id).addEventListener('change',ui)});
var nt;$('sg-name').addEventListener('input',function(){clearTimeout(nt);nt=setTimeout(ui,250)});
$('sg-dl').addEventListener('click',dl);
$('sg-print').addEventListener('click',function(){draw().then(function(){window.print()})});
window.MSPEC_draw=draw;
(D.fonts&&D.fonts.ready?D.fonts.ready:Promise.resolve()).then(function(){ui();D.documentElement.classList.add('sg-ready')});
})();
