"""Draws the site icons and the link-preview image: the tan crag van parked at the red boulder.

Run by .github/workflows/icons.yml, which commits the PNGs to the repo root:
  og-image.png (1200x630), icon-512.png, icon-192.png, apple-touch-icon.png (180).
Usage: python scripts/make_icons.py <font_dir> <out_dir>
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROCK = (27, 28, 30)          # site black
TOPO = (40, 42, 45)
CYAN = (34, 184, 207)
CHALK = (244, 241, 234)
TAN, TAN_DK = (205, 180, 140), (169, 142, 102)
GREY, DARK = (140, 144, 153), (58, 59, 62)
SAND, SAND_LIT, SAND_TOP, SAND_DK, VARNISH = (194, 105, 63), (224, 144, 94), (242, 180, 134), (143, 74, 44), (91, 52, 35)
SCRUB, SCRUB_DK = (94, 140, 74), (78, 122, 62)
CREW = [(230, 81, 0), (31, 95, 173), (46, 139, 58), (156, 39, 176), (255, 199, 44)]
SS = 4  # supersample


def topo(d, w, h, cx, cy, step, color, width):
    r = step
    while r < max(w, h) * 1.6:
        pts = []
        for k in range(181):
            a = k / 180 * 2 * math.pi
            rr = r * (1 + 0.06 * math.sin(3 * a + r * 0.01) + 0.035 * math.sin(5 * a + 1.3))
            pts.append((cx + rr * math.cos(a), cy + rr * 0.82 * math.sin(a)))
        d.line(pts, fill=color, width=width)
        r += step


def boulder(d, ox, oy, s):
    """Red sandstone boulder from the site header (70 x 40 units). (ox, oy) = top-left, s = px per unit."""
    P = lambda pts: [(ox + x * s, oy + y * s) for x, y in pts]
    d.polygon(P([(2, 40), (6, 27), (16, 15), (30, 8), (44, 7), (56, 12), (64, 22), (68, 32), (70, 40)]), fill=SAND)
    d.polygon(P([(44, 7), (56, 12), (64, 22), (68, 32), (70, 40), (46, 40), (48, 24)]), fill=SAND_DK)
    d.polygon(P([(16, 15), (30, 8), (44, 7), (48, 24), (34, 27), (20, 26)]), fill=SAND_LIT)
    d.polygon(P([(30, 8), (44, 7), (40, 11), (31, 12)]), fill=SAND_TOP)
    for a, b in [((52, 14), (53, 30)), ((57, 17), (58.5, 34)), ((61, 22), (62, 36))]:
        d.line(P([a, b]), fill=VARNISH, width=max(1, int(1.3 * s)))
    for cx, cy, r in [(26, 18, 1.3), (33, 14, 1.1), (38, 19, 1.0)]:
        d.ellipse(P([(cx - r, cy - r), (cx + r, cy + r)]), fill=CHALK)
    d.polygon(P([(0, 40), (2.5, 34), (5, 40), (6, 33), (9, 40)]), fill=SCRUB)
    d.polygon(P([(64, 40), (66, 35), (68, 40), (69, 36), (70, 40)]), fill=SCRUB_DK)
    d.rounded_rectangle(P([(14, 36.5), (30, 40)]), radius=max(1, int(s)), fill=CYAN)


def van(d, ox, oy, s):
    """Tan crag van from the site header (94 x 44 units). (ox, oy) = top-left, s = px per unit."""
    P = lambda pts: [(ox + x * s, oy + y * s) for x, y in pts]
    R = lambda x0, y0, x1, y1, r, c: d.rounded_rectangle(P([(x0, y0), (x1, y1)]), radius=max(1, int(r * s)), fill=c)
    # roof rack and two crash pads
    R(11, 6.6, 55, 7.8, 0.6, GREY)
    R(16, 7, 17, 9, 0, GREY); R(50, 7, 51, 9, 0, GREY)
    R(13, 1.6, 36, 6.6, 1.2, DARK)
    R(19, 1.6, 20.3, 6.6, 0, CYAN); R(29, 1.6, 30.3, 6.6, 0, CYAN)
    R(38, 2.8, 53, 6.6, 1, CYAN)
    body = [(4, 34), (4, 12), (5, 9.6), (7.4, 8.6), (56, 8.6), (59.2, 9.3), (61.5, 11), (70, 21), (82, 23.5),
            (86.2, 24.9), (88, 27.5), (88, 34), (87.4, 35.4), (86, 36), (6, 36), (4.6, 35.4)]
    d.polygon(P(body), fill=TAN)
    d.polygon(P([(4, 29), (88, 29), (88, 34), (87.4, 35.4), (86, 36), (6, 36), (4.6, 35.4), (4, 34)]), fill=TAN_DK)
    R(10, 12.5, 36, 21, 1.4, ROCK)
    d.polygon(P([(50, 12.5), (59.5, 12.5), (67, 21), (50, 21)]), fill=ROCK)
    d.line(P([(46, 10), (46, 35)]), fill=TAN_DK, width=max(1, int(0.6 * s)))
    R(64, 16.6, 66.2, 20, 0.8, DARK)
    R(85.4, 25.4, 87.8, 27.4, 0.8, (255, 226, 154))
    R(4, 17, 5.4, 21, 0, (192, 57, 43))
    R(85, 33.4, 90, 35.6, 1, DARK); R(2.2, 33.4, 6.2, 35.6, 1, DARK)
    for cx in (20, 70):
        for r, c in [(7.6, ROCK), (6.2, (42, 43, 46)), (3.4, (154, 158, 166)), (1.1, DARK)]:
            d.ellipse(P([(cx - r, 36 - r), (cx + r, 36 + r)]), fill=c)


def trail(d, x0, x1, y, dash, gap, width, color):
    x = x0
    while x < x1:
        d.line([(x, y), (min(x + dash, x1), y)], fill=color, width=width)
        x += dash + gap


def icon(size):
    W = size * SS
    im = Image.new("RGB", (W, W), ROCK)
    d = ImageDraw.Draw(im)
    topo(d, W, W, W * 0.78, W * 0.16, W * 0.085, TOPO, max(1, W // 170))
    ground = W * 0.70
    bs = W / 100   # boulder: 70% of the width, behind on the right
    boulder(d, W * 0.27, ground - 40 * bs, bs)
    vs = W / 140   # van: parked in front on the left
    van(d, W * 0.05, ground - 42 * vs, vs)
    trail(d, 0, W, ground + W * 0.02, W * 0.045, W * 0.03, max(2, W // 110), (120, 122, 128))
    return im.resize((size, size), Image.LANCZOS)


def og(font_dir):
    W, H = 1200 * SS, 630 * SS
    im = Image.new("RGB", (W, H), ROCK)
    d = ImageDraw.Draw(im)
    topo(d, W, H, W * 0.86, H * 0.12, 70 * SS, (38, 40, 43), 2 * SS)
    d.rectangle([0, 0, W, 10 * SS], fill=CYAN)
    title = ImageFont.truetype(os.path.join(font_dir, "ArchivoBlack-Regular.ttf"), 96 * SS)
    mono = ImageFont.truetype(os.path.join(font_dir, "IBMPlexMono-Medium.ttf"), 30 * SS)
    x0 = 80 * SS
    d.text((x0, 120 * SS), "CLIMBING", font=title, fill=(255, 255, 255))
    d.text((x0, 228 * SS), "TRACKER", font=title, fill=(255, 255, 255))
    d.rectangle([x0, 356 * SS, x0 + 90 * SS, 364 * SS], fill=CYAN)
    d.text((x0, 390 * SS), "SENDS · PBS · TRIPS · CRAGS", font=mono, fill=(170, 174, 182))
    for k, c in enumerate(CREW):
        cx = x0 + 11 * SS + k * 34 * SS
        d.ellipse([cx - 11 * SS, 466 * SS, cx + 11 * SS, 488 * SS], fill=c)
    ground = 560 * SS
    trail(d, 0, W, ground + 6 * SS, 22 * SS, 16 * SS, 4 * SS, (110, 112, 118))
    boulder(d, 905 * SS, ground - 40 * 3.9 * SS, 3.9 * SS)
    van(d, 560 * SS, ground - 42 * 3.6 * SS, 3.6 * SS)
    return im.resize((1200, 630), Image.LANCZOS)


if __name__ == "__main__":
    font_dir, out = sys.argv[1], sys.argv[2]
    og(font_dir).save(os.path.join(out, "og-image.png"))
    big = icon(512)
    big.save(os.path.join(out, "icon-512.png"))
    big.resize((192, 192), Image.LANCZOS).save(os.path.join(out, "icon-192.png"))
    big.resize((180, 180), Image.LANCZOS).save(os.path.join(out, "apple-touch-icon.png"))
    print("icons written")
