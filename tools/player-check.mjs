// What a friend without an Apple device sees when a link sent from the app opens: /mystery/ (a drawing as a code) and
// /turn/ (links sent before app 6.4). Android, Windows, a messenger's own browser and an old browser, each from the first
// screen to the last, by touch or mouse as a person would. No visit is counted (the counters are blocked).
//   node tools/player-check.mjs [folder for the pictures]           this working tree, about 20 s; needs Google Chrome
//   node tools/player-check.mjs --live [folder for the pictures]    coordigo.com as it is served now
import { spawn } from 'node:child_process';
import { deflateRawSync, inflateSync } from 'node:zlib';
import http from 'node:http'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), live = process.argv.includes('--live'), shots = process.argv.slice(2).find(a => a !== '--live');
const wait = ms => new Promise(r => setTimeout(r, ms));
const kinds = { html: 'text/html; charset=utf-8', js: 'text/javascript', png: 'image/png', css: 'text/css', webp: 'image/webp' };
const server = http.createServer((q, r) => {
  let f = path.join(root, decodeURIComponent(q.url.split('?')[0]));
  if (fs.existsSync(f) && fs.statSync(f).isDirectory()) {
    if (!q.url.endsWith('/')) { r.writeHead(301, { location: q.url + '/' }); return r.end(); }        // as GitHub Pages: the app sends /mystery#…
    f = path.join(f, 'index.html');
  }
  if (!f.startsWith(root) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': kinds[f.split('.').pop()] || 'application/octet-stream' }); r.end(fs.readFileSync(f));
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const base = live ? 'https://coordigo.com' : `http://127.0.0.1:${server.address().port}`;

// MARK: Links as the app makes them (MysteryLink.payload, TurnLink.payload)
const json = o => Buffer.from(JSON.stringify(Object.fromEntries(Object.entries(o).sort(([a], [b]) => a < b ? -1 : 1))));
const pack = o => deflateRawSync(json(o)).toString('base64url');
const code = '404F 0BFB 0545 DBDF DDFD A0A3 43F3', colors = '2,13,B 14.5,14,4 9.5,7,1';
const words = 'Meet me at the lighthouse on Saturday, bring your coat.', from = 'Jun';
const full = { v: 2, d: code, c: colors, m: words, f: from, ct: 'send' };
const pointsOf = c => c.split(' ').flatMap(s => s.match(/../g)).map(p => [parseInt(p[0], 16), parseInt(p[1], 16)]);
const digits = '1020 3040 5060 7080';       // numbers only: right-to-left text puts these in the wrong order
// A rotate puzzle: a Library picture by its id (plain), and a drawing of the sender's own (deflated).
const turnBody = { v: 1, s: 1, k: 106, o: [450, 120, 0], m: words, f: from };
const turnLink = { library: json({ ...turnBody, p: ['founder-theWickedWitch'] }).toString('base64url'), own: pack({ ...turnBody, d: code, c: colors, n: 'Harbor' }), none: '' };
const link = { full: pack(full), digits: pack({ v: 2, d: digits, m: words, f: from, ct: 'send' }), bare: pack({ v: 2, d: code, ct: 'send' }), cut: pack(full).slice(0, 60), newer: pack({ ...full, v: 3 }), none: '' };

// MARK: Who opens it
// Nothing a page copies or shares leaves the page: it is written down here instead.
const quiet = `Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.__copied=t}},configurable:true});
  document.execCommand=c=>{const e=document.activeElement;window.__copied=c==='copy'&&e?e.value.slice(e.selectionStart,e.selectionEnd):'';return !!window.__copied};`;
const noClipboard = `navigator.clipboard.writeText=()=>Promise.reject(new DOMException('Write permission denied.','NotAllowedError'));`;
const chrome = '(KHTML, like Gecko) Chrome/140.0.0.0';
const who = {
  android: { ua: `Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 ${chrome} Mobile Safari/537.36`, w: 375, h: 760, touch: true,
             js: 'navigator.share=async d=>{window.__shared=d.text};' },
  // A messenger's own browser (KakaoTalk, LINE, Instagram): no share sheet, and the clipboard says no.
  messenger: { ua: `Mozilla/5.0 (Linux; Android 14; SM-S921N; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/140.0.0.0 Mobile Safari/537.36 KAKAOTALK 10.9`,
               w: 360, h: 700, touch: true, js: 'delete Navigator.prototype.share;' + noClipboard },
  // The strictest one: a share sheet that refuses, and no copying at all.
  locked: { ua: `Mozilla/5.0 (Linux; Android 13; SM-A536E; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/128.0.0.0 Mobile Safari/537.36 Line/14.0.0`,
            w: 360, h: 700, touch: true, js: `navigator.share=()=>Promise.reject(new DOMException('Permission denied','NotAllowedError'));` + noClipboard + 'document.execCommand=()=>false;' },
  // A phone in dark mode whose browser also darkens pages by itself.
  dark: { ua: `Mozilla/5.0 (Linux; Android 14; SM-S921N) AppleWebKit/537.36 ${chrome} Mobile Safari/537.36`, w: 360, h: 700, touch: true, dark: true, js: 'delete Navigator.prototype.share;' },
  // A browser from before 2022: it cannot unpack the link by itself.
  old: { ua: `Mozilla/5.0 (Linux; Android 9; SM-G960F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/96.0.0.0 Mobile Safari/537.36`, w: 360, h: 700, touch: true,
         js: 'delete window.DecompressionStream;delete Navigator.prototype.share;' },
  windows: { ua: `Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 ${chrome} Safari/537.36 Edg/140.0.0.0`, w: 1280, h: 860, touch: false,
             js: 'delete Navigator.prototype.share;' },
  iphone: { ua: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1', w: 390, h: 760, touch: true, js: '' },
};

// MARK: One Chrome, a context of its own for each person
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'player-check-'));
const browser = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--disable-gpu', '--remote-debugging-port=0', '--user-data-dir=' + profile, 'about:blank'], { stdio: 'ignore' });
let port; for (let i = 0; i < 80 && !port; i++) { await wait(200); try { port = fs.readFileSync(path.join(profile, 'DevToolsActivePort'), 'utf8').split('\n'); } catch {} }
const ws = new WebSocket(`ws://127.0.0.1:${port[0]}${port[1]}`); await new Promise(r => ws.onopen = r);
let id = 0; const waiting = new Map(), listeners = new Map();
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) { waiting.get(m.id)?.(m.result || { error: m.error }); waiting.delete(m.id); } else listeners.get(m.sessionId)?.(m); };
const send = (method, params = {}, sessionId) => new Promise(r => { waiting.set(++id, r); ws.send(JSON.stringify({ id, method, params, sessionId })); });

