/* MSloboArt Wall Visualizer: 100% client-side. Your wall photo never leaves your browser. */
(function(){'use strict';
var D=document,W=window,$=function(s){return D.querySelector(s)},$$=function(s){return Array.prototype.slice.call(D.querySelectorAll(s))};
var PRINTS=W.VPRINTS||[],BY={};PRINTS.forEach(function(p){BY[p.s]=p});
var BASE=(D.documentElement.getAttribute('data-base')||'/msloboart/');
var SIZES=[{k:'12x16',a:12,b:16},{k:'18x24',a:18,b:24},{k:'24x36',a:24,b:36},{k:'30x40',a:30,b:40}];
var FRAMES={black:'Black gallery frame + white mat',oak:'Warm oak wood frame',canvas:'Gallery-wrapped canvas',metal:'Frameless metal / acrylic'};
var SQ=[12,20,30,36]; /* square tiers, inches */
var WALL_IN=180; /* inches of wall visible across a preset room */
var ROOMS=[
 {id:'living',name:'Living room',hang:42,draw:drawLiving},
 {id:'office',name:'Executive office',hang:40,draw:drawOffice},
 {id:'bedroom',name:'Bedroom',hang:56,draw:drawBedroom},
 {id:'entry',name:'Entryway',hang:42,draw:drawEntry},
 {id:'loft',name:'Industrial loft',hang:42,draw:drawLoft}
];
var st={room:'living',upload:null,uploadName:'',uploadWallFt:10,mode:1,size:1,frame:'canvas',light:70,pieces:[],sel:0,shopFilter:'all',q:'',series:'all',orient:'all'};
var cv=$('#vz-canvas'),ctx=cv.getContext('2d'),IMG={},drag=null;

/* ---------- images ---------- */
function art(slug){if(IMG[slug])return IMG[slug];var im=new Image();im.decoding='async';im.onload=function(){im._ok=1;var p=BY[slug];if(p&&Math.abs(im.naturalWidth/im.naturalHeight-p.w/p.h)>.01){layoutKeep();ui()}render()};im.onerror=function(){im._bad=1};im.src=BASE+'img/full/'+slug+'.jpg';IMG[slug]=im;return im}

/* ---------- geometry ---------- */
function ppi(Wpx){return Wpx/(st.upload?st.uploadWallFt*12:WALL_IN)}
/* true natural aspect ratio: measured from the loaded image (naturalWidth/naturalHeight), catalog size until it loads */
function ratio(p){var im=IMG[p.s];return(im&&im._ok&&im.naturalWidth)?im.naturalWidth/im.naturalHeight:p.w/p.h}
function orient(p){var r=ratio(p);return Math.abs(r-1)<.03?'square':(r>1?'landscape':'portrait')}
function sizeLabel(p,i){var s=SIZES[i],o=p?orient(p):'portrait';return o==='square'?SQ[i]+'×'+SQ[i]:(o==='landscape'?s.b+'×'+s.a:s.a+'×'+s.b)}
function printIn(p){var s=SIZES[st.size],r=ratio(p),o=orient(p);if(o==='square')return{w:SQ[st.size],h:SQ[st.size]};return o==='landscape'?{w:s.b,h:s.b/r}:{w:s.b*r,h:s.b}}
function borderIn(){var s=SIZES[st.size].b;if(st.frame==='black')return{f:1.1,m:Math.max(2,s*.09)};if(st.frame==='oak')return{f:1.5,m:Math.max(1.2,s*.05)};return{f:0,m:0}}
function pieceRect(pc,Wpx,Hpx){var p=BY[pc.s];if(!p)return null;var k=ppi(Wpx),pi=printIn(p),b=borderIn(),w=(pi.w+2*(b.f+b.m))*k,h=(pi.h+2*(b.f+b.m))*k;return{x:pc.x*Wpx-w/2,y:pc.y*Hpx-h/2,w:w,h:h,f:b.f*k,m:b.m*k,k:k}}
function layout(){var n=st.mode,gap=3,keep=st.pieces.slice(0,n),b=borderIn();
 var dims=keep.map(function(pc){var pi=printIn(BY[pc.s]);return{w:pi.w+2*(b.f+b.m),h:pi.h+2*(b.f+b.m)}});
 var total=dims.reduce(function(a,d){return a+d.w},0)+gap*(n-1);var wallIn=st.upload?st.uploadWallFt*12:WALL_IN;var x=(wallIn-total)/2;
 var maxH=Math.max.apply(null,dims.map(function(d){return d.h}));var cy;
 if(st.upload){cy=.42}else{var c=Math.min(roomHang()+maxH/2,100-maxH/2-1);cy=.86-c/120}
 keep.forEach(function(pc,i){pc.x=(x+dims[i].w/2)/wallIn;pc.y=cy;x+=dims[i].w+gap});st.pieces=keep}
function roomHang(){var r=ROOMS.filter(function(r){return r.id===st.room})[0];return r?r.hang:57}
function floorY(H){return .86*H}
/* preset rooms are 3:2, 180in wide => 120in tall; floor at 86% => wall visible 103in */

/* ---------- procedural rooms (no image files to break) ---------- */
function P(W,H){var k=W/WALL_IN,fy=floorY(H);return{k:k,fy:fy,x:function(i){return i*k},y:function(i){return fy-i*k}}}
function wall(c,W,H,c1,c2){var g=c.createLinearGradient(0,0,W,H);g.addColorStop(0,c1);g.addColorStop(1,c2);c.fillStyle=g;c.fillRect(0,0,W,H);var v=c.createRadialGradient(W*.5,H*.32,W*.05,W*.5,H*.4,W*.8);v.addColorStop(0,'rgba(255,248,235,.18)');v.addColorStop(1,'rgba(0,0,0,.22)');c.fillStyle=v;c.fillRect(0,0,W,H)}
function floor(c,W,H,col,col2,base){var p=P(W,H);c.fillStyle=base||'#efe9de';c.fillRect(0,p.fy-p.k*5,W,p.k*5);c.fillStyle='rgba(0,0,0,.12)';c.fillRect(0,p.fy-p.k*5,W,Math.max(1,p.k*.4));var g=c.createLinearGradient(0,p.fy,0,H);g.addColorStop(0,col);g.addColorStop(1,col2);c.fillStyle=g;c.fillRect(0,p.fy,W,H-p.fy);c.strokeStyle='rgba(0,0,0,.08)';c.lineWidth=Math.max(1,p.k*.25);for(var i=-40;i<WALL_IN+60;i+=9){c.beginPath();c.moveTo(p.x(WALL_IN/2+(i-WALL_IN/2)*.55),p.fy);c.lineTo(p.x(i),H);c.stroke()}}
function rr(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath()}
function soft(c,x,y,w,h,a){var g=c.createRadialGradient(x+w/2,y+h/2,1,x+w/2,y+h/2,w/1.6);g.addColorStop(0,'rgba(0,0,0,'+a+')');g.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=g;c.fillRect(x-w*.2,y-h*.6,w*1.4,h*2.2)}
function plant(c,p,xi,potH,col){var x=p.x(xi),k=p.k;c.fillStyle=col||'#b9a38a';rr(c,x-7*k,p.y(potH),14*k,potH*k,2*k);c.fill();c.fillStyle='#3d5a3f';for(var i=0;i<9;i++){var a=-Math.PI/2+(i-4)*.32;c.beginPath();c.ellipse(x+Math.cos(a)*14*k,p.y(potH)+Math.sin(a)*20*k-4*k,3.2*k,13*k,a+Math.PI/2,0,Math.PI*2);c.fill()}}
function lamp(c,p,xi,baseY,h,shade){var k=p.k,x=p.x(xi);c.strokeStyle='#2b2722';c.lineWidth=Math.max(1,k*.8);c.beginPath();c.moveTo(x,p.y(baseY));c.lineTo(x,p.y(baseY+h));c.stroke();c.fillStyle=shade||'#efe4cf';c.beginPath();c.moveTo(x-7*k,p.y(baseY+h-2));c.lineTo(x+7*k,p.y(baseY+h-2));c.lineTo(x+5*k,p.y(baseY+h+9));c.lineTo(x-5*k,p.y(baseY+h+9));c.closePath();c.fill();var g=c.createRadialGradient(x,p.y(baseY+h),1,x,p.y(baseY+h),40*k);g.addColorStop(0,'rgba(255,226,170,.35)');g.addColorStop(1,'rgba(255,226,170,0)');c.fillStyle=g;c.fillRect(x-40*k,p.y(baseY+h+40),80*k,80*k)}
function drawLiving(c,W,H){wall(c,W,H,'#ddd3c4','#cbbfae');floor(c,W,H,'#a07a55','#6e5038');var p=P(W,H),k=p.k;soft(c,p.x(48),p.y(4),84*k,10*k,.35);
 c.fillStyle='#4a5046';rr(c,p.x(48),p.y(33),84*k,25*k,4*k);c.fill();c.fillStyle='#565d52';rr(c,p.x(44),p.y(24),8*k,17*k,3*k);c.fill();rr(c,p.x(128),p.y(24),8*k,17*k,3*k);c.fill();
 c.fillStyle='#5f665a';for(var i=0;i<3;i++){rr(c,p.x(53+i*25.5),p.y(23),24*k,9*k,2.5*k);c.fill()}c.fillStyle='#d8c9a8';rr(c,p.x(58),p.y(31),12*k,10*k,2*k);c.fill();c.fillStyle='#b4643a';rr(c,p.x(110),p.y(31),12*k,10*k,2*k);c.fill();
 c.fillStyle='#2b2722';[54,124].forEach(function(x){c.fillRect(p.x(x),p.y(8),1.4*k,8*k)});
 c.fillStyle='#8a6a4c';rr(c,p.x(147),p.y(24),20*k,2*k,1*k);c.fill();c.fillRect(p.x(149),p.y(22),1.4*k,22*k);c.fillRect(p.x(163.6),p.y(22),1.4*k,22*k);lamp(c,p,157,24,14,'#efe4cf');plant(c,p,22,18,'#c9b79c')}
function drawOffice(c,W,H){wall(c,W,H,'#33463e','#24332c');var p=P(W,H),k=p.k;c.strokeStyle='rgba(255,255,255,.06)';c.lineWidth=Math.max(1,k*.5);for(var i=10;i<WALL_IN;i+=24){c.strokeRect(p.x(i),p.y(34),20*k,26*k)}c.fillStyle='rgba(0,0,0,.18)';c.fillRect(0,p.y(36),W,k*1.2);
 floor(c,W,H,'#5a4636','#33271e','#2a3a33');soft(c,p.x(40),p.y(3),100*k,8*k,.45);var g=c.createLinearGradient(0,p.y(30),0,p.y(0));g.addColorStop(0,'#5a3d28');g.addColorStop(1,'#3b281b');c.fillStyle=g;rr(c,p.x(40),p.y(30),100*k,26*k,1*k);c.fill();c.strokeStyle='rgba(0,0,0,.35)';for(var j=1;j<4;j++){c.beginPath();c.moveTo(p.x(40+j*25),p.y(28));c.lineTo(p.x(40+j*25),p.y(6));c.stroke()}c.fillStyle='#c9a76a';for(var j=0;j<4;j++)c.fillRect(p.x(50+j*25),p.y(18),5*k,.8*k);
 c.fillStyle='#1e1a16';c.fillRect(p.x(44),p.y(4),2*k,4*k);c.fillRect(p.x(134),p.y(4),2*k,4*k);c.fillStyle='#7a6a55';rr(c,p.x(56),p.y(36),9*k,6*k,.5*k);c.fill();c.fillStyle='#9c8b70';rr(c,p.x(66),p.y(35),7*k,5*k,.5*k);c.fill();lamp(c,p,120,30,12,'#d9cba8');plant(c,p,162,22,'#1f1c18')}
function drawBedroom(c,W,H){wall(c,W,H,'#c9ced0','#aab2b6');floor(c,W,H,'#b89a78','#87694c');var p=P(W,H),k=p.k;soft(c,p.x(52),p.y(4),76*k,10*k,.3);
 c.fillStyle='#7d8b8f';rr(c,p.x(52),p.y(50),76*k,40*k,5*k);c.fill();c.strokeStyle='rgba(255,255,255,.12)';c.lineWidth=Math.max(1,k*.6);for(var i=1;i<6;i++){c.beginPath();c.moveTo(p.x(52+i*12.6),p.y(48));c.lineTo(p.x(52+i*12.6),p.y(14));c.stroke()}
 c.fillStyle='#f2eee6';rr(c,p.x(50),p.y(24),80*k,14*k,3*k);c.fill();c.fillStyle='#e7e1d6';rr(c,p.x(58),p.y(31),28*k,9*k,3*k);c.fill();rr(c,p.x(94),p.y(31),28*k,9*k,3*k);c.fill();c.fillStyle='#c8a77a';c.fillRect(p.x(50),p.y(18),80*k,6*k);
 c.fillStyle='#e6dccb';[30,134].forEach(function(x){rr(c,p.x(x),p.y(24),16*k,24*k,1.5*k);c.fill();c.fillStyle='rgba(0,0,0,.1)';c.fillRect(p.x(x),p.y(13),16*k,.5*k);c.fillStyle='#e6dccb'});lamp(c,p,38,24,12,'#f4ead6');lamp(c,p,142,24,12,'#f4ead6')}
function drawEntry(c,W,H){wall(c,W,H,'#f0ebe2','#ddd5c7');floor(c,W,H,'#c9c2b6','#9a9184');var p=P(W,H),k=p.k;c.strokeStyle='rgba(0,0,0,.06)';for(var i=0;i<WALL_IN;i+=24){c.beginPath();c.moveTo(p.x(i),p.fy);c.lineTo(p.x(i),H);c.stroke()}soft(c,p.x(58),p.y(3),64*k,6*k,.28);
 c.fillStyle='#2b2722';rr(c,p.x(58),p.y(31),64*k,2.2*k,.5*k);c.fill();c.fillRect(p.x(60),p.y(30),1.3*k,30*k);c.fillRect(p.x(118.7),p.y(30),1.3*k,30*k);c.fillRect(p.x(60),p.y(10),60*k,1*k);
 c.fillStyle='#a9744c';rr(c,p.x(66),p.y(10),20*k,9*k,1*k);c.fill();c.fillStyle='#d7cbb6';c.beginPath();c.ellipse(p.x(104),p.y(38),5*k,7*k,0,0,Math.PI*2);c.fill();c.strokeStyle='#6d7f5c';c.lineWidth=Math.max(1,k*.5);for(var i=-2;i<=2;i++){c.beginPath();c.moveTo(p.x(104),p.y(44));c.quadraticCurveTo(p.x(104+i*3),p.y(54),p.x(104+i*5),p.y(60));c.stroke()}
 c.fillStyle='#bba98e';rr(c,p.x(132),p.y(18),30*k,3*k,1*k);c.fill();c.fillStyle='#2b2722';c.fillRect(p.x(134),p.y(15),1.2*k,15*k);c.fillRect(p.x(159),p.y(15),1.2*k,15*k);plant(c,p,20,16,'#cfc6b8')}
function drawLoft(c,W,H){var p=P(W,H),k=p.k;c.fillStyle='#8d4a35';c.fillRect(0,0,W,H);var bw=8*k,bh=2.6*k;for(var r=0,y=0;y<p.fy;r++,y+=bh+.4*k){for(var x=(r%2?-bw/2:0);x<W;x+=bw+.4*k){var t=((r*7+Math.round(x/bw)*13)%9)/9;c.fillStyle='rgb('+(138+t*30|0)+','+(70+t*18|0)+','+(52+t*12|0)+')';c.fillRect(x,y,bw,bh)}}
 var v=c.createRadialGradient(W*.5,H*.3,W*.05,W*.5,H*.4,W*.8);v.addColorStop(0,'rgba(255,240,220,.12)');v.addColorStop(1,'rgba(0,0,0,.4)');c.fillStyle=v;c.fillRect(0,0,W,H);
 floor(c,W,H,'#7b7570','#4a4642','#3a3633');soft(c,p.x(46),p.y(4),88*k,10*k,.45);c.fillStyle='#6b3f26';rr(c,p.x(46),p.y(32),88*k,22*k,4*k);c.fill();c.fillStyle='#7d4a2e';for(var i=0;i<3;i++){rr(c,p.x(50+i*27),p.y(22),26*k,8*k,2.5*k);c.fill()}rr(c,p.x(42),p.y(24),8*k,16*k,3*k);c.fill();rr(c,p.x(130),p.y(24),8*k,16*k,3*k);c.fill();c.fillStyle='#1d1b19';[50,128].forEach(function(x){c.fillRect(p.x(x),p.y(8),1.4*k,8*k)});
 c.strokeStyle='#1d1b19';c.lineWidth=Math.max(1,k*.7);c.beginPath();c.moveTo(p.x(158),p.y(0));c.lineTo(p.x(158),p.y(62));c.lineTo(p.x(150),p.y(70));c.stroke();c.fillStyle='#1d1b19';c.beginPath();c.arc(p.x(150),p.y(69),3*k,0,Math.PI*2);c.fill();var g=c.createRadialGradient(p.x(150),p.y(66),1,p.x(150),p.y(66),36*k);g.addColorStop(0,'rgba(255,210,140,.4)');g.addColorStop(1,'rgba(255,210,140,0)');c.fillStyle=g;c.fillRect(p.x(110),p.y(100),80*k,80*k)}

/* ---------- framed print rendering ---------- */
function drawPiece(c,pc,Wpx,Hpx,sel){var R=pieceRect(pc,Wpx,Hpx);if(!R)return;var im=art(pc.s),L=st.light/100,k=R.k;
 var sa=.22+.38*L,blur=(st.frame==='metal'?2.6:1.6)*k*(1.6-L*.6),off=(st.frame==='metal'?1.6:1)*k*(.6+L*.8);
 c.save();c.shadowColor='rgba(0,0,0,'+sa.toFixed(3)+')';c.shadowBlur=blur*2;c.shadowOffsetX=off*.35;c.shadowOffsetY=off;c.fillStyle='#222';c.fillRect(R.x,R.y,R.w,R.h);c.restore();
 var ix=R.x+R.f+R.m,iy=R.y+R.f+R.m,iw=R.w-2*(R.f+R.m),ih=R.h-2*(R.f+R.m);
 if(st.frame==='black'){c.fillStyle='#141312';c.fillRect(R.x,R.y,R.w,R.h);c.fillStyle='rgba(255,255,255,.08)';c.fillRect(R.x,R.y,R.w,Math.max(1,R.f*.25));c.fillStyle='#f7f4ee';c.fillRect(R.x+R.f,R.y+R.f,R.w-2*R.f,R.h-2*R.f);c.strokeStyle='rgba(0,0,0,.18)';c.lineWidth=Math.max(1,k*.15);c.strokeRect(ix-k*.15,iy-k*.15,iw+k*.3,ih+k*.3)}
 else if(st.frame==='oak'){var g=c.createLinearGradient(R.x,R.y,R.x+R.w,R.y+R.h);g.addColorStop(0,'#b98a5a');g.addColorStop(.5,'#a7774a');g.addColorStop(1,'#8c6038');c.fillStyle=g;c.fillRect(R.x,R.y,R.w,R.h);c.strokeStyle='rgba(70,40,15,.25)';c.lineWidth=Math.max(1,k*.12);for(var i=1;i<5;i++){var o=R.f*i/5;c.strokeRect(R.x+o,R.y+o,R.w-2*o,R.h-2*o)}c.fillStyle='#f3eee4';c.fillRect(R.x+R.f,R.y+R.f,R.w-2*R.f,R.h-2*R.f)}
 if(im._ok){c.drawImage(im,ix,iy,iw,ih)}else{c.fillStyle='#d9d1c3';c.fillRect(ix,iy,iw,ih)}
 if(st.frame==='canvas'){var d=1.2*k;c.fillStyle='rgba(0,0,0,.35)';c.beginPath();c.moveTo(ix+iw,iy);c.lineTo(ix+iw+d,iy+d);c.lineTo(ix+iw+d,iy+ih+d);c.lineTo(ix+iw,iy+ih);c.fill();c.fillStyle='rgba(0,0,0,.5)';c.beginPath();c.moveTo(ix,iy+ih);c.lineTo(ix+d,iy+ih+d);c.lineTo(ix+iw+d,iy+ih+d);c.lineTo(ix+iw,iy+ih);c.fill();var t=c.createLinearGradient(ix,iy,ix+iw,iy+ih);t.addColorStop(0,'rgba(255,255,255,.05)');t.addColorStop(1,'rgba(0,0,0,.06)');c.fillStyle=t;c.fillRect(ix,iy,iw,ih)}
 if(st.frame==='metal'){var s=c.createLinearGradient(ix,iy,ix+iw,iy+ih);s.addColorStop(0,'rgba(255,255,255,.16)');s.addColorStop(.35,'rgba(255,255,255,0)');s.addColorStop(.7,'rgba(255,255,255,0)');s.addColorStop(1,'rgba(255,255,255,.07)');c.fillStyle=s;c.fillRect(ix,iy,iw,ih);c.strokeStyle='rgba(255,255,255,.35)';c.lineWidth=Math.max(1,k*.1);c.strokeRect(ix,iy,iw,ih)}
 if(st.frame==='black'||st.frame==='oak'){var gl=c.createLinearGradient(R.x,R.y,R.x+R.w*.7,R.y+R.h);gl.addColorStop(0,'rgba(255,255,255,.07)');gl.addColorStop(.4,'rgba(255,255,255,0)');c.fillStyle=gl;c.fillRect(R.x+R.f,R.y+R.f,R.w-2*R.f,R.h-2*R.f)}
 var dim=(1-L)*.5;if(dim>0){c.fillStyle='rgba(12,9,6,'+dim.toFixed(3)+')';c.fillRect(R.x,R.y,R.w+(st.frame==='canvas'?1.2*k:0),R.h+(st.frame==='canvas'?1.2*k:0))}
 if(sel){c.save();c.setLineDash([6,5]);c.strokeStyle='#c9a76a';c.lineWidth=2;c.strokeRect(R.x-5,R.y-5,R.w+10,R.h+10);c.restore()}}
function drawScene(c,Wpx,Hpx,exp){c.clearRect(0,0,Wpx,Hpx);if(st.upload){c.drawImage(st.upload,0,0,Wpx,Hpx)}else{var r=ROOMS.filter(function(r){return r.id===st.room})[0]||ROOMS[0];r.draw(c,Wpx,Hpx)}
 if(st.light<100){var a=(1-st.light/100)*.38;c.fillStyle='rgba(8,6,4,'+a.toFixed(3)+')';if(!st.upload)c.fillRect(0,0,Wpx,Hpx)}
 st.pieces.forEach(function(pc,i){drawPiece(c,pc,Wpx,Hpx,!exp&&st.pieces.length>1&&i===st.sel)});
 if(exp){var fs=Math.round(Wpx*.016),pad=fs*.8;c.font='600 italic '+Math.round(fs*1.35)+'px "Cormorant Garamond",Georgia,serif';var t1='M. Slobo',t2='MSloboArt · alwaysjungle.github.io/msloboart';var w1=c.measureText(t1).width;c.font='500 '+fs+'px Inter,system-ui,sans-serif';var w2=c.measureText(t2).width;var bw=Math.max(w1,w2)+pad*2,bh=fs*3.1;c.fillStyle='rgba(20,18,16,.62)';rr(c,Wpx-bw-pad,Hpx-bh-pad,bw,bh,fs*.4);c.fill();c.fillStyle='#e9a25f';c.font='600 italic '+Math.round(fs*1.35)+'px "Cormorant Garamond",Georgia,serif';c.fillText(t1,Wpx-bw,Hpx-pad-bh+fs*1.45);c.fillStyle='#f4efe6';c.font='500 '+fs+'px Inter,system-ui,sans-serif';c.fillText(t2,Wpx-bw,Hpx-pad-fs*.75)}}

/* ---------- canvas sizing & render ---------- */
var CW=0,CH=0;
function aspect(){return st.upload?st.upload.naturalWidth/st.upload.naturalHeight:1.5}
function size(){var box=$('#vz-stage'),w=box.clientWidth||800,a=aspect(),h=w/a,maxH=Math.max(320,W.innerHeight*.72);if(h>maxH){h=maxH;w=h*a}var dpr=Math.min(2,W.devicePixelRatio||1);CW=w;CH=h;cv.style.width=w+'px';cv.style.height=h+'px';cv.width=Math.round(w*dpr);cv.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0)}
var raf=0;function render(){if(raf)return;raf=requestAnimationFrame(function(){raf=0;drawScene(ctx,CW,CH,false)})}

/* ---------- interaction ---------- */
function hit(px,py){for(var i=st.pieces.length-1;i>=0;i--){var R=pieceRect(st.pieces[i],CW,CH);if(R&&px>=R.x&&px<=R.x+R.w&&py>=R.y&&py<=R.y+R.h)return i}return -1}
function pt(e){var b=cv.getBoundingClientRect();return{x:e.clientX-b.left,y:e.clientY-b.top}}
cv.addEventListener('pointerdown',function(e){var p=pt(e),i=hit(p.x,p.y);if(i<0)return;st.sel=i;var pc=st.pieces[i];drag={i:i,dx:p.x-pc.x*CW,dy:p.y-pc.y*CH};cv.setPointerCapture(e.pointerId);cv.classList.add('dragging');ui();render();e.preventDefault()});
cv.addEventListener('pointermove',function(e){var p=pt(e);if(!drag){cv.style.cursor=hit(p.x,p.y)>=0?'grab':'default';return}st.moved=true;var pc=st.pieces[drag.i];pc.x=Math.min(.98,Math.max(.02,(p.x-drag.dx)/CW));pc.y=Math.min(.98,Math.max(.02,(p.y-drag.dy)/CH));render()});
function up(){if(drag){drag=null;cv.classList.remove('dragging');sync()}}
cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);
cv.addEventListener('keydown',function(e){var pc=st.pieces[st.sel];if(!pc)return;var s=e.shiftKey?.03:.008,m={ArrowLeft:[-s,0],ArrowRight:[s,0],ArrowUp:[0,-s],ArrowDown:[0,s]}[e.key];if(!m)return;pc.x=Math.min(.98,Math.max(.02,pc.x+m[0]));pc.y=Math.min(.98,Math.max(.02,pc.y+m[1]));render();e.preventDefault()});

