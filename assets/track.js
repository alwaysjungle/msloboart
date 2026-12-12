/* MSloboArt shared tracker: GoatCounter outbound shop-click events. No cookies, no personal data. */
(function () {
  'use strict';
  var IGNORE = false;
  try {
    IGNORE = localStorage.getItem('mslobo_ignore_me') === '1';
    if (IGNORE) localStorage.setItem('skipgc', 't'); /* GoatCounter's own opt-out flag */
    else if (localStorage.getItem('skipgc') === 't') localStorage.removeItem('skipgc');
  } catch (e) {}
  if (IGNORE) return;
  var SHOPS = { 'fineartamerica.com': 'fineartamerica', 'pixels.com': 'pixels', 'zazzle.com': 'zazzle',
    'darkroom.com': 'darkroom', 'artheroes.com': 'artheroes', 'teepublic.com': 'teepublic',
    'threadless.com': 'threadless', 'artpal.com': 'artpal', 'artmajeur.com': 'artmajeur',
    'deviantart.com': 'deviantart', 'pinterest.com': 'pinterest' };
  function shopKey(host) {
    host = (host || '').toLowerCase();
    for (var d in SHOPS) if (host === d || host.slice(-(d.length + 1)) === '.' + d) return SHOPS[d];
    return null;
  }
  function onClick(ev) {
    var a = ev.target && ev.target.closest ? ev.target.closest('a[href]') : null;
    if (!a || !a.hostname) return;
    var key = shopKey(a.hostname);
    if (!key) return;
    setTimeout(function () {
      try {
        if (window.goatcounter && typeof window.goatcounter.count === 'function')
          window.goatcounter.count({ path: '/out/' + key, title: 'Outbound click: ' + key, event: true });
      } catch (e) {}
    }, 0);
  }
  document.addEventListener('click', onClick, true);
  document.addEventListener('auxclick', function (ev) { if (ev.button === 1) onClick(ev); }, true);
})();
