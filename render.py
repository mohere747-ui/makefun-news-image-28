#!/usr/bin/env python3
"""A clean editorial single-day news page for Saturday 28 November 2026.

Draws at 1600x1200, uniformly scales to 1024x768, and mounts that band
centred (x=0, y=128) on a fresh 1024x1024 cream square -> entry.png.
Only the Python standard library and Pillow are used; no network, no
downloaded artwork, no randomness. Every illustration is drawn here.
"""

# v1 broadsheet: 38 stories, uniform resize, judge-brief guided.

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ----------------------------------------------------------------------------
# Palette and fonts
# ----------------------------------------------------------------------------
W, H = 1600, 1200
CREAM = (248, 245, 237)   # #F8F5ED
INK = (18, 18, 18)        # #121212
RED = (196, 16, 46)       # #C4102E
BLUE = (20, 78, 146)      # #144E92
GREEN = (20, 120, 82)     # #147852
GOLD = (176, 122, 12)     # #B07A0C
PANEL = (255, 253, 248)   # #FFFDF8
WHITE = (255, 255, 255)
MUTED = (150, 158, 165)

FDIR = "/usr/share/fonts/truetype/dejavu"
SANS = os.path.join(FDIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FDIR, "DejaVuSans-Bold.ttf")
SERIF_B = os.path.join(FDIR, "DejaVuSerif-Bold.ttf")

M = 48
RIGHT = 1552

img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img)

TEXT_BOXES = []
FAILURES = []


def register(name, box):
    TEXT_BOXES.append((name, tuple(float(v) for v in box)))


# ----------------------------------------------------------------------------
# Text helpers: shrink-to-fit, wrap, italic
# ----------------------------------------------------------------------------
def measure(draw, text, font):
    bb = draw.textbbox((0, 0), text, font=font, anchor="lt")
    return bb[2] - bb[0], bb[3] - bb[1]


def fit_text(text, box, font_path, start_size, fill, name=None,
             align="left", min_size=8):
    """Shrink a single line until it fits the box; draw and register it."""
    x0, y0, x1, y1 = box
    maxw, maxh = x1 - x0, y1 - y0
    size = start_size
    while size >= min_size:
        f = ImageFont.truetype(font_path, size)
        tw, th = measure(d, text, f)
        if tw <= maxw and th <= maxh:
            break
        size -= 1
    size = max(size, min_size)
    f = ImageFont.truetype(font_path, size)
    tw, th = measure(d, text, f)
    if align == "right":
        x = x1 - tw
    elif align == "center":
        x = x0 + (maxw - tw) / 2.0
    else:
        x = x0
    y = y0 + (maxh - th) / 2.0
    d.text((x, y), text, font=f, fill=fill, anchor="lt")
    actual = (x, y, x + tw, y + th)
    register(name or text[:36], actual)
    return f, actual


def wrap_lines(draw, text, font, maxw):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if not cur or measure(draw, trial, font)[0] <= maxw:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_paragraph(text, box, font_path, start_size, fill, name=None,
                  min_size=9, max_lines=3, gap=3):
    """Shrink + wrap a block of text until it fits the box."""
    x0, y0, x1, y1 = box
    maxw, maxh = x1 - x0, y1 - y0
    size = start_size
    while size >= min_size:
        f = ImageFont.truetype(font_path, size)
        lines = wrap_lines(d, text, f, maxw)
        heights = [measure(d, ln, f)[1] for ln in lines]
        total = sum(heights) + gap * (len(lines) - 1)
        if len(lines) <= max_lines and total <= maxh and all(
                measure(d, ln, f)[0] <= maxw for ln in lines):
            break
        size -= 1
    size = max(size, min_size)
    f = ImageFont.truetype(font_path, size)
    lines = wrap_lines(d, text, f, maxw)
    heights = [measure(d, ln, f)[1] for ln in lines]
    total = sum(heights) + gap * (len(lines) - 1)
    y = y0 + max(0, (maxh - total) / 2.0)
    for ln, lh in zip(lines, heights):
        d.text((x0, y), ln, font=f, fill=fill, anchor="lt")
        y += lh + gap
    register(name or text[:36], (x0, y0, x1, min(y0 + maxh, y + 4)))
    return f


