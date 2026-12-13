"""Draws the site icons and the link-preview image.

Run by .github/workflows/icons.yml, which commits the PNGs to the repo root:
  og-image.png (1200x630), icon-512.png, icon-192.png, apple-touch-icon.png (180).
Usage: python scripts/make_icons.py <font_dir> <out_dir>
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROCK = (27, 28, 30)        # site black
STONE = (74, 76, 82)
STONE_LIT = (104, 107, 115)
STONE_DARK = (52, 54, 58)
CYAN = (34, 184, 207)
CHALK = (245, 242, 236)
CREW = [(230, 81, 0), (31, 95, 173), (46, 139, 58), (156, 39, 176), (255, 199, 44)]
SS = 4  # supersample


def topo(d, w, h, cx, cy, step, color, width):
    r = step
    while r < max(w, h) * 1.6:
        wob = []
        for k in range(181):
            a = k / 180 * 2 * math.pi
            rr = r * (1 + 0.06 * math.sin(3 * a + r * 0.01) + 0.035 * math.sin(5 * a + 1.3))
            wob.append((cx + rr * math.cos(a), cy + rr * 0.82 * math.sin(a)))
        d.line(wob, fill=color, width=width)
        r += step


def boulder(d, ox, oy, s):
    """Boulder with a climber near the top and a cyan flag on the summit. (ox, oy) = bottom-left, s = scale."""
    P = lambda pts: [(ox + x * s, oy - y * s) for x, y in pts]
    d.polygon(P([(0, 0), (14, 52), (38, 88), (62, 100), (86, 82), (104, 46), (116, 0)]), fill=STONE)
    d.polygon(P([(62, 100), (86, 82), (104, 46), (116, 0), (70, 0), (66, 40)]), fill=STONE_DARK)
    d.polygon(P([(14, 52), (38, 88), (62, 100), (66, 40), (40, 30)]), fill=STONE_LIT)
    # flag
    d.line(P([(62, 100), (62, 132)]), fill=CHALK, width=max(2, int(2.6 * s)))
    d.polygon(P([(62, 132), (84, 125), (62, 118)]), fill=CYAN)
    # climber on the left face, reaching up
    lw = max(2, int(3.2 * s))
    hx, hy = 34, 78
    d.ellipse(P([(hx - 4.5, hy + 4.5), (hx + 4.5, hy - 4.5)]), fill=CHALK)
    d.line(P([(hx - 1, hy - 4), (hx - 5, hy - 20)]), fill=CHALK, width=lw)          # torso
    d.line(P([(hx - 1.5, hy - 7), (hx + 6, hy + 8)]), fill=CHALK, width=lw)          # arm up
    d.line(P([(hx - 1.5, hy - 7), (hx - 10, hy - 2)]), fill=CHALK, width=lw)         # arm out
    d.line(P([(hx - 5, hy - 20), (hx + 4, hy - 19), (hx + 3, hy - 29)]), fill=CHALK, width=lw, joint="curve")   # high-step
    d.line(P([(hx - 5, hy - 20), (hx - 11, hy - 28), (hx - 10, hy - 38)]), fill=CHALK, width=lw, joint="curve")  # straight-ish leg
    d.ellipse(P([(hx - 3.5, hy + 6.5), (hx + 3.5, hy + 2.5)]), fill=CYAN)            # helmet


def icon(size, font_dir):
    W = size * SS
    im = Image.new("RGB", (W, W), ROCK)
    d = ImageDraw.Draw(im)
    topo(d, W, W, W * 0.72, W * 0.2, W * 0.09, (40, 42, 45), max(1, W // 160))
    s = W / 170
    boulder(d, W * 0.5 - 58 * s, W * 0.82, s)
    d.rectangle([W * 0.12, W * 0.82, W * 0.88, W * 0.82 + W * 0.018], fill=CYAN)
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
    d.text((x0, 150 * SS), "CLIMBING", font=title, fill=(255, 255, 255))
    d.text((x0, 258 * SS), "TRACKER", font=title, fill=(255, 255, 255))
    d.rectangle([x0, 386 * SS, x0 + 90 * SS, 394 * SS], fill=CYAN)
    d.text((x0, 420 * SS), "SENDS · PBS · TRIPS · CRAGS", font=mono, fill=(170, 174, 182))
    for k, c in enumerate(CREW):
        cx = x0 + 11 * SS + k * 34 * SS
        d.ellipse([cx - 11 * SS, 500 * SS, cx + 11 * SS, 522 * SS], fill=c)
    s = 2.9 * SS
    boulder(d, 790 * SS, 560 * SS, s)
    d.rectangle([740 * SS, 560 * SS, 1140 * SS, 566 * SS], fill=CYAN)
    return im.resize((1200, 630), Image.LANCZOS)


if __name__ == "__main__":
    font_dir, out = sys.argv[1], sys.argv[2]
    og(font_dir).save(os.path.join(out, "og-image.png"))
    big = icon(512, font_dir)
    big.save(os.path.join(out, "icon-512.png"))
    big.resize((192, 192), Image.LANCZOS).save(os.path.join(out, "icon-192.png"))
    big.resize((180, 180), Image.LANCZOS).save(os.path.join(out, "apple-touch-icon.png"))
    print("icons written")
