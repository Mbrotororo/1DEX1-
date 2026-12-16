"""Скин 1DEX1 «после боя» для сцены 10: несколько пикселей поверх его скина —
царапина на подбородке, кровь и прореха на худи, грязь на коленях и рукавах.

Глаза, брови, рот и лоб не трогаем: лицо анимируется (character.FACES
"10_1dex1"), лоб должен оставаться одного цвета. Второй слой скина не меняем.

    python3 tools/make_hurt_skin.py   → skins/10_1dex1_hurt.png
"""

import os

from PIL import Image

FILM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(FILM, "skins", "10_1dex1.png")
DST = os.path.join(FILM, "skins", "10_1dex1_hurt.png")

BLOOD = (0x8a, 0x1a, 0x1a)       # подсохшая
FRESH = (0xa8, 0x22, 0x22)       # свежая
BRUISE = (0xa8, 0x6e, 0x5a)      # ссадина на коже
DIRT = (0x4e, 0x40, 0x46)        # грязь на ткани
MUD = (0x3e, 0x33, 0x30)         # земля на коленях
RIP_EDGE = (0x3a, 0x2f, 0x55)    # края прорехи на худи
SKIN = (0xda, 0xb3, 0x9c)        # кожа в прорехе

PIXELS = {
    # голова, спереди (8..15, 8..15): подбородок справа (для зрителя) — порез
    (14, 15): BLOOD, (15, 15): FRESH, (8, 15): BRUISE,
    # голова, левый бок (16..23, 8..15): царапина на скуле
    (17, 14): FRESH, (18, 15): BLOOD,
    # тело, спереди (20..27, 20..31): кровь на груди, прореха, грязь
    (21, 22): BLOOD, (22, 22): FRESH, (21, 23): BLOOD,
    (24, 26): RIP_EDGE, (25, 26): SKIN, (26, 26): RIP_EDGE, (25, 27): RIP_EDGE,
    (23, 30): DIRT, (24, 31): DIRT,
    # тело, сзади (32..39, 20..31): след падения на спину
    (34, 27): DIRT, (35, 27): DIRT, (35, 28): MUD,
    # правая рука, спереди (44..47, 20..31): царапина
    (45, 24): FRESH, (46, 25): BLOOD,
    # левая рука, спереди (36..39, 52..63)
    (37, 57): DIRT, (38, 58): BLOOD,
    # правая нога, спереди (4..7, 20..31): колено в земле
    (5, 26): MUD, (6, 26): MUD, (5, 27): DIRT,
    # левая нога, спереди (20..23, 52..63)
    (21, 58): MUD, (22, 58): MUD, (22, 59): DIRT,
}


def main():
    im = Image.open(SRC).convert("RGBA")
    for (x, y), rgb in PIXELS.items():
        a = im.getpixel((x, y))[3]
        if a == 0:
            raise SystemExit(f"пиксель {x},{y} прозрачный — не та грань")
        im.putpixel((x, y), (*rgb, 255))
    im.save(DST)
    print(f"{DST}: {len(PIXELS)} пикселей")


if __name__ == "__main__":
    main()
