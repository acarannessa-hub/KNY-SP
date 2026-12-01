"""Small pixel-art young people in varied everyday clothes, with idle frames.

pperson(...) returns (frame_a, frame_b_or_None, feet_row). Frame b differs only where
the figure moves (a waving arm). Sprites are outlined like the rest of the scenery.
"""
from scenery import Sprite, OUT

SKINS = [("#c68a5e", "#a66f47"), ("#a8714a", "#8a5a39"), ("#d9a273", "#b9845a"), ("#b97d55", "#98633f"), ("#8d5a3a", "#74482d")]
HAIRS = [("#2a2220", "#4a3c36"), ("#3b2a22", "#5e4636"), ("#1f1a1a", "#3e3434"), ("#4a3226", "#6b4a38")]
TOP = 12          # rows above the head for raised arms and signs
OX = 4            # left margin


def dk(c, f=0.78):
    r, g, b = (int(c[k:k + 2], 16) for k in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))


def _figure(frame, skin, hair, hair_style, top, top_c, top_c2, bottom, bottom_c, shoes, pose_l, pose_r, prop, cap_c):
    s = Sprite(OX * 2 + 20, TOP + 25)
    sk, skd = SKINS[skin % len(SKINS)]
    hc, hl = HAIRS[hair % len(HAIRS)]

    def R(c, r, w, h, col):        # relative cell rectangle
        s.r(OX + c, TOP + r, w, h, col)

    long_sleeve = top in ("hoodie", "jacket", "longsleeve")
    sleeve = top_c2 if top == "jacket" else top_c
    if hair_style == "long":
        R(2, 1, 7, 8, hc)
    if hair_style == "ponytail":
        R(9, 2, 1, 5, hc); R(9, 1, 1, 1, hl)
    # legs, bottoms, shoes
    if bottom in ("jeans", "pants", "cargo"):
        R(2, 14, 7, 2, bottom_c); R(2, 16, 3, 5, bottom_c); R(6, 16, 3, 5, bottom_c)
        R(4, 16, 1, 5, dk(bottom_c)); R(8, 14, 1, 7, dk(bottom_c))
        if bottom == "cargo":
            R(2, 17, 1, 2, dk(bottom_c, 0.7))
    else:
        R(3, 17, 2, 4, sk); R(6, 17, 2, 4, sk)
        if bottom == "shorts":
            R(2, 14, 7, 3, bottom_c); R(8, 14, 1, 3, dk(bottom_c))
        elif bottom in ("skirt", "dress"):
            col = top_c if bottom == "dress" else bottom_c
            R(2, 14, 7, 2, col); R(1, 16, 9, 2, col); R(8, 14, 1, 2, dk(col)); R(8, 16, 2, 2, dk(col))
    R(2, 21, 3, 2, shoes); R(6, 21, 3, 2, shoes); R(2, 21, 1, 1, "#ffffff" if shoes != "#fdfdff" else "#d9d8e6")
    # torso
    R(2, 7, 7, 7, top_c); R(8, 7, 1, 7, dk(top_c))
    if top == "stripes":
        for r in (8, 10, 12):
            R(2, r, 7, 1, top_c2)
    if top == "jacket":
        R(2, 7, 2, 7, top_c2); R(7, 7, 2, 7, top_c2); R(8, 7, 1, 7, dk(top_c2))
    if top == "polo":
        R(4, 7, 1, 1, top_c2); R(6, 7, 1, 1, top_c2); R(5, 8, 1, 2, dk(top_c))
    if top == "hoodie":
        R(3, 6, 1, 1, dk(top_c)); R(7, 6, 1, 1, dk(top_c)); R(4, 11, 3, 2, dk(top_c)); R(4, 8, 1, 2, top_c2); R(6, 8, 1, 2, top_c2)
    if top == "tee":
        R(4, 7, 3, 1, dk(top_c, 0.85))
    # head and hair
    R(5, 6, 1, 1, skd)
    R(3, 1, 5, 5, sk); R(7, 2, 1, 4, skd)
    if hair_style == "salakot":
        R(3, 1, 5, 1, hc)
        s.poly([(OX - 1, TOP + 1), (OX + 5, TOP - 3), (OX + 11, TOP + 1)], "#c9a46a"); R(-1, 1, 13, 1, "#8a6d4a")
    elif hair_style == "cap":
        R(2, 0, 7, 2, cap_c); R(8, 1, 3, 1, dk(cap_c)); R(2, 2, 1, 2, hc)
    else:
        R(3, 0, 5, 1, hc); R(2, 1, 7, 1, hc); R(2, 2, 1, 2, hc); R(8, 2, 1, 1, hc); R(4, 0, 1, 1, hl)
        if hair_style == "spiky":
            R(3, -1, 1, 1, hc); R(5, -1, 1, 1, hc); R(7, -1, 1, 1, hc)
        if hair_style in ("bob", "long"):
            R(2, 2, 1, 5 if hair_style == "bob" else 7, hc); R(8, 2, 1, 5 if hair_style == "bob" else 7, hc)
        if hair_style == "bun":
            R(4, -2, 3, 2, hc); R(5, -2, 1, 1, hl)
        if hair_style == "curly":
            R(3, -1, 5, 1, hc); R(2, 0, 7, 1, hc); R(1, 1, 1, 3, hc); R(9, 1, 1, 3, hc); R(5, -1, 1, 1, hl); R(3, 1, 1, 1, hl)
    R(4, 3, 1, 1, OUT); R(6, 3, 1, 1, OUT)

    # arms
    def arm(side, pose):
        c = 0 if side == "L" else 9
        far = -1 if side == "L" else 1            # step outward
        if pose == "down":
            R(c, 7, 2, 2 if not long_sleeve else 6, sleeve)
            if not long_sleeve:
                R(c, 9, 2, 4, sk)
            R(c, 13, 2, 1, sk)
        elif pose == "hip":
            R(c, 7, 2, 2, sleeve)
            R(c + 1 if side == "R" else c, 9, 1, 2, sleeve if long_sleeve else sk)
            R(c if side == "R" else c + 1, 11, 1, 1, sk)
        elif pose == "wave":
            R(c, 6, 2, 2, sleeve)
            if frame == 0:
                R(c, 1, 2, 5, sleeve if long_sleeve else sk); R(c, 0, 2, 1, sk)
            else:
                R(c + far, 1, 2, 3, sleeve if long_sleeve else sk); R(c, 4, 2, 2, sleeve if long_sleeve else sk); R(c + far * 2 if far > 0 else c - 2, 0, 2, 1, sk)
        elif pose == "up":
            R(c, 6, 2, 2, sleeve); R(c, -2, 2, 8, sleeve if long_sleeve else sk); R(c, -3, 2, 1, sk)
        elif pose == "forward":
            R(c, 7, 2, 2, sleeve); R(c + far * 2 if far > 0 else c - 2, 8, 2, 2, sleeve if long_sleeve else sk); R(c + far * 3 if far > 0 else c - 3, 8, 2, 2, sk)
        elif pose == "hold":
            R(c, 7, 2, 3, sleeve); R(c + (2 if side == "L" else -2) + (0), 10, 2, 2, sk)
        elif pose == "phone":
            R(c, 7, 2, 2, sleeve); R(c, 4, 1, 3, sleeve if long_sleeve else sk); R(c - 1, 3, 1, 2, "#1b1d29")

    arm("L", pose_l)
    arm("R", pose_r)
    if prop == "pot":
        R(4, 10, 3, 3, "#b5653a"); R(4, 10, 3, 1, "#8e4a27"); R(5, 8, 1, 2, "#3d7a29"); R(3, 7, 2, 1, "#5a9e3c"); R(6, 6, 2, 2, "#5a9e3c")
    if prop == "tote":
        R(9, 11, 3, 3, top_c2); R(9, 9, 1, 2, top_c2)
    s.outline()
    if prop == "megaphone":
        m = Sprite(9, 9)
        m.r(0, 3, 2, 3, "#3d4150"); m.poly([(2, 3), (7, 0), (7, 8), (2, 5)], "#e7bf1e"); m.r(7, 0, 1, 9, "#b8900f")
        m.outline()
        s.paste(m, OX + 13, TOP + 5)
    if prop == "sign":
        g = Sprite(17, 12)
        g.r(1, 1, 15, 10, "#fdfdff")
        g.grid(3, 3, {"h": "#e06aa3"}, [".h.h.", "hhhhh", ".hhh.", "..h.."])
        g.grid(9, 3, {"l": "#5a9e3c", "s": "#2f6e2c"}, ["..ll", ".lll", "lls.", "s..."])
        g.outline()
        s.paste(g, OX - 3, TOP - 13)
    return s


def pperson(skin=0, hair=0, hair_style="short", top="tee", top_c="#7562b5", top_c2="#ffffff", bottom="jeans",
            bottom_c="#34477a", shoes="#2b2433", pose_l="down", pose_r="down", prop=None, cap_c="#e7bf1e"):
    args = (skin, hair, hair_style, top, top_c, top_c2, bottom, bottom_c, shoes, pose_l, pose_r, prop, cap_c)
    a = _figure(0, *args)
    b = _figure(1, *args) if "wave" in (pose_l, pose_r) else None
    return a, b, TOP + 23
