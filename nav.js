/* Site-wide "Home" and "DougGarceau.com" links at the top of every page (owner's rule, Dec 8, 2026). */
(function(){
  if (window.__dgNav) return; window.__dgNav = 1;
  var p = location.pathname, seg = p.split('/').filter(Boolean)[0] || '';
  var me = document.currentScript, cfg = me && me.getAttribute('data-home');
  var secHome = cfg || (seg && !/\.html?$/.test(seg) ? '/' + seg + '/' : '/');
  var atSecHome = p === secHome || p === secHome + 'index.html';
  var css = '#dgNav{display:flex;gap:8px;align-items:center;padding:6px 12px;background:#0a1428;border-bottom:1px solid rgba(243,233,210,.25);font:700 12px/1.2 "Libre Franklin",system-ui,-apple-system,sans-serif;position:relative;z-index:2147483000}' +
    '#dgNav.fx{position:fixed;top:8px;left:8px;border:1px solid rgba(243,233,210,.35);border-radius:999px;padding:4px 6px}' +
    '#dgNav a{display:inline-block;padding:4px 12px;border:1px solid rgba(243,233,210,.75);border-radius:999px;color:#F3E9D2;text-decoration:none;letter-spacing:.04em;white-space:nowrap}' +
    '#dgNav a:hover{background:#F3E9D2;color:#0a1428}@media print{#dgNav{display:none}}';
  function run(){
    if (document.getElementById('dgNav')) return;
    var s = document.createElement('style'); s.textContent = css; document.head.appendChild(s);
    var n = document.createElement('nav'); n.id = 'dgNav'; n.setAttribute('aria-label', 'Site');
    var h = '';
    if (!atSecHome && (cfg || secHome !== '/')) h += '<a href="' + secHome + '">← Home</a>';
    h += '<a href="https://douggarceau.com/">DougGarceau.com</a>';
    n.innerHTML = h;
    var b = document.body, cs = getComputedStyle(b), hs = getComputedStyle(document.documentElement);
    if (cs.overflow === 'hidden' || hs.overflow === 'hidden' || cs.position === 'fixed') n.className = 'fx';
    b.insertBefore(n, b.firstChild);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
