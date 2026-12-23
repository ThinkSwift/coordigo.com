#!/usr/bin/env python3
"""The Library as plain pages, every picture open (founder 2026-11-04, RDM-co-site-open-library): the finished pictures as
image files Google can find, a grid of them in pages (newest number first), and one page per picture with its worksheet
(settings, PDF), its PNG and solving it here.

  node tools/library-data.mjs [library.js] > co-lib.json && python3 tools/library-pages.py co-lib.json [Coordigo library.json] [faces.json]
(tools/library-sync.sh runs the whole chain from a Coordigo ref.) The theme pages (/library/christmas/ ...) come from tools/themes.py.

The app's whole Library (242 in Coordigo 6.2) comes from Coordigo scripts/web-library.py <dir> → <dir>/library.js.

Writes library/img/<id>.png, library/index.html (+ library/<n>/ for later pages), library/<id>/index.html and the image
sitemap entries in sitemap.xml. The head, the shared app menu, tabs, footer and the App Store bar come from tools/page-shell.txt, so the
pages look like the rest of the site. Re-run whenever library.js changes (Coordigo scripts/web-library.py).
"""
import base64, html, io, json, os, re, sys
from PIL import Image, ImageChops, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGIN = 'https://coordigo.com'
PER = 24
data = json.load(open(sys.argv[1]))
# each picture's rarity, from the app's index (Coordigo Sources/Resources/Mystery/library.json), shown as the app does
TIER = {e['id']: e['tier'] for e in json.load(open(sys.argv[2]))} if len(sys.argv) > 2 else {}
# the answer's colours as the app fills them (tools/worksheet-ref.py faces), carried by each picture's page
FACES = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}
# each picture's own message and title in the app's 22 languages (Coordigo Sources/Resources/Mystery/messages.json), and
# the titles the app translates in its catalog (Localizable.xcstrings): the answer page prints them in the worksheet's language
OWN = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
# the answer page's description under each message, in the app's 22 locales, from the one source the app imports too:
# Coordigo rules/coord-16-v0 Docs/library-descriptions.json ({"pictures": [{"id", "descriptions": {locale: text}}]}),
# given as the sixth argument (tools/library-sync.sh passes it); without it, whatever the app's messages.json carries as d
# (founder 2026-11-07, RDM-co-library-descriptions-one-source: one source, never a copy per place)
if len(sys.argv) > 6:
    for e in json.load(open(sys.argv[6]))['pictures']:
        if e.get('descriptions'): OWN.setdefault(e['id'], {})['d'] = e['descriptions']
# each picture's title in the 22 locales, from the same source as the messages (Coordigo rules/coord-16-v0
# Docs/library-messages.json, pictures[].titles; tools/library-sync.sh passes it as the seventh argument). It wins over
# the app catalog's few translated titles below.
RULE_TITLES = {}
if len(sys.argv) > 7:
    GRADE_TO_APP = {'library-game-ufo': 'game-ufo', 'library-game-penguin': 'game-penguin', 'founder-duck': 'duck'}
    for e in json.load(open(sys.argv[7]))['pictures']:
        if isinstance(e.get('titles'), dict): RULE_TITLES[GRADE_TO_APP.get(e['id'], e['id'])] = e['titles']
if len(sys.argv) > 5:
    cat = json.load(open(sys.argv[5]))['strings']
    for e in json.load(open(sys.argv[2])):
        tr = {l: u['stringUnit']['value'] for l, u in cat.get(e['title'], {}).get('localizations', {}).items() if u.get('stringUnit', {}).get('value')}
        if tr: OWN.setdefault(e['id'], {}).setdefault('t', {}); OWN[e['id']]['t'] = {**tr, **(OWN[e['id']].get('t') or {})}
for k, t in RULE_TITLES.items(): OWN.setdefault(k, {})['t'] = {**(OWN.get(k, {}).get('t') or {}), **t}
def message(d, loc='en-US'): return ((OWN.get(d['id']) or {}).get('m') or {}).get(loc) or d['message']
STR = json.loads(re.search(r'MYSTERY_STRINGS\s*=\s*(\{.*\})', open(os.path.join(ROOT, 'mystery/strings.js')).read(), re.S).group(1))['en']
esc = lambda s: html.escape(s, quote=True)
# the cross stitch pattern rides along only where its renderer is (founder: public after M1-M3 and a look at the patterns)
STITCH = os.path.exists(os.path.join(ROOT, 'library', 'stitch.js'))
LANGS = ['en', 'ar', 'de', 'es', 'fr', 'hi', 'id', 'it', 'ja', 'ko', 'nl', 'pt-BR', 'ru', 'sv', 'th', 'tr', 'vi', 'zh-Hans', 'zh-Hant']

home = open(os.path.join(ROOT, 'tools/page-shell.txt')).read()   # the shared parts (the home itself: tools/home-pages.py)
HEAD = home[:home.index('</style>')]
# what the shell's head carries after its style (the shared app menu's stylesheet and script), and the menu itself
# (swiftian.com tools/app_menu.py, between its markers; founder 2026-11-08, RDM-web-app-menu-all-sites)
HEAD_TAIL = home[home.index('</style>') + len('</style>'):home.index('</head>')]
MENU = (re.search(r'<!-- app-menu -->.*?<!-- /app-menu -->', home) or [''])[0]
NAV = re.search(r'<nav class="tabs-bar".*?</nav>', home, re.S).group(0)
FOOT = re.search(r'  <!-- site-footer -->.*?<!-- /site-footer -->', home, re.S).group(0)   # shared footer (swiftian.com tools/app_menu.py)
BAR = re.search(r'<div class="appbar".*?</a></div>', home).group(0).replace('web-co-home', 'web-co-library')

solve = [d for d in data if d['theme'] != 'messages']
messages = [d for d in data if d['theme'] == 'messages']
# the app's number when the Library carries one (6.2: #1 … #242), else the order of the site's list
number = {d['id']: d.get('number') or i + 1 for i, d in enumerate(solve)}
newest = sorted(solve, key=lambda d: -number[d['id']])
KIND = {'animals': 'Animals', 'objects': 'Things', 'food-drink': 'Food & drink', 'celebration': 'Celebrations', 'fantasy-scifi': 'Fantasy & sci-fi',
        'places': 'Places', 'fashion': 'Fashion', 'plants-nature': 'Plants & nature', 'tech-games': 'Tech & games', 'vehicles': 'Vehicles',
        'arms-battle': 'Arms & armour', 'sky-space': 'Sky & space', 'art-pattern': 'Art & patterns'}
