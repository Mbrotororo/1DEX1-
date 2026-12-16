"""Шрифт Minecraft для титров: текст → картинка, пиксель в пиксель.

Берёт картинки и описания шрифта из minecraft_assets/15_font (их кладёт
tools/fetch_minecraft_assets.py: из того же client.jar, что и текстуры
блоков; в репозиторий не попадают). Ширина буквы — как в игре: до последнего
непрозрачного столбца + 1 пиксель промежутка; пробел — 4 пикселя; тень —
та же буква темнее, на 1 пиксель вправо-вниз.

Только numpy (в Blender нет PIL): PNG читает Blender (или PIL, если есть).

    font = mcfont.load()          # None, если шрифта нет
    rgba = font.render(["ЯЙЦО ДРАКОНА"], scale=8, color=(1.0, 0.84, 0.35))
    img = mcfont.to_image("Title", rgba)     # bpy-картинка (упакована в .blend)
"""

import json
import os

import numpy as np

from . import paths

FONT_DIR = os.path.join(paths.FILM, "minecraft_assets", "15_font")
LINE_H = 12                 # высота строки в пикселях шрифта (место под Й и Ё)
TOP = 3                     # запас сверху под надстрочные знаки


def _read_alpha(path):
    """PNG → альфа (h, w), сверху вниз, 0…1."""
    try:
        from PIL import Image
        return np.asarray(Image.open(path).convert("RGBA"), dtype=np.float32)[..., 3] / 255.0
    except ImportError:
        import bpy
        im = bpy.data.images.load(path, check_existing=True)
        w, h = im.size
        px = np.empty(w * h * 4, dtype=np.float32)
        im.pixels.foreach_get(px)
        a = px.reshape(h, w, 4)[::-1, :, 3].copy()
        bpy.data.images.remove(im)
        return a


class Font:
    def __init__(self, root):
        self.glyphs = {}            # символ → альфа-маска (h, w) в пикселях шрифта, ascent
        self.adv = {" ": 4}
        for inc in ("space", "default"):
            js = os.path.join(root, "font", "include", inc + ".json")
            if not os.path.exists(js):
                continue
            for p in json.load(open(js, encoding="utf-8"))["providers"]:
                if p["type"] == "space":
                    self.adv.update(p.get("advances", {}))
                    continue
                if p["type"] != "bitmap":
                    continue
                fn = p["file"].split(":", 1)[-1]
                a = _read_alpha(os.path.join(root, "textures", fn))
                rows = p["chars"]
                cw = a.shape[1] // len(rows[0])
                ch = a.shape[0] // len(rows)
                height = p.get("height", 8)
                for r, row in enumerate(rows):
                    for c, s in enumerate(row):
                        if s in ("\u0000", " ") or s in self.glyphs:
                            continue
                        m = a[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw]
                        if height != ch:                      # масштаб — ближайший пиксель
                            k = height / ch
                            ys = (np.arange(height) / k).astype(int)
                            xs = (np.arange(max(1, round(cw * k))) / k).astype(int)
                            m = m[ys][:, xs]
                        cols = np.nonzero(m.max(axis=0) > 0)[0]
                        w = int(cols[-1]) + 1 if len(cols) else 0
                        self.glyphs[s] = (m[:, :max(w, 1)], p["ascent"])
                        self.adv[s] = w + 1

    def _g(self, s):
        return self.glyphs.get(s) or self.glyphs.get("?")

    def width(self, text):
        return sum(self.adv.get(s, self.adv.get("?", 6)) for s in text)

    def line(self, text, color=(1.0, 1.0, 1.0), shadow=True):
        """Одна строка → RGBA (LINE_H, w, 4), сверху вниз, без премультипликации."""
        w = max(self.width(text) + 1, 1)
        rgb = np.zeros((LINE_H, w, 3), dtype=np.float32)
        al = np.zeros((LINE_H, w), dtype=np.float32)
        layers = [((1, 1), tuple(v * 0.25 for v in color))] if shadow else []
        layers.append(((0, 0), tuple(color)))
        for (dx, dy), col in layers:
            x = 0
            for s in text:
                if s not in self.glyphs and s in self.adv:
                    x += self.adv[s]
                    continue
                m, asc = self._g(s)
                y = TOP + 7 - asc + dy
                h_, w_ = m.shape
                y0, y1 = max(y, 0), min(y + h_, LINE_H)
                x0, x1 = x + dx, min(x + dx + w_, w)
                if y1 > y0 and x1 > x0:
                    mm = m[y0 - y:y1 - y, :x1 - x0]
                    sel = mm > 0
                    rgb[y0:y1, x0:x1][sel] = col
                    al[y0:y1, x0:x1] = np.maximum(al[y0:y1, x0:x1], mm)
                x += self.adv.get(s, w_ + 1)
        return np.dstack([rgb, al])

    def render(self, lines, scale=4, color=(1.0, 1.0, 1.0), gap=2, shadow=True):
        """Строки по центру → RGBA (h, w, 4), каждый пиксель шрифта = scale × scale.
        lines — строки или (строка, цвет)."""
        ls = [self.line(*(t if isinstance(t, tuple) else (t, color)), shadow=shadow)
              for t in lines]
        w = max(i.shape[1] for i in ls)
        h = sum(i.shape[0] for i in ls) + gap * (len(ls) - 1)
        out = np.zeros((h, w, 4), dtype=np.float32)
        y = 0
        for i in ls:
            x = (w - i.shape[1]) // 2
            out[y:y + i.shape[0], x:x + i.shape[1]] = i
            y += i.shape[0] + gap
        return np.repeat(np.repeat(out, scale, axis=0), scale, axis=1)


def stack(parts, gap=0):
    """Картинки RGBA друг под другом, по центру."""
    w = max(p.shape[1] for p in parts)
    h = sum(p.shape[0] for p in parts) + gap * (len(parts) - 1)
    out = np.zeros((h, w, 4), dtype=np.float32)
    y = 0
    for p in parts:
        x = (w - p.shape[1]) // 2
        out[y:y + p.shape[0], x:x + p.shape[1]] = p
        y += p.shape[0] + gap
    return out


def to_image(name, rgba):
    """RGBA (сверху вниз) → картинка Blender, упакованная в .blend."""
    import bpy
    h, w = rgba.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=True)
    im.pixels.foreach_set(np.ascontiguousarray(rgba[::-1]).ravel())
    im.pack()
    return im


def load(root=FONT_DIR):
    try:
        if not os.path.exists(os.path.join(root, "font", "include", "default.json")):
            return None
        return Font(root)
    except Exception as e:                       # файлы битые — титры обычным шрифтом
        print("mcfont:", e)
        return None
