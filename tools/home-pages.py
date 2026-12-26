#!/usr/bin/env python3
"""The home page: a featured landing (founder 2026-12-23, RDM-co-web-featured-home) - index.html and its 18 language copies.

  python3 tools/home-pages.py          # writes index.html, <lang>/index.html, home-words.js, jewels.js

Large pictures, each with its own message as the title; under each its card to send and its two free downloads; one button, the
CoordiGo icon with the App Store under its name, beside the menu of three (tools/site_parts.py). No puzzles: the puzzle pages
(/turn/, /mystery/) stay unlisted, for links sent from the app. To change the pictures, change FEATURED.

Pictures, titles and messages come from the picture pages (library/<id>/index.html), so run this after tools/library-pages.py.
After JEWELS_AFTER comes a black section with jewels on a gold wire (founder 2026-12-26, RDM-co-web-jewel-section): decoration, no button.
What hangs there: WIDE and SLIM in tools/jewels.js, then tools/jewel-cuts.py.

The other words are in tools/home-words.json. What all pages share is in tools/site_parts.py.
Coordigo scripts/web-landing.py wrote the old home's language copies: do not run it any more, it would overwrite these.
"""
import html, json, os, re, subprocess, sys, tempfile
sys.dont_write_bytecode = True

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import site_parts
ORIGIN = 'https://coordigo.com'
esc = lambda s: html.escape(s, quote=True)

# id, background, ink. The background is the picture's own, so the picture runs into the page.
FEATURED = [
    ('next3-cardinal', '#c9f4ff', '#1b1917'),
    ('genre-great-wave', '#ffc482', '#1b1917'),
    ('genre-sunflower', '#007aff', '#ffffff'),
    ('genre-black-cat', '#ff9300', '#1b1917'),
    ('genre-lighthouse', '#5951dd', '#ffffff'),
    ('genre-lovebirds', '#c9f4ff', '#1b1917'),
]
LAST = 'genre-dragon-eye'
JEWELS, JEWELS_AFTER = 'genre-stained-glass', 'genre-sunflower'   # whose message stands under the jewels; the picture before them
SHEETS = 'next3-hot-cocoa'   # the picture on the two sheets and the hoop
IDS = [f[0] for f in FEATURED] + [LAST, JEWELS, SHEETS]

# language: folder, the picture words' locale, its serif where Young Serif has no letters
LANGS = {'en': ('', 'en-US', ''), 'ar': ('ar', 'ar-SA', 'Noto Naskh Arabic'), 'de': ('de', 'de-DE', ''), 'es': ('es', 'es-ES', ''),
         'fr': ('fr', 'fr-FR', ''), 'hi': ('hi', 'hi', 'Noto Serif Devanagari'), 'id': ('id', 'id', ''), 'it': ('it', 'it', ''),
         'ja': ('ja', 'ja', 'Noto Serif JP'), 'ko': ('ko', 'ko', 'Noto Serif KR'), 'nl': ('nl', 'nl-NL', ''), 'pt-BR': ('pt-br', 'pt-BR', ''),
         'ru': ('ru', 'ru', 'Noto Serif'), 'sv': ('sv', 'sv', ''), 'th': ('th', 'th', 'Noto Serif Thai'), 'tr': ('tr', 'tr', ''),
         'vi': ('vi', 'vi', 'Noto Serif'), 'zh-Hans': ('zh-hans', 'zh-Hans', 'Noto Serif SC'), 'zh-Hant': ('zh-hant', 'zh-Hant', 'Noto Serif TC')}

def picture(i):
    s = open(f'library/{i}/index.html').read()
    w = json.loads(re.search(r'id="picture-words">(.*?)</script>', s, re.S).group(1).replace('<\\/', '</'))
    return html.unescape(re.search(r'data-payload="([^"]*)"', s).group(1)), w
PIC = {i: picture(i) for i in IDS}
with tempfile.NamedTemporaryFile('w', suffix='.js') as f:
    f.write('window.CO_LIBRARY=' + json.dumps([{'id': i, 'theme': '', 'payload': PIC[i][0]} for i in IDS])); f.flush()
    DRAW = {d['id']: d for d in json.loads(subprocess.run(['node', 'tools/library-data.mjs', f.name], capture_output=True, text=True, check=True).stdout)}
assert set(DRAW) == set(IDS), set(IDS) - set(DRAW)