/* ---------- wall sources ---------- */
function loadFile(f){if(!f||!/^image\//.test(f.type)){msg('Please choose an image file (JPG, PNG, HEIC exported as JPG, WebP).');return}var url=URL.createObjectURL(f),im=new Image();im.onload=function(){st.upload=im;st.uploadName=f.name;$$('.vz-room').forEach(function(b){b.setAttribute('aria-pressed','false')});$('#vz-wallw').hidden=false;size();layout();ui();render();msg('Your photo is loaded. It stays in this browser tab and is never uploaded.')};im.onerror=function(){msg('That image could not be opened. Try a JPG or PNG.')};im.src=url}
$('#vz-file').addEventListener('change',function(e){loadFile(e.target.files[0])});
var dz=$('#vz-drop');['dragenter','dragover'].forEach(function(t){dz.addEventListener(t,function(e){e.preventDefault();dz.classList.add('over')})});['dragleave','drop'].forEach(function(t){dz.addEventListener(t,function(e){e.preventDefault();dz.classList.remove('over')})});dz.addEventListener('drop',function(e){var f=e.dataTransfer&&e.dataTransfer.files[0];loadFile(f)});
$('#vz-stage').addEventListener('dragover',function(e){e.preventDefault()});$('#vz-stage').addEventListener('drop',function(e){e.preventDefault();var f=e.dataTransfer&&e.dataTransfer.files[0];if(f)loadFile(f)});
$('#vz-wallft').addEventListener('input',function(e){st.uploadWallFt=+e.target.value;$('#vz-wallft-v').textContent=st.uploadWallFt+' ft ('+Math.round(st.uploadWallFt*30.48)/100+' m)';render()});
function msg(t){$('#vz-msg').textContent=t}

/* ---------- catalog ---------- */
function seriesList(){var s=[];PRINTS.forEach(function(p){if(s.indexOf(p.se)<0)s.push(p.se)});return s}
function buildFilters(){var f=$('#vz-series');var all=['all'].concat(seriesList());f.innerHTML='';all.forEach(function(s){var b=D.createElement('button');b.type='button';b.className='chip';b.textContent=s==='all'?'All prints':s;b.setAttribute('aria-pressed',String(st.series===s));b.onclick=function(){st.series=s;buildFilters();buildGrid()};f.appendChild(b)})}
var ORI=[['all','All'],['portrait','Portrait'],['landscape','Landscape'],['square','Square']];
function buildOrient(){var f=$('#vz-orient');if(!f){f=D.createElement('div');f.id='vz-orient';f.className='chips vz-orient';f.setAttribute('role','group');f.setAttribute('aria-label','Orientation filter');var s=$('#vz-series');s.parentNode.insertBefore(f,s)}f.innerHTML='';ORI.forEach(function(o){var n=o[0]==='all'?PRINTS.length:PRINTS.filter(function(p){return orient(p)===o[0]}).length;if(!n)return;var b=D.createElement('button');b.type='button';b.className='chip';b.dataset.orient=o[0];b.textContent=o[1]+' ('+n+')';b.setAttribute('aria-pressed',String(st.orient===o[0]));b.onclick=function(){st.orient=o[0];buildOrient();buildGrid();sync()};f.appendChild(b)})}
function buildGrid(){var g=$('#vz-grid'),q=st.q.trim().toLowerCase();g.innerHTML='';var n=0;PRINTS.forEach(function(p){if(st.series!=='all'&&p.se!==st.series)return;if(st.orient!=='all'&&orient(p)!==st.orient)return;if(q&&(p.t+' '+p.se+' '+p.tg).toLowerCase().indexOf(q)<0)return;n++;var b=D.createElement('button');b.type='button';b.className='vz-thumb';b.setAttribute('aria-pressed',String(!!st.pieces[st.sel]&&st.pieces[st.sel].s===p.s));b.title=p.t;var im=D.createElement('img');im.src=BASE+'img/thumb/'+p.s+'.jpg';im.alt=p.t;im.loading='lazy';im.width=130;im.height=Math.round(130/ratio(p));b.dataset.orient=orient(p);var sp=D.createElement('span');sp.textContent=p.t;b.appendChild(im);b.appendChild(sp);b.onclick=function(){choose(p.s)};g.appendChild(b)});$('#vz-count').textContent=n+' of '+PRINTS.length+' prints'}
$('#vz-q').addEventListener('input',function(e){st.q=e.target.value;buildGrid()});
function choose(slug){if(!BY[slug])return;if(!st.pieces.length)st.pieces=[{s:slug,x:.5,y:.4}];else{var old=st.pieces[st.sel].s;st.pieces.forEach(function(pc,j){if(j!==st.sel&&pc.s===slug)pc.s=old});st.pieces[st.sel].s=slug}art(slug);layoutKeep();ui();buildGrid();render();sync()}
function layoutKeep(){if(st.mode>1||!st.moved)layout()}
function companions(slug,n){var p=BY[slug],out=[slug];if(p.set){PRINTS.forEach(function(q){if(q.set===p.set&&out.indexOf(q.s)<0)out.push(q.s)})}PRINTS.forEach(function(q){if(out.length<n&&q.se===p.se&&out.indexOf(q.s)<0&&q.pr)out.push(q.s)});PRINTS.forEach(function(q){if(out.length<n&&out.indexOf(q.s)<0)out.push(q.s)});return out.slice(0,n)}
function setMode(n){var cur=st.pieces.map(function(p){return p.s});var first=cur[0]||PRINTS[0].s;var list=cur.slice(0,n);if(list.length<n){companions(first,n).forEach(function(s){if(list.length<n&&list.indexOf(s)<0)list.push(s)})}st.mode=n;st.pieces=list.map(function(s){art(s);return{s:s,x:.5,y:.4}});st.sel=Math.min(st.sel,n-1);layout();ui();buildGrid();render();sync()}

/* ---------- buy panel ---------- */
function buy(){var pc=st.pieces[st.sel],box=$('#vz-buy');box.innerHTML='';if(!pc)return;var p=BY[pc.s];
 var h=D.createElement('h3');h.textContent=p.t;box.appendChild(h);var s=D.createElement('p');s.className='small';s.textContent=p.se+(p.set?' · '+p.set:'')+' · signed M. Slobo fine art print, printed to order';box.appendChild(s);
 var main=p.b.filter(function(x){return x.main})[0]||p.b[0];
 if(main){var a=D.createElement('a');a.className='btn gold vz-main';a.href=main.u;a.target='_blank';a.rel='noopener';a.textContent='Buy framed / canvas at '+main.n+' →';box.appendChild(a)}
 var ul=D.createElement('ul');ul.className='vz-shops';p.b.forEach(function(x){var li=D.createElement('li'),a=D.createElement('a');a.href=x.u;a.target='_blank';a.rel='noopener';var n=D.createElement('strong');n.textContent=x.n;a.appendChild(n);if(x.d){var d=D.createElement('span');d.textContent=x.d;a.appendChild(d)}if(x.pr){var pr=D.createElement('em');pr.textContent=x.pr;a.appendChild(pr)}li.appendChild(a);ul.appendChild(li)});box.appendChild(ul);
 var pg=D.createElement('a');pg.className='btn ghost';pg.href=BASE+'art/'+p.s+'/';pg.textContent='Full print page';box.appendChild(pg);
 var n2=D.createElement('p');n2.className='small';n2.textContent='Prices shown are the latest the gallery checked; the shop’s checkout has the final price, sizes, frames and delivery date. Each shop prints after you order.';box.appendChild(n2)}

/* ---------- UI state ---------- */
function ui(){$$('.vz-room').forEach(function(b){b.setAttribute('aria-pressed',String(!st.upload&&b.dataset.room===st.room))});$$('[data-mode]').forEach(function(b){b.setAttribute('aria-pressed',String(+b.dataset.mode===st.mode))});$$('[data-size]').forEach(function(b){b.setAttribute('aria-pressed',String(+b.dataset.size===st.size))});$$('[data-frame]').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.frame===st.frame))});
 var sl=$('#vz-slots');sl.innerHTML='';if(st.mode>1){st.pieces.forEach(function(pc,i){var b=D.createElement('button');b.type='button';b.className='chip';b.setAttribute('aria-pressed',String(i===st.sel));b.textContent=(i+1)+'. '+BY[pc.s].t;b.onclick=function(){st.sel=i;ui();buildGrid();render()};sl.appendChild(b)})}sl.hidden=st.mode<2;
 var cp=st.pieces[st.sel]&&BY[st.pieces[st.sel].s];$$('[data-size]').forEach(function(b){b.textContent=sizeLabel(cp,+b.dataset.size)+'″'});if(cp){var pi=printIn(cp),o=orient(cp),lab=sizeLabel(cp,st.size),r1=function(x){return Math.round(x*10)/10};$('#vz-sizeinfo').textContent='Approx. '+lab+' in ('+lab.split('×').map(function(x){return Math.round(x*2.54)}).join('×')+' cm), '+o+'. Shown at the print’s true proportions ('+r1(pi.w)+'×'+r1(pi.h)+' in), never cropped; exact sizes vary by shop.'}buy()}
