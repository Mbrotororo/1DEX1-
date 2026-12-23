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


def panel(s, x, y, z, w, d, e, c=(1., .97, .9), k=1.0, v=1.):
    """Потолочная лампа: светящаяся плита в рамке."""
    s.box((x, y, z), (w / 2 + .06, d / 2 + .06, .05), top="gray_concrete")
    s.box((x, y, z - .035), (w / 2, d / 2, .035), top="white_concrete", ex=(e, v))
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
    s.box((-1.25, 27.5, .90), (.62, .40, .03), top="iron_block#8b9298", side="iron_block#7b8288")      # стол для папок
    for a in (-.56, .56):
        s.box((-1.25 + a, 27.5, .44), (.03, .36, .43), top="gray_concrete#8a8a90")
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
            panel(s, x, y, 3.96, 1.8, .6, 5., k=.9, v=1.32)              # 1.32: гаснут рядами (волна off)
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


GLASS = ["white_concrete#ffd9a0", "white_concrete#ffe6bf", "white_concrete#dfe9ff", "white_concrete#ffc27a"]


def city(s, seed, keep, *, n=60, tops=(-14, 6), step=9, lit=.42):
    """Ночной город из башен: блоки в сетке, окна — светящиеся прямоугольники (вид 1.25: их гасит волна off)."""
    g = np.random.default_rng(seed)
    lo, hi = s.lo, s.lo + np.array(s.n)
    kinds = [s.block(c) for c in ("gray_concrete#6d727c", "light_gray_concrete#5a606c", "polished_deepslate", "stone_bricks#6a6e78", "gray_terracotta#8a8a94")]
    slab = s.block("polished_deepslate")
    for bx in range(lo[0] + 2, hi[0] - step + 2, step):
        for by in range(lo[1] + 2, hi[1] - step + 2, step):
            w, d = g.integers(5, step - 1, 2)
            x0, y0 = bx + g.integers(0, step - 1 - w + 1), by + g.integers(0, step - 1 - d + 1)
            if not keep(x0 + w / 2, y0 + d / 2):
                continue
            top = int(g.integers(tops[0], tops[1] + 1))
            i = [slice(a - b, a - b + c) for a, b, c in ((x0, lo[0], w), (y0, lo[1], d))]
            s.g[i[0], i[1], : top - lo[2]] = g.choice(kinds)
            s.g[i[0], i[1], top - lo[2] - 1] = slab
            c = [s.B(k) for k in GLASS]
            fl = g.random((top - lo[2], 64)) < lit
            for z in range(lo[2] + 1, top - 2, 2):
                k = 0
                for nx, ny, L in ((0, -1, w), (0, 1, w), (-1, 0, d), (1, 0, d)):
                    for q in range(L):
                        k += 1
                        if not fl[z - lo[2], k % 64] or g.random() < .25:
                            continue
                        u0, u1, z0, z1 = q + .2, q + .8, z + .25, z + 1.15
                        if ny:
                            y = y0 - .02 if ny < 0 else y0 + d + .02
                            P = [(x0 + a, y, b) for a, b in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))]
                        else:
                            x = x0 - .02 if nx < 0 else x0 + w + .02
                            P = [(x, y0 + a, b) for a, b in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))]
                        s.quad([np.array(p, float) for p in P], np.array([nx, ny, 0.]), [(0, 1), (1, 1), (1, 0), (0, 0)], int(g.choice(c)), (g.uniform(.6, 2.4), 1.25), 1.0)


