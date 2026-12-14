"""Приводит скины Minecraft к одному виду перед сборкой персонажа в Blender.

Что делает:
* старый формат 64x32 переводит в 64x64 так же, как это делает игра
  (левая рука и левая нога — зеркальные копии правых);
* убирает «шапку», если второй слой головы полностью залит
  (старый трюк Notch: тогда игра его не показывает);
* делает непрозрачными основные части тела (в игре они всегда непрозрачные);
* определяет тонкие руки (3 px, «Алекс») и пишет это в JSON.

    python tools/skin_tool.py INPUT.png OUTPUT.png
    python tools/skin_tool.py --info skins/*.png

Нужен Pillow: pip install pillow
"""

import argparse
import json
import sys

from PIL import Image

# (src_x, src_y, dst_x, dst_y, w, h); каждая грань отражается по горизонтали
_LEGACY_COPIES = [
    # левая нога из правой
    (4, 16, 20, 48, 4, 4), (8, 16, 24, 48, 4, 4),
    (0, 20, 24, 52, 4, 12), (4, 20, 20, 52, 4, 12),
    (8, 20, 16, 52, 4, 12), (12, 20, 28, 52, 4, 12),
    # левая рука из правой
    (44, 16, 36, 48, 4, 4), (48, 16, 40, 48, 4, 4),
    (40, 20, 40, 52, 4, 12), (44, 20, 36, 52, 4, 12),
    (48, 20, 32, 52, 4, 12), (52, 20, 44, 52, 4, 12),
]

# Основной слой: здесь прозрачности быть не должно
_OPAQUE = [(0, 0, 32, 16), (0, 16, 64, 32), (16, 48, 48, 64)]

# Пиксели, которые тонкая рука (3 px) не использует
_SLIM_UNUSED = [(50, 16, 56, 20), (54, 20, 56, 32),
                (42, 48, 48, 52), (46, 52, 48, 64)]


def is_slim(img):
    """Тонкие руки: пиксели (54,20) и (55,20) прозрачны (только у 64x64)."""
    if img.size[1] != 64:
        return False
    return img.getpixel((54, 20))[3] == 0 and img.getpixel((55, 20))[3] == 0


def _notch_hack(img, box):
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        for x in range(x0, x1):
            if img.getpixel((x, y))[3] < 128:
                return
    for y in range(y0, y1):
        for x in range(x0, x1):
            img.putpixel((x, y), (0, 0, 0, 0))


def normalize(img):
    """Возвращает (скин 64x64 RGBA, сведения)."""
    img = img.convert("RGBA")
    w, h = img.size
    if w != 64 or h not in (32, 64):
        raise ValueError(f"не скин Minecraft: {w}x{h}, ожидалось 64x64 или 64x32")
    legacy = h == 32
    if legacy:
        out = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        out.paste(img, (0, 0))
        _notch_hack(out, (32, 0, 64, 16))
        for sx, sy, dx, dy, cw, ch in _LEGACY_COPIES:
            part = out.crop((sx, sy, sx + cw, sy + ch))
            out.paste(part.transpose(Image.FLIP_LEFT_RIGHT), (dx, dy))
        img = out
    slim = is_slim(img)
    # У тонких рук пустые столбцы оставляем прозрачными, иначе тип рук потом
    # уже не определить по картинке
    keep = _SLIM_UNUSED if slim else []
    for x0, y0, x1, y1 in _OPAQUE:
        for y in range(y0, y1):
            for x in range(x0, x1):
                if any(kx0 <= x < kx1 and ky0 <= y < ky1
                       for kx0, ky0, kx1, ky1 in keep):
                    continue
                r, g, b, a = img.getpixel((x, y))
                if a != 255:
                    img.putpixel((x, y), (r, g, b, 255))
    info = {"legacy_64x32": legacy, "slim_arms": slim}
    return img, info


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("files", nargs="+")
    p.add_argument("--info", action="store_true",
                   help="только показать формат и тип рук")
    a = p.parse_args(argv)
    if a.info:
        for f in a.files:
            src = Image.open(f)
            _, info = normalize(src)
            print(f, src.size, json.dumps(info, ensure_ascii=False))
        return 0
    if len(a.files) != 2:
        p.error("нужно INPUT.png OUTPUT.png")
    img, info = normalize(Image.open(a.files[0]))
    img.save(a.files[1])
    print(a.files[1], json.dumps(info, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
