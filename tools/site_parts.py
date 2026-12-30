"""What every page of coordigo.com shares: the CoordiGo button, the menu of three (Cards first: RDM-co-web-cards) and the footer (founder 2026-12-23,
RDM-co-web-clean-site: the pages and nothing else - no Swiftian bar, no tabs, no App Store bar at the bottom, no puzzles).

Used by tools/home-pages.py, tools/library-pages.py and tools/plain-pages.py. The words are in tools/home-words.json; an
element with data-m="<key>" is put in the visitor's language by /site-menu.js, which write_menu_js() makes from that file.
"""
import html, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORE = 'https://apps.apple.com/app/id1486330879?ct='
WORDS = json.load(open(os.path.join(ROOT, 'tools/home-words.json')))
KEYS = ('menuCards', 'asCard', 'menuDraw', 'cd', 'cs', 'store', 'support', 'privacy', 'movies')
SECTIONS = (('cards', '/cards/', 'menuCards'), ('library', '/library/', 'menuDraw'), ('stitch', '/cross-stitch/', 'cs'))
FONTS = 'https://fonts.googleapis.com/css2?family=Young+Serif&family=Karla:wght@400;700&display=swap'
esc = lambda s: html.escape(s, quote=True)
# Who made an image and how it may be used, for every ImageObject. Google asks for license and acquireLicensePage
# (Search Console, 2026-12-30); both are the "Using the pictures" section of /support/.
LICENSE = 'https://coordigo.com/support/#pictures'
IMAGE_RIGHTS = {'creditText': 'CoordiGo', 'creator': {'@id': 'https://swiftian.com/#org'}, 'copyrightNotice': '© Swiftian Inc. · free to print and share',
                'license': LICENSE, 'acquireLicensePage': LICENSE}

def store(ct, w, attr='data-m'):
    return (f'<a class="store" data-apple data-store="{ct}" href="{STORE}{ct}"><img src="/art/icon-512.png" width="46" height="46" alt="">'
            f'<span><b>CoordiGo</b><span {attr}="store">{esc(w["store"])}</span></span></a>')

def header(ct, cur=None, w=WORDS['en'], attr='data-m', cls=''):
    links = ''.join(f'<a href="{url}"{" aria-current=" + chr(34) + "page" + chr(34) if kind == cur else ""} {attr}="{k}">{esc(w[k])}</a>' for kind, url, k in SECTIONS)
    return f'<header class="bar{cls}">{store(ct, w, attr)}<nav aria-label="CoordiGo">{links}</nav></header>'

def partner(w=WORDS['en'], attr='data-m'):
    """The way to the one other site: iFlipbook, whose own banner leads here (founder 2026-12-26, RDM-web-two-pairs-and-ga-home).
    Its picture is the film Summer Love; "movies" is the h1 of iflipbook.com in each language."""
    return (f'<a class="partner" href="https://iflipbook.com/"><span class="film"><img src="/art/iflipbook.webp" width="300" height="300" loading="lazy" alt=""></span>'
            f'<span><b>iFlipbook</b><span {attr}="movies">{esc(w["movies"])}</span></span></a>')

def footer(w=WORDS['en'], attr='data-m', banner=True):
    return ((partner(w, attr) + '\n' if banner else '') + f'<footer class="foot"><span dir="ltr">&copy; 2026 Swiftian Inc.</span><a href="/support/" {attr}="support">{esc(w["support"])}</a>'
            f'<a href="/privacy/" {attr}="privacy">{esc(w["privacy"])}</a></footer>')

CSS = '''.bar{display:flex;align-items:center;flex-wrap:wrap;gap:10px 30px;padding:22px 32px;font-family:Karla,system-ui,-apple-system,"Segoe UI",sans-serif}
.bar nav{display:flex;flex-wrap:wrap;gap:0 26px;margin:0;padding:0}.bar nav a{display:block;padding:10px 0 7px;border-bottom:3px solid transparent;color:inherit;text-decoration:none;font-weight:700;font-size:17px;line-height:1.3}
.bar nav a[aria-current]{border-color:currentColor}
.store{display:inline-flex;align-items:center;gap:12px;background:#fffdf8;color:#1b1917;border-radius:14px;padding:8px 18px;padding-inline-start:8px;font-size:14px;line-height:1.3;text-decoration:none}
.store img{display:block;width:46px;height:46px;border-radius:10px}.store b{display:block;font:400 20px/1.15 "Young Serif",Georgia,serif}
@media(hover:hover){.bar nav a:hover{border-color:currentColor}.store{transition:background-color .15s}.store:hover{background:#efe9da}.partner:hover .film{transform:rotate(0) scale(1.04)}}
.partner{display:flex;align-items:center;justify-content:center;gap:clamp(22px,5vw,72px);padding:clamp(36px,5vw,68px) 24px;background:#ffeb99;color:#14141a;text-decoration:none;font:700 clamp(17px,1.7vw,23px)/1.35 Karla,system-ui,-apple-system,"Segoe UI",sans-serif}
.partner b{display:block;font:400 clamp(34px,5.4vw,76px)/1.1 "Young Serif",Georgia,serif}.partner .film{flex:none;width:clamp(116px,19vw,250px);border:3px solid #14141a;border-radius:18px;overflow:hidden;transform:rotate(-4deg);transition:transform .2s}.partner img{display:block;width:100%;height:auto}
.partner:focus-visible{outline:3px solid #14141a;outline-offset:-8px}
.foot{padding:28px 32px;font:14px/1.5 Karla,system-ui,-apple-system,"Segoe UI",sans-serif;color:#5d564a;display:flex;flex-wrap:wrap;gap:8px 20px;justify-content:center}
.foot a{color:inherit;text-decoration:none;padding:4px 0}.foot a:hover{text-decoration:underline}
@media(max-width:760px){.bar{padding:14px 20px}.bar nav{gap:0 22px}.bar nav a{font-size:16px}}
'''

def write_menu_js():
    table = {l: {k: w[k] for k in KEYS} for l, w in WORDS.items()}
    with open(os.path.join(ROOT, 'site-menu.js'), 'w') as f:
        f.write('// Made by tools/site_parts.py from tools/home-words.json: the button, the menu and the footer in the visitor\'s language.\n'
                'window.CO_MENU=' + json.dumps(table, ensure_ascii=False, separators=(',', ':')) + ''';
(function () {
  var L = 'en';
  (navigator.languages || [navigator.language || 'en']).some(function (raw) {
    var l = raw.toLowerCase(), p = l.split('-')[0];
    p = p === 'zh' ? (/hant|tw|hk|mo/.test(l) ? 'zh-Hant' : 'zh-Hans') : p === 'pt' ? 'pt-BR' : p;
    if (window.CO_MENU[p]) { L = p; return true; }
  });
  var w = window.CO_MENU[L];
  document.querySelectorAll('[data-m]').forEach(function (e) { if (w[e.dataset.m]) { e.textContent = w[e.dataset.m]; e.lang = L; } });
})();
''')