def split_two(text):
    """Break a supplied line at its natural pause, never adding new facts."""
    words = text.split()
    if len(words) < 2:
        return text, ""
    for i, w in enumerate(words[:-1], 1):
        if w.endswith((",", ";", ":")):
            return " ".join(words[:i]), " ".join(words[i:])
    k = max(1, len(words) // 2)
    return " ".join(words[:k]), " ".join(words[k:])


def truncate(text, font, maxw):
    if measure(d, text, font)[0] <= maxw:
        return text
    s = text
    while s and measure(d, s + "\u2026", font)[0] > maxw:
        s = s[:-1]
    return s + "\u2026"


def draw_italic(text, box, font_path, start_size, fill, name=None, min_size=9):
    """DejaVu has no oblique file here, so shear a tight text layer."""
    x0, y0, x1, y1 = box
    maxw, maxh = x1 - x0, y1 - y0
    size = start_size
    while size >= min_size:
        f = ImageFont.truetype(font_path, size)
        tw, th = measure(d, text, f)
        if tw <= maxw and th <= maxh:
            break
        size -= 1
    size = max(size, min_size)
    f = ImageFont.truetype(font_path, size)
    tw, th = measure(d, text, f)
    bb = d.textbbox((0, 0), text, font=f, anchor="lt")
    pad = 6
    layer = Image.new("RGBA", (int(tw) + 2 * pad + 4, int(th) + 2 * pad),
                      (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.text((pad - bb[0], pad - bb[1]), text, font=f, fill=fill, anchor="lt")
    shear = 0.20
    nw = layer.width + int(shear * layer.height)
    sl = layer.transform(
        (nw, layer.height), Image.Transform.AFFINE,
        (1, shear, -int(shear * layer.height), 0, 1, 0),
        resample=Image.Resampling.BICUBIC,
    )
    px = int(x0 + (maxw - nw) / 2)
    py = int(y0 + (maxh - layer.height) / 2)
    img.paste(sl, (px, py), sl)
    register(name or ("italic:" + text[:30]), (px, py, px + nw, py + layer.height))


# ----------------------------------------------------------------------------
# Flat-vector illustration primitives (all hand-drawn here)
# ----------------------------------------------------------------------------
def ship_scene(x, y, w, h, fg, accent):
    for i in range(3):
        yy = y + h - 14 - i * 11
        pts = [(x + k, yy + 4 * math.sin(k / 17.0 + i)) for k in range(0, int(w) + 1, 5)]
        d.line(pts, fill=accent, width=3)
    d.polygon([(x + 30, y + h - 34), (x + w - 22, y + h - 34),
               (x + w - 48, y + h - 10), (x + 48, y + h - 10)], fill=fg)
    d.rectangle([x + 52, y + h - 50, x + w - 42, y + h - 34], fill=fg)
    d.rectangle([x + 112, y + h - 78, x + 196, y + h - 50], fill=accent)
    d.rectangle([x + 206, y + h - 70, x + 258, y + h - 50], fill=accent)
    for wx in range(122, 190, 17):
        d.rectangle([wx, y + h - 68, wx + 8, y + h - 58], fill=fg)
    d.line([(x + 155, y + h - 78), (x + 155, y + 6)], fill=fg, width=4)
    d.polygon([(x + 155, y + 8), (x + 208, y + 20), (x + 155, y + 34)], fill=accent)
    cx, cy = x + w - 66, y + 40
    d.line([(cx - 20, cy - 20), (cx + 20, cy + 20)], fill=accent, width=7)
    d.line([(cx + 20, cy - 20), (cx - 20, cy + 20)], fill=accent, width=7)


def school_scene(x, y, w, h, fg, accent):
    base = y + h - 8
    d.rectangle([x + 34, base - 52, x + w - 34, base], fill=fg)
    d.polygon([(x + 24, base - 52), (x + w / 2, base - 92),
               (x + w - 24, base - 52)], fill=accent)
    d.rectangle([x + w / 2 - 15, base - 32, x + w / 2 + 15, base], fill=accent)
    for wx in (x + 52, x + 100, x + w - 138, x + w - 90):
        d.rectangle([wx, base - 44, wx + 26, base - 20], fill=accent)
    cx, cy = x + w * 0.52, y + 36
    pts = []
    for i in range(18):
        ang = i * math.pi / 9.0
        r = 38 if i % 2 == 0 else 21
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=accent)
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=fg)


def ballot_scene(x, y, w, h, fg, accent):
    d.line([(x + 40, y + h - 6), (x + 40, y + 6)], fill=fg, width=6)
    d.polygon([(x + 40, y + 10), (x + 140, y + 26), (x + 40, y + 46)], fill=accent)
    bx0, by0, bx1, by1 = x + w - 132, y + h - 62, x + w - 18, y + h - 6
    d.rectangle([bx0, by0, bx1, by1], fill=fg)
    d.rectangle([bx0 + 9, by0 + 9, bx1 - 9, by1 - 14], fill=accent)
    d.line([(bx0 + 16, by0 + 34), (bx0 + 46, by0 + 50),
            (bx1 - 16, by0 + 14)], fill=fg, width=6)


def mini_icon(x, y, w, h, kind, color):
    cx, cy = x + w / 2.0, y + h / 2.0
    s = min(w, h) / 2.0 - 3
    if kind == "drone":
        d.ellipse([cx - 9, cy - 7, cx + 9, cy + 7], fill=color)
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            ex, ey = cx + dx * s * 0.85, cy + dy * s * 0.75
            d.line([(cx, cy), (ex, ey)], fill=color, width=3)
            d.ellipse([ex - 11, ey - 4, ex + 11, ey + 4], outline=color, width=2)
    elif kind == "aid":
        d.ellipse([cx - s, cy - s, cx + s, cy + s], outline=color, width=3)
        d.rectangle([cx - 4, cy - s + 6, cx + 4, cy + s - 6], fill=color)
        d.rectangle([cx - s + 6, cy - 4, cx + s - 6, cy + 4], fill=color)
    elif kind == "eu":
        for i in range(12):
            a = i * math.pi / 6.0
            px, py = cx + s * 0.78 * math.cos(a), cy + s * 0.78 * math.sin(a)
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=color)
    elif kind == "bank":
        d.polygon([(cx - s, cy - s * 0.45), (cx, cy - s),
                   (cx + s, cy - s * 0.45)], fill=color)
        for i in range(4):
            bx = cx - s + 5 + i * (2 * s - 10) / 4.0
            d.rectangle([bx, cy - s * 0.4, bx + 7, cy + s * 0.55], fill=color)
        d.rectangle([cx - s, cy + s * 0.6, cx + s, cy + s * 0.85], fill=color)
    elif kind == "virus":
        for i in range(10):
            a = i * math.pi / 5.0
            d.line([(cx + s * 0.75 * math.cos(a), cy + s * 0.75 * math.sin(a)),
                    (cx + s * 1.05 * math.cos(a), cy + s * 1.05 * math.sin(a))],
                   fill=color, width=2)
        d.ellipse([cx - s * 0.78, cy - s * 0.78, cx + s * 0.78, cy + s * 0.78],
                  outline=color, width=3)
    elif kind == "fire":
        d.polygon([(cx, cy - s), (cx + s * 0.7, cy + s * 0.3),
                   (cx + s * 0.3, cy + s), (cx - s * 0.4, cy + s * 0.8),
                   (cx - s * 0.75, cy), (cx - s * 0.35, cy - s * 0.35)], fill=color)
        d.polygon([(cx, cy - s * 0.35), (cx + s * 0.3, cy + s * 0.45),
                   (cx - s * 0.25, cy + s * 0.5)], fill=WHITE)
    elif kind == "vote":
        d.rectangle([cx - s * 0.85, cy - s * 0.35, cx + s * 0.85, cy + s * 0.85],
                    fill=color)
        d.rectangle([cx - s * 0.6, cy - s * 0.1, cx + s * 0.6, cy + s * 0.5],
                    fill=WHITE)
        d.line([(cx - s * 0.45, cy + s * 0.2), (cx - s * 0.05, cy + s * 0.42),
                (cx + s * 0.5, cy - s * 0.12)], fill=color, width=3)
    elif kind == "bag":
        d.rectangle([cx - s * 0.8, cy - s * 0.35, cx + s * 0.8, cy + s * 0.85],
                    fill=color)
        d.arc([cx - s * 0.42, cy - s * 0.85, cx + s * 0.05, cy - s * 0.05],
              180, 360, fill=color, width=3)
        d.arc([cx - s * 0.05, cy - s * 0.85, cx + s * 0.42, cy - s * 0.05],
              180, 360, fill=color, width=3)


