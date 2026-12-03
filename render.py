# render.py — render "3 December 2026 in one image" (1024x1024 PNG).
#
# Deterministic: no random numbers, no timestamps, no network. The same
# script always produces the same PNG bytes. Run: python3 render.py
# (writes entry.png next to this file and prints its size + sha256).

import hashlib
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

PAPER = (247, 242, 231)      # warm off-white newsprint
INK = (18, 24, 38)           # near-black for body text
NAVY = (20, 38, 74)          # masthead / ticker band
NAVY_DARK = (12, 24, 50)
GOLD = (201, 162, 39)        # rules and the ALSO TODAY label
RED = (178, 34, 34)          # lead kicker / accents
GREY = (90, 96, 110)         # secondary text
LINE = (200, 192, 172)       # hairline rules
CELL_BG = (255, 255, 255)    # story cells

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap using real font metrics."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def burst(draw, cx, cy, r_out, r_in, points, fill):
    """Deterministic starburst polygon (explosion flash)."""
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / points - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


def draw_kyiv_panel(draw, x0, y0, x1, y1):
    """Night skyline of Kyiv: opera dome, bell tower, embassy, drone."""
    # Sky gradient (dark navy, top to bottom).
    for yy in range(y0, y1):
        t = (yy - y0) / max(1, (y1 - y0))
        r = int(14 + (30 - 14) * t)
        g = int(27 + (58 - 27) * t)
        b = int(51 + (95 - 51) * t)
        draw.line([(x0, yy), (x1, yy)], fill=(r, g, b))
    # Stars (fixed positions).
    for sx, sy, sr in [
        (x0 + 30, y0 + 26, 2), (x0 + 90, y0 + 60, 1), (x0 + 150, y0 + 22, 2),
        (x0 + 210, y0 + 70, 1), (x0 + 260, y0 + 34, 2), (x0 + 320, y0 + 58, 1),
        (x0 + 60, y0 + 96, 1), (x0 + 180, y0 + 110, 1), (x0 + 300, y0 + 100, 2),
    ]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(230, 230, 200))
    # Crescent moon.
    mx, my, mr = x1 - 52, y0 + 44, 20
    draw.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(238, 232, 200))
    draw.ellipse([mx - mr + 9, my - mr - 2, mx + mr + 9, my + mr - 2],
                 fill=(30, 58, 95))
    # Ground line.
    gy = y1 - 46
    draw.rectangle([x0, gy, x1, y1], fill=(10, 16, 34))
    # Skyline silhouettes (dark, in front of the sky).
    sil = (8, 14, 30)
    draw.rectangle([x0 + 8, gy - 96, x0 + 66, gy], fill=sil)          # block
    draw.rectangle([x0 + 74, gy - 128, x0 + 118, gy], fill=sil)       # tower block
    draw.polygon([(x0 + 74, gy - 128), (x0 + 96, gy - 158),
                  (x0 + 118, gy - 128)], fill=sil)                    # spire
    # Opera house: base + dome.
    draw.rectangle([x0 + 132, gy - 74, x0 + 236, gy], fill=(16, 26, 52))
    draw.pieslice([x0 + 152, gy - 116, x0 + 216, gy - 52], 180, 360,
                  fill=(16, 26, 52))
    draw.rectangle([x0 + 180, gy - 128, x0 + 188, gy - 104], fill=(16, 26, 52))
    # Embassy: pale building with a tiny German tricolour.
    ex0, ex1 = x0 + 252, x0 + 336
    draw.rectangle([ex0, gy - 104, ex1, gy], fill=(58, 66, 92))
    for i, col in enumerate([(0, 0, 0), (221, 0, 0), (255, 206, 0)]):
        draw.rectangle([ex0 + 30, gy - 128 + i * 7, ex0 + 54, gy - 121 + i * 7],
                       fill=col)
    draw.line([(ex0 + 42, gy - 128), (ex0 + 42, gy - 104)], fill=(200, 200, 200))
    # Windows (lit).
    for wx in range(ex0 + 8, ex1 - 8, 16):
        for wy in (gy - 88, gy - 62, gy - 36):
            draw.rectangle([wx, wy, wx + 7, wy + 9], fill=(255, 214, 120))
    # Explosion burst near the opera dome + smoke.
    burst(draw, x0 + 150, gy - 128, 34, 14, 10, (255, 176, 32))
    burst(draw, x0 + 150, gy - 128, 20, 8, 10, (255, 232, 160))
    for sx, sy, sr in [(x0 + 128, gy - 152, 12), (x0 + 172, gy - 158, 9),
                        (x0 + 150, gy - 168, 11)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 120, 130))
    # Fire glows at the street.
    for fx in (x0 + 40, x0 + 280, x0 + 330):
        draw.ellipse([fx - 12, gy - 12, fx + 12, gy + 4], fill=(255, 120, 20))
        draw.ellipse([fx - 6, gy - 7, fx + 6, gy + 3], fill=(255, 200, 80))
    # Drone with dotted trail (bigger, clearer).
    dx, dy = x0 + 296, y0 + 96
    for i in range(6):
        px = dx - 18 - i * 13
        py = dy - 12 - i * 5
        draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 80, 60))
    draw.rectangle([dx - 15, dy - 4, dx + 15, dy + 4], fill=(24, 24, 28))
    draw.line([(dx - 21, dy - 8), (dx + 21, dy - 8)], fill=(24, 24, 28), width=3)
    draw.line([(dx - 21, dy + 8), (dx + 21, dy + 8)], fill=(24, 24, 28), width=3)
    draw.ellipse([dx - 4, dy - 4, dx + 4, dy + 4], fill=(255, 80, 60))
    # Caption inside the panel.
    cap = font(SANS_I, 13)
    draw.text((x0 + 10, y1 - 24), "Kyiv's historic centre, Wednesday night",
              font=cap, fill=(210, 210, 200))


