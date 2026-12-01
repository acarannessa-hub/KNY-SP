"""Page scenes: pixel scenery with small pixel people in everyday clothes.

People stand still (no walk cycles); vehicles, clouds, flags, confetti and props still move.
Run from the project root:  python tools/scenes/make_page_scenes.py
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scenery import *          # noqa: F401,F403  (pixel scenery helpers)
from scenery import HAIR, SKIN
from pixel_people import pperson, dk

PH = 24          # a person's height in scene units


class Scene2(Scene):
    def person(self, x, **kw):
        """A small pixel person standing with feet on the ground at x (centre)."""
        seed = kw.pop("seed", int(x))
        move = kw.pop("move", "idle")
        y = kw.pop("y", GROUND + 1)
        kw.pop("h", None)
        a, b, feet = pperson(**kw)
        px, py = int(round(x)) - 9, int(round(y)) - feet - 1
        dur = 1.8 + (seed % 5) * 0.3
        delay = -(seed % 9) * 0.27
        if b is None:
            inner = a.paths()
            cls = move
        else:
            inner = f'<g class="fa">{a.paths()}</g><g class="fb">{b.paths()}</g>'
            cls = move + " waving"
        self.raw(f'<g transform="translate({px} {py})"><g class="{cls}" style="animation-duration:{dur:.2f}s;animation-delay:{delay:.2f}s">{inner}</g></g>')

    def crowd(self, x, colors, n=6, gap=8, **kw):
        """Audience from behind: pixel heads and shoulders, each bobbing on its own beat."""
        for i in range(n):
            c = colors[i % len(colors)]
            p = Sprite(8, 14)
            p.r(1, 6, 6, 8, c); p.r(2, 1, 4, 5, HAIR[i % 3][0]); p.r(3, 1, 2, 1, HAIR[i % 3][1])
            if i % 3 == 1:
                p.r(6, 0, 1, 6, SKIN[i % 4][0])
            p.outline()
            self.add(p, x + i * gap, GROUND - 13 + (i % 2), "bob", f"animation-delay:{-i * 0.27:.2f}s")


O = {   # a wardrobe of everyday outfits
    "violet_hoodie": dict(top="hoodie", top_c="#7562b5", top_c2="#f4f2ff", bottom="jeans", bottom_c="#34477a", shoes="#f4f2ff"),
    "cyan_tee": dict(top="tee", top_c="#1fa2b8", bottom="shorts", bottom_c="#3d4150", shoes="#2b2433"),
    "gold_dress": dict(top="dress", top_c="#e7bf1e", bottom="dress", shoes="#7d6143"),
    "stripes": dict(top="stripes", top_c="#fdfdff", top_c2="#e06aa3", bottom="jeans", bottom_c="#2c3e6b", shoes="#e06aa3"),
    "denim_jacket": dict(top="jacket", top_c="#fdfdff", top_c2="#5b7fc0", bottom="pants", bottom_c="#3d4150", shoes="#2b2433"),
    "leaf_polo": dict(top="polo", top_c="#5a9e3c", top_c2="#e8f5df", bottom="cargo", bottom_c="#c9b48a", shoes="#5c4323"),
    "pink_skirt": dict(top="longsleeve", top_c="#fdfdff", bottom="skirt", bottom_c="#e06aa3", shoes="#2b2433"),
    "orange_tee": dict(top="tee", top_c="#ff8a4c", bottom="jeans", bottom_c="#34477a", shoes="#fdfdff"),
    "teal_jacket": dict(top="jacket", top_c="#ffe27a", top_c2="#147f8f", bottom="jeans", bottom_c="#2c3e6b", shoes="#2b2433"),
    "farmer": dict(top="longsleeve", top_c="#8fb7d9", bottom="pants", bottom_c="#5e5a52", shoes="#5c4323"),
    "lilac_tee": dict(top="tee", top_c="#ab97e8", bottom="skirt", bottom_c="#34477a", shoes="#fdfdff"),
    "red_hoodie": dict(top="hoodie", top_c="#d9534f", top_c2="#fdfdff", bottom="shorts", bottom_c="#2c3e6b", shoes="#fdfdff"),
}


def clouds(s, specs):
    for x, y, w, dur, d in specs:
        s.add(cloud(w), x, y, "drift", walk(-x - 40, W - x + 10, dur, d))


def introduction():
    s = Scene2()
    clouds(s, ((40, 6, 24, 70, -10), (150, 12, 18, 90, -40), (215, 4, 26, 80, -25)))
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
    s.add(carabao(0), 204, GROUND - 14)
    s.person(232, skin=1, hair=1, hair_style="salakot", pose_r="wave", **O["farmer"])
    s.add(jeepney(), 150, GROUND - 20, "drive", walk(-190, W - 150 + 10, 22, -6))
    return s


def constitution():
    s = Scene2()
    for x, y, d in ((110, 8, 0), (150, 4, -1.2), (238, 10, -2.1), (60, 14, -0.6)):
        s.add(star(), x, y, "twinkle", f"animation-delay:{d}s")
    s.add(ph_sun(), 176, 2, "spin")
    clouds(s, ((30, 20, 20, 80, -20), (120, 26, 16, 95, -60)))
    s.add(town(seed=2), 0, GROUND - 40)
    s.add(hall(), 206, GROUND - 35)
    s.add(scales(), 146, GROUND - 31, "tilt")
    s.add(book(), 112, GROUND - 25)
    s.add(gavel(), 184, GROUND - 13)
    s.ground("#cfc8e6", "#e3def3")
    s.person(98, skin=2, hair=0, hair_style="bob", pose_r="hold", pose_l="hip", **O["denim_jacket"])
    return s


def best_practices():
    s = Scene2()
    tw = town(seed=7)
    s.add(tw, 0, GROUND - 40)
    for i, (x, c) in enumerate(((100, LEAF), (132, CYAN), (196, VIOLET), (232, GOLD), (70, LEAF))):
        s.add(check_badge(c), x, 40, "rise", f"animation-delay:{-i * 1.7}s")
    glow = Sprite(30, 30); glow.disc(15, 15, 14, "#fff6c9")
    s.add(glow, 205, 2, "glow")
    s.add(bulb(), 211, 6, "bob")
    s.add(clipboard(), 150, GROUND - 42)
    s.add(medal(), 236, GROUND - 26, "bob", "animation-delay:-1s")
    s.ground("#bfe3e8", "#dcf0f3")
    s.person(134, skin=0, hair=2, hair_style="ponytail", pose_r="wave", **O["teal_jacket"])
    s.person(196, skin=3, hair=0, hair_style="curly", pose_l="hip", **O["orange_tee"])
    return s


def roster():
    s = Scene2()
    clouds(s, ((20, 8, 22, 85, -10), (140, 4, 18, 70, -50), (210, 14, 24, 95, -30)))
    s.add(town(seed=1), 0, GROUND - 40)
    for x in (100, 170, 250):
        s.add(lamp(), x, GROUND - 30)
    street(s)
    crew = [(130, "violet_hoodie", 0, 0, "short", "down", "down"), (147, "gold_dress", 2, 1, "long", "down", "wave"),
            (164, "stripes", 1, 2, "cap", "hip", "down"), (181, "leaf_polo", 3, 0, "spiky", "down", "down"),
            (198, "pink_skirt", 4, 1, "bun", "down", "wave"), (215, "cyan_tee", 0, 2, "curly", "hip", "down"),
            (232, "denim_jacket", 2, 3, "ponytail", "down", "down")]
    for x, outfit, sk, hr, st, pl, pr in crew:
        s.person(x, skin=sk, hair=hr, hair_style=st, pose_l=pl, pose_r=pr, **O[outfit])
    return s


def advocacies():
    s = Scene2()
    clouds(s, ((30, 10, 20, 80, -30), (180, 4, 24, 90, -10)))
    s.add(town(seed=4), 0, GROUND - 40)
    for x in (60, 140, 220):
        s.add(lamp(), x, GROUND - 30)
    street(s)
    s.person(140, skin=0, hair=1, hair_style="long", pose_r="forward", prop="megaphone", **O["violet_hoodie"])
    s.person(166, skin=2, hair=0, hair_style="short", pose_l="up", pose_r="up", prop="sign", **O["leaf_polo"])
    s.person(188, skin=1, hair=2, hair_style="ponytail", pose_l="hold", pose_r="hold", prop="pot", **O["gold_dress"])
    s.person(208, skin=3, hair=0, hair_style="spiky", pose_r="wave", **O["red_hoodie"])
    s.person(228, skin=4, hair=3, hair_style="bun", pose_l="hip", prop="tote", **O["lilac_tee"])
    return s


def events():
    s = Scene2()
    s.add(flag_string(W, 0, 7, 0), 0, 2, "sway-top")
    s.add(flag_string(W, 0, 6, 5), 0, 10, "sway-top", "animation-delay:-2s")
    colors = [VIOLET, CYAN, LEAF, GOLD, PINK]
    for i in range(22):
        x = 60 + (i * 37) % 200
        s.add(confetti(colors[i % 5]), x, 16 + (i * 13) % 40, "fall", f"animation-delay:{-(i * 0.73) % 6:.2f}s")
    s.add(town(seed=3), 0, GROUND - 40)
    s.add(calendar(), 102, GROUND - 31, "bob")
    s.add(stage(), 150, GROUND - 29)
    s.ground("#ecd98c", "#f7edc4")
    s.person(164, y=GROUND - 10, skin=0, hair=0, hair_style="short", pose_l="up", pose_r="up", move="hop", **O["orange_tee"])
    s.person(190, y=GROUND - 10, skin=2, hair=1, hair_style="long", pose_r="wave", pose_l="hip", **O["pink_skirt"])
    s.crowd(208, colors=[VIOLET, CYAN, "#ff8a4c", LEAF, PINK, GOLD], n=7, gap=8)
    return s


def transparency():
    s = Scene2()
    s.add(town(seed=5), 0, GROUND - 40)
    for i, x in enumerate((96, 122, 176, 214, 240, 70)):
        s.add(coin(), x, 44, "rise", f"animation-delay:{-i * 1.3}s")
    s.add(bars(), 112, GROUND - 42, "grow")
    for x, n in ((170, 4), (184, 7), (198, 10)):
        st = coin_stack(n)
        s.add(st, x, GROUND - st.h)
    s.add(coin(), 222, GROUND - 30, "flip")
    s.add(magnifier(), 226, 6, "sweep")
    s.ground("#bfe3e8", "#dcf0f3")
    s.person(244, skin=1, hair=0, hair_style="cap", pose_r="phone", prop="phone", cap_c="#1fa2b8", **O["stripes"])
    return s


def contact():
    s = Scene2()
    s.add(town(seed=6), 0, GROUND - 40)
    for x, y, dur, d in ((80, 30, 16, 0), (150, 10, 20, -7), (200, 24, 18, -12)):
        s.add(envelope(), x, y, "fly", walk(-x - 40, W - x + 10, dur, d))
    s.add(bubble(CYAN), 120, 6, "pop")
    s.add(bubble(GOLD, False), 222, 4, "pop", "animation-delay:-1.4s")
    s.add(jeepney(), 60, GROUND - 20, "drive", walk(-110, W - 60 + 10, 20, -4))
    mp = Sprite(60, 26)
    mp.r(0, 0, 60, 26, "#eef0f5"); mp.line([(0, 16), (60, 8)], WHITE, 3); mp.line([(20, 0), (30, 26)], WHITE, 3)
    mp.r(4, 3, 9, 6, G_PALE); mp.r(44, 15, 11, 8, G_PALE)
    s.add(mp, 196, GROUND - 26)
    s.add(pin(), 218, GROUND - 40, "bob")
    s.add(phone(), 168, GROUND - 35)
    s.ground("#d5d8e2", "#ecedf1")
    s.person(146, skin=2, hair=2, hair_style="bob", pose_r="phone", prop="phone", **O["cyan_tee"])
    return s


def trophy():
    s = Sprite(24, 30)
    s.r(4, 1, 16, 2, GOLD_L); s.r(5, 3, 14, 8, GOLD); s.r(6, 11, 12, 3, GOLD); s.r(8, 14, 8, 2, GOLD_D)
    s.r(15, 3, 3, 9, GOLD_D); s.r(7, 4, 2, 6, GOLD_L)
    s.r(1, 3, 4, 2, GOLD); s.r(0, 5, 2, 4, GOLD); s.r(1, 9, 4, 2, GOLD)
    s.r(19, 3, 4, 2, GOLD); s.r(22, 5, 2, 4, GOLD); s.r(19, 9, 4, 2, GOLD)
    s.r(10, 16, 4, 5, GOLD_D); s.r(7, 21, 10, 2, GOLD); s.r(5, 23, 14, 5, "#5c4323"); s.r(5, 23, 14, 1, "#7d6143")
    s.grid(9, 5, {"s": GOLD_L}, ["..s..", ".sss.", "sssss", ".s.s."])
    return s.outline()


def certificate(seal=PINK):
    s = Sprite(26, 20)
    s.r(1, 1, 24, 18, WOOD); s.r(2, 2, 22, 16, PAPER)
    for y in (5, 8, 11):
        s.r(5, y, 16 - (y % 3) * 2, 1, "#c9cdd8")
    s.disc(19, 14, 3, seal); s.r(17, 16, 2, 4, seal); s.r(20, 16, 2, 4, seal); s.disc(19, 14, 1, GOLD_L)
    return s.outline()


def podium():
    s = Sprite(60, 16)
    for x, h, c in ((0, 9, CYAN), (20, 14, VIOLET), (40, 6, LEAF)):
        s.r(x, 16 - h, 20, h, c); s.r(x, 16 - h, 20, 1, WHITE); s.r(x + 17, 16 - h + 1, 3, h - 1, dk(c))
    return s.outline()


def achievements():
    s = Scene2()
    for x, y, d in ((100, 6, 0), (140, 14, -1.1), (236, 8, -2.0), (70, 18, -0.5), (200, 4, -1.6)):
        s.add(star(), x, y, "twinkle", f"animation-delay:{d}s")
    s.add(town(seed=8), 0, GROUND - 40)
    s.add(certificate(PINK), 96, 24, "bob")
    s.add(certificate(CYAN), 226, 18, "bob", "animation-delay:-1.3s")
    colors = [VIOLET, CYAN, LEAF, GOLD, PINK]
    for i in range(18):
        x = 110 + (i * 41) % 150
        s.add(confetti(colors[i % 5]), x, 10 + (i * 11) % 34, "fall", f"animation-delay:{-(i * 0.71) % 6:.2f}s")
    s.add(podium(), 150, GROUND - 16)
    s.add(trophy(), 214, GROUND - 30, "bob", "animation-delay:-0.6s")
    s.add(medal(), 128, GROUND - 26, "bob", "animation-delay:-1.8s")
    s.ground("#efc4d8", "#fbeaf2")
    s.person(160, y=GROUND - 9, pose_r="wave", skin=1, hair=0, hair_style="curly", move="idle", **O["teal_jacket"])
    s.person(180, y=GROUND - 14, pose_l="up", pose_r="up", skin=2, hair=1, hair_style="bun", move="hop", **O["gold_dress"])
    s.person(200, y=GROUND - 6, pose_l="wave", skin=0, hair=2, hair_style="spiky", **O["red_hoodie"])
    return s


SCENES2 = {"introduction": introduction, "constitution": constitution, "best_practices": best_practices,
           "roster": roster, "advocacies": advocacies, "events": events, "financial_dashboard": transparency,
           "contact": contact, "achievements": achievements}

for name, fn in SCENES2.items():
    svg = fn().svg()
    open(f"public_site/templates/_art_{name}.html", "w", encoding="utf-8").write(
        "{# Generated: animated pixel-art scenery with small pixel people in everyday clothes, for the page head. #}\n" + svg + "\n")
    print(name, len(svg))