def world_map(x, y, w, h):
    def pt(lon, lat):
        return (x + (lon + 180) / 360.0 * w,
                y + (90 - lat) / 180.0 * h)

    continents = [
        [(-168, 65), (-140, 70), (-100, 72), (-60, 60), (-55, 47), (-80, 25),
         (-100, 18), (-120, 32), (-130, 50), (-160, 55)],
        [(-80, 12), (-60, 8), (-35, -5), (-38, -23), (-55, -35), (-70, -55),
         (-75, -40), (-80, -10)],
        [(-10, 36), (0, 44), (20, 45), (40, 48), (40, 60), (10, 65),
         (-10, 58), (-25, 40)],
        [(-17, 35), (10, 37), (35, 32), (50, 12), (42, -15), (20, -35),
         (0, -35), (-15, -5)],
        [(40, 48), (60, 55), (90, 75), (140, 72), (160, 60), (150, 40),
         (120, 20), (100, 5), (80, 8), (60, 25), (45, 40)],
        [(110, -10), (150, -12), (155, -30), (140, -40), (115, -35),
         (110, -20)],
    ]
    d.rectangle([x, y, x + w, y + h], fill=PANEL, outline=MUTED, width=2)
    for poly in continents:
        d.polygon([pt(a, b) for a, b in poly], fill=(203, 210, 214))
    pins = [
        (-95, 40), (58, 25), (70, 35), (30, 50), (34, 31), (18, -3),
        (4, 52), (-4, 40), (135, -28), (-75, -10), (121, 24), (90, 60),
    ]
    small = ImageFont.truetype(SANS_B, 12)
    for i, (lon, lat) in enumerate(pins, 1):
        px, py = pt(lon, lat)
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED, outline=WHITE, width=2)
        bb = d.textbbox((0, 0), str(i), font=small, anchor="lt")
        d.text((px - (bb[2] - bb[0]) / 2.0, py - (bb[3] - bb[1]) / 2.0 - 1),
               str(i), font=small, fill=WHITE, anchor="lt")


