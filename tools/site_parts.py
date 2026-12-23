"""What every page of coordigo.com shares: the CoordiGo button, the menu of three (Cards first: RDM-co-web-cards) and the footer (founder 2026-12-23,
RDM-co-web-clean-site: the pages and nothing else - no Swiftian bar, no tabs, no App Store bar at the bottom, no puzzles).

Used by tools/home-pages.py, tools/library-pages.py and tools/plain-pages.py. The words are in tools/home-words.json; an
element with data-m="<key>" is put in the visitor's language by /site-menu.js, which write_menu_js() makes from that file.
"""
import html, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORE = 'https://apps.apple.com/app/id1486330879?ct='
WORDS = json.load(open(os.path.join(ROOT, 'tools/home-words.json')))
KEYS = ('menuCards', 'asCard', 'menuDraw', 'cd', 'cs', 'store', 'support', 'privacy')
SECTIONS = (('cards', '/cards/', 'menuCards'), ('library', '/library/', 'menuDraw'), ('stitch', '/cross-stitch/', 'cs'))
FONTS = 'https://fonts.googleapis.com/css2?family=Young+Serif&family=Karla:wght@400;700&display=swap'
esc = lambda s: html.escape(s, quote=True)

def store(ct, w, attr='data-m'):
    return (f'<a class="store" data-apple data-store="{ct}" href="{STORE}{ct}"><img src="/art/icon-512.png" width="46" height="46" alt="">'
            f'<span><b>CoordiGo</b><span {attr}="store">{esc(w["store"])}</span></span></a>')

# The way to English, and back (founder 2026-12-23, RDM-co-web-english-switch): lang.js shows it where the page is not in English for the visitor
GLOBE = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/></svg>'
def header(ct, cur=None, w=WORDS['en'], attr='data-m', cls=''):
    links = ''.join(f'<a href="{url}"{" aria-current=" + chr(34) + "page" + chr(34) if kind == cur else ""} {attr}="{k}">{esc(w[k])}</a>' for kind, url, k in SECTIONS)
    return f'<header class="bar{cls}">{store(ct, w, attr)}<a class="lang" href="/" hreflang="en" lang="en"{" hidden" if w["menuCards"] == WORDS["en"]["menuCards"] else ""}>{GLOBE}<span>English</span></a><nav aria-label="CoordiGo">{links}</nav><script src="/lang.js"></script></header>'

def footer(w=WORDS['en'], attr='data-m'):
    return (f'<footer class="foot"><span dir="ltr">&copy; 2026 Swiftian Inc.</span><a href="/support/" {attr}="support">{esc(w["support"])}</a>'
            f'<a href="/privacy/" {attr}="privacy">{esc(w["privacy"])}</a></footer>')

CSS = '''.bar{display:flex;align-items:center;flex-wrap:wrap;gap:10px 30px;padding:22px 32px;font-family:Karla,system-ui,-apple-system,"Segoe UI",sans-serif}
.bar nav{display:flex;flex-wrap:wrap;gap:0 26px;margin:0;padding:0}.bar nav a{display:block;padding:10px 0 7px;border-bottom:3px solid transparent;color:inherit;text-decoration:none;font-weight:700;font-size:17px;line-height:1.3}
.bar nav a[aria-current]{border-color:currentColor}
.store{display:inline-flex;align-items:center;gap:12px;background:#fffdf8;color:#1b1917;border-radius:14px;padding:8px 18px;padding-inline-start:8px;font-size:14px;line-height:1.3;text-decoration:none}
.store img{display:block;width:46px;height:46px;border-radius:10px}.store b{display:block;font:400 20px/1.15 "Young Serif",Georgia,serif}
@media(hover:hover){.bar nav a:hover{border-color:currentColor}.store{transition:background-color .15s}.store:hover{background:#efe9da}}
.lang{order:3;margin-inline-start:auto;display:inline-flex;align-items:center;gap:7px;padding:10px 0;color:inherit;font-size:16px;line-height:1.3;text-decoration:none;white-space:nowrap}.lang[hidden]{display:none}.lang svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.6}.lang:hover span{text-decoration:underline;text-underline-offset:4px}
.foot{padding:28px 32px;font:14px/1.5 Karla,system-ui,-apple-system,"Segoe UI",sans-serif;color:#5d564a;display:flex;flex-wrap:wrap;gap:8px 20px;justify-content:center}
.foot a{color:inherit;text-decoration:none;padding:4px 0}.foot a:hover{text-decoration:underline}
@media(max-width:760px){.bar{padding:14px 20px}.bar nav{gap:0 22px}.bar nav a{font-size:16px}.lang{order:0;font-size:15px}.bar:has(>.lang:not([hidden])){display:grid;grid-template-columns:minmax(0,max-content) 1fr;gap:10px 12px}.bar>.store{justify-self:start}.lang:not([hidden])~nav{flex-basis:100%;grid-column:1/-1}}
@media(max-width:389px){.bar nav{gap:0 16px}.bar nav a{font-size:15.5px}}.store span{text-wrap:balance}.store :lang(ko){word-break:keep-all}
'''

def write_menu_js():
    table = {l: {k: w[k] for k in KEYS} for l, w in WORDS.items()}
    with open(os.path.join(ROOT, 'site-menu.js'), 'w') as f:
        f.write('// Made by tools/site_parts.py from tools/home-words.json: the button, the menu and the footer in the visitor\'s language.\n'
                'window.CO_MENU=' + json.dumps(table, ensure_ascii=False, separators=(',', ':')) + ''';
(function () {
  var L = window.CO_LANG.L, w = window.CO_MENU[L];   // /lang.js
  document.querySelectorAll('[data-m]').forEach(function (e) { if (w[e.dataset.m]) { e.textContent = w[e.dataset.m]; e.lang = L; } });
})();
''')
