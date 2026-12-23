#!/usr/bin/env python3
"""Each picture as one page to look at: the finished picture edge to edge, and its name, message and story under it, on the
color the picture stands on (founder 2026-12-23, RDM-co-web-drawing-poster). library/files/<id>/<name>-coordinate-drawing.webp

  tools/drawing-files.py [--ids a,b]      (a python3 with Pillow; about a minute for all)

Only the picture's own dots are drawn, never a dot on the corner of a line. No grid and no coordinates: those are on the
worksheet. Pictures and words come from the built pages (library/<id>/index.html), the addresses from tools/page-files.json.
"""
import concurrent.futures, functools, html, http.server, json, os, re, subprocess, sys, tempfile, threading, time
from PIL import Image
sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
W, H, COLS, ROWS = 1200, 1600, 4, 3   # a page; the pages in one screenshot
sys.path.insert(0, 'tools')
from picture import INK, ground, lines
esc = html.escape
plan = {i: f['drawing'] for i, f in json.load(open('tools/page-files.json'))['library'].items()}
ids = sys.argv[sys.argv.index('--ids') + 1].split(',') if '--ids' in sys.argv else list(plan)

def read(i):
    s = open(f'library/{i}/index.html').read()
    w = json.loads(re.search(r'id="picture-words">(.*?)</script>', s, re.S).group(1).replace('<\\/', '</'))
    clean = lambda t: re.sub('[\U0001F000-\U0001FFFF\u2600-\u27BF\uFE0F\u200D]', '', t).strip()
    return html.unescape(re.search(r'data-payload="([^"]*)"', s).group(1)), *(clean(w[k]['en-US']) for k in 'tmd')
WORDS = {i: read(i) for i in ids}
with tempfile.NamedTemporaryFile('w', suffix='.js') as f:
    f.write('window.CO_LIBRARY=' + json.dumps([{'id': i, 'theme': '', 'payload': WORDS[i][0]} for i in ids])); f.flush()
    DRAW = {d['id']: d for d in json.loads(subprocess.run(['node', 'tools/library-data.mjs', f.name], capture_output=True, text=True, check=True).stdout)}
if set(DRAW) != set(ids): sys.exit(f'not read: {sorted(set(ids) - set(DRAW))}')

def svg(d):
    o = ['<svg viewBox="0 0 15 15"><rect width="15" height="15" fill="#fffdf8"/>']
    o += ['<path fill="#%02x%02x%02x" fill-rule="evenodd" d="%s"/>' % (*f['color'], f['d']) for f in d['fills']]
    o.append(f'<path fill="none" stroke="{INK}" stroke-width=".13" stroke-linecap="round" stroke-linejoin="round" d="{lines(d)}"/>')
    o += [f'<circle cx="{s[0][0]}" cy="{s[0][1]}" r=".17" fill="{INK}"/>' for s in d['segments'] if len(s) == 1]
    return ''.join(o) + '</svg>'

def page(i):
    _, t, m, story = WORDS[i]; color, ink, cut = ground(DRAW[i]); seam = ' seam' if cut else ''
    return (f'<div class="p{seam}" style="--bg:{color};--ink:{ink}">{svg(DRAW[i])}<div class="t" id="{i}"><p class="n">{esc(t)}'
            f'<span><img src="/art/icon-512.png">CoordiGo</span></p><h2>{esc(m)}</h2><p class="d">{esc(story)}</p></div></div>')
CSS = f'''*{{box-sizing:border-box}}body{{margin:0;display:flex;flex-wrap:wrap;width:{W * COLS}px}}
.p{{width:{W}px;height:{H}px;background:var(--bg);color:var(--ink);position:relative;overflow:hidden;font-family:Karla,sans-serif}}
.p>svg{{display:block;width:{W + 2}px;height:{W + 2}px;margin:-1px}}
.t{{position:absolute;left:0;right:0;top:{W}px;bottom:0;padding:0 76px 8px;display:flex;flex-direction:column;justify-content:center}}.seam .t{{border-top:10.4px solid {INK}}}
.n{{font-size:26px;font-weight:700;margin:0 0 10px;display:flex;justify-content:space-between;align-items:center}}
.n span{{display:flex;align-items:center;gap:11px;font:400 25px/1 "Young Serif",serif}}.n img{{width:40px;height:40px;border-radius:9px}}
h2{{font:400 62px/1.1 "Young Serif",Georgia,serif;margin:0 0 20px;text-wrap:balance}}.d{{font-size:27px;line-height:1.45;margin:0;text-wrap:pretty}}'''
# the words must fit and be in their own typefaces: said in the title, read back with --dump-dom
CHECK = '''<script>addEventListener('load', async () => { await document.fonts.ready;
const over = [...document.querySelectorAll('.t')].filter(t => [...t.children].reduce((n, c) => n + c.offsetHeight + parseFloat(getComputedStyle(c).marginBottom), 0) > t.clientHeight - 24).map(t => t.id);
document.title = document.fonts.check('62px "Young Serif"') && document.fonts.check('27px Karla') ? 'FIT ' + over.join(',') : 'NO FONT'; })</script>'''

tmp = os.path.relpath(tempfile.mkdtemp(dir='tools', prefix='.drawing-'))
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
def sheet(k):
    group = ids[k:k + COLS * ROWS]; name = f'{tmp}/{k}'; rows = -(-len(group) // COLS)
    open(name + '.html', 'w').write('<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Young+Serif&family=Karla:wght@400;700&display=block" '
                                    f'rel="stylesheet"><style>{CSS}</style>' + ''.join(map(page, group)) + CHECK)
    url = f'http://127.0.0.1:{srv.server_address[1]}/{name}.html'
    base = [CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1', f'--window-size={W * COLS},{H * rows}', '--virtual-time-budget=12000']
    dom = subprocess.run(base + [f'--user-data-dir={tempfile.mkdtemp()}', '--dump-dom', url], capture_output=True, text=True, timeout=90).stdout
    said = (re.search(r'<title>(.*?)</title>', dom) or ['', 'no answer'])[1]
    if said != 'FIT ': return [f'{group[0]}…: {said}']
    p = subprocess.Popen(base + [f'--user-data-dir={tempfile.mkdtemp()}', f'--screenshot={ROOT}/{name}.png', url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try: p.wait(60)
    except subprocess.TimeoutExpired: p.kill()   # Chrome sometimes stays after the picture is written
    im = Image.open(name + '.png').convert('RGB'); bad = []
    if im.size != (W * COLS, H * rows): return [f'{group[0]}…: screenshot {im.size}']
    for n, i in enumerate(group):
        x, y = n % COLS * W, n // COLS * H; out = plan[i].strip('/'); os.makedirs(os.path.dirname(out), exist_ok=True)
        im.crop((x, y, x + W, y + H)).save(out, 'WEBP', quality=86, method=6)
    return bad
try:
    with concurrent.futures.ThreadPoolExecutor(4) as ex: fail = sum(ex.map(sheet, range(0, len(ids), COLS * ROWS)), [])
finally:
    import shutil; shutil.rmtree(tmp, ignore_errors=True)
print('FAIL' if fail else 'PASS', f'{len(ids)} drawings', *fail); sys.exit(bool(fail))