def flat(B):
    """Квартира: гостиная (y −5…3), коридор (y 4…12), ванная (x 2…6, y 7…12). Вентиляция — в стене гостиной под потолком."""
    import city as C
    s = C.City((-56, -94, -28), (56, 15, 9), B, 3)                  # окно выходит на проспект с девятого этажа
    s.lz = None
    X, Y, Z = s.X + .5, s.Y + .5, s.Z + .5
    C.around(s, (0, 24, -27), lambda x, y: y < -37)
    box = (np.abs(X) < 8) & (Y > -6) & (Y < 14) & (Z > -1) & (Z < 5)
    live = (np.abs(X) < 5) & (Y > -5) & (Y < 3) & (Z > 0) & (Z < 4)
    cor = (np.abs(X) < 1) & (Y > 3) & (Y < 12) & (Z > 0) & (Z < 4)
    bath = (X > 2) & (X < 6) & (Y > 7) & (Y < 12) & (Z > 0) & (Z < 4)
    vent = (X > 2) & (X < 4) & (Y > 3) & (Y < 7) & (Z > 3) & (Z < 4)
    door = (X > 1) & (X < 2) & (Y > 8) & (Y < 10) & (Z > 0) & (Z < 3)
    s.g[box & (Z < 0)] = s.block("spruce_planks", refl=.55)
    s.mix(box & (Z > 0), (s.block("white_terracotta#b9b7a4"), 3), (s.block("white_terracotta#aeac9a"), 2), seed=5, sc=2)
    s.g[box & (Z > 0) & (Z < 1) & (Y < 5) & (np.abs(X) < 7)] = s.block("dark_oak_planks")
    s.g[box & (Z > 4)] = s.block("white_concrete#b5b5b0")
    wet = (X > 1) & (X < 7) & (Y > 6) & (Y < 13) & (Z > 0) & (Z < 4) & ~vent
    s.g[wet & (X > 1.9) & ~((Y < 7) & (X < 2))] = s.block("white_concrete#c4ccd0")
    s.g[bath] = 0
    s.g[(X > 2) & (X < 6) & (Y > 7) & (Y < 12) & (Z < 0) & (Z > -1)] = s.block("polished_andesite#b8c2c8", refl=1.1)
    duct = (X > 1) & (X < 5) & (Y > 3) & (Y < 8) & (Z > 2) & (Z < 5)
    s.g[duct & (Y > 4) & (Y < 7) & ~bath] = s.block("iron_block#70757c")
    s.g[live | cor | vent | door] = 0
    s.g[(np.abs(X) < 3) & (Y > -6) & (Y < -5) & (Z > 1) & (Z < 3)] = 0        # окно
    for x in (-3, -1, 1, 3):
        s.box((x, -5.5, 2), (.05, .06, 1.), top="spruce_planks")
    for z in (1.04, 2.96):
        s.box((0, -5.5, z), (3., .08, .05), top="spruce_planks")
    s.box((0, -4.86, 1.0), (3.2, .22, .04), top="spruce_planks")
    for sd in (-1, 1):                                                          # шторы
        for i in range(4):
            s.box((sd * (3.0 + .17 * i), -4.86 + .05 * (i % 2), 1.75), (.09, .06, 1.4), top="red_wool#a0525a", side="red_wool#a0525a")
    # вентиляция: рамка (сама решётка — предмет, она падает)
    for x in (1.97, 4.03):
        s.box((x, 2.97, 3.5), (.05, .05, .5), top="iron_block#8d9298")
    s.box((3, 2.97, 3.03), (1.08, .05, .05), top="iron_block#8d9298")
    # диван спинкой к вентиляции, столик, ковёр
    sofa(s, -.4, -1.2)
    s.box((-.4, -3.1, .42), (.75, .36, .03), top="dark_oak_planks", side="dark_oak_planks")
    for a in (-.68, .68):
        s.box((-.4 + a, -3.1, .2), (.03, .3, .2), top="dark_oak_planks", side="dark_oak_planks")
    s.box((-.2, -2.6, .012), (2.4, 1.7, .012), top="red_wool#8a4a48", side="red_wool#8a4a48")
    s.box((-.2, -2.6, .018), (2.1, 1.4, .012), top="yellow_wool#b89a6a", side="yellow_wool#b89a6a")
    # проигрыватель — настоящий блок jukebox на тумбе
    s.box((-4.1, 1.9, .3), (.6, .55, .3), top="dark_oak_planks", side="dark_oak_planks")
    s.box((-4.1, 1.9, 1.1), (.5, .5, .5), top="jukebox_top", side="jukebox_side")
    for i in range(3):
        s.box((-4.5 + .8, .4 - i * 1.0, 1.0), (.0, .0, .0), top="bookshelf") if False else None
        s.box((-4.62, -.4 - i, 1.0), (.36, .5, 1.0), top="dark_oak_planks", side="bookshelf")
    # торшер и лампа под потолком
    s.box((3.9, -3.7, .02), (.2, .2, .02), top="gray_concrete")
    s.box((3.9, -3.7, .85), (.025, .025, .85), top="gray_concrete")
    s.box((3.9, -3.7, 1.78), (.24, .24, .18), top="white_concrete#ffdca8", side="white_concrete#ffdca8", ex=(5., 1.))
    s.lamps.append(((3.9, -3.7, 1.7), (1.0, .72, .42), 1.0))
    s.box((-.4, .9, 3.72), (.02, .02, .28), top="gray_concrete")
    s.box((-.4, .9, 3.34), (.17, .17, .13), top="white_concrete#ffdca8", side="white_concrete#ffdca8", ex=(6., 1.))
    s.lamps.append(((-.4, .9, 3.2), (1.0, .74, .45), 1.0))
    # кресло мужа и крестик на стене
    chair(s, 3.4, -.4, 180)
    # коридор: коврик, вешалка, дверь нараспашку
    s.box((0, 8, .012), (.55, 3.4, .012), top="green_wool#6a7a58", side="green_wool#6a7a58")
    s.box((.93, 11.1, 1.02), (.04, .48, 1.02), top="spruce_planks", side="spruce_planks")
    # ванная: ванна, раковина, зеркало
    tub(s, 4.75, 7.62)
    s.box((2.55, 11.55, .55), (.09, .09, .55), top="white_concrete")
    s.box((2.75, 11.62, 1.0), (.42, .32, .10), top="white_concrete")
    s.box((2.75, 11.60, 1.09), (.30, .20, .02), top="light_gray_concrete")
    s.box((2.75, 11.96, 2.05), (.62, .03, .62), top="iron_block#8d9298")
    s.box((2.75, 11.92, 2.05), (.56, .02, .56), top="light_blue_concrete#30363c", side="light_blue_concrete#30363c")
    s.box((4, 9.5, 3.94), (.4, .4, .05), top="white_concrete", ex=(5., 1.))
    s.lamps.append(((4, 9.5, 3.6), (.85, .95, 1.0), .8))
    return s


