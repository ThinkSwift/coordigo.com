// A picture as a card with the reader's own words, to send as an image or to print and fold (founder 2026-12-23, RDM-co-web-cards).
// Everything is drawn here, in the browser: the words are never sent to us and never stored. The same code draws the card on the
// page, the image that is sent, the printed sheet and the images in the lists (tools/card-files.py), so they cannot differ.
(function () {
  const W = 1200, H = 1600, INK = '#1b1917', PAPER = '#fffdf8', PAD = 76;
  const SERIF = '"Young Serif", Georgia, "Noto Serif", serif', SANS = 'Karla, system-ui, -apple-system, "Segoe UI", sans-serif';
  const face = (family, size, weight = 400) => `${weight} ${size}px ${family}`;
  const TABLE = window.CO_CARD_WORDS || {}, $ = id => document.getElementById(id);

  // MARK: The reader's language, as /site-menu.js picks it, and the picture's own title and message in it
  const L = (() => {
    for (const raw of navigator.languages || [navigator.language || 'en']) {
      const l = raw.toLowerCase(); let p = l.split('-')[0];
      p = p === 'zh' ? (/hant|tw|hk|mo/.test(l) ? 'zh-Hant' : 'zh-Hans') : p === 'pt' ? 'pt-BR' : p;
      if (TABLE[p]) return p;
    }
    return 'en';
  })();
  const say = (k, l = L) => (TABLE[l] || {})[k] || (TABLE.en || {})[k] || '';
  const USUAL = { en: 'en-US', es: 'es-ES', ar: 'ar-SA', de: 'de-DE', fr: 'fr-FR', nl: 'nl-NL' };
  const pick = (all, l) => all ? all[l] || all[USUAL[l]] || all['en-US'] || '' : '';
  const plain = s => s.replace(/[\u{1F000}-\u{1FFFF}\u2600-\u27BF\uFE0F\u200D]/gu, '').replace(/\s+/g, ' ').trim();   // the picture's message without its emoji, as on every page
  const RIGHT = /[\u0590-\u08FF\uFB1D-\uFDFF\uFE70-\uFEFE]/, rtl = s => { const m = /\p{L}/u.exec(s); return !!m && RIGHT.test(m[0]); };   // as its first letter runs

  // MARK: Lines. Breaks at spaces, and between words in the scripts written without them; the lines come out about equally long
  const meter = document.createElement('canvas').getContext('2d');
  const width = (s, font) => { meter.font = font; return meter.measureText(s).width; };
  const pieces = s => {
    if (!(window.Intl && Intl.Segmenter)) return s.split(/(\s+)/);
    const out = [];
    for (const { segment: w } of new Intl.Segmenter(L, { granularity: 'word' }).segment(s)) {
      if (out.length && !/\s$/.test(out[out.length - 1]) && !/^\s/.test(w) && (/^[\u3040-\u309F\p{P}\p{M}]+$/u.test(w) || /[\p{Ps}\p{Pi}'’-]$/u.test(out[out.length - 1]))) out[out.length - 1] += w; else out.push(w);
    }
    return out;
  };
  const wrap = (s, font, w) => s.split('\n').flatMap(part => {
    const out = []; let line = '';
    const all = pieces(part).flatMap(p => width(p.trim(), font) > w ? [...p] : [p]);   // a word wider than the card breaks between letters
    for (const p of all) if (line.trim() && width((line + p).trimEnd(), font) > w) { out.push(line.trim()); line = p.trimStart(); } else line += p;
    if (line.trim() || !out.length) out.push(line.trim());
    return out;
  });
  const balanced = (s, font, w) => {
    const n = wrap(s, font, w).length; if (n < 2) return wrap(s, font, w);
    let lo = w * 0.45, hi = w;
    while (hi - lo > 4) { const mid = (lo + hi) / 2; if (wrap(s, font, mid).length > n) lo = mid; else hi = mid; }
    return wrap(s, font, hi);
  };
  // The largest size from `max` down at which the words fit the box
  function fit(s, w, h, max, min, lead) {
    for (let size = max; ; size = Math.max(min, size - 2)) {
      const ls = balanced(s, face(SERIF, size), w);
      if (ls.length * size * lead <= h || size === min) return { size, lines: ls, h: ls.length * size * lead, over: ls.length * size * lead > h };
    }
  }
  const put = (ctx, s, x, y, font, color, right) => {
    ctx.font = font; ctx.fillStyle = color; ctx.textBaseline = 'alphabetic'; ctx.direction = rtl(s) ? 'rtl' : 'ltr'; ctx.textAlign = right ? 'right' : 'left'; ctx.fillText(s, x, y);
  };

  // MARK: The card, 1200 × 1600: the picture edge to edge, the words under it on the color it stands on
  const icon = new Image(); const iconReady = new Promise(ok => { icon.onload = icon.onerror = ok; }); icon.src = '/art/icon-512.png';
  function mark(ctx, x, y, size, color) {   // x = left, y = middle
    ctx.save(); ctx.beginPath(); if (ctx.roundRect) ctx.roundRect(x, y - size / 2, size, size, size * 0.225); else ctx.rect(x, y - size / 2, size, size); ctx.clip();
    if (icon.naturalWidth) ctx.drawImage(icon, x, y - size / 2, size, size); ctx.restore();
    put(ctx, 'CoordiGo', x + size * 1.28, y + size * 0.21, face(SERIF, size * 0.62), color);
  }
  const markWidth = size => size * 1.28 + width('CoordiGo', face(SERIF, size * 0.62));
  // o: { to, words, from, paper, mark, right }; answers whether every word fits
  function draw(ctx, p, o) {
    const paper = o.paper || PAPER, bg = p.bg === PAPER ? paper : p.bg, u = (W + 2) / 15;
    ctx.save(); ctx.beginPath(); ctx.rect(0, 0, W, H); ctx.clip();
    ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H); ctx.fillStyle = paper; ctx.fillRect(0, 0, W, W);
    ctx.save(); ctx.beginPath(); ctx.rect(0, 0, W, W); ctx.clip(); ctx.translate(-1, -1); ctx.scale(u, u);
    for (const [c, d] of p.fills) { ctx.fillStyle = c; ctx.fill(new Path2D(d), 'evenodd'); }
    ctx.strokeStyle = INK; ctx.lineWidth = 0.13; ctx.lineCap = ctx.lineJoin = 'round'; ctx.stroke(new Path2D(p.lines));
    ctx.fillStyle = INK; for (const [x, y] of p.dots) { ctx.beginPath(); ctx.arc(x, y, 0.17, 0, 7); ctx.fill(); }
    ctx.restore();
    if (p.seam) { ctx.fillStyle = INK; ctx.fillRect(0, W, W, 10.4); }
    const top = W + (p.seam ? 34 : 8), bottom = H - 34, right = o.right, x = right ? W - PAD : PAD;
    const foot = o.from || o.mark !== false ? 58 : 0, head = o.to ? 46 : 0;
    const f = fit(o.words, W - 2 * PAD, bottom - top - head - foot, 62, 30, 1.13), all = head + f.h + foot;
    let y = top + (bottom - top - all) / 2;
    if (o.to) put(ctx, shorten(o.to, face(SANS, 30, 700), W - 2 * PAD), x, y + 28, face(SANS, 30, 700), p.ink, right);
    y += head;
    f.lines.forEach((t, i) => put(ctx, t, x, y + f.size * (0.9 + i * 1.13), face(SERIF, f.size), p.ink, right));
    y += f.h;
    if (foot) {
      const mw = o.mark === false ? 0 : markWidth(40);
      if (o.from) put(ctx, shorten(o.from, face(SANS, 30), W - 2 * PAD - mw - 40), x, y + 46, face(SANS, 30), p.ink, right);
      if (mw) mark(ctx, right ? PAD : W - PAD - mw, y + 37, 40, p.ink);
    }
    ctx.restore(); return !f.over;
  }
  const shorten = (s, font, w) => { if (width(s, font) <= w) return s; while (s && width(s + '…', font) > w) s = [...s].slice(0, -1).join(''); return s + '…'; };

  // MARK: The printed sheet: one side of one page, folded in half twice. The picture keeps a white edge all round, because a
  // printer cannot print to the edge of the paper; the inside is left empty for a pen when no words are typed.
  const SIZE = { letter: [612, 792], a4: [595.28, 841.89] };
  function sheet(p, o, paper, dpi = 300) {
    const [w, h] = SIZE[paper], k = dpi / 72, c = document.createElement('canvas'); c.width = Math.round(w * k); c.height = Math.round(h * k);
    const ctx = c.getContext('2d'), pw = w / 2, ph = h / 2; ctx.scale(k, k); ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, w, h);
    const cw = Math.min(pw - 43.2, (ph - 43.2) * 0.75), ch = cw / 0.75;                     // the front, lower right
    ctx.save(); ctx.translate(pw + (pw - cw) / 2, ph + (ph - ch) / 2); ctx.scale(cw / W, cw / W); draw(ctx, p, { words: o.cover, paper: '#fff', mark: false, right: o.coverRight }); ctx.restore();
    mark(ctx, (pw - markWidth(17)) / 2, h - 44, 17, INK);                                    // the back, lower left
    ctx.save(); ctx.translate(pw, ph); ctx.rotate(Math.PI);                                  // the inside, upper left, upside down until folded
    const m = 40, iw = pw - 2 * m, x = o.right ? pw - m : m;
    if (o.words || o.to || o.from) {
      const f = o.words ? fit(o.words, iw, ph - 2 * m - 60, 25, 11, 1.32) : { size: 0, lines: [], h: 0 }, all = (o.to ? 28 : 0) + f.h + (o.from ? 30 : 0);
      let y = o.words ? (ph - all) / 2 : m + 10;
      if (o.to) { put(ctx, shorten(o.to, face(SANS, 15, 700), iw), x, y + 13, face(SANS, 15, 700), INK, o.right); y += 28; }
      f.lines.forEach((t, i) => put(ctx, t, x, y + f.size * (0.98 + i * 1.32), face(SERIF, f.size), INK, o.right));
      y = o.words ? y + f.h : ph - m - 40;
      if (o.from) put(ctx, shorten(o.from, face(SANS, 15), iw), x, y + 24, face(SANS, 15), INK, o.right);
    }
    ctx.restore(); return c;
  }
  const fonts = s => document.fonts ? Promise.all([face(SERIF, 62), face(SANS, 30), face(SANS, 30, 700)].map(f => document.fonts.load(f, s + ' CoordiGo'))).catch(() => {}) : Promise.resolve();
  const image = (p, o, scale = 1) => { const c = document.createElement('canvas'); c.width = W * scale; c.height = H * scale; const ctx = c.getContext('2d'); ctx.scale(scale, scale); c.fits = draw(ctx, p, o); return c; };
  window.CoCard = { draw, sheet, image, fonts, ready: iconReady, rtl, plain, pick, L };

  // MARK: The page in the reader's language
  if (L !== 'en') document.querySelectorAll('[data-c]').forEach(e => { const s = say(e.dataset.c); if (s) { e.textContent = s; e.lang = L; if (L === 'ar' && e.dataset.c !== 'cards') e.dir = 'rtl'; } });
  const data = $('card'), form = $('cardForm'); if (!data || !form) return;
  const P = JSON.parse(data.textContent), own = P.words || {}, cover = plain(pick(own.m, L)), name = pick(own.t, L);
  const field = n => form.elements[n];
  field('words').placeholder = cover; form.lang = L; if (L === 'ar') form.dir = 'rtl';
  if (L !== 'en' && name) { $('cardName').textContent = say('of').replace('{t}', name); $('cardName').lang = L; }
  const LETTER = ['US', 'CA', 'MX', 'PH', 'PR', 'CL', 'CO', 'VE', 'GT', 'CR', 'PA', 'DO', 'SV', 'NI', 'HN', 'BZ'];
  const paper = LETTER.includes(((navigator.language || 'en-US').split('-')[1] || 'US').toUpperCase()) ? 'letter' : 'a4';

  // "For Emma" in the language of what is typed: someone reading the page in Korean may write a card in English
  const LATIN = ['en', 'de', 'es', 'fr', 'it', 'pt-BR', 'nl', 'sv', 'tr', 'vi', 'id'];
  function typed() {
    const get = n => field(n).value.replace(/[ \t]+/g, ' ').trim(), to = get('to'), words = get('words').replace(/\n{3,}/g, '\n\n'), from = get('from');
    const latin = !LATIN.includes(L) && words && /^[\u0000-\u024F\u2000-\u206F]*$/.test(to + words);
    return { to: to && say('for', latin ? 'en' : L).replace('{n}', to), words, from, any: !!(to || words || from) };
  }
  const forImage = t => { const words = t.words || cover; return { ...t, words, right: rtl(words) }; };
  const track = (n, props) => import('/trace/track.js').then(m => m.track(n, { id: P.id, ...props })).catch(() => {});

  // MARK: Drawing as it is typed; the image to send is made right behind it, so that Send answers at once (a phone opens its
  // share sheet only straight after a tap)
  const box = $('cardView'), view = document.createElement('canvas'); view.setAttribute('role', 'img');
  let made = null, doc = null, turn = 0, timer = 0;
  const key = () => JSON.stringify(typed());
  const blob = c => new Promise(ok => c.toBlob(ok, 'image/png'));
  async function makeImage() { const k = key(); if (made && made.key === k) return made; const f = new File([await blob(image(P, forImage(typed())))], P.file + '.png', { type: 'image/png' }); made = { key: k, file: f }; return made; }
  async function show() {
    const n = ++turn, t = typed(), o = forImage(t);
    await Promise.all([fonts(o.to + o.words + o.from), iconReady]); if (n !== turn) return;
    const scale = Math.min(1, Math.max(0.6, box.clientWidth * Math.min(devicePixelRatio || 1, 2) / W));
    view.width = W * scale; view.height = H * scale; const ctx = view.getContext('2d'); ctx.scale(scale, scale); draw(ctx, P, o);
    view.setAttribute('aria-label', [o.to, o.words, o.from].filter(Boolean).join('. '));
    if (!view.isConnected) box.replaceChildren(view);
    clearTimeout(timer); timer = setTimeout(() => { if (n === turn) makeImage(); }, 250);
  }
  const status = s => { $('cardStatus').textContent = s; };
  const canSend = f => !!(navigator.share && navigator.canShare && navigator.canShare({ files: [f] }));
  // where the browser cannot hand a picture to another app, the button says what it does instead
  if (!canSend(new File([''], 'card.png', { type: 'image/png' }))) { $('cardSend').textContent = say('save'); $('cardSave').hidden = true; }
  const keep = f => { const a = document.createElement('a'); a.href = URL.createObjectURL(f); a.download = f.name; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); };
  async function save() { const m = await makeImage(); keep(m.file); status(say('saved')); track('card_save', { own: typed().words ? 1 : 0 }); }
  $('cardSend').addEventListener('click', async () => {
    const ready = made && made.key === key(); status(ready ? '' : say('busy'));
    const mine = typed().words ? 1 : 0, m = ready ? made : await makeImage(); status('');
    if (!canSend(m.file)) return save();
    try { await navigator.share({ files: [m.file] }); track('card_send', { own: mine }); } catch (e) { if (!e || e.name !== 'AbortError') save(); }
  });
  $('cardSave').addEventListener('click', e => { e.preventDefault(); save(); });

  // MARK: Print: a PDF of the sheet in the browser's own viewer, in a tab opened at the tap
  let lib = null;
  const loadPDF = () => lib || (lib = new Promise((ok, fail) => {
    const s = document.createElement('script'); s.src = 'https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js';
    s.onload = () => ok(window.jspdf); s.onerror = () => { lib = null; fail(new Error('jsPDF')); }; document.head.appendChild(s);
  }));
  async function pdf() {
    const k = key(); if (doc && doc.key === k) return doc;
    const t = typed(); await Promise.all([fonts(t.to + t.words + t.from + cover), iconReady]);
    const j = await loadPDF(), c = sheet(P, { ...t, cover, coverRight: rtl(cover), right: rtl(t.words || t.to || cover) }, paper), d = new j.jsPDF({ unit: 'pt', format: SIZE[paper], compress: true });
    d.addImage(c.toDataURL('image/jpeg', 0.95), 'JPEG', 0, 0, ...SIZE[paper]); d.setProperties({ title: $('cardName').textContent });
    doc = { key: k, blob: d.output('blob') }; return doc;
  }
  window.CoCard.pdf = pdf; window.CoCard.typed = typed;
  const print = $('cardPrint');
  for (const e of ['pointerenter', 'focus']) print.addEventListener(e, () => { loadPDF().catch(() => {}); }, { once: true });
  print.addEventListener('click', async () => {
    const tab = window.open('', '_blank'), was = print.textContent; print.disabled = true; print.textContent = say('busy'); status('');
    try { const url = URL.createObjectURL((await pdf()).blob); if (tab) tab.location.href = url; else location.href = url; track('card_print', { own: typed().words ? 1 : 0 }); }
    catch (e) { if (tab) tab.close(); keep((await makeImage()).file); status(say('saved')); }
    finally { print.disabled = false; print.textContent = was; }
  });
  form.addEventListener('submit', e => e.preventDefault());
  let wait = 0; form.addEventListener('input', () => { clearTimeout(wait); wait = setTimeout(show, 60); status(''); });
  addEventListener('resize', () => { clearTimeout(wait); wait = setTimeout(show, 200); });
  show();
})();