COUNT = sum(1 for n in os.listdir('library') if os.path.exists(f'library/{n}/index.html') and 'id="picture-words"' in open(f'library/{n}/index.html').read())
WORDS = json.load(open('tools/home-words.json'))
plain = lambda s: re.sub('[\U0001F000-\U0001FFFF\u2600-\u27BF\uFE0F\u200D]', '', s).strip()   # a title has no emoji
def words(lang):
    w = {k: v.replace('{n}', str(COUNT)) for k, v in WORDS[lang].items()}
    loc = LANGS[lang][1]
    for i in IDS: w['t:' + i] = PIC[i][1]['t'][loc]
    for i in IDS[:-1]: w['m:' + i] = plain(PIC[i][1]['m'][loc])
    return w
W = {l: words(l) for l in LANGS}

def svg(i, label):
    o = [f'<svg viewBox="0 0 15 15" role="img" aria-label="{esc(label)}" preserveAspectRatio="xMidYMid slice"><rect width="15" height="15" fill="#fff"/>']
    o += ['<path fill="#%02x%02x%02x" fill-rule="evenodd" d="%s"/>' % (*f['color'], f['d']) for f in DRAW[i]['fills']]
    lines = ''.join('M' + 'L'.join(f'{x} {y}' for x, y in s) + ('h0' if len(s) == 1 else '') for s in DRAW[i]['segments'])
    return ''.join(o) + f'<path fill="none" stroke="#1b1917" stroke-width=".13" stroke-linecap="round" stroke-linejoin="round" d="{lines}"/></svg>'

def one(pattern):
    d = os.path.dirname(pattern); got = [n for n in os.listdir(d) if n.endswith(os.path.basename(pattern))]
    assert len(got) == 1, (pattern, got); return f'/{d}/{got[0]}'
SHEET, DRAWING = one(f'library/files/{SHEETS}/-worksheet.webp'), one(f'library/files/{SHEETS}/-coordinate-drawing.webp')
CARDS = json.load(open('tools/card-files.json'))   # each picture as a card (tools/card_pages.py)
CHART = one(f'cross-stitch/files/{SHEETS}/-chart.webp')