def sofa(s, x, y, c="blue_wool#5a6a8a"):
    s.box((x, y, .24), (1.25, .48, .24), top=c, side=c)
    for a in (-.6, .6):
        s.box((x + a, y - .06, .53), (.585, .42, .06), top="blue_wool#66789a", side="blue_wool#66789a")
    s.box((x, y + .46, .58), (1.25, .13, .58), top=c, side=c)
    for a in (-1.32, 1.32):
        s.box((x + a, y, .38), (.13, .55, .38), top=c, side=c)


def chair(s, x, y, a, c="brown_wool#8a6a50"):
    R = rot("z", a)
    q = lambda v: np.array([x, y, 0]) + R @ np.array(v, float)       # noqa: E731
    s.box(q((0, 0, .24)), (.45, .45, .24), R, top=c, side=c)
    s.box(q((0, .46, .62)), (.45, .12, .62), R, top=c, side=c)
    for k in (-.5, .5):
        s.box(q((k, 0, .38)), (.11, .5, .38), R, top=c, side=c)


def tub(s, x, y):
    """Ванна вдоль стены (длинной стороной по x)."""
    for a, h in (((x, y - .5, .38), (1.05, .06, .38)), ((x, y + .5, .38), (1.05, .06, .38)), ((x - 1.05, y, .38), (.06, .56, .38)), ((x + 1.05, y, .38), (.06, .56, .38)), ((x, y, .06), (1.0, .5, .06))):
        s.box(a, h, top="white_concrete", side="white_concrete")
    s.box((x, y, .56), (.99, .44, .01), top="black_concrete#584048", side="black_concrete#584048", ex=(1.6, 0.))
    s.box((x + 1.0, y, .98), (.03, .03, .22), top="iron_block")
    s.box((x + .9, y, 1.18), (.13, .03, .03), top="iron_block")


