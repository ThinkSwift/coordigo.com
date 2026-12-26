#!/usr/bin/env python3
"""The small pages: the shared header and footer on support and privacy, and the forwarding pages at the addresses that are gone.

  python3 tools/plain-pages.py

GitHub Pages cannot redirect, so an address that was taken out keeps a page that forwards at once and names /library/ as the
canonical one (founder 2026-12-23, RDM-co-web-clean-site). trace/track.js is not one of them: every page's measurement loads it.
"""
import os, re, sys
sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from site_parts import CSS, FONTS, footer, header, write_menu_js

GONE = ['pictures', 'trace', 'halloween'] + ['pictures/' + n for n in
        'bell-at-night dry-wind first-snow harvest-light lamplight late-shift noon-road red-leaves the-long-country white-morning'.split()]
for g in GONE:
    os.makedirs(g, exist_ok=True)
    open(g + '/index.html', 'w').write('''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Coordinate drawings · CoordiGo</title>
<link rel="canonical" href="https://coordigo.com/library/">
<meta http-equiv="refresh" content="0; url=/library/">
</head>
<body><p><a href="/library/">Coordinate drawings</a></p></body>
</html>
''')

STYLE = '''<style>
*{box-sizing:border-box}html,body{margin:0}html{color-scheme:light;-webkit-text-size-adjust:100%}
body{background:#fffdf8;color:#1b1917;font:17px/1.65 Karla,system-ui,-apple-system,"Segoe UI",sans-serif;-webkit-font-smoothing:antialiased}
.wrap{max-width:660px;margin:0 auto;padding:0 20px 40px}
h1,h2{font-family:"Young Serif",Georgia,serif;font-weight:400;text-wrap:balance}h1{font-size:clamp(32px,5vw,44px);line-height:1.15;margin:52px 0 6px}h2{font-size:22px;line-height:1.3;margin:38px 0 0}
.lead{font-size:19px;margin-top:16px}.date,.lead,.prices,p.a,ul{color:#5d564a}.date,.prices{font-size:15px}
p{margin:8px 0 0}ul{margin:8px 0 0;padding-inline-start:20px}li{margin:4px 0}strong{color:#1b1917}.wrap a{color:inherit;text-underline-offset:3px}
''' + CSS + '''.bar{background:#c9f4ff}
</style>'''
for name in ('support', 'privacy'):
    p = name + '/index.html'; s = open(p).read(); one = lambda pat, new, t: re.subn(pat, lambda _: new, t, count=1, flags=re.S)
    s = re.sub(r'<link[^>]*fonts\.googleapis\.com/css2[^>]*>\n?', '', s)
    s, a = one(r'<style>.*?</style>', f'<link href="{FONTS}" rel="stylesheet">\n{STYLE}' if FONTS not in s else STYLE, s)
    s, b = one(r'(?<=<body>\n)(?:<header class="bar">.*?</header>\n)?', header('web-co-' + name) + '\n', s)
    s = re.sub(r'\s*<nav><a href="/"><span class="name">CoordiGo</span></a></nav>', '', s, count=1)
    s, c = one(r'[ \t]*<footer.*?</footer>\n(?:\s*</div>)?' if 'class="foot"' not in s else r'<footer class="foot">.*?</footer>\n',
               ('  </div>\n' if 'class="foot"' not in s else '') + footer(banner=False) + '\n', s)
    if '/site-menu.js' not in s:
        s, d = one(r'(?=</body>)', '<script src="/site-menu.js"></script>\n<script type="module" src="/trace/track.js"></script>\n', s); assert d
    assert a and b and c, (name, a, b, c); open(p, 'w').write(s)
write_menu_js()
print(f'{len(GONE)} forwarding pages, support and privacy')
