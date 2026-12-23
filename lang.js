// The language the site speaks: the visitor's own, or English when they pick it in the header (founder 2026-12-23, RDM-co-web-english-switch).
// Loaded in the header (tools/site_parts.py), before every script that shows words; those read window.CO_LANG. The choice stays on the device.
(function () {
  var NAMES = { en: 'English', ar: 'العربية', de: 'Deutsch', es: 'Español', fr: 'Français', hi: 'हिन्दी', id: 'Bahasa Indonesia', it: 'Italiano',
    ja: '日本語', ko: '한국어', nl: 'Nederlands', 'pt-BR': 'Português', ru: 'Русский', sv: 'Svenska', th: 'ไทย', tr: 'Türkçe', vi: 'Tiếng Việt',
    'zh-Hans': '简体中文', 'zh-Hant': '繁體中文' };
  var KEY = 'co_lang', own = 'en', page = document.documentElement.lang, typed = {};
  function english() { try { return localStorage.getItem(KEY) === 'en'; } catch (e) { return false; } }
  (navigator.languages || [navigator.language || 'en']).some(function (raw) {
    var l = raw.toLowerCase(), p = l.split('-')[0];
    p = p === 'zh' ? (/hant|tw|hk|mo/.test(l) ? 'zh-Hant' : 'zh-Hans') : p === 'pt' ? 'pt-BR' : p;
    if (NAMES[p]) { own = p; return true; }
  });
  var chosen = english(), L = chosen ? 'en' : own, fixed = page !== 'en', shown = fixed ? page : L;   // fixed: /ko/, /ja/ ... are written in one language
  window.CO_LANG = { own: own, L: L, name: NAMES[own] };

  var a = document.querySelector('.bar .lang'), to = shown === 'en' ? own : 'en';
  a.hidden = to === shown; a.lang = a.hreflang = to; a.lastElementChild.textContent = NAMES[to];
  a.addEventListener('click', function (e) {
    if (e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    try { if (to === 'en') localStorage.setItem(KEY, 'en'); else localStorage.removeItem(KEY); } catch (x) {}
    try { history.replaceState({ typed: typed }, ''); } catch (x) {}   // what was typed on this page comes back after the reload
    var go = function () { if (go.done) return; go.done = true; if (fixed) location.href = '/'; else location.reload(); };
    import('/trace/track.js').then(function (m) { m.track('lang_switch', { from: shown, to: to }); go(); }).catch(go); setTimeout(go, 400);
  });
  addEventListener('pageshow', function (e) { if (e.persisted && english() !== chosen) location.reload(); });   // Back, to a page from before the choice

  ['input', 'change'].forEach(function (t) {
    document.addEventListener(t, function (e) { var f = e.target; if (e.isTrusted && f.name && f.name !== 'lang') typed[f.name] = f.type === 'checkbox' ? f.checked : f.value; }, true);
  });
  var back = (history.state || {}).typed;
  if (back) {
    try { history.replaceState(null, ''); } catch (x) {}
    typed = back;
    document.addEventListener('DOMContentLoaded', function () {
      Object.keys(back).forEach(function (n) {
        var f = document.querySelector('main [name="' + n + '"]'), v = back[n]; if (!f) return;
        if (f.type === 'radio') f = document.querySelector('main [name="' + n + '"][value="' + v + '"]') || f;
        if (f.type === 'checkbox') f.checked = v; else if (f.type === 'radio') f.checked = true; else f.value = v;
        ['input', 'change'].forEach(function (t) { f.dispatchEvent(new Event(t, { bubbles: true })); });
      });
    });
  }
})();
