"""Pixel-art scenery library for the public page heads (sprites, town, props, Scene assembly).

Used by make_page_scenes.py. Older notes below describe the first version.

Each page head gets a full-bleed scene (public_site/templates/_art_<page>.html) whose
elements move: members in the organization's uniform walk across, a jeepney drives by,
banderitas sway, confetti falls, coins rise, envelopes fly. Scenes are weighted to the
right so the title and lead on the left stay clear. Run from the project root.
Pass a PNG path to also write a still preview sheet.
"""
import math
import sys
from PIL import Image, ImageDraw

W, H = 260, 72
GROUND = 66
KEY = (255, 255, 255)
OUT = "#2b2433"

VIOLET, CYAN, LEAF, GOLD, PINK = "#7562b5", "#1fa2b8", "#5a9e3c", "#e7bf1e", "#e06aa3"
INDIGO, INK, SLATE = "#4f3d96", "#1b1d29", "#3d4150"
WHITE, PAPER, MIST, MIST_D = "#fdfdff", "#f6f3ea", "#e9e5f5", "#cfc8e6"
SKIN = [("#c68a5e", "#a66f47"), ("#a8714a", "#8a5a39"), ("#d9a273", "#b9845a"), ("#b97d55", "#98633f")]
HAIR = [("#2a2220", "#4a3c36"), ("#3b2a22", "#5e4636"), ("#1f1a1a", "#3e3434")]
# the uniform: white polo, purple shoulders and collar, white trousers
SHIRT, SHIRT_D = "#fbfbfe", "#d9d8e6"
YOKE, YOKE_D, YOKE_L = "#8b6fd0", "#6650a8", "#ab97e8"
PANTS, PANTS_D = "#efeef5", "#cfcde0"
SHOE, SHOE_L = "#2b2433", "#4a4058"
WOOD, WOOD_L, THATCH, THATCH_D = "#7d6143", "#a5865f", "#c9a46a", "#8a6d4a"
G_DARK, G_MID, G_LIGHT, G_PALE, G_FIELD = "#2f6e2c", "#3d7a29", "#5a9e3c", "#d4f0d6", "#a8d891"
GOLD_D, GOLD_L = "#b8900f", "#ffe27a"


