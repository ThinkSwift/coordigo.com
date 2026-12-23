"""What a finished picture stands on: the color most of its lower edge has, for the words under it (tools/drawing-files.py, tools/card_pages.py)."""
import collections, re
from PIL import Image, ImageChops, ImageDraw
INK, LIGHT, PAPER = '#1b1917', '#fffdf8', (255, 253, 248)

def foot(d, n=300):
    """That color, and how much of the edge has it."""
    im = Image.new('RGB', (n, n), PAPER)
    for f in d['fills']:
        m = Image.new('1', (n, n), 0)
        for ring in re.findall(r'M([^MZ]+)Z', f['d']):
            v = [float(x) * n / 15 for x in re.findall(r'-?[\d.]+', ring)]
            one = Image.new('1', (n, n), 0); ImageDraw.Draw(one).polygon(list(zip(v[::2], v[1::2])), fill=1); m = ImageChops.logical_xor(m, one)
        im.paste(Image.new('RGB', (n, n), tuple(f['color'])), (0, 0), m)
    color, k = collections.Counter(im.getpixel((x, n - 4)) for x in range(2, n - 2)).most_common(1)[0]
    return color, k / (n - 4)
def luminance(c):
    a = [v / 255 / 12.92 if v / 255 <= .03928 else ((v / 255 + .055) / 1.055) ** 2.4 for v in c]
    return .2126 * a[0] + .7152 * a[1] + .0722 * a[2]
def ground(d):
    """(color, ink on it, whether a line parts it from the picture): light words on blue, brown, red, purple and the dark colors;
    a picture cut by the page's words gets a line there."""
    c, share = foot(d); return '#%02x%02x%02x' % c, INK if luminance(c) > .262 else LIGHT, share < .97
def lines(d): return ''.join('M' + 'L'.join(f'{x} {y}' for x, y in s) for s in d['segments'] if len(s) > 1)
def dots(d): return [s[0] for s in d['segments'] if len(s) == 1]