CSS = '''*{box-sizing:border-box}html,body{margin:0}html{color-scheme:light;-webkit-text-size-adjust:100%}
body{background:#f7f4ec;color:#1b1917;font-family:Karla,system-ui,-apple-system,"Segoe UI",sans-serif;-webkit-font-smoothing:antialiased;overflow-wrap:break-word}
a{color:inherit;text-decoration:none}a:focus-visible{outline:3px solid #1b1917;outline-offset:3px}
h1,h2,h3{font-family:"Young Serif",var(--serif,Georgia),Georgia,serif;font-weight:400;margin:0;text-wrap:balance}
:lang(ko) h1,:lang(ko) h2,:lang(ko) h3,:lang(ja) h1,:lang(ja) h2,:lang(ja) h3,:lang(zh) h1,:lang(zh) h2,:lang(zh) h3,:lang(ru) h1,:lang(ru) h2,:lang(ru) h3,:lang(vi) h1,:lang(vi) h2,:lang(vi) h3,:lang(ar) h1,:lang(ar) h2,:lang(ar) h3,:lang(hi) h1,:lang(hi) h2,:lang(hi) h3,:lang(th) h1,:lang(th) h2,:lang(th) h3{font-weight:700}
:lang(ko){word-break:keep-all}:lang(ja){word-break:auto-phrase}
.top{position:absolute;z-index:3;top:0;inset-inline:0}
.feat{display:grid;grid-template-columns:1fr 1fr;background:var(--bg);color:var(--ink);min-height:min(50vw,820px)}
.pic{position:relative;overflow:hidden}.pic svg{position:absolute;inset:-1px;width:calc(100% + 2px);height:calc(100% + 2px);display:block}
.flip .pic{order:2}.say{display:flex;align-items:center;justify-content:center;padding:72px 6vw}.in{width:100%;max-width:500px}.first .say{padding-top:120px}
.name{font-size:18px;margin:0 0 16px}.feat h1,.feat h2{font-size:clamp(32px,4vw,58px);line-height:1.12}
:lang(ko) .feat h1,:lang(ko) .feat h2,:lang(ja) .feat h1,:lang(ja) .feat h2,:lang(zh) .feat h1,:lang(zh) .feat h2,:lang(ar) .feat h1,:lang(ar) .feat h2,:lang(hi) .feat h1,:lang(hi) .feat h2,:lang(th) .feat h1,:lang(th) .feat h2,:lang(vi) .feat h1,:lang(vi) .feat h2,:lang(ru) .feat h1,:lang(ru) .feat h2{font-size:clamp(29px,3.5vw,50px);line-height:1.35}
.get{display:flex;gap:14px;margin:40px 0 0;flex-wrap:wrap}.get a{display:flex;align-items:center;gap:13px;background:#fffdf8;color:#1b1917;border-radius:12px;padding:9px;padding-inline-end:20px;font-size:14.5px;line-height:1.35}
.get img{display:block;flex:none;width:52px;height:52px;object-fit:cover;border-radius:5px;border:1px solid #1b191722}.get b{display:block;font-size:16.5px}.get .send img{width:39px;border-radius:4px}.get+.get{margin-top:14px}
.two{padding:120px 32px 130px;max-width:1240px;margin:auto}.big{font-size:clamp(34px,4.6vw,64px);line-height:1.12;text-align:center}
.lead{text-align:center;font-size:20px;line-height:1.5;color:#5d564a;margin:20px auto 0;max-width:34em;text-wrap:balance}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:64px;margin-top:76px}.pair>a{display:block;min-width:0}.obj{position:relative;aspect-ratio:1.1}
.obj img{position:absolute;width:56%;height:auto;border-radius:4px;background:#fff;box-shadow:0 2px 4px #1b191718,0 18px 40px #1b19172b}
.obj img:first-child{left:6%;top:0;transform:rotate(-4deg)}.obj img:last-child{right:6%;top:12%;transform:rotate(3deg)}.obj .hoop{width:54%;border-radius:14px}.obj img.hoop:last-child{top:30%}
.pair h3{font-size:34px;line-height:1.25;margin:52px 0 8px}.pair p{font-size:18px;line-height:1.5;color:#5d564a;margin:0;max-width:26em}
.go{display:inline-block;margin-top:20px;border:1.5px solid #1b1917;border-radius:12px;padding:11px 20px;font-weight:700;font-size:16.5px}
@media(hover:hover){.go,.get a{transition:background-color .15s,color .15s}.pair>a:hover .go{background:#1b1917;color:#fffdf8}.get a:hover{background:#efe9da}}
.end{position:relative;height:min(62vw,760px);min-height:520px;overflow:hidden;color:#fff}.eye svg{position:absolute;inset:0;width:100%;height:100%}
.end:after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,#0c140eee 0,#0c140ebb 42%,#0c140e00 78%)}[dir=rtl] .end:after{transform:scaleX(-1)}
.over{position:absolute;z-index:2;inset-inline-start:6vw;bottom:9%;max-width:min(440px,36vw)}.over h2{font-size:clamp(28px,3.5vw,50px);line-height:1.18;margin-bottom:34px}
@media(max-width:760px){.feat{grid-template-columns:1fr;min-height:0}.flip .pic{order:0}.pic{aspect-ratio:1}
.say,.first .say{padding:36px 22px 52px;justify-content:flex-start}.name{margin-bottom:10px}.get{margin-top:28px}.get a{width:100%}
.two{padding:76px 22px 84px}.pair{grid-template-columns:1fr;gap:72px;margin-top:52px}.pair h3{margin-top:40px}
.end{height:640px}.eye svg{height:62%}.end:after,[dir=rtl] .end:after{transform:none;background:linear-gradient(#0c140e00 25%,#0c140e 60%)}.over{inset-inline:22px;bottom:44px;max-width:none}}
@media(max-width:1200px){.top{position:static;background:#c9f4ff}.first .say{padding-top:72px}}@media(max-width:760px){.first .say{padding-top:36px}}
@media(max-width:360px){.big{font-size:30px}.feat h2,.feat h1{font-size:28px}}
.jewels{position:relative;background:#09080c;color:#f6eed8;overflow:hidden}.jewels canvas{display:block;width:100%;height:clamp(446px,46vw,740px)}
.jewels h2{font-size:clamp(30px,3.7vw,54px);line-height:1.15;text-align:center;max-width:16em;margin:0 auto;padding:clamp(20px,3vw,44px) 24px clamp(76px,9vw,132px)}
''' + site_parts.CSS