pages = max(1, -(-len(newest) // PER))
# the two sections' hubs: a dozen to a page, room around each (founder 2026-11-08: too many at once tired the eye)
# worksheets sit closer than patterns (founder 2026-11-08): 6 across on a computer and 3 on a phone, patterns 4 and 2
HUB_PER = {'library': 18, 'stitch': 12}
hub_count = lambda kind: max(1, -(-len(newest) // HUB_PER[kind]))

def badge(d):
    t = TIER.get(d['id']); return f'<span class="tier {t.lower()}">{t}</span>' if t else ''
def title(d): return (f"#{number[d['id']]} " if d['id'] in number else '') + d['title']
def points(d): return sum(len(s) for s in d['segments'])
def length(d):
    n = points(d); return STR['quick' if n < 40 else 'medium' if n < 90 else 'long']
def alt(d):
    what = d['title'] + (f" — “{d['message']}”" if d['message'] else '')
    return f"{what}: a CoordiGo mystery picture, drawn by joining points on a 16 × 16 grid"
def file_stem(d): return 'coordigo' + (f"-{number[d['id']]}" if d['id'] in number else '') + '-' + d['id']
# Each printable's two pages as images, so search sees them (founder 2026-11-08; English, Letter, as a page opens). No PDF files:
# the sheets' words are drawn as print-resolution images, ~0.7-1.3 MB a PDF, too heavy to keep here. Made by tools/page-files.py from the built pages (it reads tools/page-files.json, written below) and kept between runs.
def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
def files_of(kind, d):
    s = slug(d['title']) or d['id']
    if kind == 'library':
        b = f'/library/files/{d["id"]}/'
        return {'img': [b + f'{s}-mystery-picture-worksheet.webp', b + f'{s}-mystery-picture-answer.webp', b + f'{s}-coordinate-drawing.webp']}   # the last: the sheet solved (founder 2026-12-23, RDM-co-web-coordinate-drawing)
    b = f'/cross-stitch/files/{d["id"]}/'
    return {'img': [b + f'{s}-cross-stitch-pattern.webp', b + f'{s}-cross-stitch-chart.webp']}
def have(u): return os.path.exists(os.path.join(ROOT, u.strip('/')))
def files_have(kind, d):
    f = files_of(kind, d); return f if all(have(u) for u in f['img']) else None

# MARK: Themes (tools/themes.py; founder 2026-12-22, RDM-co-web-theme-pages) - what people type is a theme, not a number
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from themes import THEMES
BY_ID = {d['id']: d for d in newest}
OF = {}   # each picture's own theme: the first that lists it, the seasons last
SEASONS = ('winter', 'easter-spring', 'summer', 'fall')   # a robin is a bird before it is spring
for th in sorted(THEMES, key=lambda th: th['slug'] in SEASONS):
    th['pics'] = [BY_ID.get(i) or sys.exit(f'themes.py: {th["slug"]} names an unknown picture {i}') for i in th['ids'].split()]
    if th['slug'] in BY_ID or th['slug'] in ('img', 'files', 'stitch') or th['slug'].isdigit(): sys.exit(f'themes.py: the address {th["slug"]} is taken')
    for d in th['pics']: OF.setdefault(d['id'], th)
if set(BY_ID) - set(OF): sys.exit(f'themes.py: no theme for {sorted(set(BY_ID) - set(OF))}')
def theme_label(th): return th.get('label') or th['name']
def theme_word(th): return ' '.join(w if i == 0 or w in ('Day', 'Year') else w.lower() for i, w in enumerate(th['name'].split()))   # in a sentence-case heading
PROPER = {'christmas', 'valentines-day', 'halloween', 'thanksgiving', 'new-year', 'easter-spring'}
def theme_in(th): return theme_word(th) if th['slug'] in PROPER else theme_word(th).lower()   # inside a sentence
WHAT = {'library': 'coordinate drawing worksheets', 'stitch': 'cross stitch patterns'}

# MARK: The pictures as PNGs — the fills at their raster cells, the lines drawn smooth at 3x and filtered down.
def render(d, size=600, pad=30):
    S = 3; W = size * S
    im = Image.new('RGB', (W, W), (255, 253, 248))
    side = (size - 2 * pad) * S; ox = oy = pad * S; u = side / 15
    # each face filled even-odd (its rings XORed: a hole stays open), in the engine's order (tools/library-data.mjs fills)
    for f in d.get('fills') or []:
        mask = Image.new('1', (W, W), 0)
        for ring in re.findall(r'M([^MZ]+)Z', f['d']):
            nums = [float(v) for v in re.findall(r'-?[\d.]+', ring)]
            pts = [(ox + nums[i] * u, oy + nums[i + 1] * u) for i in range(0, len(nums) - 1, 2)]
            one = Image.new('1', (W, W), 0); ImageDraw.Draw(one).polygon(pts, fill=1)
            mask = ImageChops.logical_xor(mask, one)
        im.paste(Image.new('RGB', (W, W), tuple(f['color'])), (0, 0), mask)
    dr = ImageDraw.Draw(im)
    lw = max(2, int(0.2 * u)); r = lw / 2
    for seg in d['segments']:
        pts = [(ox + x * u, oy + y * u) for x, y in seg]
        if len(pts) == 1:
            x, y = pts[0]; dr.ellipse((x - lw * 0.9, y - lw * 0.9, x + lw * 0.9, y + lw * 0.9), fill=(27, 25, 23)); continue
        dr.line(pts, fill=(27, 25, 23), width=lw)
        for x, y in pts: dr.ellipse((x - r, y - r, x + r, y + r), fill=(27, 25, 23))
    return im.resize((size, size), Image.LANCZOS)

import shutil
for name in os.listdir(os.path.join(ROOT, 'library')):
    # kept: the worksheet's own files and the cross stitch pattern's (library/stitch*: coordigo-engine export_web.py, stitch.js)
    if name not in ('worksheet.js', 'worksheet-words.js', 'worksheet-site-words.js', 'printmark.png', 'stitch.js', 'stitch-words.js', 'stitch-draw.js', 'stitch', 'files'):
        q = os.path.join(ROOT, 'library', name); shutil.rmtree(q) if os.path.isdir(q) else os.remove(q)
os.makedirs(os.path.join(ROOT, 'library/img'), exist_ok=True)
for d in data:
    render(d).save(os.path.join(ROOT, 'library/img', d['id'] + '.png'), optimize=True)

# MARK: Pages
CSS = '''
  /* the Library, open (founder 2026-11-04): pictures as images, a page per picture with its worksheet */
  .tile{display:block;text-decoration:none;color:inherit}
  .tile .face img{position:absolute;inset:0;width:100%;height:100%;display:block}
  /* rarity as in the app (Coordigo Theme.swift): the frame in its colour, a chip with its name */
  .tier{display:inline-block;font:600 11.5px/1 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;padding:3px 7px;border-radius:999px;margin-right:6px;vertical-align:1px;
    background:#efebe4;color:#3d3a37}
  .tier.rare{background:#d6e8ff;color:#00468f} .tier.epic{background:#e2e0fa;color:#2f2a8f} .tier.legendary{background:#ffe2bd;color:#6b3a00}
  .tile.rare .face, .pic-grid figure.rare{border:2px solid #007aff} .tile.epic .face, .pic-grid figure.epic{border:2px solid #5952de}
  .tile.legendary .face, .pic-grid figure.legendary{border:3px solid #ff9400}
  .pager{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:22px 0 0}
  .pager a{min-width:44px;height:44px;display:grid;place-items:center;border-radius:12px;border:1px solid var(--line);background:var(--mat);color:var(--ink);
    text-decoration:none;font:600 15px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
  .pager a[aria-current]{border-color:var(--ink);background:var(--ink);color:var(--paper)}
  /* hubs: a dozen pictures to a page, at most four across, wide gaps, the name alone under each */
  .hub{padding:52px 0 8px}
  .hub h1{font-weight:400;font-size:clamp(30px,4.2vw,42px);line-height:1.15;margin:0 0 14px}
  .hub .sub{max-width:32em;font-size:17px;line-height:1.65;margin:0 0 52px}
  .hub .grid{grid-template-columns:repeat(4,minmax(0,1fr));gap:56px 44px}
  .hub .tile .face{border-radius:20px;border:0;box-shadow:0 1px 2px rgba(0,0,0,.18),0 10px 30px rgba(0,0,0,.18)}
  .hub .tile .face img{object-fit:contain}
  .hub .tile .t{font:400 18px/1.3 "Young Serif",Georgia,serif;text-align:center;margin:16px 4px 0}
  .hub .tile:hover .face{transform:translateY(-2px);transition:transform .2s}
  .hub .walk{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:16px;margin:64px 0 0;font:15px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:var(--muted)}
  .hub .walk a{color:var(--ink);text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:10px 18px}
  .hub .walk > :last-child{justify-self:end} .hub .walk > :first-child{justify-self:start}
  @media (max-width:900px){ .hub .grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:44px 28px} }
  @media (max-width:760px){ .hub{padding:32px 0 4px} .hub .sub{margin-bottom:36px} .hub .grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:36px 20px} .hub .tile .t{font-size:16px;margin-top:12px} .hub .walk{margin-top:44px} }
  .hub.dense .grid{grid-template-columns:repeat(6,minmax(0,1fr));gap:40px 26px}
  .hub.dense .tile .face{border-radius:14px;box-shadow:0 1px 2px rgba(0,0,0,.16),0 6px 18px rgba(0,0,0,.14)}
  .hub.dense .tile .t{font-size:15px;margin-top:11px}
  @media (max-width:900px){ .hub.dense .grid{grid-template-columns:repeat(4,minmax(0,1fr))} }
  @media (max-width:760px){ .hub.dense .grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:26px 12px} .hub.dense .tile .face{border-radius:10px} .hub.dense .tile .t{font-size:12.5px;margin-top:8px} }
  .crumb{font:13px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:var(--muted);margin:22px 0 0}
  .crumb a{color:inherit}
  .pic-page h1{margin:6px 0 4px}
  .pic-page .count{color:var(--muted);margin:0}
  .pic-page .words{font-style:italic;margin:8px 0 0}
  .pic-grid{display:grid;grid-template-columns:minmax(0,260px) minmax(0,560px);gap:28px;align-items:start;margin:18px 0 0}   /* the picture about half the width it had (founder 2026-11-08) */
  .pic-grid figure{margin:0;background:var(--mat);border:1px solid var(--hair);border-radius:16px;box-shadow:var(--shadow);overflow:hidden}
  .pic-grid figure img{display:block;width:100%;height:auto}
  .menu{background:var(--mat);border:1px solid var(--hair);border-radius:16px;box-shadow:var(--shadow);padding:18px}
  .menu h2{font-size:19px;margin:0 0 10px}
  .menu fieldset{border:0;padding:0;margin:0 0 12px;display:grid;gap:8px;font:15px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
  .menu legend{font-weight:600;margin-bottom:4px}
  .menu label{display:flex;gap:8px;align-items:center}
  .seg{display:inline-flex;border:1px solid var(--line);border-radius:999px;overflow:hidden;width:max-content}
  .seg label{padding:6px 14px;cursor:pointer}
  .seg input{position:absolute;opacity:0;pointer-events:none}
  .menu select{font:15px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;padding:6px 10px;border-radius:10px;border:1px solid var(--line);background:var(--paper);color:var(--ink);width:max-content}
  .seg label:has(input:checked){background:var(--ink);color:var(--paper)}
  .menu-head{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:0 0 10px}
  .menu-head h2{margin:0}
  .seg.kind{margin:0 0 14px;font:15px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
  .seg.kind[hidden],#wsOnly[hidden]{display:none!important}
  .langrow{display:flex;align-items:center;gap:8px;margin:0 0 14px;font:15px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
  .langrow[hidden]{display:none}
  .langrow svg{width:18px;height:18px;fill:none;stroke:var(--muted);stroke-width:1.6}
  .menu .check{display:flex;gap:8px;align-items:center;font:15px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;margin:0 0 12px}
  .menu .field{display:grid;gap:5px;font:13px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:var(--muted);margin:0 0 12px}
  .menu .field input,.menu .field textarea{font:15px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:var(--ink);background:var(--paper);
    border:1px solid var(--line);border-radius:10px;padding:8px 10px;resize:vertical;width:100%;box-sizing:border-box}
  .menu .field.names{grid-template-columns:1fr 1fr;gap:8px;margin-top:-4px}
  .menu .field.names[hidden]{display:none}
  .acts.quiet{margin-top:8px}
  .acts.quiet .act{border-color:var(--line);font-weight:500}
  .sheets{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:20px;margin:24px 0 0}
  .sheets canvas{display:block;width:100%;height:auto;background:#fff;border-radius:4px;box-shadow:0 1px 3px rgba(0,0,0,.18),0 8px 24px rgba(0,0,0,.12)}
  .acts{display:flex;flex-wrap:wrap;gap:8px}
  .act{font:600 14px/1.2 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;cursor:pointer;border:1px solid var(--ink);border-radius:999px;
    padding:10px 16px;background:none;color:var(--ink);text-decoration:none;display:inline-block}
  .act.primary{background:var(--ink);color:var(--paper)}
  .act[disabled]{opacity:.5;cursor:default}
  #player{display:block;width:100%;height:640px;border:0;margin:22px 0 0}
  #player[hidden]{display:none}
  .also{margin:18px 0 0;font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
  .also a{color:var(--ink)}
  figure.hoop,.face.hoop{background:#fff}
  figure.hoop img,.face.hoop img{object-fit:contain}
  .free{color:var(--muted);font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;margin:4px 0 14px}
  .pn{display:flex;justify-content:space-between;gap:12px;margin:26px 0 0;font:14px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
  .pn a{color:var(--ink)}
  /* a theme's page: each printable as the sheet you get, with the finished picture laid on its corner; and the row of themes */
  .hub .crumb{margin:0 0 10px}
  .hub .themes{display:flex;flex-wrap:wrap;gap:8px;margin:-24px 0 48px;padding:0;font:15px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
  .hub .themes a{color:var(--ink);text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:9px 15px}
  .hub .themes a:hover{border-color:var(--ink)}
  .hub .themes.last{margin:18px 0 0}
  .hub h2,.pic-page .more-row h2{font-weight:400;font-size:22px;line-height:1.3;margin:0}
  .hub h2{margin-top:72px}
  .hub .picks{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:52px 38px}
  .hub.dense .picks{grid-template-columns:repeat(6,minmax(0,1fr));gap:44px 30px}
  .pick{display:block;text-decoration:none;color:inherit}
  /* a picture's page: the sheet solved, in full view */
  .plot{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:48px;align-items:center;margin:72px 0 0}
  .plot h2{font-weight:400;font-size:28px;line-height:1.25;margin:0 0 12px}
  .plot p{max-width:26em;font-size:17px;line-height:1.6;margin:0}
  .plot img{display:block;width:100%;height:auto;background:#fff;border-radius:4px;box-shadow:0 1px 2px rgba(0,0,0,.14),0 14px 34px rgba(60,45,20,.16)}
  @media (max-width:760px){ .plot{grid-template-columns:1fr;gap:22px;margin:52px 0 0} }
  .pick .sheet{position:relative;display:block}
  .pick .sheet > img{display:block;width:100%;height:auto;background:#fff;border-radius:4px;box-shadow:0 1px 2px rgba(0,0,0,.16),0 10px 26px rgba(0,0,0,.16);transition:transform .2s}
  .pick:hover .sheet > img{transform:translateY(-3px)}
  .pick .sheet .on{position:absolute;right:-10px;bottom:-12px;width:46%;background:#fff;padding:5px;border-radius:5px;transform:rotate(3deg);box-shadow:0 1px 2px rgba(0,0,0,.16),0 8px 20px rgba(40,30,10,.22)}
  .pick .sheet .on img{display:block;width:100%;height:auto;border-radius:2px}
  .pick .t{display:block;font:400 18px/1.3 "Young Serif",Georgia,serif;margin:24px 0 0}
  .pick .d{display:block;font:14px/1.4 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:var(--muted);margin:4px 0 0}
  .pic-page .more-row{margin-top:64px}
  .pic-page .more-row h2 a{color:inherit;text-underline-offset:5px;text-decoration-thickness:1px;text-decoration-color:var(--line)}
  .pic-page .more-row .row{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:22px;margin:22px 0 0}
  .pic-page .more-row .tile .face{border-radius:14px;border:0;box-shadow:0 1px 2px rgba(0,0,0,.16),0 6px 18px rgba(0,0,0,.14)}
  .pic-page .more-row .tile .t{font:400 15px/1.3 "Young Serif",Georgia,serif;text-align:center;margin:11px 2px 0}
  @media (max-width:900px){ .hub .picks,.hub.dense .picks{grid-template-columns:repeat(3,minmax(0,1fr));gap:44px 30px} }
  @media (max-width:760px){ .hub .picks,.hub.dense .picks{grid-template-columns:repeat(2,minmax(0,1fr));gap:36px 24px} .pick .t{font-size:16px;margin-top:20px} .hub .themes{margin:-12px 0 36px}
    .hub .themes a{padding:11px 14px} .pic-page .more-row .row{grid-template-columns:repeat(3,minmax(0,1fr));gap:20px 12px} .pic-page .more-row .tile .t{font-size:13px} }
  @media (max-width:760px){ .pic-grid{grid-template-columns:1fr} .pic-grid figure{width:100%;max-width:220px;margin:0 auto} }
  /* the picture page as a product page (founder 2026-11-08: the big picture looked childish, the form unrefined): the printed pages
     small on a backdrop with the finished picture laid on them like a sample, the words and the way to get it beside them */
  .pic-page{--stage:#ece5d7}
  @media (prefers-color-scheme: dark){ .pic-page{--stage:#252731} }
  .pic-page h1{font-size:clamp(28px,3.8vw,42px);line-height:1.1;margin:8px 0 8px}
  .pic-hero{display:grid;grid-template-columns:minmax(0,1fr) 330px;gap:56px;align-items:start;margin:30px 0 0}
  .stage{position:relative;background:var(--stage);border-radius:24px;padding:44px 44px 52px}
  .stage .sheets{display:flex;justify-content:center;gap:22px;margin:0}
  .stage .sheets:empty::before{content:"";display:block;width:100%;aspect-ratio:1.62}
  .stage .sheets canvas,.stage .sheets img{display:block;height:auto;background:#fff;width:calc(50% - 11px);cursor:zoom-in;border-radius:3px;box-shadow:0 1px 2px rgba(0,0,0,.14),0 14px 34px rgba(60,45,20,.16);transition:transform .2s}
  .stage .sheets :is(canvas,img):hover,.stage .sheets :is(canvas,img):focus-visible{transform:translateY(-3px)}
  .stage .sheets :is(canvas,img):focus-visible{outline:2px solid var(--ink);outline-offset:3px}
  .sample{position:absolute;left:-18px;bottom:-26px;width:112px;margin:0;background:#fff;padding:7px;border-radius:6px;transform:rotate(-4deg);
    box-shadow:0 1px 2px rgba(0,0,0,.16),0 12px 28px rgba(40,30,10,.22);pointer-events:none}
  .sample img{display:block;width:100%;height:auto;border-radius:2px}
  .sample.hoop{padding:4px}
  .aside .words{font:italic 21px/1.35 "Young Serif",Georgia,serif;margin:0 0 14px}
  .aside .free{font-size:15px;line-height:1.6;margin:0 0 22px}
  .aside .menu{background:none;border:0;box-shadow:none;padding:22px 0 0;border-top:1px solid var(--line);border-radius:0}
  .aside .menu h2{font-size:17px}
  .aside .acts{margin:4px 0 0}
  .aside .act{padding:12px 20px}
  .more{margin:18px 0 0;font:15px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
  .more summary{cursor:pointer;color:var(--muted);list-style:none;display:inline-flex;align-items:center;gap:8px}
  .more summary::-webkit-details-marker{display:none}
  .more summary::after{content:"";width:6px;height:6px;border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;transform:rotate(45deg) translateY(-2px);transition:transform .15s}
  .more[open] summary::after{transform:rotate(-135deg) translateY(-1px)}
  .more[open] summary{margin-bottom:14px}
  .quiet-links{display:flex;flex-wrap:wrap;gap:6px 18px;margin:20px 0 0;font:14px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
  .quiet-links a,.quiet-links button{color:var(--muted);background:none;border:0;padding:0;font:inherit;cursor:pointer;text-decoration:underline;text-underline-offset:3px;text-decoration-color:var(--line)}
  .quiet-links a:hover,.quiet-links button:hover{color:var(--ink)}
  .pic-page .pn{margin-top:72px;padding-top:22px;border-top:1px solid var(--hair)}
  dialog.zoom{padding:0;border:0;background:transparent;max-width:none;max-height:none;overflow:visible}
  dialog.zoom::backdrop{background:rgba(20,18,16,.74)}
  dialog.zoom :is(canvas,img){display:block;width:auto;height:auto;max-width:94vw;max-height:92vh;background:#fff;border-radius:4px;cursor:zoom-out}
  @media (max-width:900px){ .pic-hero{grid-template-columns:minmax(0,1fr) 290px;gap:36px} .stage{padding:30px 28px 40px} }
  @media (max-width:760px){
    .pic-hero{grid-template-columns:1fr;gap:44px;margin-top:22px}
    .stage{padding:22px 16px 30px;border-radius:18px}
    .stage .sheets{gap:12px} .stage .sheets :is(canvas,img){width:calc(50% - 6px)}
    .sample{width:72px;left:-6px;bottom:-18px;padding:4px}
  }
'''

I18N = '''<script src="/store.js"></script>
<script src="/mystery/strings.js"></script>
<script>
  (function () {   // the site's words in the reader's language, and the App Store bar on every device once Coordigo 6.2 is in the store
    var table = window.MYSTERY_STRINGS || {}, lang = (navigator.language || 'en').toLowerCase(), L = 'en';
    if (lang.indexOf('zh') === 0) L = /hant|tw|hk|mo/.test(lang) ? 'zh-Hant' : 'zh-Hans';
    else if (lang.indexOf('pt') === 0) L = 'pt-BR'; else if (table[lang.split('-')[0]]) L = lang.split('-')[0];
    document.querySelectorAll('[data-t]').forEach(function (el) { var s = (table[L] || {})[el.dataset.t]; if (s && s.indexOf('%') < 0) el.textContent = s; });
    var pin = (location.search.match(/[?&]utm_campaign=(web-co-pin-[a-z]+)/) || [])[1];   // a visit from a Pinterest pin (tools/pins.py) keeps its board's ct for the session
    try { if (pin) sessionStorage.setItem('co_ct', pin); else pin = sessionStorage.getItem('co_ct'); } catch (e) {}
    document.querySelectorAll('[data-store]').forEach(function (a) { a.href = 'https://apps.apple.com/app/id1486330879?ct=' + (pin || a.dataset.store); });
    var preview = /[?&]store=preview/.test(location.search);
    if (!preview && window.CO_STORE !== true) document.querySelectorAll('[data-apple]').forEach(function (e) { e.hidden = true; });
    var cur = document.querySelector('.tabs [aria-current]'), bar = cur && cur.parentNode;   // a phone shows the current tab
    if (bar && bar.scrollWidth > bar.clientWidth) bar.scrollLeft = cur.offsetLeft - (bar.clientWidth - cur.offsetWidth) / 2;
  })();
</script>'''

def head(page_title, desc, path, image=None, ld=None):
    h = re.sub(r'<title>.*?</title>', f'<title>{esc(page_title)}</title>', HEAD, count=1)
    h = re.sub(r'<!-- hreflang:start -->.*?<!-- hreflang:end -->\n', '', h, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">', h, count=1)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{ORIGIN}{path}">', h, count=1)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{ORIGIN}{path}">', h, count=1)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(page_title)}">', h, count=1)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(desc)}">', h, count=1)
    if image: h = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{ORIGIN}{image}">', h, count=1)
    if ld: h = h.replace('</script>', '</script>\n<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>', 1)
    return h + CSS + '</style>' + HEAD_TAIL + '</head>\n'

def nav(cur):
    n = NAV.replace(' aria-current="page"', '')
    at = {'library': '/library/', 'stitch': '/cross-stitch/'}.get(cur)
    return n.replace(f'href="{at}">', f'href="{at}" aria-current="page">') if at else n

def tile(d):
    t = TIER.get(d['id'], '').lower()
    return (f'<a class="tile{" " + t if t else ""}" href="/library/{d["id"]}/"><div class="face"><img src="/library/img/{d["id"]}.png" width="600" height="600" '
            f'loading="lazy" alt="{esc(alt(d))}"></div><div class="t">{esc(title(d))}</div>'
            f'<div class="d">{badge(d)}{esc(d["message"] if d["theme"] == "messages" else KIND.get(d["theme"], length(d)))}</div></a>')

def body(inner, kind='library'):
    return f'''<body>
<main>
{'  ' + MENU + chr(10) if MENU else ''}  {nav(kind)}
{inner}
{FOOT}
</main>
{BAR}
{I18N}
<script type="module" src="/trace/track.js"></script>
<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "644eea6fa19b4175b7160496dfbd77a8"}}'></script>
</body>
</html>
'''

# MARK: Two kinds of page per picture (founder 2026-11-08, RDM-co-site-free-printables: each printable has its own pages that
# people searching for it land on, each found by its own free-download search; the Library and the worksheet pages were the
# same thing, so they are one):
# Named as equals (founder 2026-11-08): each section is an activity done on paper with the same picture, and each page names
# its format the way people search for it:
#   /library/<id>/       Coordinate graphing: "<Picture> Coordinate Graphing Worksheet · Free Printable Mystery Picture PDF"
#   /cross-stitch/<id>/  Cross stitch:        "<Picture> Cross Stitch Pattern · Free Printable PDF"
# and a hub for each (/library/, /cross-stitch/, paged).
SEC = {
    'library': {'path': '/library/', 'crumb': 'Worksheets', 't': 'navSheets'},
    'stitch': {'path': '/cross-stitch/', 'crumb': 'Cross stitch', 't': 'stitchCaps'},
}
LANG_ROW = '''          <div class="langrow" id="langSet" role="radiogroup" aria-label="Language" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/></svg><div class="seg"><label><input type="radio" name="lang" value="" id="langOwn"> <span id="langOwnName"></span></label><label><input type="radio" name="lang" value="en"> <span lang="en">English</span></label></div></div>
          <fieldset>
            <legend data-w="paper">Paper</legend>
            <div class="seg"><label><input type="radio" name="paper" value="letter"> <span data-w="letter">Letter</span></label><label><input type="radio" name="paper" value="a4"> <span data-w="a4">A4</span></label></div>
          </fieldset>
'''
WS_ONLY = '''          <details class="more" id="wsOnly"{hide}><summary data-ws="more">More options</summary>
          <label class="check"><input type="checkbox" name="answer" checked> <span data-w="answerPage">Answer page in color</span></label>
          <label class="check"><input type="checkbox" name="fields"> <span data-ws="lines">Name and class lines</span></label>
          <div class="field names" id="fieldNames" hidden><input type="text" name="label1" maxlength="18" autocomplete="off" aria-label="1"><input type="text" name="label2" maxlength="18" autocomplete="off" aria-label="2"></div>
          <label class="field"><span data-ws="titleField">Title · optional, on the answer page</span><input type="text" name="title" maxlength="40" autocomplete="off"></label>
          <label class="field"><span data-ws="wordsField">Words · optional, on the answer page</span><textarea name="words" maxlength="120" rows="2"></textarea></label>
          </details>
'''
SWITCH = '          <div class="seg kind" id="kindSet" role="radiogroup" hidden><label><input type="radio" name="kind" value="worksheet" checked> <span data-w="worksheet">Worksheet</span></label><label><input type="radio" name="kind" value="stitch"> <span data-st="menu">Cross stitch pattern</span></label></div>\n'

def menu(kind, d):
    if kind == 'library':
        top, form_head, extra = '<h2>Print the worksheet</h2>', '', f'''
        <div class="quiet-links">
          <button id="solveHere" type="button">Solve it here</button>
          <a href="/library/img/{d['id']}.png" download="{file_stem(d)}.png">Save the picture (PNG)</a>
        </div>'''
    else:
        top = '<h2>Get the pattern</h2>'
        form_head = '          <input type="hidden" name="kind" value="stitch">\n' if kind == 'stitch' else ''
        extra = ''
    return f'''      <div class="menu">
        <div class="menu-head">{top}</div>
        <form id="sheetForm" onsubmit="return false">
{form_head}{LANG_ROW}          <div class="acts">
            <button class="act primary" id="sheetPrint" type="button" data-w="print">Print</button>
            <button class="act" id="sheetPDF" type="button" data-w="sharePDF">Share as PDF</button>
          </div>
{WS_ONLY.format(hide=' hidden' if kind == 'stitch' else '')}        </form>{extra}
      </div>'''

def stitch_facts(d):
    p = json.load(open(os.path.join(ROOT, 'library', 'stitch', d['id'] + '.json')))
    xs, ys = [], []
    for c in p['cells']: xs += [c[0], c[0] + 1]; ys += [c[1], c[1] + 1]
    for s in p['lines']:
        for a, b in s: xs.append(a); ys.append(b)
    return {'W': max(xs) - min(xs), 'H': max(ys) - min(ys), 'colors': len(p['colors']), 'cells': len(p['cells'])}

def drawing_alt(d): return f'{d["title"]} coordinate drawing with points and answer, from CoordiGo'
def drawing(d):
    f = files_have('library', d)
    if not f: return ''
    return (f'<section class="plot"><div><h2>{esc(d["title"])} coordinate drawing</h2><p>The worksheet solved: each of the {points(d)} points in its place on the '
            f'coordinate grid, joined in order, in the picture’s own colors. Check a finished drawing against it, or copy it onto graph paper.</p></div>'
            f'<img src="{f["img"][2]}" width="979" height="1267" alt="{esc(drawing_alt(d))}"></section>')

def stills(kind, d, h1):
    f = files_have(kind, d)
    if not f: return ''
    names = ['the grid and the points', 'the answer page'] if kind == 'library' else ['the floss key and how to stitch it', 'the chart']   # the coordinate drawing has its own place below
    return ''.join(f'<img src="{u}" width="979" height="1267" tabindex="0" data-still alt="{h1} from CoordiGo, page {i + 1}: {n}">' for i, (u, n) in enumerate(zip(f['img'], names)))

def sheet_page(kind, d, prev, nxt):
    sec = SEC[kind]; path = f'{sec["path"]}{d["id"]}/'; T = t = d['title']   # as written: "eiffel Tower" and "christmas tree" were wrong
    own = OF[d['id']]; at = own['pics'].index(d)
    near = (own['pics'][at + 1:] + own['pics'][:at])[:6]   # the next six round the theme, so every picture is linked as often as the others
    link = lambda e, label: f'<a href="{sec["path"]}{e["id"]}/">{label}: {esc(title(e))}</a>' if e else '<span></span>'
    words = f'<p class="words">“{esc(message(d))}”</p>' if message(d) else ''
    attrs = f'''data-picture="{d['id']}" data-number="{number.get(d['id'], 0)}" data-title="{esc(d['title'])}" data-tier="{TIER.get(d['id'], '')}" data-file="{file_stem(d)}" data-payload="{esc(d['payload'])}"'''
    pic = f'<figure class="sample"><img src="/library/img/{d["id"]}.png" width="600" height="600" alt="{esc(alt(d))}"></figure>'

    if kind == 'library':
        h1 = f'{esc(T)} coordinate graphing worksheet'
        count = f'''{badge(d)}Free printable PDF · {len(d['segments'])} lines · {points(d)} points{'' if d['theme'] == 'messages' else ' · ' + esc(length(d))}'''
        lead = (f'<p class="free">Plot the points on the 16 × 16 coordinate grid, join each line in order and the picture appears: {esc(t)}. '
                f'The answer page comes with it. Letter or A4, in your language or English: download, print or share it free, or solve it here.</p>')
        page_title = f'{T} Mystery Picture · Free Coordinate Drawing and Graphing Worksheet (PDF) · CoordiGo'
        desc = (f'Free printable {t} coordinate drawing worksheet, a coordinate graphing mystery picture (PDF): plot the points on a 16 × 16 grid and join '
                f'them. Coordinate drawing with points and answer included. Letter or A4, in your language or English.')
        image = f'/library/img/{d["id"]}.png'
        ld_main = {'@type': ['CreativeWork', 'LearningResource'], 'name': f'{T} coordinate graphing worksheet', 'url': ORIGIN + path,
                   'image': ORIGIN + image, 'description': desc, 'isAccessibleForFree': True, 'learningResourceType': 'Worksheet',
                   'educationalUse': 'Coordinate graphing', 'encodingFormat': 'application/pdf', 'inLanguage': LANGS,
                   'publisher': {'@id': 'https://swiftian.com/#org'}, 'isPartOf': {'@id': 'https://coordigo.com/#site'}}
    else:
        f = stitch_facts(d)
        h1 = f'{esc(T)} cross stitch pattern'
        count = f'Free PDF · {f["W"]} × {f["H"]} stitches · {f["colors"]} DMC colours + black backstitch · {f["cells"]} crosses'
        lead = (f'<p class="free">A small counted cross stitch pattern: the chart with a symbol for every colour, the DMC floss key and '
                f'how to stitch it. It comes out about {f["W"] / 14 * 2.54:.1f} × {f["H"] / 14 * 2.54:.1f} cm on 14 count Aida, '
                f'small enough for a 10 cm hoop. The PDF is free, for Letter or A4, in your language or English.</p>')
        page_title = f'{T} Cross Stitch Pattern · Free PDF Chart · CoordiGo'
        desc = (f'Free {t} cross stitch pattern (PDF): {f["W"]} × {f["H"]} stitches, {f["colors"]} DMC colours plus black backstitch, '
                f'a chart with symbols and a floss key. Letter or A4, in your language or English.')
        image = f'/cross-stitch/img/{d["id"]}.jpg'
        pic = f'<figure class="sample hoop"><img src="{image}" width="600" height="648" alt="{esc(T)} cross stitch pattern from CoordiGo, stitched in a hoop"></figure>'
        words = ''
        ld_main = {'@type': 'CreativeWork', 'name': f'{T} cross stitch pattern', 'url': ORIGIN + path, 'image': ORIGIN + image,
                   'description': desc, 'isAccessibleForFree': True, 'genre': 'Cross stitch pattern', 'encodingFormat': 'application/pdf',
                   'inLanguage': LANGS, 'publisher': {'@id': 'https://swiftian.com/#org'}, 'isPartOf': {'@id': 'https://coordigo.com/#site'}}
    have_files = files_have(kind, d)
    plain = h1.replace('&amp;', '&')
    shots = [(ORIGIN + image, f'{T} cross stitch pattern from CoordiGo, stitched in a hoop' if kind == 'stitch' else alt(d))]
    if have_files:
        names = ['the grid and the points', 'the answer page'] if kind == 'library' else ['the floss key and how to stitch it', 'the chart']
        shots += [(ORIGIN + u, f'{plain} from CoordiGo, page {i + 1}: {n}') for i, (u, n) in enumerate(zip(have_files['img'], names))]
        if kind == 'library': shots.insert(1, (ORIGIN + have_files['img'][2], drawing_alt(d)))
    ld_main['image'] = [{'@type': 'ImageObject', 'contentUrl': u, 'url': u, 'caption': c, 'creditText': 'CoordiGo',
                         'creator': {'@id': 'https://swiftian.com/#org'}, 'copyrightNotice': '© Swiftian Inc. · free to print and share'}
                        for u, c in shots]
    graph = ([ld_main] if ld_main else []) + [{'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': sec['crumb'], 'item': ORIGIN + sec['path']},
        {'@type': 'ListItem', 'position': 2, 'name': theme_label(own), 'item': f'{ORIGIN}{sec["path"]}{own["slug"]}/'},
        {'@type': 'ListItem', 'position': 3, 'name': h1.replace('&amp;', '&'), 'item': ORIGIN + path}]}]
    inner = f'''
  <section class="pic-page" {attrs}>
    <p class="crumb"><a href="{sec['path']}" data-t="{sec['t']}">{sec['crumb']}</a> › <a href="{sec['path']}{own['slug']}/">{esc(theme_label(own))}</a></p>
    <h1>{h1}</h1>
    <p class="count">{count}</p>
    <div class="pic-hero">
      <div class="stage">
        <div class="sheets" id="sheetPreview" aria-live="polite">{stills(kind, d, h1)}</div>
        {pic}
      </div>
      <div class="aside">
        {words}
        {lead}
{menu(kind, d)}
      </div>
    </div>
    {drawing(d) if kind == 'library' else ''}
    {'<iframe id="player" title="Mystery picture" hidden></iframe>' if kind == 'library' else ''}
    <section class="more-row"><h2><a href="{sec['path']}{own['slug']}/">{esc(theme_word(own))} {WHAT[kind]}</a></h2>
      <div class="row">{''.join(hub_tile(kind, e) for e in near)}</div></section>
    <nav class="pn" aria-label="More pictures">{link(prev, 'Newer')}{link(nxt, 'Older')}</nav>
  </section>
  <dialog class="zoom" id="zoom" aria-label="Page"></dialog>
'''
    out = os.path.join(ROOT, path.strip('/'), 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    page = head(page_title, desc, path, image, {'@context': 'https://schema.org', '@graph': graph}) + body(inner, kind)
    stitch_js = STITCH and kind == 'stitch'
    page = page.replace('<script src="/mystery/strings.js"></script>',
                        '<script src="/mystery/strings.js"></script>\n<script src="/mystery/engine.js"></script>\n'
                        + (f'<script type="application/json" id="faces">{json.dumps(FACES[d["id"]], separators=(",", ":"))}</script>\n' if d['id'] in FACES else '')
                        + (f'<script type="application/json" id="picture-words">{json.dumps(OWN[d["id"]], ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")}</script>\n' if d['id'] in OWN else '')
                        + '<script src="/library/worksheet-words.js"></script>\n<script src="/library/worksheet-site-words.js"></script>\n<script src="/library/worksheet.js"></script>'
                        + ('\n<script src="/library/stitch-words.js"></script>\n<script src="/library/stitch-draw.js"></script>\n<script src="/library/stitch.js"></script>' if stitch_js else ''), 1)
    # the worksheet's typefaces (Latin; other scripts use the reader's own fonts)
    page = page.replace('</head>', '<link href="https://fonts.googleapis.com/css2?family=Young+Serif&family=Karla:wght@400;700&family=JetBrains+Mono:wght@500;600&family=Silkscreen&display=swap" rel="stylesheet">\n</head>', 1)
    open(out, 'w').write(page)

def hub_tile(kind, d):
    if kind == 'stitch':
        href, src, w, h, alt_ = f'/cross-stitch/{d["id"]}/', f'/cross-stitch/img/{d["id"]}.jpg', 600, 648, f'{d["title"]} cross stitch pattern from CoordiGo, stitched in a hoop'
    else:
        href, src, w, h, alt_ = f'/library/{d["id"]}/', f'/library/img/{d["id"]}.png', 600, 600, f'{d["title"]} mystery picture from CoordiGo'
    return (f'<a class="tile" href="{href}"><div class="face{" hoop" if kind == "stitch" else ""}"><img src="{src}" width="{w}" height="{h}" '
            f'loading="lazy" alt="{esc(alt_)}"></div><div class="t">{esc(d["title"])}</div></a>')

HUB = {
    # each section in its own words for its own readers; no count (founder 2026-11-08: the number is no boast and will grow,
    # and the two need not advertise that they share their pictures)
    'library': {'h1': 'Coordinate drawing worksheets',
                'sub': 'Each worksheet hides a picture in a list of coordinates. Plot the points on the grid, join them in order and watch it '
                       'appear; the answer is on the back page. Print it free on Letter or A4, in your language or English.',
                'title': 'Free Coordinate Drawing Worksheets · Coordinate Graphing Mystery Pictures (PDF) · CoordiGo',
                'desc': 'Free printable coordinate drawing worksheets, each a mystery picture: plot coordinates on a 16 × 16 grid, join the points and a picture appears. '
                        'Answer page included. PDF for Letter or A4, in your language or English.'},
    'stitch': {'h1': 'Small cross stitch patterns',
               'sub': 'Little designs that fit in a 10 cm hoop, about 5 cm across on 14 count Aida. Every pattern comes with a symbol chart, '
                      'a DMC floss key and a short stitch guide. Free PDF for Letter or A4, in your language or English.',
               'title': 'Free Cross Stitch Patterns · Small PDF Charts with DMC Key · CoordiGo',
               'desc': 'Free small counted cross stitch patterns: symbol charts, DMC floss keys and a stitch guide, about 5 cm on 14 count Aida. '
                       'PDF for Letter or A4, in your language or English.'},
}
def theme_links(kind, cur=None, last=False):
    links = ''.join(f'<a href="{SEC[kind]["path"]}{th["slug"]}/">{esc(theme_label(th))}</a>' for th in THEMES if th is not cur)
    return f'<nav class="themes{" last" if last else ""}" aria-label="Themes">{links}</nav>'

def card(kind, d, first):
    f = files_have(kind, d) or sys.exit(f'no page images for {kind} {d["id"]}: run tools/page-files.py, then this again'); T = d['title']
    if kind == 'stitch':
        s = stitch_facts(d); sheet, on, w, h = f['img'][1], f'/cross-stitch/img/{d["id"]}.jpg', 600, 648
        alt1, alt2, facts = f'{T} cross stitch chart from CoordiGo', f'{T} cross stitch pattern from CoordiGo, stitched in a hoop', f'{s["W"]} × {s["H"]} stitches · {s["colors"]} DMC colors'
    else:
        sheet, on, w, h = f['img'][2], f'/library/img/{d["id"]}.png', 600, 600   # the drawing: blank sheets all look alike
        alt1, alt2, facts = drawing_alt(d), f'{T} mystery picture from CoordiGo', f'{points(d)} points · {length(d)}'
    lazy = '' if first else 'loading="lazy" '
    return (f'<a class="pick" href="{SEC[kind]["path"]}{d["id"]}/"><span class="sheet"><img src="{sheet}" width="979" height="1267" {lazy}alt="{esc(alt1)}">'
            f'<span class="on"><img src="{on}" width="{w}" height="{h}" {lazy}alt="{esc(alt2)}"></span></span>'
            f'<span class="t">{esc(T)}</span><span class="d">{esc(facts)}</span></a>')

def theme_page(kind, th):
    sec = SEC[kind]; path = f'{sec["path"]}{th["slug"]}/'; h1 = f'{theme_word(th)} {WHAT[kind]}'
    names = [d['title'] for d in th['pics'][:5]]; some = ', '.join(names[:-1]) + ' and ' + names[-1]
    if kind == 'library':
        page_title = f'{th["name"]} Coordinate Drawing Worksheets · Free Coordinate Graphing Mystery Pictures (PDF) · CoordiGo'
        desc = f'Free printable {theme_in(th)} coordinate drawing worksheets: {some}. Coordinate graphing mystery pictures with points and answers. PDF, Letter or A4.'
        how = 'Each one is shown solved, as a coordinate drawing with its points; the PDF comes with a blank grid and an answer page, free, Letter or A4. The grid is 16 × 16 and its coordinates run from 0 to F.'
        words, image = th['ws'], f'/library/img/{th["pics"][0]["id"]}.png'
    else:
        page_title = f'Free {th["name"]} Cross Stitch Patterns · Small PDF Charts · CoordiGo'
        desc = f'Free small {theme_in(th)} cross stitch patterns: {some}. Symbol chart, DMC floss key and stitch guide in each PDF, about 2 in (5 cm) on 14 count Aida.'
        how = 'Free PDF with a symbol chart, a DMC floss key and a stitch guide, Letter or A4. About 2 inches (5 cm) across on 14 count Aida.'
        words, image = th['cs'], f'/cross-stitch/img/{th["pics"][0]["id"]}.jpg'
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', 'name': h1, 'url': ORIGIN + path, 'description': desc, 'image': ORIGIN + image, 'isPartOf': {'@id': 'https://coordigo.com/#site'},
         'mainEntity': {'@type': 'ItemList', 'itemListElement': [
             {'@type': 'ListItem', 'position': i + 1, 'name': d['title'], 'url': f'{ORIGIN}{sec["path"]}{d["id"]}/'} for i, d in enumerate(th['pics'])]}},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': sec['crumb'], 'item': ORIGIN + sec['path']},
            {'@type': 'ListItem', 'position': 2, 'name': h1, 'item': ORIGIN + path}]}]}
    inner = f'''
  <section class="hub">
    <p class="crumb"><a href="{sec['path']}" data-t="{sec['t']}">{sec['crumb']}</a></p>
    <h1>{esc(h1)}</h1>
    <p class="sub">{esc(words)} {how}</p>
    <div class="picks">{''.join(card(kind, d, i < 4) for i, d in enumerate(th['pics']))}</div>
    <h2>More themes</h2>
    {theme_links(kind, th, True)}
  </section>
'''
    out = os.path.join(ROOT, path.strip('/'), 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(head(page_title, desc, path, image, ld) + body(inner, kind))

def hub_page(kind, k):
    sec = SEC[kind]; base = sec['path']; path = base if k == 1 else f'{base}{k}/'
    items = newest[(k - 1) * HUB_PER[kind]: k * HUB_PER[kind]]; hub_pages = hub_count(kind)
    at = lambda i: base if i == 1 else f'{base}{i}/'
    walk = (f'<a href="{at(k - 1)}" rel="prev">← Newer</a>' if k > 1 else '<span class="gap"></span>') + f'<span>{k} / {hub_pages}</span>' \
           + (f'<a href="{at(k + 1)}" rel="next">Older →</a>' if k < hub_pages else '<span class="gap"></span>')
    h = HUB[kind]
    inner = f'''
  <section class="hub{' dense' if kind == 'library' else ''}">
    <h1>{h['h1']}</h1>
    <p class="sub">{h['sub']}</p>
    {theme_links(kind)}
    <div class="picks">{''.join(card(kind, d, i < 6) for i, d in enumerate(items))}</div>
    <nav class="walk" aria-label="Pages">{walk}</nav>
  </section>
'''
    first = items[0]['id']
    image = f'/cross-stitch/img/{first}.jpg' if kind == 'stitch' else f'/library/img/{first}.png'
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': h['h1'], 'url': ORIGIN + path, 'description': h['desc'],
          'isPartOf': {'@id': 'https://coordigo.com/#site'}}
    out = os.path.join(ROOT, path.strip('/'), 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    # a later page says what is on it: 43 pages with one title were one page to a search engine (2026-12-22)
    names = [d['title'] for d in items]; what = 'coordinate drawing worksheets' if kind == 'library' else 'cross stitch patterns'
    page_title = h['title'] if k == 1 else f'{names[0]}, {names[1]} and more · Free {what}, page {k} · CoordiGo'
    desc = h['desc'] if k == 1 else f'Free printable {what}, page {k}: {", ".join(names[:-1])} and {names[-1]}. PDF for Letter or A4.'
    ld.update(name=h['h1'] if k == 1 else f'{h["h1"]}, page {k}', description=desc)
    open(out, 'w').write(head(page_title, desc, path, image, ld) + body(inner, kind))

# the two sections are made again from nothing each time (the hoop images stay: tools/stitch-hoops.py makes them)
shutil.rmtree(os.path.join(ROOT, 'worksheets'), ignore_errors=True)   # merged into /library/ (founder 2026-11-08)
for sec in ('cross-stitch',):
    base = os.path.join(ROOT, sec); os.makedirs(base, exist_ok=True)
    for name in os.listdir(base):
        if name not in ('img', 'files'):
            q = os.path.join(base, name); shutil.rmtree(q) if os.path.isdir(q) else os.remove(q)

order = newest + messages
for i, d in enumerate(order):
    sheet_page('library', d, order[i - 1] if i > 0 else None, order[i + 1] if i + 1 < len(order) else None)
for k in range(1, hub_count('library') + 1): hub_page('library', k)
for th in THEMES:
    for kind in ('library',) + (('stitch',) if STITCH else ()): theme_page(kind, th)
for kind in (('stitch',) if STITCH else ()):
    for k in range(1, hub_count(kind) + 1): hub_page(kind, k)
    for i, d in enumerate(newest):
        sheet_page(kind, d, newest[i - 1] if i > 0 else None, newest[i + 1] if i + 1 < len(newest) else None)

# MARK: Sitemap — every Library page, each picture's page with its image
sm_path = os.path.join(ROOT, 'sitemap.xml'); sm = open(sm_path).read()
sm = re.sub(r'\s*<url><loc>https://coordigo\.com/(?:library|worksheets|cross-stitch|postcards)/[^<]*</loc>.*?</url>', '', sm, flags=re.S)
if 'xmlns:image' not in sm:
    sm = sm.replace('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"', 1)
def sm_images(kind, d, first):
    f = files_have(kind, d)
    return ''.join(f'<image:image><image:loc>{ORIGIN}{u}</image:loc></image:image>' for u in [first] + (f['img'] if f else []))
img = lambda u: f'<image:image><image:loc>{ORIGIN}{u}</image:loc></image:image>'
def hub_urls(kind, first):
    n = HUB_PER[kind]
    return [f'  <url><loc>{ORIGIN}{SEC[kind]["path"]}{f"{k}/" if k > 1 else ""}</loc>' + ''.join(img(files_of(kind, d)['img'][first]) for d in newest[(k - 1) * n: k * n]) + '</url>' for k in range(1, hub_count(kind) + 1)]
urls = hub_urls('library', 2)
def theme_urls(kind, first):
    return [f'  <url><loc>{ORIGIN}{SEC[kind]["path"]}{th["slug"]}/</loc>' + ''.join(img(files_of(kind, d)['img'][first]) for d in th['pics']) + '</url>' for th in THEMES]
urls += theme_urls('library', 2)
urls += [f'  <url><loc>{ORIGIN}/library/{d["id"]}/</loc>{sm_images("library", d, f"/library/img/{d["id"]}.png")}</url>' for d in order]

for base, hoop in ([('cross-stitch', lambda i: f'/cross-stitch/img/{i}.jpg')] if STITCH else []):
    urls += hub_urls('stitch', 1)
    urls += theme_urls('stitch', 1)
    urls += [f'  <url><loc>{ORIGIN}/{base}/{d["id"]}/</loc>{sm_images("stitch", d, hoop(d["id"]))}</url>' for d in newest]

import datetime
TODAY = datetime.date.today().isoformat()
urls = [u.replace('</loc>', f'</loc><lastmod>{TODAY}</lastmod>', 1) for u in urls]
sm = sm.replace('</urlset>', '\n'.join(urls) + '\n</urlset>')
# what tools/page-files.py makes: each page's two images
json.dump({'library': {d['id']: files_of('library', d) for d in order}, 'stitch': {d['id']: files_of('stitch', d) for d in newest} if STITCH else {}},
          open(os.path.join(ROOT, 'tools', 'page-files.json'), 'w'), indent=1)
open(sm_path, 'w').write(sm)
print(f'{len(data)} pictures · {hub_count('library')} Library pages · {len(THEMES)} themes · {len(order)} picture pages · cross stitch: {hub_count('stitch')} hub pages and {len(newest)} pages')