async function open(person, url, lang = 'en-US', extra = '') {
  const p = who[person], { browserContextId } = await send('Target.createBrowserContext');
  const { targetId } = await send('Target.createTarget', { url: 'about:blank', browserContextId });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  const errors = []; listeners.set(sessionId, m => { if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description?.split('\n')[0]); });
  const s = (method, params) => send(method, params, sessionId);
  const val = async x => { const r = await s('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true, userGesture: true }); return r.result?.value ?? r.exceptionDetails?.exception?.description; };
  for (const d of ['Page', 'Runtime', 'Network']) await s(d + '.enable');
  await s('Network.setBlockedURLs', { urls: ['*workers.dev*', '*cloudflareinsights*', '*apps.apple.com*'] });
  await s('Network.setUserAgentOverride', { userAgent: p.ua, acceptLanguage: lang });
  await s('Emulation.setDeviceMetricsOverride', { width: p.w, height: p.h, deviceScaleFactor: p.w < 700 ? 2 : 1, mobile: p.touch });
  if (p.touch) await s('Emulation.setTouchEmulationEnabled', { enabled: true });
  if (p.dark) { await s('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] }); await s('Emulation.setAutoDarkModeOverride', { enabled: true }); }
  await s('Page.addScriptToEvaluateOnNewDocument', { source: quiet + p.js + extra });
  await s('Page.navigate', { url: base + url });
  for (let i = 0; i < 60 && (await val('document.readyState')) !== 'complete'; i++) await wait(100);
  await wait(400);
  // The same link opened again later, on the same device.
  const again = async () => { await s('Page.reload'); await wait(500); for (let i = 0; i < 60 && (await val('document.readyState')) !== 'complete'; i++) await wait(100); await wait(400); };
  const tap = async (x, y) => {
    if (p.touch) { await s('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] }); await s('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); }
    else for (const type of ['mouseMoved', 'mousePressed', 'mouseReleased']) await s('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 });
  };
  const press = async sel => { const r = await val(`(()=>{const e=document.querySelector(${JSON.stringify(sel)});if(!e||!e.offsetParent)return null;e.scrollIntoView({block:'center'});const b=e.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]})()`); if (!r) return false; await tap(...r); await wait(250); return true; };
  const at = async (x, y) => val(`(()=>{const v=document.getElementById('svg'),q=v.createSVGPoint();q.x=${x};q.y=${y};const r=q.matrixTransform(v.getScreenCTM());return [r.x,r.y]})()`);
  // The colour a person sees at a place on the board (one pixel of the screen).
  const color = async (x, y) => pixel(...await at(x, y));
  const shade = async (sel, x, y) => pixel(...await val(`(()=>{const b=document.querySelector(${JSON.stringify(sel)}).getBoundingClientRect();return [b.x+b.width*${x},b.y+b.height*${y}]})()`));
  const pixel = async (cx, cy) => {
    const png = Buffer.from((await s('Page.captureScreenshot', { format: 'png', clip: { x: Math.round(cx), y: Math.round(cy), width: 1, height: 1, scale: 1 } })).data, 'base64');
    let i = 8; const parts = [];
    while (i < png.length) { const n = png.readUInt32BE(i), kind = png.toString('latin1', i + 4, i + 8); if (kind === 'IDAT') parts.push(png.subarray(i + 8, i + 8 + n)); i += 12 + n; }
    return [...inflateSync(Buffer.concat(parts)).subarray(1, 4)];
  };
  const solve = async list => { for (const [x, y] of list) { await tap(...await at(x, y)); await wait(25); } };
  // Every word a person sees, and every link they can press.
  const seen = () => val(`(()=>{const on=e=>e.offsetParent&&getComputedStyle(e).visibility!=='hidden'&&[...(function*(n){for(;n&&n.nodeType===1;n=n.parentElement)yield n})(e)].every(n=>+getComputedStyle(n).opacity>.5);
    return {text:document.querySelector('main,.wrap').innerText.replace(/\\s+/g,' ').trim(),links:[...document.querySelectorAll('a[href],button')].filter(on).map(a=>[a.innerText.replace(/\\s+/g,' ').trim(),a.getAttribute('href')||'button',a.id])}})()`);
  const shot = async n => { if (shots) fs.writeFileSync(path.join(shots, n + '.png'), Buffer.from((await s('Page.captureScreenshot', { format: 'png' })).data, 'base64')); };
  return { val, tap, press, solve, seen, shot, errors, at, color, shade, again };
}

// MARK: The cases
const bad = [], said = []; const ok = (what, x, note = '') => { if (!x) bad.push(what + (note ? ' — ' + note : '')); };
const words_ = JSON.parse(JSON.stringify((() => { const w = {}; new Function('window', fs.readFileSync(root + '/mystery/strings.js', 'utf8'))(w); return w.MYSTERY_STRINGS; })()));
const T = words_.en;
const store = l => /apps\.apple\.com/.test(l[1]);

async function whole(person, lang = 'en-US', key = 'en', kind = 'full') {
  const t = words_[key], n = `${person}-${key}-${kind}`, p = await open(person, '/mystery#' + link[kind], lang), points = pointsOf(kind === 'digits' ? digits : code);
  const first = await p.seen(); await p.shot(n + '-1');
  ok(`${n}: the puzzle opens`, first.text.includes(t.start), first.text.slice(0, 160));
  if (!await p.press('#start')) { said.push(`${n} | did not open: ${first.text.slice(0, 120)}`); return; }
  // Left to right in every language, line after line.
  ok(`${n}: the code reads left to right`, await p.val(`(()=>{const s=[...document.querySelectorAll('#code > span')].map(e=>e.getBoundingClientRect());return s.every((r,i)=>!i||r.top>s[i-1].top+4||r.left>s[i-1].left)})()`) === true);
  await p.solve(points.slice(0, 3)); await p.shot(n + '-2');
  if (who[person].dark) {
    const paper = await p.color(7.5, 12.5), ink = await p.color(4, 7.3), around = await p.shade('#board', .985, .985);
    ok(`${n}: black lines on white paper, the numbers on it too`, paper.every(v => v > 240) && ink.every(v => v < 60) && around.every(v => v > 235), `paper ${paper}, line ${ink}, around ${around}`);
  }
  await p.solve(points.slice(3)); await wait(6200);
  const end = await p.seen(); await p.shot(n + '-3');
  if (kind !== 'bare') ok(`${n}: the words and the name are read`, end.text.includes(words) && end.text.includes(from), end.text.slice(0, 200));
  ok(`${n}: nothing is left drawn over the picture`, await p.val(`['pen','ring'].length&&[...document.querySelectorAll('#svg > g[stroke-dasharray],#svg > circle')].every(e=>e.getAttribute('visibility')==='hidden')`) === true);
  if (kind !== 'bare') ok(`${n}: the sender's words keep their own direction`, await p.val(`getComputedStyle(document.getElementById('revealMsg')).direction`) === 'ltr');
  const apple = person === 'iphone';
  // "Send one back" opens the App Store: a promise only an Apple device can keep.
  ok(`${n}: no button promises what this device cannot do`, apple || !end.links.some(l => l[0].startsWith(t.sendBack)), JSON.stringify(end.links));
  for (const [screen, v] of [['first', first], ['last', end]]) ok(`${n}: the app link says what it runs on, ${screen} screen`, apple || !v.links.some(store) || v.text.includes(t.getSubWatch), JSON.stringify(v.links));
  ok(`${n}: the app does not open where it cannot run`, apple || !end.links.concat(first.links).some(l => l[1].startsWith('coordigo:')));
  if (!apple) {
    const shows = () => p.val(`document.getElementById('reveal').innerText+[...document.querySelectorAll('#reveal textarea')].filter(e=>e.offsetParent).map(e=>' ['+e.value+']').join('')`);
    const before = await shows(); await p.press('#tellThem'); await wait(300);
    const did = await p.val(`window.__shared?'shared: '+window.__shared:window.__copied?'copied: '+window.__copied:''`), after = await shows();
    ok(`${n}: 'Tell them' does something`, !!did || before !== after, 'nothing happened'); await p.shot(n + '-4');
    said.push(`${n} | ${end.links.map(l => l[0]).join(' · ')} | tell: ${did || (before !== after ? 'shown to copy by hand:' + (after.match(/\[.*\]/) || [' the page changed'])[0] : 'NOTHING')}`);
  } else said.push(`${n} | ${end.links.map(l => l[0]).join(' · ')}`);
  await p.again(); const later = await p.seen();
  ok(`${n}: opened again, the finished picture and its words are there`, later.text.includes(t.solved) && (kind === 'bare' || later.text.includes(words)), later.text.slice(0, 160));
  ok(`${n}: no error`, !p.errors.length, p.errors[0]);
}
async function card(person, kind, expect) {
  const n = `${person}-${kind}`, p = await open(person, '/mystery' + (link[kind] ? '#' + link[kind] : '')), v = await p.seen(); await p.shot(n);
  ok(`${n}: says what happened`, v.text.includes(expect), v.text.slice(0, 160));
  ok(`${n}: the app link says what it runs on`, !v.links.some(store) || v.text.includes(T.getSubWatch), JSON.stringify(v.links));
  ok(`${n}: Library goes to the pictures`, !v.links.some(l => l[0] === T.libCaps && l[1] !== '/library/'), JSON.stringify(v.links));
  ok(`${n}: no error`, !p.errors.length, p.errors[0]); said.push(`${n} | ${v.text.slice(0, 150)} | ${v.links.map(l => l[0] + '→' + l[1]).join(' · ')}`);
}
async function turn(person, kind) {
  const n = `${person}-turn-${kind}`, p = await open(person, '/turn' + (turnLink[kind] ? '#' + turnLink[kind] : '')), first = await p.seen(); await p.shot(n + '-1');
  if (kind === 'none') { ok(`${n}: says the link is incomplete`, first.text.includes('The link is incomplete.'), first.text.slice(0, 160));
    await p.press('#again'); await wait(1500); const next = await p.seen(); await p.shot(n + '-2');
    ok(`${n}: a new puzzle they asked for has no such note`, !next.text.includes('The link is incomplete.') && /Stage 1/.test(next.text), next.text.slice(0, 160));
    ok(`${n}: no error`, !p.errors.length, p.errors[0]); said.push(`${n} | ${first.text.slice(0, 160)} | then ${next.text.slice(0, 60)}`); return; }
  ok(`${n}: the friend's puzzle opens`, await p.val(`document.getElementById('problem').hidden`) === true, first.text.slice(0, 160));
  if (who[person].dark) { const paper = await p.shade('#board', .5, .04); ok(`${n}: the paper stays white`, paper.every(v => v > 240), 'paper ' + paper); }
  await p.press('#answer');
  for (let i = 0; i < 100 && await p.val(`document.getElementById('caption').hidden`); i++) await wait(100);
  await wait(500); const end = await p.seen(); await p.shot(n + '-2');
  ok(`${n}: the words and the name are read`, end.text.includes(words) && end.text.includes(from), end.text.slice(0, 300));
  ok(`${n}: the app link says what it runs on`, person === 'iphone' || !end.links.some(store) || end.text.includes(T.getSubWatch), JSON.stringify(end.links));
  ok(`${n}: no error`, !p.errors.length, p.errors[0]); said.push(`${n} | ${end.text.slice(0, 220)} | ${end.links.map(l => l[0]).join(' · ')}`);
}

const t0 = Date.now(), run = async (n, f) => { try { await f; } catch (e) { bad.push(n + ' stopped: ' + e.message); } };
await Promise.all([
  run('android', whole('android')), run('messenger', whole('messenger')), run('old', whole('old')), run('windows', whole('windows')), run('iphone', whole('iphone')),
  run('android ko', whole('android', 'ko-KR', 'ko')), run('android ar', whole('android', 'ar-SA', 'ar')), run('android bare', whole('android', 'en-US', 'en', 'bare')),
  run('android ar digits', whole('android', 'ar-SA', 'ar', 'digits')), run('locked', whole('locked')), run('dark', whole('dark')),
  run('cut', card('android', 'cut', T.broken)), run('newer', card('android', 'newer', T.newer)), run('none', card('android', 'none', T.noPicture)), 
  run('turn', turn('android', 'library')), run('turn own', turn('android', 'own')), run('turn own old', turn('old', 'own')), run('turn dark', turn('dark', 'library')), run('turn none', turn('android', 'none')), run('turn iphone', turn('iphone', 'library')),
]);
console.log(said.join('\n')); console.log(bad.length ? `FAIL ${bad.length}\n` + bad.join('\n') : 'PASS', `(${Math.round((Date.now() - t0) / 1000)} s)`);
browser.kill(); server.close(); try { fs.rmSync(profile, { recursive: true, force: true }); } catch {}
process.exit(bad.length ? 1 : 0);
