"""Карта Агента (сцена 3): пиктограмма замка без букв, пиксели на пергаменте.

    python3 tools/make_map.py   → props/map_castle.png, map_castle_arrow.png,
                                  map_castle_plan.png

Север — вверху (как в мире: +Y). Главные ворота — внизу (юг, дорога),
внутренние ворота — в стене двора, башня яйца — север-центр, яйцо на её
вершине, зал Ордена с ледяным трезубцем — запад.
1) карта; 2) + стрелка углём от ворот через двор к башне; 3) + кружок вокруг
яйца и железные фишки (рыцари) на стенах.
"""

import os
import random

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "props")
W, H = 100, 72
INK = (58, 40, 26)
RED = (150, 28, 22)


def parchment(seed=4):
    rnd = random.Random(seed)
    im = Image.new("RGB", (W, H))
    px = im.load()
    for y in range(H):
        for x in range(W):
            e = min(x, y, W - 1 - x, H - 1 - y)
            k = rnd.uniform(-10, 10) - (14 if e < 2 else 0) - (6 if e < 4 else 0)
            px[x, y] = (int(222 + k), int(198 + k), int(150 + k * 0.8))
    return im


def base():
    im = parchment()
    d = ImageDraw.Draw(im)
    # внешняя стена с башнями по углам
    d.rectangle((18, 10, 81, 63), outline=INK, width=2)
    for (x, y) in ((18, 10), (80, 10), (18, 62), (80, 62)):
        d.rectangle((x - 3, y - 3, x + 3, y + 3), fill=INK)
    # главные ворота (юг) — разрыв в стене и мост
    d.rectangle((45, 61, 54, 65), fill=(222, 198, 150))
    d.line((46, 64, 46, 70), fill=INK)
    d.line((53, 64, 53, 70), fill=INK)
    # внутренняя стена двора и внутренние ворота
    d.rectangle((28, 20, 71, 50), outline=INK, width=1)
    d.rectangle((47, 49, 52, 51), fill=(222, 198, 150))
    d.line((46, 49, 46, 52), fill=INK)
    d.line((53, 49, 53, 52), fill=INK)
    # башня яйца (север-центр): круг, на вершине яйцо
    d.ellipse((42, 12, 57, 27), outline=INK, width=2)
    d.ellipse((47, 15, 52, 22), fill=(40, 16, 52))
    d.point((49, 16), fill=(150, 80, 200))
    # зал Ордена (запад) с ледяным трезубцем
    d.rectangle((30, 30, 40, 44), outline=INK)
    d.line((35, 33, 35, 42), fill=(70, 140, 190))
    for x in (33, 35, 37):
        d.line((x, 32, x, 34), fill=(70, 140, 190))
    d.line((33, 34, 37, 34), fill=(70, 140, 190))
    # двор: тропинки пунктиром
    for y in range(28, 48, 3):
        d.point((49, y), fill=INK)
    return im


def arrow(im):
    d = ImageDraw.Draw(im)
    pts = [(49, 70), (49, 58), (49, 50), (51, 40), (50, 30)]
    for a, b in zip(pts, pts[1:]):
        d.line((*a, *b), fill=RED, width=2)
    d.polygon([(50, 26), (46, 31), (54, 31)], fill=RED)
    return im


def plan(im):
    d = ImageDraw.Draw(im)
    d.ellipse((40, 10, 59, 29), outline=RED, width=1)
    rnd = random.Random(9)
    for _ in range(26):
        side = rnd.choice("nsew")
        if side in "ns":
            x, y = rnd.randint(22, 77), 10 if side == "n" else 63
        else:
            x, y = 18 if side == "w" else 81, rnd.randint(14, 59)
        d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=(150, 152, 158), outline=(70, 70, 76))
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    b = base()
    b.save(os.path.join(OUT, "map_castle.png"))
    a = arrow(base())
    a.save(os.path.join(OUT, "map_castle_arrow.png"))
    plan(arrow(base())).save(os.path.join(OUT, "map_castle_plan.png"))
    print("saved maps to", OUT)


if __name__ == "__main__":
    main()
