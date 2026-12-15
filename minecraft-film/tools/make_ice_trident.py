"""Ледяной трезубец Командора из ванильного трезубца (перекраска по яркости).

    python3 tools/make_ice_trident.py   → props/ice_trident.png (16×16)

Древко: бирюза → холодный голубой лёд; зубцы: серо-белые → почти белые с
голубым отливом. Форма и пиксели те же, что в игре.
"""

import colorsys
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "minecraft_assets", "12_items_all", "trident.png")
OUT = os.path.join(ROOT, "props", "ice_trident.png")


def ice(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    if s < 0.12:                                 # зубцы: серые и белые
        l2 = 0.62 + 0.38 * l
        r2, g2, b2 = colorsys.hls_to_rgb(0.54, l2, 0.55)
    else:                                        # древко: бирюза → лёд
        l2 = 0.22 + 0.9 * l
        r2, g2, b2 = colorsys.hls_to_rgb(0.56, min(l2, 0.86), 0.62)
    return tuple(int(round(c * 255)) for c in (r2, g2, b2))


def main():
    im = Image.open(SRC).convert("RGBA")
    out = Image.new("RGBA", im.size)
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = im.getpixel((x, y))
            out.putpixel((x, y), (*ice(r, g, b), a) if a else (0, 0, 0, 0))
    out.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
