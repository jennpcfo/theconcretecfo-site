"""Draws the site's share image and icons from the brand colours and the Red Hat Display typeface.

Writes, into site/:
  og.png                1200x630 share image for Facebook and other link previews
  favicon.svg           the "CFO" mark, letters as outlines (no font needed to show it)
  favicon-32.png, favicon-16.png, favicon.ico, apple-touch-icon.png (180x180)

Run it again only when the headline, brand or colours change:
  python3 -I tools/og.py        (needs Pillow and fontTools: pip install Pillow fonttools)

The typeface is tools/fonts/RedHatDisplay[wght].ttf (SIL Open Font License, tools/fonts/OFL.txt).
"""

import os
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
FONT = os.path.join(ROOT, "tools", "fonts", "RedHatDisplay[wght].ttf")

# Pour Profit's look (Jenn, 2026-12-09): charcoal and gold, Big Shoulders Display for the share image's words.
NAVY = "#111313"   # was navy; the name is kept so the icon code reads the same
AMBER = "#ffd35f"  # bright gold
GOLD = "#e0a51e"
WHITE = "#f1f1ec"
SOFT = "#b9bbb5"
LINE = "#353938"
DISPLAY = os.path.join(SITE, "fonts", "big-shoulders-display-1.woff2")
MONO = os.path.join(SITE, "fonts", "ibm-plex-mono-2.woff2")
EMBLEM = os.path.join(SITE, "emblem-128.png")

HEADLINE = "What does it cost you just to get out of bed?"
BRAND = "The Concrete CFO"
BYLINE = "FROM POUR PROFIT CFO GROUP"
EYEBROW = "For concrete contractors"
DOMAIN = "theconcretecfo.com"
MARK = "CFO"


def font(size, weight):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([weight])
    return f


def wrap(draw, text, f, width):
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if draw.textlength(trial, font=f) <= width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    lines.append(line)
    return lines


def disp(size, weight=900):
    f = ImageFont.truetype(DISPLAY, size)
    try: f.set_variation_by_axes([weight])
    except Exception: pass
    return f


def share_image():
    W, H, PAD = 1200, 630, 72
    img = Image.new("RGB", (W, H), "#080909")
    d = ImageDraw.Draw(img)
    # a soft gold glow from the top, as on pourprofitcfo.com
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((W * 0.15, -H * 0.9, W * 0.85, H * 0.55), fill=40)
    from PIL import ImageFilter
    img.paste(Image.new("RGB", (W, H), "#ffd35f"), (0, 0), glow.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(img)

    # Wordmark, top left, as in the site header: emblem, THE CONCRETE CFO, FROM POUR PROFIT CFO GROUP.
    em = Image.open(EMBLEM).convert("RGBA").resize((76, 76), Image.LANCZOS)
    img.paste(em, (PAD, 46), em)
    d.text((PAD + 92, 50), BRAND.upper(), font=disp(46), fill=WHITE)
    d.text((PAD + 94, 102), BYLINE, font=ImageFont.truetype(MONO, 17), fill=AMBER)

    # Gold accent bar, then the eyebrow and the headline, in capitals like the site's headings.
    d.rectangle((PAD, 172, PAD + 72, 178), fill=GOLD)
    d.text((PAD, 196), EYEBROW.upper(), font=ImageFont.truetype(MONO, 22), fill=AMBER)
    size = 104
    while True:
        hf = disp(size)
        lines = wrap(d, HEADLINE.upper(), hf, W - 2 * PAD)
        if len(lines) <= 3 or size <= 64:
            break
        size -= 2
    y = 246
    for line in lines:
        d.text((PAD, y), line, font=hf, fill=WHITE)
        y += int(size * 0.98)

    # Domain, bottom right, above a thin rule.
    d.line((PAD, H - 78, W - PAD, H - 78), fill=LINE, width=2)
    df = ImageFont.truetype(MONO, 22)
    d.text((W - PAD - d.textlength(DOMAIN, font=df), H - 60), DOMAIN, font=df, fill=SOFT)

    img.save(os.path.join(SITE, "og.png"), optimize=True)


def mark_png(px):
    """The CFO mark at px x px, drawn at 4x then scaled down for smooth edges."""
    s = px * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, s - 1, s - 1), radius=int(s * 0.2), fill=NAVY)
    size = int(s * 0.5)
    while True:
        f = font(size, 900)
        l, t, r, b = d.textbbox((0, 0), MARK, font=f)
        if r - l <= s * 0.8:
            break
        size -= 1
    d.text(((s - (r - l)) / 2 - l, (s - (b - t)) / 2 - t), MARK, font=f, fill=AMBER)
    return img.resize((px, px), Image.LANCZOS)


def mark_svg():
    """favicon.svg with the letters turned into outlines, so it looks the same without the font."""
    tt = instantiateVariableFont(TTFont(FONT), {"wght": 900})
    glyphs, cmap = tt.getGlyphSet(), tt.getBestCmap()
    upm = tt["head"].unitsPerEm
    hmtx = tt["hmtx"]
    names = [cmap[ord(c)] for c in MARK]
    advance = sum(hmtx[n][0] for n in names)
    cap = tt["OS/2"].sCapHeight or int(upm * 0.7)

    box = 64
    scale = box * 0.8 / advance  # letters fill 80% of the width
    x0 = (box - advance * scale) / 2
    baseline = (box + cap * scale) / 2

    pen = SVGPathPen(glyphs, ntos=lambda v: ("%.2f" % v).rstrip("0").rstrip("."))
    x = 0
    for n in names:
        # Font units are y-up; SVG is y-down. Flip, scale and move into place.
        tp = TransformPen(pen, (scale, 0, 0, -scale, x0 + x * scale, baseline))
        glyphs[n].draw(tp)
        x += hmtx[n][0]
    path = pen.getCommands()
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        f'<rect width="64" height="64" rx="13" fill="{NAVY}"/>'
        f'<path fill="{AMBER}" d="{path}"/></svg>\n'
    )
    with open(os.path.join(SITE, "favicon.svg"), "w") as fh:
        fh.write(svg)


def icons():
    mark_png(32).save(os.path.join(SITE, "favicon-32.png"), optimize=True)
    mark_png(16).save(os.path.join(SITE, "favicon-16.png"), optimize=True)
    mark_png(48).save(os.path.join(SITE, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
    # Apple draws its own rounded corners and needs no transparency: a full navy square.
    a = Image.new("RGB", (180, 180), NAVY)
    m = mark_png(180)
    a.paste(m, (0, 0), m)
    a.save(os.path.join(SITE, "apple-touch-icon.png"), optimize=True)


if __name__ == "__main__":
    if not os.path.exists(FONT):
        sys.exit(f"missing {FONT}")
    share_image()
    mark_svg()
    icons()
    print("wrote og.png, favicon.svg, favicon-32.png, favicon-16.png, favicon.ico, apple-touch-icon.png")
