#!/usr/bin/env python3
"""The cut of the jewel pictures on the home page -> tools/jewels.json (founder 2026-12-26, RDM-co-web-jewel-section).

  python3 tools/jewel-cuts.py      # needs a Mac and ~/Projects/WatchApps/ArrowPuzzle; then tools/home-pages.py

The pictures are those named in WIDE of tools/jewels.js: pictures of the library, cut as jewels by Arrow Puzzle's own package. The page
gets every facet's points and which way it looks, and lights it itself."""
import json, os, re, subprocess, tempfile
T = os.path.dirname(os.path.abspath(__file__))
use = sorted(set(re.findall(r"\['([\w-]+)', [.\d]+, \d+\]", open(T + '/jewels.js').read())))
with tempfile.TemporaryDirectory() as b:
    out = b + '/cuts.json'
    subprocess.run(['swift', 'run', '-c', 'release', '--package-path', T + '/jewel-cuts', '--scratch-path', b + '/build', 'facets', out, *use], check=True)
    d = json.load(open(out))
assert set(d) == set(use), set(use) - set(d)

def hang(p):   # what floated beside it is gone, so it hangs by its new middle
    X, Y = [x for j in p['j'] for x in j['o'][0][::2]], [y for j in p['j'] for y in j['o'][0][1::2]]
    cx, cy = (min(X) + max(X)) / 2, (min(Y) + max(Y)) / 2
    mv = lambda r: [round(v - (cy if i % 2 else cx), 2) for i, v in enumerate(r)]
    for j in p['j']:
        j['o'] = [mv(r) for r in j['o']]
        if 'f' in j: j['m'] = mv(j['m']); j['f'] = [mv(q[:4]) + q[4:] for q in j['f']]
    p['l'], p['b'], p['w'], p['h'] = [mv(l) for l in p['l']], [mv(b) for b in p['b']], max(X) - min(X), max(Y) - min(Y)

# on a wire nothing floats beside a picture: the fish's bubbles (its only pale blue; their outlines are its last lines), the diamond's sparkles
f = d.get('genre-clownfish')
if f: f['j'] = [j for j in f['j'] if j['c'] != [201, 245, 255]]; f['l'] = f['l'][:-8]; hang(f)
f = d.get('genre-diamond')
if f: f['l'] = []; hang(f)
json.dump(d, open(T + '/jewels.json', 'w'), separators=(',', ':'), sort_keys=True)
print('jewels:', len(d), 'pictures,', os.path.getsize(T + '/jewels.json') // 1024, 'KB')
