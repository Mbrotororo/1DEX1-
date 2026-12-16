"""Реквизит сцены 10 и сцены после титров (пиксели, как предметы в игре).

    python3 tools/make_s10_props.py

* props/ice_trident_broken.png — обломок ледяного трезубца Командора (верх с
  зубцами и половина древка, конец древка рваный);
* skins/knights/commander_bandaged.png — Командор с перевязанным левым
  предплечьем (бинт на обоих слоях скина, на бинте пятно крови);
* props/order_badge.png — нагрудный герб Ордена (как на знамени: красное
  поле, золотой ромб, чёрное яйцо, золотая кайма), щиток 10×12;
* props/onion.png — луковица Шефа (в игре лука нет — свой предмет 16×16);
* props/page_map_crossed.png — страница блокнота Агента: карта замка со
  стрелкой к башне, перечёркнутая большим крестом;
* props/page_egg_wall.png — следующая страница: новое яйцо на стене замка.
"""

import os
import random
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import make_map  # noqa: E402

PROPS = os.path.join(ROOT, "props")
KNIGHTS = os.path.join(ROOT, "skins", "knights")


def broken_trident():
    im = Image.open(os.path.join(PROPS, "ice_trident.png")).convert("RGBA")
    px = im.load()
    for y in range(16):
        for x in range(16):
            # древко идёт по диагонали из (0, 15) вверх-вправо: всё ниже излома
            # (x + 15 - y < 9) убрать
            if x + (15 - y) < 6:
                px[x, y] = (0, 0, 0, 0)
    # рваный конец: один пиксель торчит, один отломан
    for (x, y) in ((2, 12),):
        px[x, y] = (0, 0, 0, 0)
    out = os.path.join(PROPS, "ice_trident_broken.png")
    im.save(out)
    return out


BANDAGE = (0xe8, 0xe4, 0xda)
BANDAGE_D = (0xc9, 0xc2, 0xb4)
BLOOD = (0x9a, 0x1e, 0x1e)


def commander_bandaged():
    im = Image.open(os.path.join(KNIGHTS, "commander.png")).convert("RGBA")
    # левая рука: основной слой x 32..47, второй слой x 48..63, строки 52..63;
    # предплечье — нижние 6 строк (58..63); бинт на строках 57..61
    for x0 in (32, 48):
        for y in range(57, 62):
            for x in range(x0, x0 + 16):
                c = BANDAGE if (x + y) % 3 else BANDAGE_D
                if y in (57, 61):
                    c = BANDAGE_D
                im.putpixel((x, y), (*c, 255))
    # пятно крови спереди (передняя грань руки: x0+4..x0+7)
    for (dx, y) in ((5, 59), (6, 59), (6, 60)):
        for x0 in (32, 48):
            im.putpixel((x0 + dx, y), (*BLOOD, 255))
    out = os.path.join(KNIGHTS, "commander_bandaged.png")
    im.save(out)
    return out


GOLD = (0xe8, 0xb8, 0x2c)
GOLD_D = (0xa8, 0x7a, 0x14)
RED = (0xb0, 0x2e, 0x26)
RED_D = (0x80, 0x1c, 0x18)
BLACK = (0x1d, 0x1d, 0x21)
PURP = (0x89, 0x32, 0xb8)


def badge():
    W, H = 10, 12
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rows = [
        "GGGGGGGGGG",
        "GRRRRRRRRG",
        "GRRRYRRRRG",
        "GRRYKYRRRG",
        "GRYKKKYRRG",
        "GRYKPKYRRG",
        "GRRYKYRRRG",
        "GRRRYRRRRG",
        ".GRRRRRRG.",
        "..GRRRRG..",
        "...GRRG...",
        "....GG....",
    ]
    pal = {"G": GOLD, "R": RED, "Y": GOLD, "K": BLACK, "P": PURP}
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            c = pal[ch]
            # тень по правому и нижнему краю — объём, как у предметов в игре
            if ch == "G" and (x >= W - 2 or y >= 8):
                c = GOLD_D
            if ch == "R" and (x >= 7):
                c = RED_D
            im.putpixel((x, y), (*c, 255))
    out = os.path.join(PROPS, "order_badge.png")
    im.save(out)
    return out


def onion():
    rows = [
        "................",
        ".......g........",
        "......gG........",
        "......Gg.g......",
        ".......Gg.......",
        "......wWWw......",
        ".....wWpWWw.....",
        "....wWpWWpWw....",
        "...wWpWWWpWWw...",
        "...wWpWWWpWWw...",
        "...wpWWWWWpWw...",
        "....wpWWWpWw....",
        ".....wpWWpw.....",
        "......wbbw......",
        ".......b........",
        "................",
    ]
    pal = {"g": (0x5e, 0x9c, 0x2e), "G": (0x3f, 0x76, 0x1c), "w": (0xb8, 0x96, 0xb0),
           "W": (0xea, 0xd8, 0xe2), "p": (0x9a, 0x5c, 0x8e), "b": (0x8a, 0x6a, 0x48)}
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                im.putpixel((x, y), (*pal[ch], 255))
    out = os.path.join(PROPS, "onion.png")
    im.save(out)
    return out


def page_map_crossed():
    im = make_map.arrow(make_map.base())
    d = ImageDraw.Draw(im)
    ink = (34, 24, 18)
    for k in (-1, 0, 1):
        d.line((14 + k, 6, 86 + k, 68), fill=ink, width=3)
        d.line((86 + k, 6, 14 + k, 68), fill=ink, width=3)
    out = os.path.join(PROPS, "page_map_crossed.png")
    im.save(out)
    return out


def page_egg_wall():
    im = make_map.parchment(seed=11)
    d = ImageDraw.Draw(im)
    ink = make_map.INK
    W, H = make_map.W, make_map.H
    # стена с зубцами поперёк страницы, по ней — каменная кладка
    top = 44
    d.rectangle((6, top, W - 7, H - 6), outline=ink, width=1)
    for x in range(6, W - 7, 8):
        d.rectangle((x, top - 5, x + 4, top), outline=ink, fill=None)
    for y in range(top + 6, H - 6, 6):
        off = 0 if (y // 6) % 2 else 4
        for x in range(6 + off, W - 7, 8):
            d.line((x, y - 6, x, y), fill=ink)
        d.line((6, y, W - 7, y), fill=ink)
    # яйцо на стене, над зубцами — тёмное, с фиолетовыми искрами
    cx = 52
    d.ellipse((cx - 7, top - 22, cx + 7, top - 2), fill=(40, 16, 52), outline=ink)
    for (x, y) in ((cx - 3, top - 16), (cx + 2, top - 11), (cx - 1, top - 7)):
        d.point((x, y), fill=(150, 80, 200))
    rnd = random.Random(5)
    for _ in range(9):
        x = cx + rnd.randint(-16, 16)
        y = top - 24 + rnd.randint(-8, 10)
        d.point((x, y), fill=(150, 80, 200))
    # кружок вокруг яйца красным — «цель»
    d.ellipse((cx - 13, top - 28, cx + 13, top + 4), outline=make_map.RED, width=1)
    out = os.path.join(PROPS, "page_egg_wall.png")
    im.save(out)
    return out


def main():
    for f in (broken_trident, commander_bandaged, badge, onion, page_map_crossed,
              page_egg_wall):
        print(f())


if __name__ == "__main__":
    main()
