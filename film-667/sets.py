"""Места фильма «Папка 667»: блоки Minecraft + мелкие детали коробками. Метры, пол z = 0."""
import numpy as np
import models                                                       # noqa: F401  (пути)
from world import Set as _Set, rot


class Set(_Set):
    """Декорация, которая помнит свои коробки — для проверки, что никто не проходит сквозь мебель."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.solid = []

    def box(self, c, half, R=None, **k):
        super().box(c, half, R, **k)
        self.solid.append((np.array(c, float), np.array(half, float), np.eye(3) if R is None else np.asarray(R)))


def lines(s, *a, **k):
    s.box(*a, **k)


def cabinet(s, x, y, side, seed, *, h=2.0, tint="8b9298", open_=None):
    """Картотечный шкаф 1×0,6 м: четыре ящика с ручками и бирками. side: +1 — лицом к +x."""
    g = np.random.default_rng(abs(seed))
    c = "light_gray_concrete#" + tint
    s.box((x, y, h / 2), (.30, .485, h / 2), top=c, side=c)
    n = 4
    for i in range(n):
        z = h * (i + .5) / n
        out = .34 if open_ == i else g.choice([0, 0, 0, .012, .03])
        s.box((x + side * (.305 + out / 2), y, z), (.012 + out / 2, .455, h / n / 2 - .022), top="iron_block#" + tint, side="iron_block#" + tint)
        s.box((x + side * (.335 + out), y, z - .05), (.018, .10, .018), top="gray_concrete")
        s.box((x + side * (.320 + out), y, z + .10), (.006, .09, .045), top="white_concrete")


def panel(s, x, y, z, w, d, e, c=(1., .97, .9), k=1.0):
    """Потолочная лампа: светящаяся плита в рамке."""
    s.box((x, y, z), (w / 2 + .06, d / 2 + .06, .05), top="gray_concrete")
    s.box((x, y, z - .035), (w / 2, d / 2, .035), top="white_concrete", ex=(e, 1.))
    if k:
        s.lamps.append(((x, y, z - .35), c, k))


def archive(B):
    """Архив под офисом: длинный коридор шкафов, в конце шкаф 667 за решёткой."""
    s = Set((-7, -8, -2), (7, 34, 7), B, 5)
    X, Y, Z = s.X + .5, s.Y + .5, s.Z + .5
    fl = [(s.block("polished_andesite", refl=1.15), 4), (s.block("polished_andesite#c8ccd2", refl=1.15), 3), (s.block("polished_deepslate", refl=1.2), 1)]
    s.mix(Z < 0, *fl, seed=1, sc=2.5, grain=.8)
    wall = [(s.block("light_gray_concrete#9aa3aa"), 3), (s.block("light_gray_concrete#8f989f"), 2)]
    inn = (np.abs(X) < 3) & (Y > -7) & (Y < 32) & (Z > 0) & (Z < 5)
    s.mix((Z > 0) & ~inn, *wall, seed=2)
    beam = inn & (Z > 4) & (np.mod(s.Y, 6) == 0)
    s.g[beam] = s.block("polished_deepslate")
    col = inn & (np.abs(X) > 2) & (np.mod(s.Y, 6) == 0)
    s.g[col] = s.block("polished_deepslate")
    for y in range(-6, 28):
        if y % 6 == 0:
            continue
        for sd in (-1, 1):
            cabinet(s, sd * 2.68, y + .5, -sd, y * 7 + sd, open_=2 if (y, sd) in ((5, 1), (10, -1)) else None)
            if np.random.default_rng(abs(y * 13 + sd)).random() < .55:   # коробки с делами наверху
                g = np.random.default_rng(abs(y * 17 + sd))
                s.box((sd * 2.68, y + .5 + g.uniform(-.1, .1), 2.17), (.24, .3, .17), rot("z", g.uniform(-9, 9)), top="barrel_top#b79a78", side="brown_terracotta#d8b48c")
    for y in (-3, 3, 9, 15, 21, 27):                                # лампы и трубы
        panel(s, 0, y, 4.93, 1.5, .5, 5., k=1.0)
    for x, r in ((-1.9, .11), (-1.62, .07), (1.8, .14)):
        s.box((x, 12.5, 4.62), (r, 19.5, r), top="gray_concrete#9a9a9a")
    # шкаф 667: отдельно, под красной лампой, весь в цепях
    y = 29.6
    s.box((0, y, 1.35), (.8, .4, 1.35), top="polished_blackstone", side="polished_blackstone")
    for z in (.45, 1.15, 1.85, 2.4):
        s.box((0, y - .41, z), (.7, .02, .28 if z < 2 else .16), top="netherite_block", side="netherite_block")
    for a in (-32, 32):
        for q in np.linspace(-1.25, 1.25, 9):
            d = np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))])
            p = np.array([0, y - .47, 1.35]) + d * q
            s.box(p, (.045, .03, .15), rot("y", a), top="iron_block#8a8a90")
    s.box((0, y - .52, 1.35), (.13, .06, .16), top="gold_block")
    s.box((0, 31.9, 3.9), (.35, .06, .10), top="red_concrete", ex=(6., 1.))
    return s


def lobby(B):
    """Опенспейс ФБР у лифта: столы, перегородки, лифт в торце (y > 8)."""
    s = Set((-14, -16, -2), (14, 16, 7), B, 9)
    X, Y, Z = s.X + .5, s.Y + .5, s.Z + .5
    s.mix(Z < 0, (s.block("polished_andesite", refl=1.0), 3), (s.block("polished_diorite#a9adb2", refl=1.05), 2), seed=1, sc=2., grain=.9)
    inn = (np.abs(X) < 12) & (Y > -14) & (Y < 8) & (Z > 0) & (Z < 4)
    cab = (np.abs(X) < 3) & (Y > 8) & (Y < 12) & (Z > 0) & (Z < 4)
    s.mix((Z > 0) & ~inn & ~cab, (s.block("light_gray_concrete#a7b0b8"), 3), (s.block("light_gray_concrete#9ba4ac"), 2), seed=2)
    s.g[(np.abs(X) < 4) & (Y > 8) & (Y < 9) & (Z > 0) & (Z < 4) & ~cab] = s.block("polished_deepslate")
    s.g[(Y > 8) & (Y < 9) & cab & (Z > 3)] = s.block("polished_deepslate")
    in_ = (np.abs(X) < 4) & (Y > 9) & (Y < 13) & (Z > 0) & (Z < 5) & (s.g > 0)
    s.g[in_ & (Y > 9)] = s.block("dark_oak_planks")
    s.g[(np.abs(X) < 3) & (Y > 8) & (Y < 12) & (Z < 0) & (Z > -1)] = s.block("polished_blackstone", refl=1.2)
    for sd in (-1, 1):                                              # створки лифта наполовину в стенах, рама, поручни
        s.box((sd * 2.84, 8.62, 1.5), (.14, .06, 1.5), top="iron_block#b9bec4")
        s.box((sd * 2.93, 8.05, 1.55), (.10, .10, 1.6), top="iron_block#8d9298")
        s.box((sd * 2.90, 10.6, 1.05), (.03, 1.2, .04), top="gold_block")
    s.box((0, 8.05, 3.12), (3.03, .10, .12), top="iron_block#8d9298")
    s.box((0, 11.93, 1.05), (2.7, .03, .04), top="gold_block")
    s.box((0, 7.97, 3.45), (.42, .04, .17), top="black_concrete")
    s.box((0, 7.925, 3.45), (.10, .01, .10), top="red_concrete", ex=(7., 1.))
    s.box((3.4, 7.96, 1.25), (.10, .03, .17), top="iron_block")
    s.box((3.4, 7.925, 1.30), (.035, .01, .035), top="orange_concrete", ex=(6., 1.))
    panel(s, 0, 10.4, 3.96, 3.6, 1.7, 9., k=0)
    for x in (-8, 0, 8):
        for y in (-10, -4, 2):
            panel(s, x, y, 3.96, 1.8, .6, 5., k=.9)
    g = np.random.default_rng(4)
    for x in (-9.5, -6, 6, 9.5):                                    # столы с мониторами
        for y in (-10.5, -6.5, -2.5, 1.5):
            desk(s, x, y, g)
    return s


def desk(s, x, y, g):
    s.box((x, y, .74), (.85, .42, .035), top="spruce_planks", side="spruce_planks")
    for a in (-.78, .78):
        s.box((x + a, y, .36), (.035, .38, .36), top="gray_concrete")
    s.box((x, y + .5, .95), (.95, .03, .55), top="gray_wool#c8d0dc", side="gray_wool#c8d0dc")
    s.box((x - .1, y + .12, 1.10), (.34, .03, .21), rot("z", g.uniform(-12, 12)), top="black_concrete")
    s.box((x - .1, y + .20, .84), (.05, .04, .09), top="black_concrete")
    s.box((x - .1, y - .14, .785), (.26, .09, .012), rot("z", g.uniform(-6, 6)), top="gray_concrete")
    for _ in range(3):
        s.box((x + g.uniform(.3, .7), y + g.uniform(-.25, .25), .78 + .01 * _), (.10, .14, .006), rot("z", g.uniform(0, 60)), top="white_concrete")
    s.box((x + .55, y + .2, .83), (.04, .04, .055), top="red_terracotta" if g.random() < .5 else "white_concrete")


SETS = dict(archive=archive, lobby=lobby)


def sky(kind):
    v, u = np.mgrid[0:128, 0:512]
    az, el = (u / 512 - .5) * 2 * np.pi, (v / 128) ** 2 * np.pi / 2
    if kind == "room":                                              # отражения в помещении: ряд ламп на потолке
        a = np.full((128, 512, 3), .010) + np.exp(-((el - .75) / .10) ** 2)[..., None] * (np.cos(az * 6) > .3)[..., None] * np.array([.22, .23, .25])
    else:
        a = np.exp(-el * 2.2)[..., None] * np.array([.030, .034, .052]) + np.array([.004, .006, .012])
    return a


def studio(B):
    s = Set((-10, -8, -2), (10, 10, 8), B, 1)
    s.g[(s.Z + .5 < 0)] = s.block("light_gray_concrete#c8c8c8")
    s.g[(s.Y + .5 > 6)] = s.block("light_gray_concrete#c8c8c8")
    s.lamps.append(((0, -4, 5), (.5, .5, .5), 1.))
    return s


SETS["studio"] = studio
