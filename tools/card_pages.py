"""/cards/: every picture as a card with the reader's own words, to send or to print (founder 2026-12-23, RDM-co-web-cards).

Called by tools/library-pages.py, which has the pictures, their words and the page's shell. Writes /cards/ (paged), /cards/<occasion>/ and
/cards/<id>/ and answers their sitemap lines. The lists' images are made by tools/card-files.py from the pages; cards/card.js does the rest."""
import html, json, os, re, shutil
from occasions import FIRST, OCCASIONS
from picture import dots, ground, lines
import site_parts
PER = 16
esc = lambda s: html.escape(s, quote=True)
plain = lambda s: re.sub('[\U0001F000-\U0001FFFF\u2600-\u27BF\uFE0F\u200D]', '', s or '').strip()
heading = lambda t: ' '.join(w if i and w in ('of', 'the', 'a', 'an', 'on', 'in', 'with', 'and', 'at', 'to', 'under', 'for', 'by') else w[0].upper() + w[1:] for i, w in enumerate(t.split()))   # Monarch Butterfly
NAMES = {'thank-you': 'Thank you', 'thinking-of-you': 'Thinking of you', 'good-luck': 'Good luck', 'get-well': 'Get well', 'just-because': 'Just because', 'easter': 'Easter and spring'}
label = lambda o: NAMES.get(o['slug'], o['name'])