class Sprite:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = Image.new("RGB", (w, h), KEY)
        self.d = ImageDraw.Draw(self.img)

    def r(self, x, y, w, h, c):
        if w > 0 and h > 0:
            self.d.rectangle([x, y, x + w - 1, y + h - 1], fill=c)

    def p(self, x, y, c):
        self.r(x, y, 1, 1, c)

    def poly(self, pts, c):
        self.d.polygon(pts, fill=c)

    def line(self, pts, c, w=1):
        self.d.line(pts, fill=c, width=w)

    def disc(self, cx, cy, rad, c):
        for j in range(-rad, rad + 1):
            half = int(math.floor(math.sqrt(rad * rad - j * j) + 0.3))
            self.r(cx - half, cy + j, 2 * half + 1, 1, c)

    def grid(self, x0, y0, pal, lines):
        for j, line in enumerate(lines):
            for i, ch in enumerate(line):
                if ch in pal:
                    self.p(x0 + i, y0 + j, pal[ch])

    def outline(self, c=OUT):
        px = self.img.load()
        filled = [[px[x, y] != KEY for x in range(self.w)] for y in range(self.h)]
        for y in range(self.h):
            for x in range(self.w):
                if not filled[y][x] and any(
                        0 <= x + dx < self.w and 0 <= y + dy < self.h and filled[y + dy][x + dx]
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    px[x, y] = tuple(int(c[k:k + 2], 16) for k in (1, 3, 5))
        return self

    def paste(self, other, x, y):
        sp, op = self.img.load(), other.img.load()
        for j in range(other.h):
            for i in range(other.w):
                if op[i, j] != KEY and 0 <= x + i < self.w and 0 <= y + j < self.h:
                    sp[x + i, y + j] = op[i, j]

    def paths(self):
        px = self.img.load()
        by = {}
        for y in range(self.h):
            x = 0
            while x < self.w:
                c = px[x, y]
                if c == KEY:
                    x += 1
                    continue
                x2 = x
                while x2 + 1 < self.w and px[x2 + 1, y] == c:
                    x2 += 1
                by.setdefault(c, []).append(f"M{x} {y}h{x2 - x + 1}v1h-{x2 - x + 1}z")
                x = x2 + 1
        return "".join(f'<path fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}" d="{"".join(d)}"/>' for c, d in by.items())


# ------------------------------------------------------------------ a member in uniform
def member(skin=0, hair=0, style="short", pose="stand", step=0):
    """20 x 36 sprite, outlined; feet end on row 33."""
    s = Sprite(20, 36)
    sk, skd = SKIN[skin]
    hr, hrl = HAIR[hair]
    o = 1
    if style == "long":
        s.r(5 + o, 3, 8, 9, hr)
    # head and face
    s.r(6 + o, 2, 6, 7, sk); s.r(11 + o, 3, 1, 6, skd)
    s.r(5 + o, 1, 8, 3, hr); s.r(5 + o, 4, 1, 2, hr); s.r(12 + o, 4, 1, 1, hr)
    s.p(7 + o, 1, hrl); s.p(8 + o, 1, hrl); s.p(6 + o, 3, hr); s.p(9 + o, 3, hr)
    if style == "spiky":
        s.p(6 + o, 0, hr); s.p(9 + o, 0, hr); s.p(11 + o, 0, hr)
    if style == "ponytail":
        s.r(13 + o, 3, 2, 2, hr); s.r(14 + o, 5, 2, 5, hr); s.p(14 + o, 4, hrl)
    if style == "long":
        s.r(5 + o, 4, 1, 8, hr); s.r(12 + o, 4, 1, 8, hr)
    s.p(7 + o, 5, OUT); s.p(10 + o, 5, OUT); s.r(8 + o, 7, 2, 1, skd)
    s.r(8 + o, 9, 2, 1, skd)
    # polo with purple shoulders and collar
    s.r(5 + o, 10, 8, 9, SHIRT); s.r(12 + o, 13, 1, 6, SHIRT_D); s.r(5 + o, 18, 8, 1, SHIRT_D)
    s.r(5 + o, 10, 8, 3, YOKE); s.r(6 + o, 10, 6, 1, YOKE_L)
    s.r(8 + o, 10, 2, 3, SHIRT); s.p(7 + o, 10, YOKE_D); s.p(10 + o, 10, YOKE_D)
    s.p(9 + o, 14, SHIRT_D); s.p(9 + o, 16, SHIRT_D)
    # arms
    left_up = pose in ("both_up",)
    right_up = pose in ("wave", "both_up")
    for side, x in (("L", 3 + o), ("R", 13 + o)):
        up = left_up if side == "L" else right_up
        if up:
            s.r(x, 9, 2, 3, YOKE); s.r(x, 3, 2, 6, sk); s.r(x, 2, 2, 1, skd)
        elif side == "R" and pose == "megaphone":
            s.r(x, 10, 2, 3, YOKE); s.r(x + 2, 11, 3, 2, sk)
        elif pose == "hold":
            s.r(x, 10, 2, 4, YOKE); s.r(x, 14, 2, 2, sk)
            s.r(x + (2 if side == "L" else -1), 15, 2, 2, sk)
        else:
            s.r(x, 10, 2, 4, YOKE); s.r(x if side == "L" else x + 1, 10, 1, 4, YOKE_D)
            sway = (1 if step == 1 else -1) if pose == "walk" else 0
            s.r(x, 14 + (sway if side == "L" else -sway), 2, 4, sk); s.r(x, 18 + (sway if side == "L" else -sway), 2, 1, skd)
    if pose == "hold":
        s.r(7 + o, 13, 4, 4, "#b5653a"); s.r(7 + o, 13, 4, 1, "#8e4a27")
        s.r(9 + o, 9, 1, 4, G_MID); s.r(6 + o, 9, 3, 2, G_LIGHT); s.r(10 + o, 8, 3, 2, G_LIGHT); s.r(8 + o, 7, 2, 2, G_MID)
    # trousers and shoes
    s.r(5 + o, 19, 8, 3, PANTS)
    lx, rx, ll, rl = 5 + o, 10 + o, 0, 0
    if pose == "walk":
        if step == 0:
            lx, ll = 4 + o, -1
        else:
            rx, rl = 11 + o, -1
    s.r(lx, 22, 3, 9 + ll, PANTS); s.r(lx + 2, 22, 1, 9 + ll, PANTS_D)
    s.r(rx, 22, 3, 9 + rl, PANTS); s.r(rx + 2, 22, 1, 9 + rl, PANTS_D)
    s.r(lx - 1, 31 + ll, 4, 2, SHOE); s.p(lx, 31 + ll, SHOE_L)
    s.r(rx, 31 + rl, 4, 2, SHOE); s.p(rx + 1, 31 + rl, SHOE_L)
    return s.outline()


# ------------------------------------------------------------------ props
def palm(height=30, lean=4):
    s = Sprite(40, height + 12)
    bx, by = 20, height + 11
    cx, cy = bx + lean, by - height
    for y in range(by, cy, -1):
        t = (by - y) / (by - cy)
        x = bx + (cx - bx) * t * t - 2 * t * (1 - t)
        w = 3 if t < 0.5 else 2
        s.r(int(round(x - w / 2)), y, w, 1, WOOD_L if (by - y) // 2 % 2 else WOOD)
    for ang, length, droop, col in [(160, 13, 0.6, G_DARK), (20, 13, 0.6, G_DARK), (120, 9, 0.35, G_MID), (60, 9, 0.35, G_MID),
                                    (190, 11, 0.85, G_LIGHT), (-10, 12, 0.85, G_LIGHT), (140, 12, 0.6, G_LIGHT), (35, 12, 0.6, G_LIGHT)]:
        a, prev = math.radians(ang), None
        for k in range(31):
            d = length * k / 30
            pt = (int(round(cx + math.cos(a) * d)), int(round(cy - math.sin(a) * d + droop * d * d / length)))
            if prev:
                s.line([prev, pt], col, 2 if k < 18 else 1)
            prev = pt
    s.r(cx - 2, cy + 1, 2, 2, "#6b4f2a"); s.r(cx + 1, cy + 2, 2, 2, "#5c4323")
    return s


def cloud(w=22):
    s = Sprite(w + 2, 9)
    s.r(4, 3, w - 6, 4, WHITE); s.r(1, 5, w - 1, 3, WHITE); s.r(7, 1, 7, 3, WHITE); s.r(w - 9, 2, 5, 2, WHITE)
    s.r(2, 7, w - 3, 1, "#e6e2f5")
    return s


def jeepney():
    s = Sprite(46, 26)
    s.r(4, 4, 34, 2, WHITE); s.r(3, 6, 36, 1, VIOLET)
    s.r(3, 7, 36, 11, "#dcdfe8"); s.r(3, 7, 36, 1, "#f1f2f6")
    for x in range(6, 35, 6):
        s.r(x, 8, 4, 5, "#3b4a7a"); s.p(x, 8, "#6d7fb3")
    s.r(3, 14, 36, 1, CYAN); s.r(3, 15, 36, 1, GOLD); s.r(3, 16, 36, 1, PINK)
    s.r(39, 10, 5, 8, "#cfd3de"); s.r(39, 10, 5, 1, "#f1f2f6"); s.r(43, 12, 1, 2, GOLD_L)
    s.r(40, 8, 2, 2, "#3b4a7a")
    s.r(2, 18, 43, 2, SLATE); s.r(44, 16, 2, 3, "#9aa0b0")
    s.r(22, 2, 3, 2, "#c0c4cf"); s.r(21, 1, 5, 1, "#9aa0b0")   # roof ornament
    s.disc(11, 20, 3, INK); s.disc(11, 20, 1, "#9aa0b0")
    s.disc(34, 20, 3, INK); s.disc(34, 20, 1, "#9aa0b0")
    return s.outline()


def kubo():
    s = Sprite(26, 22)
    s.r(4, 16, 1, 6, WOOD); s.r(20, 16, 1, 6, WOOD); s.r(12, 16, 1, 6, WOOD)
    s.r(3, 9, 19, 7, "#d9b77a")
    for x in range(4, 22, 3):
        s.r(x, 9, 1, 7, "#c49a5c")
    s.r(6, 10, 3, 3, "#5c4323"); s.r(14, 10, 4, 6, THATCH_D)
    s.poly([(0, 9), (12, 0), (25, 9)], WOOD_L); s.r(0, 9, 26, 1, THATCH_D); s.r(4, 5, 17, 1, THATCH_D)
    return s.outline()


def carabao(step=0):
    s = Sprite(24, 15)
    s.grid(1, 1, {"b": "#4b4752", "d": "#3a3740", "h": "#ddd3c2", "e": INK, "n": "#6b6672"}, [
        "h..........h........",
        ".hh......hh.........",
        "..hhhhhhhh..........",
        "...bbbbbb...........",
        "..bbebbebbbbbbbbbbb.",
        "..bbbbbbbbbbbbbbbbbb",
        "...nnnbbbbbbbbbbbbbb",
        "....nnbbbbbbbbbbbbbb",
        "......bbbbbbbbbbbbbd",
        ("......bb..bb...bb..d" if step == 0 else ".....bb....bb.bb...d"),
        ("......bb..bb...bb..." if step == 0 else ".....bb....bb.bb...."),
        ("......dd..dd...dd..." if step == 0 else ".....dd....dd.dd...."),
    ])
    return s.outline()


def farmer(step=0):
    m = member(skin=1, hair=1, style="short", pose="walk", step=step)
    s = Sprite(22, 36)
    s.paste(m, 0, 0)
    s.poly([(1, 4), (10, -2), (19, 4)], THATCH); s.r(1, 4, 19, 1, THATCH_D)
    return s


def star(c=GOLD):
    s = Sprite(9, 9)
    s.grid(1, 1, {"s": c, "l": GOLD_L}, ["...s...", "..sls..", "sssssss", ".sssss.", "..sss..", ".ss.ss.", "s.....s"])
    return s


def ph_sun():
    s = Sprite(38, 38)
    cx = cy = 19
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        for d in range(10, 18):
            s.r(int(round(cx + math.cos(a) * d)) - (1 if d < 14 else 0), int(round(cy + math.sin(a) * d)), 2 if d < 14 else 1, 1, GOLD)
    s.disc(cx, cy, 8, GOLD); s.disc(cx - 2, cy - 2, 3, GOLD_L)
    return s


def hall():
    s = Sprite(48, 36)
    s.poly([(2, 10), (24, 0), (46, 10)], MIST); s.r(2, 10, 45, 2, MIST_D)
    for x in (5, 14, 23, 32, 41):
        s.r(x, 12, 4, 18, MIST); s.r(x + 3, 12, 1, 18, MIST_D)
    s.r(2, 30, 45, 2, MIST_D); s.r(0, 32, 48, 2, MIST); s.r(0, 34, 48, 2, MIST_D)
    return s


def scales():
    s = Sprite(34, 32)
    s.r(16, 2, 2, 26, GOLD_D); s.r(12, 27, 10, 2, GOLD_D); s.r(10, 29, 14, 2, GOLD)
    s.r(4, 3, 26, 2, GOLD); s.disc(17, 2, 2, GOLD)
    for px in (5, 28):
        s.line([(px, 5), (px - 4, 14)], GOLD_D); s.line([(px, 5), (px + 4, 14)], GOLD_D)
        s.r(px - 5, 14, 11, 2, GOLD); s.r(px - 3, 16, 7, 1, GOLD_D)
    return s


def book():
    s = Sprite(34, 26)
    s.r(15, 12, 3, 11, WOOD); s.r(11, 22, 11, 2, WOOD)
    s.poly([(1, 4), (16, 7), (16, 14), (1, 11)], PAPER); s.poly([(16, 7), (31, 4), (31, 11), (16, 14)], PAPER)
    s.r(16, 7, 1, 7, INDIGO); s.line([(1, 11), (16, 14), (31, 11)], INDIGO)
    for k in range(3):
        s.line([(4, 7 + k * 2), (13, 9 + k * 2)], "#b9b2d6"); s.line([(19, 9 + k * 2), (28, 7 + k * 2)], "#b9b2d6")
    s.r(22, 0, 2, 7, "#c0392b")
    return s.outline()


def gavel():
    s = Sprite(20, 14)
    s.r(6, 10, 12, 3, WOOD); s.r(7, 9, 10, 1, WOOD_L)
    s.line([(4, 5), (13, 9)], WOOD_L, 2); s.r(0, 1, 7, 5, WOOD); s.r(0, 1, 7, 1, WOOD_L)
    return s.outline()


def clipboard():
    s = Sprite(34, 42)
    s.r(1, 3, 32, 38, WOOD); s.r(2, 4, 30, 36, WOOD_L); s.r(4, 7, 26, 31, WHITE)
    s.r(10, 1, 14, 5, SLATE); s.r(13, 0, 8, 2, SLATE)
    for k, c in enumerate((LEAF, CYAN, VIOLET, GOLD)):
        y = 10 + k * 7
        s.r(6, y, 5, 5, "#d7dbe5"); s.r(7, y + 1, 3, 3, WHITE)
        if k < 3:
            s.line([(7, y + 2), (8, y + 4), (12, y - 1)], c, 2)
        s.r(13, y + 1, 14 - k * 2, 2, "#c9cdd8")
    return s.outline()


def bulb():
    s = Sprite(18, 24)
    s.disc(8, 8, 7, GOLD_L); s.r(5, 4, 2, 2, WHITE); s.line([(6, 10), (8, 13), (10, 10)], GOLD_D)
    s.r(4, 15, 9, 2, "#c9cdd8"); s.r(5, 17, 7, 2, "#9aa0b0"); s.r(6, 19, 5, 1, SLATE)
    return s.outline()


def medal():
    s = Sprite(20, 24)
    s.poly([(2, 0), (8, 0), (12, 10), (6, 10)], VIOLET); s.poly([(16, 0), (10, 0), (6, 10), (12, 10)], CYAN)
    s.disc(9, 15, 6, GOLD); s.disc(9, 15, 4, GOLD_L)
    s.grid(7, 13, {"s": GOLD_D}, ["..s..", ".sss.", "sssss", ".s.s."])
    return s.outline()


def check_badge(c):
    s = Sprite(12, 12)
    s.disc(5, 5, 5, c); s.line([(2, 5), (4, 7), (8, 3)], WHITE, 2)
    return s


def calendar():
    s = Sprite(30, 30)
    s.r(0, 3, 30, 27, WHITE); s.r(0, 3, 30, 7, GOLD); s.r(5, 0, 2, 5, SLATE); s.r(23, 0, 2, 5, SLATE)
    for j in range(3):
        for i in range(5):
            s.r(3 + i * 5, 13 + j * 5, 3, 3, "#dfe2ea")
    s.r(17, 17, 7, 7, VIOLET); s.r(19, 19, 3, 3, WHITE)
    return s.outline()


def stage():
    s = Sprite(56, 30)
    s.r(0, 18, 56, 3, WOOD_L); s.r(0, 21, 56, 9, WOOD); s.r(2, 23, 52, 1, WOOD_L)
    s.r(27, 2, 1, 16, SLATE); s.r(24, 17, 7, 1, SLATE); s.r(26, 0, 3, 4, INK)
    return s


def coin(face=False):
    s = Sprite(16, 16)
    s.disc(7, 7, 7, GOLD_D); s.disc(7, 7, 6, GOLD); s.disc(7, 7, 4, GOLD_L)
    s.grid(4, 4, {"p": GOLD_D}, [".pppp", "ppppp", ".p..p", "ppppp", ".ppp.", ".p...", ".p..."])
    return s


def coin_stack(n):
    s = Sprite(12, n * 3 + 3)
    for k in range(n):
        y = s.h - 3 - k * 3
        s.r(1, y, 10, 3, GOLD); s.r(1, y, 10, 1, GOLD_L); s.r(1, y + 2, 10, 1, GOLD_D)
    return s.outline(GOLD_D)


def bars():
    s = Sprite(48, 42)
    s.r(0, 0, 1, 41, SLATE); s.r(0, 41, 48, 1, SLATE)
    for i, (h, c) in enumerate(((14, CYAN), (22, LEAF), (30, VIOLET), (38, GOLD))):
        s.r(4 + i * 11, 41 - h, 8, h, c); s.r(4 + i * 11, 41 - h, 8, 1, WHITE)
    return s


def magnifier():
    s = Sprite(22, 22)
    s.disc(13, 8, 8, SLATE); s.disc(13, 8, 6, "#d7f0f4"); s.r(10, 4, 2, 2, WHITE)
    s.line([(7, 14), (1, 20)], SLATE, 3)
    return s


def envelope():
    s = Sprite(26, 18)
    s.r(1, 1, 24, 16, WHITE); s.poly([(1, 1), (13, 10), (25, 1)], VIOLET)
    s.line([(1, 16), (10, 8)], "#d5d9e2"); s.line([(25, 16), (16, 8)], "#d5d9e2")
    s.grid(11, 2, {"h": WHITE}, [".h.h.", "hhhhh", ".hhh.", "..h.."])
    return s.outline()


def phone():
    s = Sprite(20, 34)
    s.r(1, 1, 18, 32, INK); s.r(3, 4, 14, 25, "#dff3f6"); s.r(8, 30, 4, 1, "#7b8090")
    s.r(5, 7, 8, 3, CYAN); s.r(7, 12, 8, 3, VIOLET); s.r(5, 17, 6, 3, CYAN); s.r(7, 22, 8, 3, GOLD)
    return s


def bubble(c, dots=True):
    s = Sprite(26, 16)
    s.r(1, 1, 24, 10, c); s.poly([(5, 11), (11, 11), (5, 15)], c)
    if dots:
        for x in (7, 12, 17):
            s.r(x, 5, 2, 2, WHITE)
    else:
        s.r(5, 4, 15, 1, WHITE); s.r(5, 7, 10, 1, WHITE)
    return s


def pin():
    s = Sprite(16, 20)
    s.disc(7, 7, 7, PINK); s.poly([(1, 10), (13, 10), (7, 19)], PINK); s.disc(7, 7, 3, WHITE)
    return s.outline()


def megaphone():
    s = Sprite(12, 12)
    s.r(0, 4, 3, 4, SLATE); s.poly([(3, 4), (10, 0), (10, 11), (3, 7)], GOLD); s.r(10, 0, 1, 12, GOLD_D)
    return s.outline()


def placard():
    s = Sprite(30, 20)
    s.r(1, 1, 28, 17, WHITE)
    s.grid(4, 5, {"h": PINK}, [".hh.hh.", "hhhhhhh", "hhhhhhh", ".hhhhh.", "..hhh..", "...h..."])
    s.grid(16, 5, {"l": LEAF, "s": G_DARK}, ["...lll.", "..lllll", ".lllll.", "lllls..", "..s....", ".s....."])
    return s.outline()


def flag_string(width, y0, sag, offset):
    s = Sprite(width, sag + 10)
    pts = [(x, int(round(sag * math.sin(math.pi * x / width)))) for x in range(0, width + 1, 2)]
    s.line(pts, SLATE)
    colors = [VIOLET, CYAN, LEAF, GOLD, PINK]
    for i, x in enumerate(range(3 + offset, width - 6, 10)):
        y = int(round(sag * math.sin(math.pi * x / width)))
        s.poly([(x, y + 1), (x + 6, y + 1), (x + 3, y + 7)], colors[(i + offset) % 5])
    return s


def sprout():
    s = Sprite(5, 5)
    s.r(2, 2, 1, 3, G_MID); s.r(0, 1, 2, 1, G_LIGHT); s.r(3, 0, 2, 2, G_LIGHT)
    return s


def confetti(c):
    s = Sprite(2, 2)
    s.r(0, 0, 2, 2, c)
    return s



# ------------------------------------------------------------------ the town: houses, shops, buildings, street
HOUSE_COLORS = [("#f3e6c8", "#e0cfa6"), ("#e6f2ee", "#c8e0d8"), ("#efe8fa", "#d6cbef"), ("#fbe9ef", "#efcad7"), ("#e8f3fb", "#c9dff0")]
ROOFS = ["#b4553f", "#4f6fa8", "#5a9e3c", "#8a6d4a", "#7562b5"]


def house(w, h, wall, roof, kind=0):
    s = Sprite(w, h + 8)
    c, cd = wall
    s.r(1, 7, w - 2, h, c); s.r(w - 3, 7, 2, h, cd)
    if kind == 1:   # pitched roof
        s.poly([(0, 7), (w // 2, 0), (w - 1, 7)], roof); s.r(0, 7, w, 1, OUT)
    else:           # flat roof with parapet
        s.r(0, 5, w, 2, roof)
    for wx in range(3, w - 5, 6):
        s.r(wx, 10, 3, 3, "#5d6f9a"); s.p(wx, 10, "#9fb0d6")
    s.r(w // 2 - 2, 7 + h - 6, 4, 6, "#7d6143")
    return s


def shop(w=26, h=16):
    s = house(w, h, HOUSE_COLORS[0], "#e7bf1e")
    for x in range(1, w - 1, 4):
        s.r(x, 13, 2, 2, "#e06aa3"); s.r(x + 2, 13, 2, 2, "#fdfdff")
    s.r(3, 16, w - 6, 5, "#3b4a7a"); s.r(3, 16, w - 6, 1, "#6d7fb3")
    return s


def tower(w, h, c, cd):
    s = Sprite(w, h)
    s.r(0, 0, w, h, c); s.r(w - 3, 0, 3, h, cd); s.r(0, 0, w, 1, cd)
    for y in range(3, h - 4, 5):
        for x in range(2, w - 4, 4):
            s.r(x, y, 2, 3, "#9fb0d6")
    return s


def lamp():
    s = Sprite(6, 30)
    s.r(2, 3, 1, 27, SLATE); s.r(2, 2, 4, 1, SLATE); s.r(4, 3, 2, 2, GOLD_L)
    return s


def town(width=W, seed=0):
    """A backdrop row of houses and buildings, 40 cells tall, bottom on row 39."""
    s = Sprite(width, 40)
    x, i = -seed * 7 % 23, seed
    towers = [(18, 34, "#dfe3f0", "#c4cadf"), (14, 28, "#e9e4f6", "#cfc6ea"), (16, 38, "#e0eef2", "#c3dbe2")]
    while x < width:
        k = (i * 7 + seed) % 6
        if k == 0:
            t = tower(*towers[i % 3]); s.paste(t, x, 40 - t.h); x += t.w + 1
        elif k == 3:
            sp = shop(); s.paste(sp, x, 40 - sp.h); x += sp.w + 1
        else:
            w = 18 + (i * 5) % 10
            hh = 14 + (i * 3) % 8
            sp = house(w, hh, HOUSE_COLORS[i % 5], ROOFS[(i * 2) % 5], kind=i % 2)
            s.paste(sp, x, 40 - sp.h); x += w + 1
        i += 1
    return s.outline("#b9b4cc")


def street(scene, y=GROUND):
    g = Sprite(W, H - y)
    g.r(0, 0, W, 2, "#d8d5e2"); g.r(0, 2, W, H - y - 2, "#6b6f80"); g.r(0, 2, W, 1, "#585c6c")
    for x in range(2, W, 16):
        g.r(x, 4, 8, 1, "#f4f1e6")
    scene.add(g, 0, y)

# ------------------------------------------------------------------ scene assembly
class Scene:
    def __init__(self):
        self.items = []          # (svg, preview_sprite, x, y)

    def add(self, spr, x, y, cls="", style=""):
        a = f' class="{cls}"' if cls else ""
        st = f' style="{style}"' if style else ""
        self.items.append((f'<g transform="translate({x} {y})"><g{a}{st}>{spr.paths()}</g></g>', spr, x, y))

    def frames(self, a, b, x, y, cls="", style=""):
        """Two-frame walk: frame b shows on alternate beats."""
        st = f' style="{style}"' if style else ""
        c = f' class="{cls}"' if cls else ""
        self.items.append((f'<g transform="translate({x} {y})"><g{c}{st}><g class="f-a">{a.paths()}</g><g class="f-b">{b.paths()}</g></g></g>', a, x, y))

    def raw(self, svg):
        self.items.append((svg, None, 0, 0))

    def ground(self, top, body, y=GROUND):
        g = Sprite(W, H - y)
        g.r(0, 0, W, H - y, body); g.r(0, 0, W, 1, top)
        self.add(g, 0, y)

    def svg(self):
        return (f'<svg class="page-scene" viewBox="0 0 {W} {H}" preserveAspectRatio="xMaxYMax slice" shape-rendering="crispEdges" aria-hidden="true" focusable="false">'
                + "".join(i[0] for i in self.items) + "</svg>")

    def preview(self):
        im = Sprite(W, H)
        for _, spr, x, y in self.items:
            if spr:
                im.paste(spr, x, y)
        return im.img


def walk(dist_from, dist_to, dur, delay=0):
    return f"--from:{dist_from}px;--to:{dist_to}px;animation-duration:{dur}s;animation-delay:{delay}s"


def introduction():
    s = Scene()
    for x, y, w, dur, d in ((40, 6, 24, 70, -10), (150, 12, 18, 90, -40), (215, 4, 26, 80, -25)):
        s.add(cloud(w), x, y, "drift", walk(-x - 40, W - x + 10, dur, d))
    sun = Sprite(18, 18); sun.disc(9, 9, 8, GOLD_L)
    s.add(sun, 196, 12, "glow")
    hills = Sprite(W, 40)
    hills.poly([(0, 18), (50, 12), (100, 16), (160, 8), (210, 14), (260, 10), (260, 40), (0, 40)], G_PALE)
    hills.poly([(0, 26), (70, 21), (140, 24), (200, 19), (260, 22), (260, 40), (0, 40)], G_FIELD)
    for k, y in enumerate((28, 31, 34)):
        for x in range(0, W, 7):
            hills.r(x + k * 2, y, 4, 1, "#c9ebb6")
    s.add(hills, 0, 30)
    s.add(kubo(), 168, 33)
    for x, h, lean, d in ((120, 28, 4, 0), (140, 22, -3, -1.5), (222, 30, -4, -3), (244, 24, 3, -2.2), (196, 18, 2, -0.7)):
        sp = palm(h, lean)
        s.add(sp, x - 20, GROUND - sp.h + 1, "sway", f"animation-delay:{d}s")
    s.ground("#7fb86a", G_LIGHT)
    road = Sprite(W, 6); road.r(0, 0, W, 6, "#c9b48a"); road.r(0, 0, W, 1, "#e0cfa8")
    for x in range(4, W, 14):
        road.r(x, 3, 6, 1, "#f4ead2")
    s.add(road, 0, GROUND)
    s.add(jeepney(), 150, GROUND - 20, "drive", walk(-190, W - 150 + 10, 22, -6))
    s.frames(carabao(0), carabao(1), 206, GROUND - 14, "amble", walk(-206 - 30, W - 206 + 30, 120, -60))
    s.frames(farmer(0), farmer(1), 228, GROUND - 33, "amble", walk(-228 - 30, W - 228 + 30, 120, -60))
    return s


def constitution():
    s = Scene()
    for x, y, d in ((110, 8, 0), (150, 4, -1.2), (238, 10, -2.1), (60, 14, -0.6)):
        s.add(star(), x, y, "twinkle", f"animation-delay:{d}s")
    s.add(ph_sun(), 176, 2, "spin")
    for x, y, w, dur, d in ((30, 20, 20, 80, -20), (120, 26, 16, 95, -60)):
        s.add(cloud(w), x, y, "drift", walk(-x - 40, W - x + 10, dur, d))
    s.add(town(seed=2), 0, GROUND - 40)
    s.add(hall(), 206, GROUND - 35)
    s.add(scales(), 146, GROUND - 31, "tilt")
    s.add(book(), 112, GROUND - 25)
    s.add(gavel(), 184, GROUND - 13)
    s.ground("#cfc8e6", "#e3def3")
    s.frames(member(0, 0, "short", "walk", 0), member(0, 0, "short", "walk", 1), 90, GROUND - 33, "amble", walk(-120, W - 90 + 20, 70, -30))
    return s


def best_practices():
    s = Scene()
    for i, (x, c) in enumerate(((100, LEAF), (132, CYAN), (196, VIOLET), (232, GOLD), (70, LEAF))):
        s.add(check_badge(c), x, 40, "rise", f"animation-delay:{-i * 1.7}s")
    glow = Sprite(30, 30); glow.disc(15, 15, 14, "#fff6c9")
    s.add(glow, 205, 2, "glow")
    s.add(bulb(), 211, 6, "bob")
    s.add(clipboard(), 150, GROUND - 42)
    s.add(medal(), 236, GROUND - 26, "bob", "animation-delay:-1s")
    s.ground("#bfe3e8", "#dcf0f3")
    tw = town(seed=7)
    s.items.insert(0, (f'<g transform="translate(0 {GROUND - 40})">{tw.paths()}</g>', tw, 0, GROUND - 40))
    s.add(member(2, 0, "long", "wave"), 124, GROUND - 33)
    s.add(member(1, 2, "spiky", "stand"), 188, GROUND - 33)
    return s


def roster():
    s = Scene()
    for x, y, w, dur, d in ((20, 8, 22, 85, -10), (140, 4, 18, 70, -50), (210, 14, 24, 95, -30)):
        s.add(cloud(w), x, y, "drift", walk(-x - 40, W - x + 10, dur, d))
    s.add(town(seed=1), 0, GROUND - 40)
    for x in (100, 170, 250):
        s.add(lamp(), x, GROUND - 30)
    street(s)
    crew = [(118, 0, 0, "long", "stand"), (138, 1, 1, "short", "wave"), (158, 2, 2, "ponytail", "stand"),
            (178, 3, 0, "spiky", "stand"), (198, 1, 1, "long", "wave"), (218, 0, 2, "short", "stand"), (238, 2, 0, "ponytail", "stand")]
    for i, (x, sk, hr, st, pose) in enumerate(crew):
        s.add(member(sk, hr, st, pose), x, GROUND - 33 - (i % 2), "bob" if pose == "wave" else "", f"animation-delay:{-i * 0.4}s")
    s.frames(member(3, 1, "short", "walk", 0), member(3, 1, "short", "walk", 1), 80, GROUND - 33, "amble", walk(-110, W - 80 + 20, 60, -20))
    return s


def advocacies():
    s = Scene()
    for x, y, w, dur, d in ((30, 10, 20, 80, -30), (180, 4, 24, 90, -10)):
        s.add(cloud(w), x, y, "drift", walk(-x - 40, W - x + 10, dur, d))
    s.add(town(seed=4), 0, GROUND - 40)
    for x in (60, 140, 220):
        s.add(lamp(), x, GROUND - 30)
    street(s)
    # the march: everyone shares one walk so the group moves together
    group = Sprite(150, 50)
    parts_a, parts_b = Sprite(150, 50), Sprite(150, 50)
    for spr in (parts_a, parts_b):
        spr.paste(placard(), 26, 0)
    for i, (x, sk, hr, st, pose) in enumerate(((0, 0, 1, "long", "megaphone"), (30, 2, 0, "short", "both_up"),
                                               (60, 1, 2, "ponytail", "hold"), (90, 3, 0, "spiky", "wave"), (120, 2, 1, "long", "walk"))):
        a = member(sk, hr, st, pose if pose != "walk" else "walk", 0)
        b = member(sk, hr, st, pose if pose != "walk" else "walk", 1)
        parts_a.paste(a, x, 14); parts_b.paste(b, x, 14)
        if pose == "megaphone":
            for spr in (parts_a, parts_b):
                spr.paste(megaphone(), x + 19, 22)
    s.frames(parts_a, parts_b, 104, GROUND - 47, "march", walk(-104 - 160, W - 104 + 10, 48, -20))
    return s


def events():
    s = Scene()
    s.add(flag_string(W, 0, 7, 0), 0, 2, "sway-top")
    s.add(flag_string(W, 0, 6, 5), 0, 10, "sway-top", "animation-delay:-2s")
    colors = [VIOLET, CYAN, LEAF, GOLD, PINK]
    for i in range(22):
        x = 60 + (i * 37) % 200
        s.add(confetti(colors[i % 5]), x, 16 + (i * 13) % 40, "fall", f"animation-delay:{-(i * 0.73) % 6:.2f}s")
    s.add(town(seed=3), 0, GROUND - 40)
    s.add(calendar(), 102, GROUND - 31, "bob")
    s.add(stage(), 150, GROUND - 29)
    s.add(member(0, 0, "short", "both_up"), 154, GROUND - 47, "bob")
    s.add(member(2, 1, "long", "wave"), 184, GROUND - 47, "bob", "animation-delay:-1.2s")
    s.ground("#ecd98c", "#f7edc4")
    for i, x in enumerate(range(208, 262, 8)):
        c = colors[i % 5]
        p = Sprite(8, 16); p.r(1, 6, 6, 10, c); p.r(2, 1, 4, 5, SKIN[i % 4][0]); p.r(2, 1, 4, 1, HAIR[i % 3][0])
        s.add(p.outline(), x, GROUND - 14 + (i % 2), "bob", f"animation-delay:{-i * 0.3}s")
    return s


def transparency():
    s = Scene()
    for i, x in enumerate((96, 122, 176, 214, 240, 70)):
        s.add(coin(), x, 44, "rise", f"animation-delay:{-i * 1.3}s")
    s.add(town(seed=5), 0, GROUND - 40)
    s.add(bars(), 112, GROUND - 42, "grow")
    for x, n in ((170, 4), (184, 7), (198, 10)):
        st = coin_stack(n)
        s.add(st, x, GROUND - st.h)
    s.add(coin(), 222, GROUND - 30, "flip")
    s.add(magnifier(), 226, 6, "sweep")
    s.ground("#bfe3e8", "#dcf0f3")
    return s


def contact():
    s = Scene()
    for i, (x, y, dur, d) in enumerate(((80, 30, 16, 0), (150, 10, 20, -7), (200, 24, 18, -12))):
        s.add(envelope(), x, y, "fly", walk(-x - 40, W - x + 10, dur, d))
    s.add(bubble(CYAN), 120, 6, "pop")
    s.add(bubble(GOLD, False), 222, 4, "pop", "animation-delay:-1.4s")
    s.add(town(seed=6), 0, GROUND - 40)
    s.frames(jeepney(), jeepney(), 60, GROUND - 20, "drive", walk(-110, W - 60 + 10, 20, -4))
    mp = Sprite(60, 26)
    mp.r(0, 0, 60, 26, "#eef0f5"); mp.line([(0, 16), (60, 8)], WHITE, 3); mp.line([(20, 0), (30, 26)], WHITE, 3)
    mp.r(4, 3, 9, 6, G_PALE); mp.r(44, 15, 11, 8, G_PALE)
    s.add(mp, 196, GROUND - 26)
    s.add(pin(), 218, GROUND - 40, "bob")
    s.add(phone(), 168, GROUND - 35)
    s.ground("#d5d8e2", "#ecedf1")
    s.add(member(1, 0, "ponytail", "wave"), 140, GROUND - 33)
    return s


SCENES = {"introduction": introduction, "constitution": constitution, "best_practices": best_practices,
          "roster": roster, "advocacies": advocacies, "events": events, "financial_dashboard": transparency,
          "contact": contact}
