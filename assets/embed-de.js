/* MSloboArt embed page: live preview + copy embed code (wave 18) */
(function(){'use strict';var D=document,$=function(i){return D.getElementById(i)};var SITE='https://alwaysjungle.github.io/msloboart/';
var art=$('em-art'),th=$('em-theme'),w=$('em-w'),h=$('em-h'),code=$('em-code'),fr=$('em-frame'),msg=$('em-msg');if(!art)return;
function cl(v,a,b,d){v=parseInt(v,10);return isNaN(v)?d:Math.max(a,Math.min(b,v))}
function qs(){var v=art.value,p=v.indexOf('set:')===0?'set='+encodeURIComponent(v.slice(4)):'art='+encodeURIComponent(v);return p+'&theme='+th.value}
function upd(){var W=cl(w.value,240,1200,380),H=cl(h.value,300,1200,520),q=qs();
 var C={"widget": "https://alwaysjungle.github.io/msloboart/de/embed/widget.html", "home": "https://alwaysjungle.github.io/msloboart/de/", "frame": "Wandkunst-Vorschau von M. Slobo", "credit": "Texanische Wandkunst von M. Slobo", "rtl": ""};
 code.value='<iframe src="'+C.widget+'?'+q.replace(/&/g,'&amp;')+'" width="'+W+'" height="'+H+'" style="border:0;max-width:100%" loading="lazy" title="'+C.frame+'"></iframe>\n<p'+C.rtl+' style="font:12px/1.4 sans-serif;margin:4px 0"><a href="'+C.home+'" target="_blank" rel="noopener">'+C.credit+'</a></p>';
 var src='widget.html?'+q;if(fr.getAttribute('src')!==src)fr.setAttribute('src',src);fr.width=W;fr.height=H}
function copied(ok){msg.textContent=ok?"Kopiert ✓ Fügen Sie den Code in das HTML Ihrer Seite ein.":"Markieren Sie den Code oben und kopieren Sie ihn (Strg/Cmd+C).";D.documentElement.setAttribute('data-copied',ok?'1':'0')}
function fallback(){code.focus();code.select();var ok=false;try{ok=D.execCommand('copy')}catch(e){}copied(ok)}
$('em-copy').addEventListener('click',function(){upd();if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(code.value).then(function(){copied(true)},fallback)}else fallback()});
[art,th].forEach(function(e){e.addEventListener('change',upd)});[w,h].forEach(function(e){e.addEventListener('input',upd)});
var q=new URLSearchParams(location.search);if(q.get('art'))art.value=q.get('art');upd();D.documentElement.classList.add('em-ready')})();