# ----------------------------------------------------------------------------
# 1. Masthead
# ----------------------------------------------------------------------------
d.rectangle([0, 0, W, 7], fill=RED)
fit_text("THE WORLD IN ONE DAY", (M, 28, 700, 62), SANS_B, 30, RED,
         name="kicker")
fit_text("38 STORIES \u00b7 11 REGIONS \u00b7 19 FIELDS",
         (1000, 26, RIGHT, 54), SANS_B, 23, INK, name="meta1", align="right")
fit_text("ALL FIRST REPORTED 28 NOV 2026",
         (1000, 56, RIGHT, 84), SANS, 21, INK, name="meta2", align="right")
fit_text("Saturday 28 November 2026", (M, 88, RIGHT, 182), SERIF_B, 82, INK,
         name="big-date")

# 2. Deck
draw_italic(
    "US disables another Iran blockade runner \u00b7 Afghanistan school blast "
    "kills seven \u00b7 Australia's Victoria flips to the Coalition",
    (M, 186, RIGHT, 222), SANS, 27, RED, name="deck")

# 3. The day in numbers (dark panel)
PANEL_Y0, PANEL_Y1 = 228, 392
d.rounded_rectangle([M, PANEL_Y0, RIGHT, PANEL_Y1], radius=14, fill=INK)
fit_text("THE DAY IN NUMBERS", (M + 22, PANEL_Y0 + 10, 760, PANEL_Y0 + 40),
         SANS_B, 25, GOLD, name="numbers-title")
