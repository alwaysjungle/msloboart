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