$$('.vz-room').forEach(function(b){b.addEventListener('click',function(){st.room=b.dataset.room;st.upload=null;st.moved=false;$('#vz-wallw').hidden=true;size();layout();ui();render();sync()})});
$$('[data-mode]').forEach(function(b){b.addEventListener('click',function(){setMode(+b.dataset.mode)})});
$$('[data-size]').forEach(function(b){b.addEventListener('click',function(){st.size=+b.dataset.size;if(st.mode>1||!st.moved)layout();ui();render();sync()})});
$$('[data-frame]').forEach(function(b){b.addEventListener('click',function(){st.frame=b.dataset.frame;if(st.mode>1||!st.moved)layout();ui();render();sync()})});
$('#vz-light').addEventListener('input',function(e){st.light=+e.target.value;render()});
$('#vz-center').addEventListener('click',function(){st.moved=false;layout();render()});

/* ---------- export ---------- */
$('#vz-save').addEventListener('click',function(){var ew=st.upload?Math.min(3000,st.upload.naturalWidth):2400,eh=Math.round(ew/aspect());var oc=D.createElement('canvas');oc.width=ew;oc.height=eh;var c=oc.getContext('2d');var pending=st.pieces.filter(function(pc){return!art(pc.s)._ok});if(pending.length){msg('Still loading the print image, try again in a second.');return}
 drawScene(c,ew,eh,true);var name='msloboart-room-preview-'+st.pieces.map(function(p){return p.s}).join('+')+'.png';
 function dl(url){var a=D.createElement('a');a.href=url;a.download=name;D.body.appendChild(a);a.click();a.remove()}
 if(oc.toBlob)oc.toBlob(function(b){if(!b){msg('Could not create the image.');return}var u=URL.createObjectURL(b);dl(u);setTimeout(function(){URL.revokeObjectURL(u)},4000);msg('Saved '+name)},'image/png');else dl(oc.toDataURL('image/png'))});

