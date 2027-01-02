# New Library pictures on the site

The site's Library is a copy of the app's. #325-#444 went up before the app that carries them, on the founder's word (2027-01-03,
RDM-co-lines-like-quotes): the site advertises the app. So no page says that the app on sale has them. The repository is public:
a branch with pictures the founder has not passed stays on the Mac.

1. `tools/themes.py`: give each new id a theme. `library-pages.py` stops when one has none.
2. Python 3.12+ with Pillow (`~/Projects/coordigo-engine/.venv/bin` first in PATH).
3. `tools/library-sync.sh ~/Projects/Coordigo <ref>` - writes each picture's page, then stops for the images the lists need. Expected.
4. `tools/page-files.py`, `tools/drawing-files.py --ids <new>`, `tools/stitch-hoops.py --ids <new>`, then `tools/library-sync.sh` again,
   then `tools/card-files.py --ids <new>`.
5. `tools/turn-library.py ~/Projects/Coordigo <ref>` (always name the ref).
6. Checks: `tools/worksheet-check.py`, the same with `--kind stitch`, `node tools/turn-check.mjs <Coordigo scripts/web-turn-reference.sh output> <Coordigo library.json>`, `node tools/player-check.mjs`; after the push `--live`.

Do not run Coordigo's `scripts/web-landing.py` (it writes the English home over the 18 translated ones) and not
`scripts/printables-kit.py` before this is merged (it copies the site's charts over the app's).