def page(lang):
    w, (folder, _, serif) = W[lang], LANGS[lang]
    url = f'{ORIGIN}/{folder}/' if folder else ORIGIN + '/'
    t = lambda k: f' data-w="{k}">{esc(w[k])}'
    def store(ct): return site_parts.store(ct, w, 'data-w')
    def get(i): return (f'<div class="get"><a class="send" href="/cards/{i}/"><img src="{CARDS[i]}" width="39" height="52" loading="lazy" alt=""><span><b{t("asCard")}</b><span{t("cardSub")}</span></span></a></div>'
                        f'<div class="get"><a href="/library/{i}/"><img src="/library/img/{i}.png" width="52" height="52" loading="lazy" alt=""><span><b{t("cd")}</b><span{t("pdf")}</span></span></a>'
                        f'<a href="/cross-stitch/{i}/"><img src="/cross-stitch/img/{i}.jpg" width="52" height="52" loading="lazy" alt=""><span><b{t("cs")}</b><span{t("pdf")}</span></span></a></div>')
    def feat(k):
        i, bg, ink = FEATURED[k]; h = 'h2' if k else 'h1'; cls = 'feat flip first' if k == 0 else 'feat' if k % 2 else 'feat flip'
        return (f'<section class="{cls}" style="--bg:{bg};--ink:{ink}">\n<div class="pic">{svg(i, w["t:" + i])}</div>\n'
                f'<div class="say"><div class="in"><p class="name"{t("t:" + i)}</p><{h}{t("m:" + i)}</{h}>\n{get(i)}</div></div></section>\n')
    alt = lambda k: esc(f'{w["t:" + SHEETS]}: {w[k]}, CoordiGo')
    sheet = lambda src, a, cls='', wh='width="979" height="1267"': f'<img{cls} src="{src}" {wh} loading="lazy" alt="{a}">'
    two = (f'<section class="two"><h2 class="big"{t("free")}</h2><p class="lead"{t("lead")}</p>\n<div class="pair">'
           f'<a href="/library/"><div class="obj">{sheet(SHEET, "")}{sheet(DRAWING, alt("cd"), "", 'width="1200" height="1600"')}</div>'
           f'<h3{t("draw")}</h3><p{t("drawSub")}</p><span class="go"{t("drawGo")}</span></a>\n'
           f'<a href="/cross-stitch/"><div class="obj">{sheet(CHART, "")}' + sheet(f'/cross-stitch/img/{SHEETS}.jpg', alt('cs'), ' class="hoop"', 'width="600" height="648"') +
           f'</div><h3{t("stitch")}</h3><p{t("stitchSub")}</p><span class="go"{t("stitchGo")}</span></a></div></section>\n')
    end = (f'<section class="end"><div class="eye">{svg(LAST, w["t:" + LAST])}</div><div class="over"><h2{t("m:" + LAST)}</h2>{store("web-co-home-get")}</div></section>\n')
    jewels = f'<section class="jewels"><canvas aria-hidden="true"></canvas><h2{t("m:" + JEWELS)}</h2></section>\n'
    links = [f'<link rel="alternate" hreflang="{l}" href="{ORIGIN}/{LANGS[l][0] + "/" if LANGS[l][0] else ""}">' for l in LANGS] + [f'<link rel="alternate" hreflang="x-default" href="{ORIGIN}/">']
    ld = json.dumps({'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebSite', '@id': ORIGIN + '/#site', 'name': 'CoordiGo', 'alternateName': 'CoordiGo: Mystery Pictures', 'url': ORIGIN + '/', 'publisher': {'@id': 'https://swiftian.com/#org'}},
        {'@type': 'SoftwareApplication', 'name': 'CoordiGo', 'alternateName': 'CoordiGo: Mystery Pictures', 'url': ORIGIN + '/', 'image': ORIGIN + '/apple-touch-icon.png', 'operatingSystem': 'iOS, iPadOS, macOS, watchOS',
         'applicationCategory': 'GameApplication', 'description': 'A picture stays a secret until someone connects the dots. Solve a 16 × 16 mystery picture, then draw your own and send it to a friend as a code.', 'author': {'@id': 'https://swiftian.com/#org'}},
        {'@type': 'Organization', '@id': 'https://swiftian.com/#org', 'name': 'Swiftian Inc.', 'url': 'https://swiftian.com/', 'logo': 'https://swiftian.com/apple-touch-icon.png',
         'sameAs': ['https://pythoneer.io/', 'https://spriteer.com/', 'https://iflipbook.com/', 'https://coordigo.com/']}]}, ensure_ascii=False)
    title, fonts = esc('CoordiGo · ' + w['title']), 'https://fonts.googleapis.com/css2?family=Young+Serif&family=Karla:wght@400;700&display=swap'
    own = f'<link href="https://fonts.googleapis.com/css2?family={serif.replace(" ", "+")}:wght@700&display=swap" rel="stylesheet">\n' if serif else ''
    root = f' style="--serif:\'{serif}\'"' if serif else ''
    swap = '''<script src="/home-words.js"></script>
<script>
(function () {   // the visitor's own language on the English address; /ko/, /ja/ ... are the same page for search
  var H = window.CO_HOME, L = 'en';
  (navigator.languages || [navigator.language || 'en']).some(function (raw) {
    var l = raw.toLowerCase(), p = l.split('-')[0];
    p = p === 'zh' ? (/hant|tw|hk|mo/.test(l) ? 'zh-Hant' : 'zh-Hans') : p === 'pt' ? 'pt-BR' : p;
    if (p === 'en' || H[p]) { L = p; return true; }
  });
  if (L === 'en') return;
  var root = document.documentElement, w = H[L], f = w.serif;
  root.lang = L; if (L === 'ar') root.dir = 'rtl';
  if (f) {
    root.style.setProperty('--serif', "'" + f + "'");
    var k = document.createElement('link'); k.rel = 'stylesheet';
    k.href = 'https://fonts.googleapis.com/css2?family=' + f.replace(/ /g, '+') + ':wght@700&display=swap'; document.head.appendChild(k);
  }
  document.querySelectorAll('[data-w]').forEach(function (e) { if (w[e.dataset.w]) e.textContent = w[e.dataset.w]; });
})();
</script>
''' if not folder else ''
    return f'''<!doctype html>
<html lang="{lang}"{' dir="rtl"' if lang == 'ar' else ''}{root}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="p:domain_verify" content="bcf3668df62d22017fbe4dd0caf4bc02">
<title>{title}</title>
<meta name="description" content="{esc(w['desc'])}">
<meta name="theme-color" content="{FEATURED[0][1]}">
<link rel="canonical" href="{url}">
<script type="application/ld+json">{ld}</script>
<meta property="og:type" content="website">
<meta property="og:site_name" content="CoordiGo">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{esc(w['desc'])}">
<meta property="og:image" content="{ORIGIN}/og-home.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="apple-itunes-app" content="app-id=1486330879">
{chr(10).join(links)}
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png?v=20261103">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png?v=20261103">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png?v=20261103">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=20261103">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{fonts}" rel="stylesheet">
{own}<style>{CSS}</style>
</head>
<body>
<!-- made by tools/home-pages.py -->
{site_parts.header('web-co-home', None, w, 'data-w', ' top')}
<main>
{feat(0)}{two}{''.join(feat(k) + (jewels if FEATURED[k][0] == JEWELS_AFTER else '') for k in range(1, len(FEATURED)))}{end}</main>
{site_parts.footer(w, 'data-w')}
{swap}<script src="/jewels.js"></script>
<script src="/store.js"></script>
<script>if (!/[?&]store=preview/.test(location.search) && window.CO_STORE !== true) document.querySelectorAll('[data-apple]').forEach(function (e) {{ e.hidden = true; e.style.display = 'none'; }});</script>
<script type="module" src="/trace/track.js"></script>
<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "644eea6fa19b4175b7160496dfbd77a8"}}'></script>
</body>
</html>
'''

for l, (folder, _, serif) in LANGS.items():
    os.makedirs(folder or '.', exist_ok=True)
    open(os.path.join(folder, 'index.html'), 'w').write(page(l))
open('jewels.js', 'w').write('// The jewels on the home page (tools/home-pages.py from tools/jewels.js and tools/jewels.json)\nwindow.CO_JEWELS = ' + open('tools/jewels.json').read() + ';\n' + open('tools/jewels.js').read())
js = {l: {**{k: v for k, v in w.items() if k not in ('title', 'desc', 't:' + SHEETS, 't:' + JEWELS)}, **({'serif': LANGS[l][2]} if LANGS[l][2] else {})} for l, w in W.items() if l != 'en'}
open('home-words.js', 'w').write('// The home page in the visitor\'s language (tools/home-pages.py)\nwindow.CO_HOME = ' + json.dumps(js, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(f'home: {len(LANGS)} languages, {COUNT} pictures, index.html {os.path.getsize("index.html") // 1024} KB')