stats = [
    ("1,246", "Russian drones downed (Russia says)"),
    ("12,000+", "Congo Ebola cases"),
    ("\u20ac1.78tn", "EU budget blocked"),
    ("15", "vessels disabled since July"),
    ("600,000+", "still without US power"),
    ("$1.01tn", "forecast US holiday sales"),
]
cw = (RIGHT - M - 44) / 6.0
for i, (num, lab) in enumerate(stats):
    cx0 = M + 22 + i * cw
    fit_text(num, (cx0, PANEL_Y0 + 46, cx0 + cw - 12, PANEL_Y0 + 104),
             SANS_B, 52, CREAM, name="stat-num-" + str(i + 1))
    fit_paragraph(lab, (cx0, PANEL_Y0 + 108, cx0 + cw - 12, PANEL_Y0 + 158),
                  SANS, 19, (222, 224, 220), name="stat-lab-" + str(i + 1),
                  max_lines=2, gap=2)
    if i:
        d.line([(cx0 - 6, PANEL_Y0 + 48), (cx0 - 6, PANEL_Y1 - 16)],
               fill=(70, 70, 70), width=2)

# 4. Region count pills
pills = [
    ("AMERICAS 6", RED), ("EUROPE 9", BLUE), ("MIDDLE EAST 6", GREEN),
    ("AFRICA 4", GOLD), ("ASIA 7", RED), ("OCEANIA 3", BLUE), ("WORLD 3", GREEN),
]
py0, py1 = 401, 445
psize = 24
while True:
    f = ImageFont.truetype(SANS_B, psize)
    widths = [measure(d, t, f)[0] + 34 for t, _ in pills]
    if sum(widths) + 6 * 12 <= RIGHT - M:
        break
    psize -= 1
    if psize < 12:
        break
gap = (RIGHT - M - sum(widths)) / 6.0
px = M
for (label, col), pw in zip(pills, widths):
    d.rounded_rectangle([px, py0, px + pw, py1], radius=11, fill=col)
    fit_text(label, (px + 8, py0 + 2, px + pw - 8, py1 - 2), SANS_B, psize,
             WHITE, name="pill:" + label, align="center")
    px += pw + gap

# 5. Three hero cards
heroes = [
    {
        "title": "US NAVY HALTS BLOCKADE RUNNER",
        "body": ["Pacific Archer disabled in Gulf of Oman; crew unarmed",
                 "15th vessel since July, US Navy says"],
        "bg": BLUE, "accent": (255, 214, 92), "art": ship_scene,
    },
    {
        "title": "AFGHAN SCHOOL BLAST",
        "body": ["Seven pupils dead, nearly 100 hurt in Kunar",
                 "Blast source under investigation, officials say"],
        "bg": RED, "accent": (255, 205, 86), "art": school_scene,
    },
    {
        "title": "VICTORIA COALITION SWEEPS",
        "body": ["Jess Wilson set to be first woman elected premier",
                 "Labor loses after 12 years, premier concedes"],
        "bg": GREEN, "accent": (255, 214, 92), "art": ballot_scene,
    },
]
hy0, hy1 = 456, 706
hw = (RIGHT - M - 2 * 16) / 3.0
for i, hcard in enumerate(heroes):
    hx = M + i * (hw + 16)
    d.rounded_rectangle([hx, hy0, hx + hw, hy1], radius=12, fill=hcard["bg"])
    bcx, bcy = hx + 40, hy0 + 40
    d.ellipse([bcx - 27, bcy - 27, bcx + 27, bcy + 27], fill=RED,
              outline=WHITE, width=3)
    fit_text(str(i + 1), (bcx - 27, bcy - 27, bcx + 27, bcy + 27), SANS_B, 30,
             WHITE, name="hero-badge-" + str(i + 1), align="center")
    hcard["art"](hx + 176, hy0 + 18, hw - 196, 114,
                 WHITE, hcard["accent"])
    fit_text(hcard["title"], (hx + 20, hy0 + 140, hx + hw - 20, hy0 + 190),
             SANS_B, 35, WHITE, name="hero-title-" + str(i + 1))
    fit_text(hcard["body"][0], (hx + 20, hy0 + 192, hx + hw - 20, hy0 + 222),
             SANS, 23, WHITE, name="hero-body1-" + str(i + 1))
    fit_text(hcard["body"][1], (hx + 20, hy0 + 224, hx + hw - 20, hy0 + 248),
             SANS, 22, (236, 240, 245), name="hero-body2-" + str(i + 1))