def story_cell(draw, x, y, w, h, tag, tag_bg, headline, sub):
    draw.rectangle([x, y, x + w, y + h], fill=CELL_BG, outline=LINE, width=1)
    # Tag chip.
    tf = font(SANS_B, 13)
    tw = draw.textlength(tag, font=tf)
    draw.rectangle([x + 12, y + 12, x + 24 + tw, y + 34], fill=tag_bg)
    draw.text((x + 18, y + 15), tag, font=tf, fill=(255, 255, 255))
    # Headline (up to 3 lines) + sub (up to 2 lines).
    hf = font(SERIF_B, 23)
    lines = wrap(draw, headline, hf, w - 24)[:3]
    yy = text_block(draw, x + 12, y + 44, lines, hf, INK, 28)
    sf = font(SANS, 15)
    slines = wrap(draw, sub, sf, w - 24)[:2]
    text_block(draw, x + 12, yy + 4, slines, sf, GREY, 19)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    d.rectangle([0, 0, W, 92], fill=NAVY)
    d.text((32, 18), "THE WORLD", font=font(SERIF_B, 52), fill=(255, 255, 255))
    d.text((W - 32 - d.textlength("THURSDAY 3 DECEMBER 2026",
                                  font=font(SANS_B, 20)), 26),
            "THURSDAY 3 DECEMBER 2026", font=font(SANS_B, 20),
            fill=(255, 255, 255))
    d.text((W - 32 - d.textlength("ONE IMAGE  ·  ONE DAY",
                                  font=font(SANS, 13)), 56),
            "ONE IMAGE  ·  ONE DAY", font=font(SANS, 13), fill=GOLD)
    d.rectangle([0, 92, W, 96], fill=GOLD)

    # ---- Lead story ----
    lx, lw = 32, 564
    d.text((lx, 112), "UKRAINE  —  LEAD", font=font(SANS_B, 16), fill=RED)
    hf = font(SERIF_B, 40)
    head = "RUSSIAN STRIKES KILL 25, DAMAGE GERMAN EMBASSY IN KYIV"
    lines = wrap(d, head, hf, lw)
    y = text_block(d, lx, 138, lines, hf, INK, 48)
    sf = font(SANS, 19)
    sub = ("Drones hit the capital's historic centre by the National "
           "Opera — 25 killed across Ukraine, 90+ wounded. Berlin: "
           "\u201cWe will not be intimidated.\u201d")
    slines = wrap(d, sub, sf, lw)
    text_block(d, lx, y + 10, slines, sf, (52, 58, 74), 25)
    # Lead illustration panel.
    draw_kyiv_panel(d, 612, 104, 992, 468)

    # ---- Divider ----
    d.line([(32, 484), (992, 484)], fill=LINE, width=2)

    # ---- 2x2 story grid ----
    cw, ch = 468, 148
    story_cell(d, 32, 496, cw, ch, "UNITED STATES", NAVY,
               "EPSTEIN FILES BILL HEADS TO TRUMP",
               "Senate passes it unanimously, a day after the House "
               "voted 419\u20134; states and survivors could sue for "
               "withheld files.")
    story_cell(d, 524, 496, cw, ch, "CHINA", (90, 40, 90),
               "KIM'S FIRST STATE VISIT TO CHINA IN 44 YEARS",
               "Xi rolls out the red carpet in Beijing; talks, a "
               "banquet and tea at Zhongnanhai as the visit wraps up.")
    story_cell(d, 32, 652, cw, ch, "SPORT", (24, 90, 44),
               "GUKESH HALTS LOSING STREAK WITH GAME 7 DRAW",
               "World Chess Championship: the champion trails "
               "Sindarov but steadies the match.")
    story_cell(d, 524, 652, cw, ch, "BUSINESS", (122, 74, 10),
               "WALL ST MOURNS THE \u2018ORACLE OF OMAHA\u2019",
               "Warren Buffett, 96, died Tuesday; tributes pour in "
               "as Berkshire opens its first era without him.")

    # ---- Ticker ----
    d.rectangle([0, 816, W, 880], fill=NAVY_DARK)
    d.text((32, 832), "ALSO TODAY", font=font(SANS_B, 17), fill=GOLD)
    tf = font(SANS, 15)
    tick = ("EU boards a Russian \u2018shadow fleet\u2019 ship  \u2022  China "
            "tests a space weapon, Pentagon says  \u2022  NASA grows "
            "fruit in ISS-like chambers  \u2022  UN chief race "
            "deadlocked  \u2022  Paraguay ex-first lady charged")
    tlines = wrap(d, tick, tf, W - 32 - 222)[:2]
    text_block(d, 32 + 190, 826, tlines, tf, (235, 235, 235), 20)

    # ---- Footer ----
    d.line([(32, 900), (992, 900)], fill=LINE, width=2)
    ff = font(SANS, 14)
    src = "Sources: BBC  ·  Reuters  ·  AP  ·  CNN  ·  NPR  ·  India Today"
    d.text(((W - d.textlength(src, font=ff)) / 2, 916), src,
           font=ff, fill=GREY)
    note = ("3 December 2026 — rendered from verified reports  ·  "
            "make.fun news-image-20261203")
    d.text(((W - d.textlength(note, font=ff)) / 2, 940), note,
           font=ff, fill=GREY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG")
    data = open(out, "rb").read()
    print(f"entry.png: {img.size[0]}x{img.size[1]}, {len(data)} bytes")
    print("sha256:", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