def write(root, origin, head, body, newest, own_words, slug):
    base = os.path.join(root, 'cards'); os.makedirs(base, exist_ok=True)
    for name in os.listdir(base):
        q = os.path.join(base, name)
        if os.path.isdir(q) and name != 'files': shutil.rmtree(q)
    by_id = {d['id']: d for d in newest}; own = {}
    for o in OCCASIONS:
        o['pics'] = [by_id[i] for i in o['ids'].split()]
        assert o['slug'] not in by_id and not o['slug'].isdigit(), o['slug']
        for d in o['pics']: own.setdefault(d['id'], o)
    order = [by_id[i] for i in FIRST] + [d for d in newest if d['id'] not in FIRST]; count = -(-len(order) // PER)
    message = lambda d: plain(own_words[d['id']]['m']['en-US'])
    image = lambda d: f'/cards/files/{slug(d["title"]) or d["id"]}-card-{d["id"]}.webp'
    alt = lambda d: f'{d["title"]} card: “{message(d)}”, from CoordiGo'
    crumbs = lambda *c: {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': origin + u} for i, (n, u) in enumerate(c)]}
    scripts = '\n<script src="/cards/words.js"></script>\n<script src="/cards/card.js"></script>'
    def save(path, page, extra=''):
        out = os.path.join(root, path.strip('/'), 'index.html'); os.makedirs(os.path.dirname(out), exist_ok=True)
        a = '<script src="/site-menu.js"></script>'; assert page.count(a) == 1
        open(out, 'w').write(page.replace(a, a + extra + scripts))
    def tile(d, lazy=True):
        return (f'<a class="card" href="/cards/{d["id"]}/"><img src="{image(d)}" width="900" height="1200"{" loading=" + chr(34) + "lazy" + chr(34) if lazy else ""} alt="{esc(alt(d))}"></a>')
    def reasons(cur=None, last=False):
        return (f'<nav class="themes{" last" if last else ""}" aria-label="Occasions">'
                + ''.join(f'<a href="/cards/{o["slug"]}/" data-c="o-{o["slug"]}">{esc(label(o))}</a>' for o in OCCASIONS if o is not cur) + '</nav>')
    band = lambda h1, key, p: f'<div class="band"><div><h1 data-c="{key}">{esc(h1)}</h1><p data-c="sub">{esc(p)}</p></div></div>\n'
    SUB = 'Pick a picture, write your words, then send it or print it. Free.'
    urls = []
    def listed(path, pics): urls.append(f'  <url><loc>{origin}{path}</loc>' + ''.join(f'<image:image><image:loc>{origin}{image(d)}</image:loc></image:image>' for d in pics) + '</url>')

    for k in range(1, count + 1):
        items = order[(k - 1) * PER: k * PER]; path = '/cards/' if k == 1 else f'/cards/{k}/'; names = [d['title'] for d in items]
        at = lambda i: '/cards/' if i == 1 else f'/cards/{i}/'
        walk = ((f'<a href="{at(k - 1)}" rel="prev" aria-label="Previous page">←</a>' if k > 1 else '<span class="gap"></span>') + f'<span>{k} / {count}</span>'
                + (f'<a href="{at(k + 1)}" rel="next" aria-label="Next page">→</a>' if k < count else '<span class="gap"></span>'))
        title = 'Free Cards to Write, Send or Print · CoordiGo' if k == 1 else f'{names[0]}, {names[1]} and more · Free cards, page {k} · CoordiGo'
        desc = ('Free cards with a picture and your own words: birthday, Valentine’s Day, thank you, get well and more. Send one as an image or print it and fold it. No sign-up.'
                if k == 1 else f'Free cards to write, send or print, page {k}: {", ".join(names[:-1])} and {names[-1]}.')
        ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Cards' if k == 1 else f'Cards, page {k}', 'url': origin + path, 'description': desc, 'isPartOf': {'@id': origin + '/#site'}}
        inner = f'\n  <section class="hub">\n    {reasons()}\n    <div class="picks">{"".join(tile(d, i > 5) for i, d in enumerate(items))}</div>\n    <nav class="walk" aria-label="Pages">{walk}</nav>\n  </section>\n'
        save(path, head(title, desc, path, image(items[0]), ld) + body(inner, 'cards', band('Cards', 'cards', SUB), 'web-co-cards')); listed(path, items)

    for o in OCCASIONS:
        path = f'/cards/{o["slug"]}/'; n = o['name']; h1 = f'{label(o)} cards'
        title = f'Free {n} Cards · Write, Send or Print · CoordiGo'
        some = [d['title'] for d in o['pics'][:4]]
        desc = f'Free {n if o["slug"] in ("valentines-day", "christmas", "new-year", "easter", "halloween", "thanksgiving") else n.lower()} cards with your own words: {", ".join(some[:-1])} and {some[-1]}. Send as an image, or print one page and fold it. No sign-up.'
        ld = {'@context': 'https://schema.org', '@graph': [
            {'@type': 'CollectionPage', 'name': h1, 'url': origin + path, 'description': desc, 'image': origin + image(o['pics'][0]), 'isPartOf': {'@id': origin + '/#site'},
             'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': d['title'], 'url': f'{origin}/cards/{d["id"]}/'} for i, d in enumerate(o['pics'])]}},
            crumbs(('Cards', '/cards/'), (h1, path))]}
        inner = f'\n  <section class="hub">\n    <div class="picks">{"".join(tile(d, i > 5) for i, d in enumerate(o["pics"]))}</div>\n    <h2 data-c="cards">More cards</h2>\n    {reasons(o, True)}\n  </section>\n'
        save(path, head(title, desc, path, image(o['pics'][0]), ld) + body(inner, 'cards', band(h1, 'o-' + o['slug'], o['sub']), 'web-co-cards')); listed(path, o['pics'])

    for i, d in enumerate(newest):
        T, m, o, path = d['title'], message(d), own.get(d['id']), f'/cards/{d["id"]}/'; bg, ink, seam = ground(d)
        data = {'id': d['id'], 'file': f'{slug(T) or d["id"]}-card', 'bg': bg, 'ink': ink, 'seam': seam, 'fills': [['#%02x%02x%02x' % tuple(f['color']), f['d']] for f in d['fills']],
                'lines': lines(d), 'dots': dots(d), 'words': {k: own_words[d['id']][k] for k in 'tm'}}
        pool = o['pics'] if o else newest; at = pool.index(d); near = (pool[at + 1:] + pool[:at])[:6]
        title = f'{heading(T)} Card · Write Your Own Words, Send or Print Free · CoordiGo'
        desc = f'Free {T[0].lower() + T[1:] if T.split()[0] in ("The",) else T} card: “{m}” Write your own words, send it as an image or print one page and fold it twice. No sign-up.'
        ld = {'@context': 'https://schema.org', '@graph': [
            {'@type': 'CreativeWork', 'name': f'{T} card', 'url': origin + path, 'description': desc, 'isAccessibleForFree': True, 'genre': 'Greeting card', 'publisher': {'@id': 'https://swiftian.com/#org'},
             'isPartOf': {'@id': origin + '/#site'}, 'image': {'@type': 'ImageObject', 'contentUrl': origin + image(d), 'url': origin + image(d), 'caption': alt(d), 'creditText': 'CoordiGo',
                                                               'creator': {'@id': 'https://swiftian.com/#org'}, 'copyrightNotice': '© Swiftian Inc. · free to print and share'}},
            crumbs(('Cards', '/cards/'), *([(f'{label(o)} cards', f'/cards/{o["slug"]}/')] if o else []), (f'{T} card', path))]}
        more = (f'<h2><a href="/cards/{o["slug"]}/" data-c="o-{o["slug"]}">{esc(label(o))} cards</a></h2>' if o else '<h2><a href="/cards/" data-c="cards">More cards</a></h2>')
        en = lambda k: site_parts.WORDS['en'][k]
        inner = f'''
  <section class="write">
    <div class="view" id="cardView"><img src="{image(d)}" width="900" height="1200" fetchpriority="high" alt="{esc(alt(d))}"></div>
    <form id="cardForm">
      <h1 id="cardName">{esc(T)} card</h1>
      <div class="two"><label><span data-c="to">To</span><input name="to" type="text" maxlength="40" autocomplete="off"></label>
      <label><span data-c="from">From</span><input name="from" type="text" maxlength="40" autocomplete="off"></label></div>
      <label><span data-c="words">Your words</span><textarea name="words" rows="4" maxlength="220" placeholder="{esc(m)}"></textarea></label>
      <div class="acts"><button class="act primary" id="cardSend" type="button" data-c="send">Send</button><button class="act" id="cardPrint" type="button" data-c="print">Print</button></div>
      <p class="quiet" id="cardStatus" role="status"></p>
      <p class="quiet"><span data-c="note">Free. Your words stay on this device.</span> <span data-c="fold">Prints on one side of one sheet. Fold it in half, then in half again.</span></p>
      <p class="quiet"><a id="cardSave" href="{image(d)}" download data-c="save">Save the picture</a></p>
      <a class="secret" data-apple data-store="web-co-cards-secret" href="{site_parts.STORE}web-co-cards-secret"><img src="/art/icon-512.png" width="46" height="46" alt=""><span><b data-c="secret">Make it a secret</b><span data-c="secretSub">In the app, they draw the picture to read your words.</span></span></a>
      <p class="same"><span data-c="also">The same picture</span><a href="/library/{d["id"]}/" data-m="cd">{en("cd")}</a><a href="/cross-stitch/{d["id"]}/" data-m="cs">{en("cs")}</a></p>
    </form>
  </section>
  <section class="more-row">{more}
    <div class="row">{"".join(tile(e) for e in near)}</div></section>
'''
        save(path, head(title, desc, path, image(d), ld) + body(inner, 'cards', '', 'web-co-cards'),
             f'\n<script type="application/json" id="card">{json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<" + chr(92) + "/")}</script>')
        listed(path, [d])
    json.dump({d['id']: image(d) for d in newest}, open(os.path.join(root, 'tools/card-files.json'), 'w'), indent=1)
    missing = [d['id'] for d in newest if not os.path.exists(os.path.join(root, image(d).strip('/')))]
    print(f'cards: {len(newest)} cards, {count} pages, {len(OCCASIONS)} occasions' + (f' · {len(missing)} images missing: run tools/card-files.py' if missing else ''))
    return urls