def roof(B):
    """Крыша ФБР 26×26 м, вокруг и ниже — город на все стороны."""
    import city as C
    s = C.City((-79, -75, -37), (79, 63, 9), B, 7)
    s.lz = None
    X, Y, Z = s.X + .5, s.Y + .5, s.Z + .5
    C.around(s, (0, -38, -36), lambda x, y: max(abs(x), abs(y - 38)) > 20)
    r = np.maximum(np.abs(X), np.abs(Y))
    s.g[(r < 14) & (Z < 0)] = s.block("polished_deepslate")
    s.mix((r < 13) & (Z < 0) & (Z > -1), (s.block("polished_deepslate", refl=1.15), 3), (s.block("gray_concrete#8a8f98", refl=.8), 2), (s.block("polished_andesite#7e848c", refl=1.3), 2), seed=4, sc=2.6, grain=.5)
    s.g[(r > 13) & (r < 14) & (Z > 0) & (Z < 1)] = s.block("polished_deepslate", "polished_andesite#8a9098")
    hut = (X > 5) & (X < 11) & (Y > 6) & (Y < 12) & (Z > 0) & (Z < 4)       # будка лестницы
    s.g[hut] = s.block("light_gray_concrete#7c838c", "polished_deepslate")
    s.box((8, 5.95, 1.1), (.62, .05, 1.1), top="iron_block#6a7078")
    s.box((8, 5.90, 2.7), (.22, .05, .08), top="red_concrete", ex=(6., 1.))
    s.lamps.append(((8, 5.4, 2.7), (1., .12, .08), .8))
    for x, y in ((-8.5, 7.5), (-8.5, 3.6), (7.5, -7.5)):                   # вентиляция
        s.box((x, y, .8), (1.3, 1.0, .8), top="iron_block#7c828a", side="iron_block#6a7078")
        s.box((x, y, 1.66), (.7, .7, .06), top="iron_bars" if False else "gray_concrete")
        for k in (-.6, 0, .6):
            s.box((x + k, y - 1.02, .8), (.22, .03, .55), top="gray_concrete#6a6a6a")
    s.box((-9.5, -8.5, 3.5), (.10, .10, 3.5), top="iron_block#6a7078")      # мачта с красным огнём
    for z in (2, 4, 6):
        s.box((-9.5, -8.5, z), (.6, .04, .04), top="iron_block#6a7078")
    s.box((-9.5, -8.5, 7.1), (.12, .12, .12), top="red_concrete", ex=(9., 1.))
    s.lamps.append(((-9.5, -8.5, 7.1), (1., .10, .06), .9))
    for a, b in ((-3.4, -3.4), (3.4, -3.4), (3.4, 3.4), (-3.4, 3.4)):       # разметка площадки: буква H
        pass
    for x in (-1.6, 1.6):
        s.box((x, 0, .006), (.28, 2.2, .006), top="white_concrete#9aa0a8", side="white_concrete#9aa0a8")
    s.box((0, 0, .006), (1.4, .28, .006), top="white_concrete#9aa0a8", side="white_concrete#9aa0a8")
    return s


SETS = dict(archive=archive, lobby=lobby, flat=flat, roof=roof)


def fbm(u, v, seed, n=5):
    """Бесшовный по u облачный шум 0…1 (u в оборотах)."""
    g = np.random.default_rng(seed)
    o, a, k = 0., .5, 6
    for _ in range(n):
        q = g.random((k * 2, k))
        x, y = u * k, v * k
        i, j = np.floor(x).astype(int), np.floor(y).astype(int)
        f, h = x - i, y - j
        f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h)
        p = lambda A, B: q[B % (2 * k), A % k]                       # noqa: E731,B023
        o = o + a * ((p(i, j) * (1 - f) + p(i + 1, j) * f) * (1 - h) + (p(i, j + 1) * (1 - f) + p(i + 1, j + 1) * f) * h)
        a, k = a * .55, k * 2
    return o


def sky(kind):
    v, u = np.mgrid[0:256, 0:1024]
    U, el = u / 1024, (v / 256) ** 2 * np.pi / 2
    az = (U - .5) * 2 * np.pi
    if kind == "room":                                              # отражения в помещении: ряд ламп на потолке
        return np.full((256, 1024, 3), .010) + np.exp(-((el - .75) / .10) ** 2)[..., None] * (np.cos(az * 6) > .3)[..., None] * np.array([.22, .23, .25])
    if kind == "storm":                                             # тучи с холодными просветами
        w = 1 / (np.sin(el) + .16)
        n = fbm(U + .02 * fbm(U, w * .3, 5), w * .42, 9, 6)
        n = np.clip((n - .36) / .42, 0, 1)
        c = (.012 + .11 * n ** 2.2)[..., None] * np.array([.62, .78, 1.12])
        return c + np.exp(-el * 9)[..., None] * np.array([.055, .060, .080])
    if kind == "dawn":
        n = fbm(U, 1 / (np.sin(el) + .2) * .4, 12, 6)
        s_ = np.exp(-(az / .9) ** 2)
        c = np.exp(-el * 3.2)[..., None] * (np.array([.50, .30, .22]) + s_[..., None] * np.array([1.5, .62, .16])) + (1 - np.exp(-el * 2.2))[..., None] * np.array([.12, .20, .40])
        return c * (1 - .35 * np.clip((n - .45) * 3, 0, 1) * np.exp(-el))[..., None]
    n = fbm(U, 1 / (np.sin(el) + .2) * .4, 7, 5)                    # ночной город: зарево снизу
    return np.exp(-el * 3.0)[..., None] * np.array([.080, .062, .060]) + np.array([.006, .009, .018]) + (np.clip(n - .4, 0, 1) * np.exp(-el * 1.5))[..., None] * np.array([.05, .045, .05])