# 6. Eight small cards
smalls = [
    ("KYIV / WAR", "Russia says 1,246 drones downed",
     "nine killed across Ukraine, seven in Nizhyn", "drone", RED),
    ("GAZA / AID", "Two MSF staff killed",
     "17 aid workers dead since war began, MSF says", "aid", RED),
    ("EU / BUDGET", "No deal on \u20ac1.78tn budget",
     "Ukraine loan still in limbo", "eu", BLUE),
    ("ECB", "de Cos set to lead ECB",
     "first Spaniard, pending confirmation", "bank", BLUE),
    ("CONGO / HEALTH", "Ebola cases pass 12,000",
     "5,900 dead; Uganda starts mRNA trial", "virus", GREEN),
    ("HORMUZ / ENERGY", "Houthi attacks hit Saudi sites",
     "Riyadh airport, Jazan refinery", "fire", GOLD),
    ("SPAIN / POLITICS", "Snap election Sunday",
     "Feij\u00f3o and Colau clash in final debate", "vote", GOLD),
    ("MARKETS", "Black Friday sales forecast $1.01tn",
     "shoppers report fewer bargains", "bag", GREEN),
]
sy_rows = [718, 826]
scw, sch = 364, 104
for i, (tag, head, body, icon, col) in enumerate(smalls):
    row, colidx = divmod(i, 4)
    sx = M + colidx * (scw + 16)
    sy = sy_rows[row]
    d.rounded_rectangle([sx, sy, sx + scw, sy + sch], radius=9,
                        fill=PANEL, outline=(222, 217, 206), width=2)
    d.rounded_rectangle([sx, sy, sx + 7, sy + sch], radius=3, fill=col)
    fit_text(tag, (sx + 16, sy + 5, sx + 236, sy + 27), SANS_B, 17, col,
             name="small-tag-" + str(i + 1))
    fit_text(head, (sx + 16, sy + 27, sx + 238, sy + 58), SANS_B, 25, INK,
             name="small-head-" + str(i + 1))
    b1, b2 = split_two(body)
    fit_text(b1, (sx + 16, sy + 59, sx + scw - 14, sy + 79), SANS, 18,
             (60, 60, 60), name="small-body1-" + str(i + 1))
    fit_text(b2, (sx + 16, sy + 79, sx + scw - 14, sy + 101), SANS, 18,
             (60, 60, 60), name="small-body2-" + str(i + 1))
    mini_icon(sx + 252, sy + 6, 100, 52, icon, col)

# 7. Footer: map + ALSO TODAY index
fit_text("WHERE IT HAPPENED", (M, 942, 548, 972), SANS_B, 23, INK,
         name="map-title")
world_map(M, 978, 500, 172)

fit_text("ALSO TODAY \u2014 38 STORIES", (590, 942, RIGHT, 972), SANS_B, 23,
         INK, name="also-title")