/* w17-ba: Before / After share card (drawn locally, nothing uploaded) */
function lowUSD(p){var best=null;p.b.forEach(function(x){var m=/^(from )?\$(\d+(?:\.\d+)?)$/.exec(x.pr||'');if(m){var v=+m[2];if(!best||v<best.v)best={v:v,l:x.pr,n:x.n}}});return best}
function baFit(c,t,max,font,px){var s=px;c.font=font.replace('#',s);while(c.measureText(t).width>max&&s>12){s-=1;c.font=font.replace('#',s)}return s}
function beforeAfter(){if(!st.pieces.length)return Promise.resolve(false);var pending=st.pieces.filter(function(pc){return!art(pc.s)._ok});if(pending.length){msg('Still loading the print image, try again in a second.');return Promise.resolve(false)}
 var fonts=D.fonts&&D.fonts.load?Promise.all([D.fonts.load('600 40px "Cormorant Garamond"'),D.fonts.load('italic 600 40px "Cormorant Garamond"'),D.fonts.load('500 20px Inter'),D.fonts.load('600 20px Inter')]).catch(function(){}):Promise.resolve();
 return fonts.then(function(){var a=aspect(),pw=1200,ph=Math.round(pw/a);if(ph>1100){ph=1100;pw=Math.round(ph*a)}
  var pad=56,gap=32,head=112,n=Math.min(st.pieces.length,3),foot=48+n*100+104,oc=D.createElement('canvas');oc.width=pad*2+pw*2+gap;oc.height=head+ph+foot;var c=oc.getContext('2d'),CWd=oc.width;
  c.fillStyle='#f4efe6';c.fillRect(0,0,CWd,oc.height);
  c.fillStyle='#a8834a';c.font='600 26px Inter,system-ui,sans-serif';c.textAlign='left';c.fillText('BEFORE  /  AFTER',pad,52);
  c.fillStyle='#1f1d1a';var ttl=st.pieces.slice(0,3).map(function(pc){return BY[pc.s].t}).join(' + ')+' on my wall';baFit(c,ttl,CWd-pad*2,'600 #px "Cormorant Garamond",Georgia,serif',54);c.fillText(ttl,pad,98);
  function panel(x,label,withArt){var t=D.createElement('canvas');t.width=pw;t.height=ph;var tc=t.getContext('2d'),keep=st.pieces,ks=st.sel;if(!withArt)st.pieces=[];st.sel=-1;try{drawScene(tc,pw,ph,false)}finally{st.pieces=keep;st.sel=ks}
   c.save();c.shadowColor='rgba(31,29,26,.2)';c.shadowBlur=22;c.shadowOffsetY=8;c.drawImage(t,x,head);c.restore();
   c.font='600 26px Inter,system-ui,sans-serif';var lw=c.measureText(label).width+52;c.fillStyle=withArt?'rgba(208,112,42,.92)':'rgba(20,18,16,.72)';rr(c,x+22,head+22,lw,52,26);c.fill();c.fillStyle='#fff';c.textBaseline='middle';c.fillText(label,x+48,head+49);c.textBaseline='alphabetic'}
  panel(pad,'BEFORE',false);panel(pad+pw+gap,'AFTER',true);
  var y=head+ph+74;st.pieces.slice(0,3).forEach(function(pc){var p=BY[pc.s],pi=printIn(p),lab=sizeLabel(p,st.size),lo=lowUSD(p),r1=function(x){return Math.round(x*10)/10};
   c.fillStyle='#1f1d1a';c.font='600 46px "Cormorant Garamond",Georgia,serif';c.textAlign='left';c.fillText(p.t,pad,y);
   var line=p.se+' · approx. '+lab+' in, '+orient(p)+', shown uncropped at '+r1(pi.w)+' × '+r1(pi.h)+' in · '+FRAMES[st.frame]+(lo?' · checked price '+lo.l+' at '+lo.n:'');
   c.fillStyle='#5b554c';baFit(c,line,CWd-pad*2,'500 #px Inter,system-ui,sans-serif',30);c.fillText(line,pad,y+42);y+=100});
  var fy=oc.height-92;c.fillStyle='#1f1d1a';c.fillRect(0,fy,CWd,92);c.fillStyle='#e9a25f';c.font='italic 600 44px "Cormorant Garamond",Georgia,serif';c.textAlign='left';c.fillText('M. Slobo',pad,fy+60);
  c.fillStyle='#f4efe6';c.font='500 30px Inter,system-ui,sans-serif';c.textAlign='right';c.fillText('MSloboArt · alwaysjungle.github.io/msloboart',CWd-pad,fy+57);c.textAlign='left';
  var name='msloboart-before-after-'+st.pieces.map(function(p){return p.s}).join('+')+'.png';
  return new Promise(function(done){oc.toBlob(function(b){if(!b){msg('Could not create the image.');done(false);return}var f=null;try{f=new File([b],name,{type:'image/png'})}catch(e){}
   function dl(){var u=URL.createObjectURL(b),el=D.createElement('a');el.href=u;el.download=name;D.body.appendChild(el);el.click();el.remove();setTimeout(function(){URL.revokeObjectURL(u)},4000);msg('Saved '+name+' ('+oc.width+'×'+oc.height+')');done(true)}
   if(f&&navigator.canShare&&W.matchMedia&&W.matchMedia('(pointer:coarse)').matches&&navigator.canShare({files:[f]}))navigator.share({files:[f],title:'Before / after — MSloboArt'}).then(function(){done(true)},dl);else dl()},'image/png')})})}