def studio(B):
    s = Set((-10, -8, -2), (10, 10, 8), B, 1)
    s.g[(s.Z + .5 < 0)] = s.block("light_gray_concrete#c8c8c8")
    s.g[(s.Y + .5 > 6)] = s.block("light_gray_concrete#c8c8c8")
    s.lamps.append(((0, -4, 5), (.5, .5, .5), 1.))
    return s


SETS["studio"] = studio


def _city(B):
    import city as C                                                # большой, собирается только когда нужен
    return C.city(B)


SETS["city"] = _city


def vault(B):
    """Дальний зал архива (после титров): шкафы 666, 667 и открытый пустой 668, рядом столик с телефоном."""
    import city as C
    s = Set((-9, -7, -2), (9, 6, 7), B, 5)
    X, Y, Z = s.X + .5, s.Y + .5, s.Z + .5
    s.mix(Z < 0, (s.block("polished_andesite", refl=1.15), 4), (s.block("polished_andesite#c8ccd2", refl=1.15), 3), (s.block("polished_deepslate", refl=1.2), 1), seed=1, sc=2.5, grain=.8)
    inn = (np.abs(X) < 8) & (Y > -6) & (Y < 3) & (Z > 0) & (Z < 4)
    s.mix((Z > 0) & ~inn, (s.block("light_gray_concrete#7d868d"), 3), (s.block("light_gray_concrete#727b82"), 2), seed=2)
    s.g[inn & (Y > 2) & (np.mod(s.X, 4) == 2)] = s.block("polished_deepslate")
    k = "polished_blackstone"
    y = 2.0
    for n, x in (("666", -3.2), ("667", 0.), ("668", 3.2)):
        s.box((x, y - .02, 2.44), (.80, .40, .26), top=k, side=k)     # верх с номером
        m = C.text(n, 1, 0)[4:12]
        m = m[:, m.any(0).argmax():]
        w = m.shape[1] - m[:, ::-1].any(0).argmax()
        for r, c in np.argwhere(m[:, :w]):
            s.box((x + (c - (w - 1) / 2) * .040, y - .428, 2.60 - r * .040), (.020, .006, .020), top="white_concrete", ex=(.55, 1.))
        s.box((x, 2.66, 3.42), (.30, .05, .09), top="red_concrete", ex=(6., 1.))
        if n != "668":
            s.box((x, y, 1.09), (.80, .40, 1.09), top=k, side=k)
            for z in (.42, 1.10, 1.78):
                s.box((x, y - .41, z), (.70, .02, .28), top="netherite_block", side="netherite_block")
            for a in (-36, 36):
                for q in np.linspace(-1.05, 1.05, 8):
                    d = np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))])
                    s.box(np.array([x, y - .47, 1.10]) + d * q, (.045, .03, .15), rot("y", a), top="iron_block#8a8a90")
            s.box((x, y - .52, 1.10), (.13, .06, .16), top="gold_block")
        else:
            s.box((x, y + .37, 1.09), (.729, .03, 1.09), top=k, side=k)
            for a in (-.765, .765):
                s.box((x + a, y, 1.09), (.035, .40, 1.09), top=k, side=k)
            s.box((x, y, .035), (.73, .37, .035), top=k, side=k)
            a = np.radians(-104)                                    # дверца распахнута
            h = np.array([x - .78, y - .42, 1.09])
            s.box(h + np.array([np.cos(a), np.sin(a), 0]) * .76, (.76, .025, 1.05), rot("z", -104), top="netherite_block", side="netherite_block")
    s.box((5.15, 1.75, .80), (.48, .34, .03), top="iron_block#8b9298", side="iron_block#7b8288")
    for a in (-.42, .42):
        s.box((5.15 + a, 1.75, .39), (.03, .30, .38), top="gray_concrete#8a8a90")
    return s


SETS["vault"] = vault
