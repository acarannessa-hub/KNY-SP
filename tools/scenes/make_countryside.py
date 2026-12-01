"""Generate the pixel-art Candelaria countryside (public_site/templates/_countryside.html).

Hills, rice rows, a bahay kubo and coconut palms on a pixel grid, in the idiom of the
organization's posters. Run from the project root:  python tools/scenes/make_countryside.py
"""
import math
from PIL import Image, ImageDraw

C = 8                      # scene cell size in viewBox units
TOP, BOTTOM, WIDTH = -240, 340, 1600


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d for a, b, c, d in zip(p0, p1, p2, p3))


def curve(start, segs):
    pts, cur = [], start
    for s in segs:
        c1, c2, end = s[0:2], s[2:4], s[4:6]
        for i in range(60):
            pts.append(bez(cur, c1, c2, end, i / 60))
        cur = end
    pts.append(cur)
    return pts


def y_at(pts, x):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * ((x - x0) / (x1 - x0) if x1 != x0 else 0)
    return pts[-1][1] if x > pts[-1][0] else pts[0][1]


def snap(v):
    return int(round(v / C)) * C


def land(pts, color):
    cols, d = [], []
    for i in range(WIDTH // C):
        cols.append(snap(y_at(pts, i * C + C / 2)))
    i = 0
    while i < len(cols):
        j = i
        while j + 1 < len(cols) and cols[j + 1] == cols[i]:
            j += 1
        d.append(f"M{i*C} {cols[i]}H{(j+1)*C}V{BOTTOM}H{i*C}z")
        i = j + 1
    return f'<path fill="{color}" d="{"".join(d)}"/>'


def dashes(pts, x0, x1, color, on=4, off=2, offset=0):
    d = []
    for i in range(x0 // C, x1 // C):
        if (i + offset) % (on + off) < on:
            d.append(f"M{i*C} {snap(y_at(pts, i*C + C/2))}h{C}v{C/2:g}h-{C}z")
    return f'<path fill="{color}" d="{"".join(d)}"/>'


def runs(img, palette):
    """Pixel image -> one path per color, horizontal runs, in cell units."""
    w, h = img.size
    px = img.load()
    out = []
    for color in palette:
        rgb = tuple(int(color[k:k + 2], 16) for k in (1, 3, 5))
        d = []
        for y in range(h):
            x = 0
            while x < w:
                if px[x, y] == rgb:
                    x2 = x
                    while x2 + 1 < w and px[x2 + 1, y] == rgb:
                        x2 += 1
                    d.append(f"M{x} {y}h{x2-x+1}v1h-{x2-x+1}z")
                    x = x2 + 1
                else:
                    x += 1
        if d:
            out.append(f'<path fill="{color}" d="{"".join(d)}"/>')
    return "".join(out)


TRUNK_D, TRUNK_L = "#7d6143", "#a5865f"
G_DARK, G_MID, G_LIGHT = "#2f6e2c", "#3d7a29", "#5a9e3c"
NUT = "#6b4f2a"
SPRITE_W, SPRITE_H = 44, 42


def palm(lean, height, fronds, nuts, curl):
    """One coconut palm sprite; base of the trunk at (22, 41)."""
    img = Image.new("RGB", (SPRITE_W, SPRITE_H), (255, 255, 255))
    dr = ImageDraw.Draw(img)
    bx, by = 22, SPRITE_H - 1
    cx, cy = bx + lean, by - height
    mx = bx + lean * 0.15 + curl                           # trunk bends like a real coconut palm
    for y in range(by, cy, -1):
        t = (by - y) / (by - cy)
        x = (1 - t) ** 2 * bx + 2 * (1 - t) * t * mx + t * t * cx
        w = 3 if t < 0.55 else 2
        col = TRUNK_L if (by - y) // 2 % 2 else TRUNK_D
        x0 = int(round(x - w / 2))
        dr.rectangle([x0, y, x0 + w - 1, y], fill=col)
    for (ang, length, droop, col) in fronds:
        a = math.radians(ang)
        prev = None
        for k in range(0, 41):
            t = k / 40
            s = length * t
            x = cx + math.cos(a) * s
            y = cy - math.sin(a) * s + droop * (s * s) / length
            p = (int(round(x)), int(round(y)))
            if prev:
                width = 3 if t < 0.3 else (2 if t < 0.7 else 1)
                dr.line([prev, p], fill=col, width=width)
            prev = p
    for (dx, dy) in nuts:
        dr.rectangle([cx + dx, cy + dy, cx + dx + 1, cy + dy + 1], fill=NUT)
    return runs(img, [TRUNK_D, TRUNK_L, G_DARK, G_MID, G_LIGHT, NUT])


PALMS = {
    "palm-a": palm(lean=5, height=30, curl=-3, nuts=[(-2, 1), (0, 2), (1, 0)], fronds=[
        (160, 15, 0.55, G_DARK), (20, 15, 0.55, G_DARK), (120, 11, 0.35, G_MID), (55, 12, 0.4, G_MID),
        (185, 13, 0.75, G_MID), (-5, 14, 0.8, G_LIGHT), (90, 8, 0.2, G_LIGHT), (140, 14, 0.6, G_LIGHT), (35, 14, 0.6, G_LIGHT)]),
    "palm-b": palm(lean=-6, height=27, curl=3, nuts=[(-1, 1), (1, 2)], fronds=[
        (170, 14, 0.7, G_DARK), (10, 16, 0.6, G_DARK), (130, 12, 0.45, G_MID), (65, 10, 0.3, G_MID),
        (200, 11, 0.9, G_LIGHT), (-15, 13, 0.85, G_LIGHT), (150, 15, 0.62, G_LIGHT), (40, 13, 0.5, G_LIGHT)]),
    "palm-c": palm(lean=2, height=34, curl=-2, nuts=[(-2, 1), (0, 2), (1, 1), (-1, 3)], fronds=[
        (165, 16, 0.6, G_DARK), (15, 16, 0.6, G_DARK), (110, 10, 0.3, G_MID), (75, 10, 0.3, G_MID),
        (190, 12, 0.85, G_MID), (-10, 12, 0.85, G_MID), (145, 15, 0.55, G_LIGHT), (35, 15, 0.55, G_LIGHT), (95, 7, 0.1, G_LIGHT)]),
}

# bahay kubo: thatch roof, bamboo walls, stilts, a dark window
hut = Image.new("RGB", (22, 18), (255, 255, 255))
hd = ImageDraw.Draw(hut)
hd.rectangle([4, 14, 4, 17], fill="#7d6143"); hd.rectangle([17, 14, 17, 17], fill="#7d6143"); hd.rectangle([10, 14, 10, 17], fill="#7d6143")
hd.rectangle([3, 8, 18, 13], fill="#d9b77a")
for x in range(4, 18, 3):
    hd.line([(x, 8), (x, 13)], fill="#c49a5c")
hd.rectangle([7, 9, 9, 11], fill="#5c4323")
hd.rectangle([13, 9, 15, 13], fill="#8a6d4a")
hd.polygon([(0, 8), (11, 0), (21, 8)], fill="#a5865f")
hd.line([(0, 8), (21, 8)], fill="#8a6d4a"); hd.line([(3, 5), (18, 5)], fill="#8a6d4a")
HUT = runs(hut, ["#7d6143", "#d9b77a", "#c49a5c", "#5c4323", "#8a6d4a", "#a5865f"])

back = curve((0, 230), [(180, 170, 360, 190, 520, 210), (700, 232, 860, 160, 1060, 170), (1260, 180, 1420, 210, 1600, 190)])
mid = curve((0, 262), [(220, 220, 420, 240, 640, 250), (860, 260, 1040, 214, 1260, 226), (1420, 234, 1520, 250, 1600, 244)])
front = curve((0, 300), [(260, 284, 520, 296, 800, 302), (1080, 308, 1340, 290, 1600, 296)])
rows = [curve((0, 286 + k * 18), [(380, 262 + k * 18, 640, 268 + k * 18, 1600, 282 + k * 18)]) for k in range(3)]


def place(pid, x, y, s, delay, cls):
    k = C * s
    sway = f'<animateTransform attributeName="transform" type="rotate" values="-1.2 0 0;1.2 0 0;-1.2 0 0" dur="6s" begin="{delay}" repeatCount="indefinite"/>'
    return (f'<g class="{cls}" transform="translate({x} {snap(y)})"><g>{sway}'
            f'<use href="#{pid}" transform="scale({k:g}) translate(-22 -41)"/></g></g>')


def sun():
    cx, cy, r = 1080, 112, 7          # in cells of C
    d = []
    for j in range(-r, r + 1):
        half = int(math.floor(math.sqrt(r * r - j * j) + 0.3))
        d.append(f"M{(cx // C - half) * C} {(cy // C + j) * C}h{(2 * half + 1) * C}v{C}h-{(2 * half + 1) * C}z")
    return f'<path class="sun-core" fill="#ffe27a" d="{"".join(d)}"/>'



def night_sky():
    """A pixel crescent moon and scattered stars, shown only at night."""
    d = []
    cx, cy, r = 448, 40, 6           # viewBox units
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            if i * i + j * j <= r * r + 2 and (i - 3) ** 2 + (j + 2) ** 2 > (r - 1) ** 2:
                d.append(f"M{(cx // C + i) * C} {(cy // C + j) * C}h{C}v{C}h-{C}z")
    moon = f'<path class="moon" fill="#fff3c4" d="{"".join(d)}"/>'
    stars = []
    pts = [(60, -180), (140, -120), (230, -200), (330, -90), (470, -170), (560, -60), (640, -190), (760, -130),
           (860, -200), (960, -90), (1050, -170), (1150, -110), (1250, -190), (1350, -70), (1450, -150), (1540, -200),
           (100, -40), (700, -20), (1000, 10), (1500, -10), (400, -210), (1200, 0)]
    pts = [(x, y) for x, y in pts if not 470 < x < 1130 or y < -190]
    for k, (x, y) in enumerate(pts):
        x, y = x // C * C, y // C * C
        big = k % 4 == 0
        dd = f"M{x} {y}h{C}v{C}h-{C}z" + (f"M{x - C} {y}h{C}v{C}h-{C}zM{x + C} {y}h{C}v{C}h-{C}zM{x} {y - C}h{C}v{C}h-{C}zM{x} {y + C}h{C}v{C}h-{C}z" if big else "")
        stars.append(f'<path class="star" style="animation-delay:{-(k * 0.37) % 3:.2f}s" fill="#fffbe6" d="{dd}"/>')
    return f'<g class="sky-night">{moon}{"".join(stars)}</g>'


svg = [
    '<svg class="countryside" viewBox="0 -240 1600 580" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">',
    '<defs><radialGradient id="sun" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff3b8"/><stop offset=".55" stop-color="#ffe27a" stop-opacity=".55"/><stop offset="1" stop-color="#ffe27a" stop-opacity="0"/></radialGradient>',
    "".join(f'<g id="{k}">{v}</g>' for k, v in PALMS.items()),
    f'<g id="kubo">{HUT}</g></defs>',
    '<g class="sky-sun"><circle class="sun" cx="1084" cy="116" r="130" fill="url(#sun)" shape-rendering="auto"/>',
    sun(),
    '</g><g class="land">',
    land(back, "#d4f0d6"),
    place("palm-b", 1210, 186, 0.5, "-3.2s", "palm-wide"),
    land(mid, "#a8d891"),
    *[dashes(r, 0, 1600, "#c9ebb6", offset=k * 2) for k, r in enumerate(rows)],
    f'<use href="#kubo" transform="translate({snap(640)} {snap(250) - 18 * 4 + 8}) scale(4)"/>',
    place("palm-c", 470, 256, 0.5, "-2s", "palm-wide"),
    place("palm-a", 860, 262, 0.5, "-1.1s", "palm-phone"),
    land(front, "#5a9e3c"),
    dashes(front, 0, 1600, "#4a8a32", on=1, off=5, offset=3),
    place("palm-a", 150, 300, 1, "0s", "palm-wide"),
    place("palm-b", 275, 296, 0.75, "-1.4s", "palm-wide"),
    place("palm-c", 1380, 298, 1, "-2.6s", "palm-wide"),
    place("palm-a", 1500, 300, 0.75, "-0.8s", "palm-wide"),
    place("palm-c", 455, 300, 1, "-0.4s", "palm-phone"),
    place("palm-b", 565, 300, 0.75, "-1.9s", "palm-phone"),
    place("palm-a", 1095, 300, 1, "-2.2s", "palm-phone"),
    place("palm-b", 1185, 300, 0.75, "-3s", "palm-phone"),
    '</g><rect class="veil" x="0" y="150" width="1600" height="190"/>',
    night_sky(),
    "</svg>",
]
open("public_site/templates/_countryside.html", "w", encoding="utf-8").write(
    "{# Generated by a script: pixel-art Candelaria countryside (hills, rice rows, bahay kubo, coconut palms). #}\n" + "\n".join(svg) + "\n")
print("bytes:", sum(len(s) for s in svg))
