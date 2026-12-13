"""Draws the site icons and the link-preview image: the custom Sprinter crag van parked at the red boulder.

Run by .github/workflows/icons.yml, which commits the PNGs to the repo root:
  og-image.png (1200x630), icon-512.png, icon-192.png, apple-touch-icon.png (180).
Usage: python scripts/make_icons.py <font_dir> <out_dir>
"""
import math
import os
import re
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


# Same drawing as VAN_ART in index.html: a custom high-roof Sprinter (94 x 44 units, facing right).
# r = rounded rect [x, y, w, h, radius], c = circle [cx, cy, r], p = SVG path (M/L/Q/Z), l = line [x1, y1, x2, y2, width]
VAN_ART = [["r", 8, 7.6, 58, 1, 0.5, "#8C9099"], ["r", 12, 8, 0.9, 1.4, 0, "#8C9099"], ["r", 38, 8, 0.9, 1.4, 0, "#8C9099"], ["r", 62, 8, 0.9, 1.4, 0, "#8C9099"], ["r", 10, 2.4, 22, 5.2, 1.2, "#3A3B3E"], ["r", 16, 2.4, 1.2, 5.2, 0, "#22B8CF"], ["r", 25, 2.4, 1.2, 5.2, 0, "#22B8CF"], ["r", 34, 3.6, 16, 4, 1, "#22B8CF"], ["r", 58, 6.1, 9, 1.5, 0.5, "#2A2B2E"], ["c", 60, 6.85, 0.45, "#FFE29A"], ["c", 62.5, 6.85, 0.45, "#FFE29A"], ["c", 65, 6.85, 0.45, "#FFE29A"], ["p", "M4 33 L4 11.6 Q4 9.4 6.4 9.4 L70.5 9.4 Q72.6 9.4 73.6 11.2 L79.6 20.6 Q80.6 22 82.6 22.4 L87.6 23.6 Q90.2 24.2 90.2 27 L90.2 33 Q90.2 35 88.2 35 L6 35 Q4 35 4 33 Z", "#E9E3D6"], ["p", "M4 28.6 L90.2 28.6 L90.2 33 Q90.2 35 88.2 35 L6 35 Q4 35 4 33 Z", "#3A3B3E"], ["r", 4, 25.4, 76, 1.4, 0, "#CDB48C"], ["p", "M80 25.4 L86 25.4 L84.5 26.8 L80 26.8 Z", "#CDB48C"], ["r", 10, 12.6, 20, 6.2, 3.1, "#1B1C1E"], ["r", 44, 12.6, 12.5, 7.8, 1.2, "#1B1C1E"], ["r", 61.5, 12.6, 8.7, 7.8, 0.4, "#1B1C1E"], ["p", "M71.6 11.8 L73 11.8 L78.4 20.4 L71.6 20.4 Z", "#1B1C1E"], ["l", 42.5, 10.4, 42.5, 28.4, 0.45, "#C9C2B4"], ["l", 58.4, 10.4, 58.4, 28.4, 0.45, "#C9C2B4"], ["l", 70.9, 11, 70.9, 28.4, 0.45, "#C9C2B4"], ["r", 55.2, 22, 2.2, 0.8, 0.4, "#8C9099"], ["r", 66.6, 21.6, 2, 0.8, 0.4, "#8C9099"], ["r", 70.6, 15, 1.8, 3, 0.6, "#2A2B2E"], ["p", "M86.4 24.2 L89.6 25 L89.6 26.6 L86.4 26.4 Z", "#FFE29A"], ["r", 88.6, 27.4, 1.6, 1.2, 0, "#1B1C1E"], ["r", 85.6, 32.4, 6, 2.4, 1, "#2A2B2E"], ["r", 1.4, 10, 0.8, 19, 0, "#8C9099"], ["r", 2.9, 10, 0.8, 19, 0, "#8C9099"], ["r", 1.4, 12.5, 2.3, 0.6, 0, "#8C9099"], ["r", 1.4, 16.5, 2.3, 0.6, 0, "#8C9099"], ["r", 1.4, 20.5, 2.3, 0.6, 0, "#8C9099"], ["r", 1.4, 24.5, 2.3, 0.6, 0, "#8C9099"], ["r", 4, 20, 1.2, 4, 0, "#C0392B"], ["r", 1.6, 32.4, 5, 2.4, 1, "#2A2B2E"], ["c", 20, 35, 8.2, "#1B1C1E"], ["c", 74, 35, 8.2, "#1B1C1E"]]
VAN_WHEELS, VAN_WHEEL_Y = (20, 74), 35
VAN_WHEEL = [[7.2, "#2A2B2E"], [4.4, "#1B1C1E"], [3.6, "#8C9099"], [1.2, "#3A3B3E"]]


def hexc(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def path_points(dstr):
    """Flatten an SVG path made of M, L, Q and Z into a point list."""
    toks = re.findall(r"[MLQZ]|-?[\d.]+", dstr)
    pts, i, cur = [], 0, (0.0, 0.0)
    while i < len(toks):
        c = toks[i]; i += 1
        if c in ("M", "L"):
            cur = (float(toks[i]), float(toks[i + 1])); i += 2; pts.append(cur)
        elif c == "Q":
            cx, cy, x, y = map(float, toks[i:i + 4]); i += 4
            x0, y0 = cur
            for k in range(1, 9):
                u = k / 8
                pts.append(((1 - u) ** 2 * x0 + 2 * (1 - u) * u * cx + u * u * x, (1 - u) ** 2 * y0 + 2 * (1 - u) * u * cy + u * u * y))
            cur = (x, y)
    return pts


def van(d, ox, oy, s):
    """The crag van (94 x 44 units). (ox, oy) = top-left, s = px per unit."""
    P = lambda pts: [(ox + x * s, oy + y * s) for x, y in pts]
    for a in VAN_ART:
        t, col = a[0], hexc(a[-1])
        if t == "r":
            x, y, w, h, r = a[1:6]
            d.rounded_rectangle(P([(x, y), (x + w, y + h)]), radius=max(0, int(r * s)), fill=col)
        elif t == "c":
            cx, cy, r = a[1:4]
            d.ellipse(P([(cx - r, cy - r), (cx + r, cy + r)]), fill=col)
        elif t == "p":
            d.polygon(P(path_points(a[1])), fill=col)
        elif t == "l":
            x1, y1, x2, y2, w = a[1:6]
            d.line(P([(x1, y1), (x2, y2)]), fill=col, width=max(1, int(w * s)))
    for cx in VAN_WHEELS:
        for r, c in VAN_WHEEL:
            d.ellipse(P([(cx - r, VAN_WHEEL_Y - r), (cx + r, VAN_WHEEL_Y + r)]), fill=hexc(c))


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
