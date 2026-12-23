#!/usr/bin/env python3
"""The cards' images for the lists and for search, 900 x 1200 WebP: drawn in headless Chrome by cards/card.js itself, with each picture's own
message, so an image is exactly the card its page shows (founder 2026-12-23, RDM-co-web-cards).

  tools/card-files.py [--ids a,b]     after tools/library-pages.py; the addresses are in tools/card-files.json. Under a minute for all."""
import functools, http.server, json, os, re, subprocess, sys, tempfile, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
plan = json.load(open('tools/card-files.json'))
ids = sys.argv[sys.argv.index('--ids') + 1].split(',') if '--ids' in sys.argv else list(plan)
data = [json.loads(re.search(r'id="card">(.*?)</script>', open(f'cards/{i}/index.html').read(), re.S)[1].replace('<\\/', '</')) for i in ids]
PAGE = '''<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Young+Serif&family=Karla:wght@400;700&display=block" rel="stylesheet">
<script src="/cards/words.js"></script><script src="/cards/card.js"></script><script>addEventListener('load', async () => {
const D = await (await fetch('/_data')).json(), plain = s => s.replace(/[\\u{1F000}-\\u{1FFFF}\\u2600-\\u27BF\\uFE0F\\u200D]/gu, '').trim(); await CoCard.ready;
for (const p of D) { const words = plain(p.words.m['en-US']); await CoCard.fonts(words);
  if (!document.fonts.check('62px "Young Serif"', words)) { await fetch('/_bad?no font for ' + p.id, { method: 'POST' }); continue; }
  const c = CoCard.image(p, { words }, 0.75); if (!c.fits) await fetch('/_bad?too long: ' + p.id, { method: 'POST' });
  await fetch('/_save?' + p.id, { method: 'POST', body: await new Promise(ok => c.toBlob(ok, 'image/webp', 0.86)) }); }
await fetch('/_end', { method: 'POST' }); });</script>'''
done, bad, end = [], [], threading.Event()
class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def reply(self, body=b'', kind='text/plain'):
        self.send_response(200); self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path == '/_page': self.reply(PAGE.encode(), 'text/html; charset=utf-8')
        elif self.path == '/_data': self.reply(json.dumps(data).encode(), 'application/json')
        else: super().do_GET()
    def do_POST(self):
        what, _, q = self.path.partition('?'); b = self.rfile.read(int(self.headers.get('Content-Length') or 0))
        if what == '/_save':
            p = plan[q].strip('/'); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b); done.append(q)
        elif what == '/_bad': bad.append(q.replace('%20', ' '))
        else: end.set()
        self.reply()
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
c = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', f'--user-data-dir={tempfile.mkdtemp()}', '--lang=en-US', f'http://127.0.0.1:{srv.server_address[1]}/_page'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
ok = end.wait(240); c.terminate()
if '--ids' not in sys.argv:   # an image no card has any more
    for f in set(os.listdir('cards/files')) - {os.path.basename(u) for u in plan.values()}: os.remove('cards/files/' + f)
fail = not ok or bad or len(done) != len(ids)
print('FAIL' if fail else 'PASS', f'{len(done)}/{len(ids)} card images', *bad); sys.exit(bool(fail))