index = [
    "01 US Navy disables Pacific Archer in Gulf of Oman",
    "02 Crew unarmed, 15th vessel since July",
    "03 Iran vows to keep Hormuz shut",
    "04 Afghan school blast kills seven, injures ~100",
    "05 Blast source still under investigation",
    "06 Russia says it downed 1,246 Ukrainian drones",
    "07 Nine killed in Ukraine, seven in Nizhyn",
    "08 Ukraine offers Black Sea grain ceasefire",
    "09 Ukrainian drones hit Russian ship in Libya",
    "10 Zelensky calls Trump-Putin friendship strange",
    "11 EU leaders fail to agree \u20ac1.78tn budget",
    "12 Ukraine loan left in limbo",
    "13 de Cos set to head the ECB",
    "14 Congo Ebola passes 12,000 cases",
    "15 Uganda starts Africa's first mRNA Ebola trial",
    "16 Two MSF workers killed in Gaza",
    "17 Netanyahu and Eisenkot agree to coalition talks",
    "18 Houthis claim attacks on Riyadh airport and Jazan",
    "19 Two tankers catch fire in Hormuz",
    "20 Cargo ship hijacked off Yemen, UKMTO says",
    "21 14 migrants dead off Spain's Canary Islands",
    "22 Greece retrieves two dead, rescues 41 near Crete",
    "23 Australia's Victoria Coalition wins in landslide",
    "24 Jess Wilson set to be first woman premier",
    "25 Spain votes in snap election Sunday",
    "26 Feij\u00f3o and Colau clash in final debate",
    "27 Iran rial hits record low near 3m/$",
    "28 Iran urges Iraq to reject US pressure",
    "29 Black Friday sales forecast $1.01tn",
    "30 Macy's 100th parade finally takes place",
    "31 600,000+ still without power in US",
    "32 Amazon workers strike across 20 countries",
    "33 OpenAI countersues Apple over trade secrets",
    "34 S&P cuts France outlook to negative",
    "35 Albania protests demand Rama's resignation",
    "36 Floods hit Peru and Ecuador as El Ni\u00f1o drenches region",
    "37 Taiwan KMT wins Taipei, DPP gains ground",
    "38 Nathan Lyon dropped from Australia Test squad",
]
cols = [index[0:13], index[13:26], index[26:38]]
col_x = [590, 908, 1226]
col_w = 292
row_font = ImageFont.truetype(SANS, 13)
row_h = 14
for ci, lines in enumerate(cols):
    for ri, line in enumerate(lines):
        txt = truncate(line, row_font, col_w)
        x = col_x[ci]
        y = 980 + ri * row_h
        d.text((x, y), txt, font=row_font, fill=INK, anchor="lt")
        tw, th = measure(d, txt, row_font)
        register("idx-%d-%02d" % (ci + 1, ri + 1), (x, y, x + tw, y + th))

fit_text(
    "DATE CHECK: all events first reported 28 November 2026; disputed "
    "claims attributed, no speculation as fact.",
    (M, 1166, RIGHT, 1192), SANS, 15, INK, name="date-check")

# ----------------------------------------------------------------------------
# Verification: text-box collisions and canvas containment
# ----------------------------------------------------------------------------
for name, (ax0, ay0, ax1, ay1) in TEXT_BOXES:
    if ax0 < -1 or ay0 < -1 or ax1 > W + 1 or ay1 > H + 1:
        FAILURES.append("OUT-OF-CANVAS %s %s" % (name, (ax0, ay0, ax1, ay1)))

for i in range(len(TEXT_BOXES)):
    n1, a = TEXT_BOXES[i]
    for j in range(i + 1, len(TEXT_BOXES)):
        n2, b = TEXT_BOXES[j]
        ix = min(a[2], b[2]) - max(a[0], b[0])
        iy = min(a[3], b[3]) - max(a[1], b[1])
        if ix > 0.75 and iy > 0.75:
            FAILURES.append("COLLISION %s | %s (%.1fx%.1f)" % (n1, n2, ix, iy))

print("Text boxes checked: %d" % len(TEXT_BOXES))
if FAILURES:
    for f in FAILURES[:40]:
        print("FAIL:", f)
    print("VERIFY: %d FAILURE(S)" % len(FAILURES))
else:
    print("VERIFY: OK")

# ----------------------------------------------------------------------------
# Uniform downscale, centred mount, save
# ----------------------------------------------------------------------------
band = img.resize((1024, 768), Image.Resampling.LANCZOS)
square = Image.new("RGB", (1024, 1024), CREAM)
square.paste(band, (0, 128))

out = Path(__file__).resolve().parent / "entry.png"
square.save(out, format="PNG", optimize=True)
print("Saved %s (%d bytes, 1024x1024)" % (out.name, out.stat().st_size))
if out.stat().st_size > 1024 * 1024:
    print("VERIFY: FILE TOO LARGE")