var baBtn=$('#vz-ba');if(baBtn)baBtn.addEventListener('click',function(){beforeAfter()});
/* /w17-ba */

/* ---------- URL deep links ---------- */
function sync(){try{var u=new URL(location.href);u.searchParams.set('art',st.pieces.map(function(p){return p.s}).join(','));if(!st.upload)u.searchParams.set('room',st.room);u.searchParams.set('size',SIZES[st.size].k);u.searchParams.set('frame',st.frame);if(st.orient!=='all')u.searchParams.set('orient',st.orient);else u.searchParams.delete('orient');history.replaceState(null,'',u.pathname+'?'+u.searchParams.toString().replace(/%2C/g,','))}catch(e){}}
function init(){var q=new URLSearchParams(location.search);var arts=(q.get('art')||'').split(',').map(function(s){return s.trim().toLowerCase()}).filter(function(s){return BY[s]});
 if(!arts.length)arts=[(BY['longhorn-thunder']?'longhorn-thunder':PRINTS[0].s)];arts=arts.slice(0,3);
 var r=q.get('room');if(r&&ROOMS.some(function(x){return x.id===r}))st.room=r;var sz=q.get('size');SIZES.forEach(function(s,i){if(s.k===sz)st.size=i});var fr=q.get('frame');if(fr&&FRAMES[fr])st.frame=fr;var oq=q.get('orient');if(oq&&ORI.some(function(o){return o[0]===oq}))st.orient=oq;
 st.mode=arts.length;st.pieces=arts.map(function(s){art(s);return{s:s,x:.5,y:.4}});st.sel=0;
 buildOrient();buildFilters();size();layout();ui();buildGrid();render();
 var lt;W.addEventListener('resize',function(){clearTimeout(lt);lt=setTimeout(function(){size();render()},120)});
 if(D.fonts&&D.fonts.ready)D.fonts.ready.then(render);D.documentElement.classList.add('vz-ready')}
W.MSLOBO_VZ={state:st,render:render,choose:choose,setMode:setMode,orient:function(s){return BY[s]?orient(BY[s]):null},printIn:function(s){return BY[s]?printIn(BY[s]):null}};
init();
})();
