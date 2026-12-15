"""Кастомное оружие злодеев и рыцарей — пиксельные спрайты 32×32 (катана 16×16).

    python3 tools/make_weapons.py      → weapons/*.png + weapons/grips.json

Нарисовано по картинке 1DEX1 (3×3 оружия + катана): те же цвета и силуэты,
но в стиле предметов Minecraft — диагональ от рукояти (слева внизу) к острию
(справа вверху), свет сверху-слева, тёмная грань снизу-справа.

Рисуем в повёрнутых на 45° координатах: a — вдоль оружия (0 у рукояти,
31 у острия), c — поперёк (минус — верхне-левая сторона, плюс — нижне-правая).
Пиксель (x, y) ↔ a = (x + 31 − y) / 2, c = (x − 31 + y) / 2.

grips.json: где кулак держит предмет (пиксели от левого верхнего угла) и
рекомендуемый размер пикселя в метрах — items.build читает их сам.
"""

import colorsys
import json
import math
import os
import random

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "weapons")
ASSETS = os.path.join(ROOT, "minecraft_assets", "01_weapons")
N = 32


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def shade(col, k):
    r, g, b = col
    if k >= 1:
        return tuple(min(255, int(c + (255 - c) * (k - 1))) for c in (r, g, b))
    return tuple(int(c * k) for c in (r, g, b))


def ac(x, y):
    u = N - 1 - y
    return (x + u) / 2, (x - u) / 2


def xy(a, c):
    """(a, c) → пиксель."""
    return int(round(a + c)), int(round(N - 1 - (a - c)))


class Sprite:
    def __init__(self, seed=1):
        self.px = {}
        self.rnd = random.Random(seed)

    def fill(self, pred, color):
        """color — (r,g,b) или функция (a, c) → (r,g,b)/None."""
        for y in range(N):
            for x in range(N):
                a, c = ac(x, y)
                if pred(a, c):
                    col = color(a, c) if callable(color) else color
                    if col is not None:
                        self.px[(x, y)] = hexc(col) if isinstance(col, str) else col

    def band(self, a0, a1, c0, c1, color):
        self.fill(lambda a, c: a0 <= a <= a1 and c0 <= c <= c1, color)

    def dot(self, x, y, col):
        if 0 <= x < N and 0 <= y < N:
            self.px[(x, y)] = hexc(col) if isinstance(col, str) else col

    def disc(self, a, c, r, col):
        for y in range(N):
            for x in range(N):
                aa, cc = ac(x, y)
                if (aa - a) ** 2 + (cc - c) ** 2 <= r * r:
                    self.dot(x, y, col(aa, cc) if callable(col) else col)

    def image(self, bevel=True, noise=0.05):
        im = Image.new("RGBA", (N, N))
        for (x, y), col in self.px.items():
            k = 1.0
            if bevel:
                if (x + 1, y) not in self.px or (x, y + 1) not in self.px:
                    k = 0.72                      # нижне-правая грань — в тени
                elif (x - 1, y) not in self.px or (x, y - 1) not in self.px:
                    k = 1.12                      # верхне-левая — на свету
            k *= 1.0 + self.rnd.uniform(-noise, noise)
            im.putpixel((x, y), (*shade(col, k), 255))
        return im


def stripes(a, period, c1, c2, width=1.0):
    return c1 if (a % period) < width else c2


# ---------------------------------------------------------------- оружие
def herobrine_greatsword():
    """Красный двуручный меч Херобрина: широкое алое лезвие с белым долом.
    Рукоять длинная (двуручная, ~0,35 м): кулак (0,22 м) держит её середину,
    гарда и навершие видны над и под кулаком — меч держат за рукоять."""
    s = Sprite(11)
    s.band(0, 1.6, -1.5, 1.5, "#9c1616")                   # навершие
    s.dot(*xy(0.5, 0), "#ff4a3a")
    s.band(1.6, 9.4, -0.5, 0.5, lambda a, c: "#6a1c1c" if int(a) % 2 else "#2a1818")
    s.band(1.6, 2.4, -0.5, 1, "#3a363c")                   # кольцо у навершия

    def blade(a, c):
        hw = 2.6 if a < 26.5 else max(0.0, (30.8 - a) * 0.6)
        if not (-hw <= c <= hw + 0.5):
            return None
        if c <= -hw + 0.6:
            return "#ef5a4e"                       # заточенная кромка
        if 13 <= a <= 27.5 and -1.0 <= c <= -0.5:
            return "#f4d8cc"                       # белый дол
        if c >= hw - 0.6:
            return "#6c0c10"
        if c >= 1.0:
            return "#9a1418"
        return "#c42222"
    s.fill(lambda a, c: 11.4 <= a <= 31, blade)
    for a in (16, 21, 26):                         # засечки на доле
        s.dot(*xy(a, -1.5), "#f4d8cc")
        s.dot(*xy(a, 0.0), "#f4d8cc")
    # гарда: широкая красная, тёмная середина с алым камнем
    s.band(9.5, 11.5, -5, 5.5, lambda a, c: "#6e0d10" if abs(c) >= 4.5 else "#b81c1c")
    s.band(9.5, 11.5, -1, 1.5, "#3a363c")
    s.dot(*xy(10.5, 0), "#ff3030")
    # хват: середина рукояти a=5,5, c=0 → пиксель (5,5; 25,5) + 0,5 до центра
    return s, (6.0, 26.0), 0.031


def crimson_lance():
    """Багровое копьё: тёмно-красное древко, бежевая муфта, белое остриё."""
    s = Sprite(12)
    s.band(0, 1.5, -0.5, 1, "#d9c79a")
    s.band(1.5, 19.5, 0, 0.5, lambda a, c: "#6a1014" if int(a) % 4 == 0 else "#8e1a1a")
    s.band(19, 22.5, -1.5, 2, lambda a, c: "#a89060" if 20.5 <= a <= 21 else "#dccaa0")
    s.band(19, 20.5, 2, 3, "#c01818")              # кисточка
    s.band(17.5, 19, 2.5, 3.5, "#9a1010")

    def head(a, c):
        hw = 1.6 - (a - 22.5) * 0.18
        if not (-hw <= c <= hw + 0.5):
            return None
        if 23 <= a <= 27.5 and 0 <= c <= 0.5:
            return "#b01818"
        return "#eeeef6"
    s.fill(lambda a, c: 22.5 <= a <= 31, head)
    return s, (10.0, 21.0), 0.046


def grey_spear():
    """Копьё сэра Грея: оранжевое древко, зелёная обмотка, чёрная муфта с
    красным, тёмный наконечник."""
    s = Sprite(13)
    s.band(0, 1.5, -0.5, 1, "#1e2c26")
    s.band(1.5, 5, 0, 0.5, lambda a, c: "#2a4a36" if int(a) % 2 else "#1c3426")
    s.band(5, 18.5, 0, 0.5, lambda a, c: "#a85e1c" if int(a) % 3 == 0 else "#c8782a")
    s.band(18, 21.5, -1.5, 2, "#18181c")
    s.band(19, 20.5, -0.5, 1, "#c41c1c")
    s.band(21.5, 22.5, -1, 1.5, "#d8c49a")

    def head(a, c):
        hw = 1.4 - (a - 22.5) * 0.15
        if not (-hw <= c <= hw + 0.5):
            return None
        if c <= -hw + 0.6:
            return "#6a584a"
        return "#2a2420"
    s.fill(lambda a, c: 22.5 <= a <= 31, head)
    return s, (10.0, 21.0), 0.046


def reaper_scythe():
    """Коса Жнеца: фиолетовое древко с золотыми кольцами, изогнутое лезвие."""
    s = Sprite(14)
    s.band(0, 1.5, -0.5, 1, "#d8c49a")
    s.band(1.5, 24.5, 0, 0.5,
           lambda a, c: "#d8b060" if int(a) in (7, 14, 21) else
           ("#4e1c74" if int(a) % 3 == 0 else "#6c2a9c"))
    s.band(23.5, 26, -1.5, 2, lambda a, c: "#a87830" if 24.5 <= a <= 25 else "#d8b060")
    # лезвие — квадратичная кривая от муфты назад-вверх, к рукояти
    p0, p1, p2 = (25.5, -0.5), (29.5, -7.0), (18.5, -11.5)
    for i in range(240):
        t = i / 239
        a = (1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0]
        c = (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]
        r = 1.9 * (1 - t) + 0.35
        s.disc(a, c, r, lambda aa, cc, a=a, c=c, r=r:
               "#c8a8f8" if math.hypot(aa - a, cc - c) > r * 0.6 and (aa - a) > 0 else "#8a5ad8")
    return s, (9.0, 22.0), 0.048


def _staff(s, shaft, ring):
    s.band(0, 2, -0.5, 1, lambda a, c: "#c01818" if a < 0.8 else "#d8c49a")
    s.band(2, 21.5, 0, 0.5, lambda a, c: ring if int(a) in (8, 9, 15, 16) else shaft)
    s.band(20.5, 23, -1.5, 2, "#d8c49a")
    s.band(22.5, 27.5, -3, -1.5, lambda a, c: "#d8c49a" if a < 26.5 else "#b8a070")
    s.band(22.5, 27.5, 2, 3.5, lambda a, c: "#d8c49a" if a < 26.5 else "#b8a070")


def double_staff():
    """Посох Двойника: тёмное древко, бежевая корона, красное пламя."""
    s = Sprite(15)
    _staff(s, "#2c1c30", "#d8c49a")
    s.band(23, 27, -1, 1.5, lambda a, c: "#ff7a3a" if abs(c - 0.25) < 0.6 else "#d01818")

    def flame(a, c):
        if 27 <= a <= 29.5 and -1.5 <= c <= 0:
            return "#ff3a1a"
        if 27 <= a <= 30.5 and 1 <= c <= 2:
            return "#e02010"
        if 27 <= a <= 31 and 0 <= c <= 0.5:
            return "#ffa040"
        return None
    s.fill(lambda a, c: a >= 27, flame)
    return s, (9.0, 22.0), 0.044


def keeper_staff():
    """Посох Хранительницы: зелёное древко, бежевые когти, росток-кристалл."""
    s = Sprite(16)
    _staff(s, "#1c4a2c", "#d8c49a")
    s.band(23, 27.5, -1, 1.5, lambda a, c: "#b8f088" if c <= -0.5 else "#6ad04a")
    s.band(27.5, 30, -0.5, 1, "#3a9a32")
    s.band(30, 31, 0, 0.5, "#b8f088")
    for a, c in ((25, -4.5), (28, 3.5), (29.5, -2.5), (21.5, 3.5)):
        s.dot(*xy(a, c), "#7ad050")              # листики-искры вокруг
    return s, (9.0, 22.0), 0.044


def recolor_bow(src, wood, string, accent=None, wings=None, seed=17):
    """Ванильный лук (16×16) ×2 → 32×32 в новых цветах; wings — перья у концов."""
    im = Image.open(os.path.join(ASSETS, src)).convert("RGBA").resize((N, N), Image.NEAREST)
    out = Image.new("RGBA", (N, N))
    rnd = random.Random(seed)
    for y in range(N):
        for x in range(N):
            r, g, b, al = im.getpixel((x, y))
            if not al:
                continue
            h, l, sat = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if sat < 0.15 and l > 0.45:             # тетива
                col = string
            else:
                col = wood
                if accent and 5 <= x <= 11 and 11 <= y <= 20:
                    col = accent                    # рукоять в середине
            k = 0.55 + 0.9 * l
            k *= 1 + rnd.uniform(-0.04, 0.04)
            out.putpixel((x, y), (*shade(hexc(col), k), 255))
    if wings:
        # перья веером наружу (вверх-влево) с внешней стороны плеч лука
        f1, f2 = wings
        edge = [(x, y) for y in range(N) for x in range(N)
                if out.getpixel((x, y))[3] and (x - 1 < 0 or y - 1 < 0 or
                                                 not out.getpixel((x - 1, y - 1))[3])]
        for n, (x, y) in enumerate(sorted(edge)):
            if 8 <= x + (N - 1 - y) <= 50 and abs(x - (N - 1 - y)) < 10:
                continue                            # у рукояти перьев нет
            ln = 3 + (n % 3)
            for i in range(1, ln + 1):
                xx, yy = x - i, y - i // 2 - (1 if i > 2 else 0)
                if 0 <= xx < N and 0 <= yy < N and out.getpixel((xx, yy))[3] == 0:
                    out.putpixel((xx, yy), (*hexc(f1 if (n + i) % 3 else f2), 255))
    return out


def katana():
    """Катана Тени: картинка 1DEX1 уже 16×16, увеличенная в 16 раз."""
    src = "/root/.claude/uploads/79e55e07-f30c-5b55-81fe-a728dac5d19e/1f8fa027-image.png"
    keep = os.path.join(OUT, "shadow_katana.png")
    if not os.path.exists(src):
        return None
    im = Image.open(src).convert("RGBA")
    out = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            p = im.getpixel((x * 16 + 8, y * 16 + 8))
            if p[3] > 128 and not (p[0] > 245 and p[1] > 245 and p[2] > 245):
                out.putpixel((x, y), (p[0], p[1], p[2], 255))
    out.save(keep)
    return keep


def main():
    os.makedirs(OUT, exist_ok=True)
    grips = {}
    for fn in (herobrine_greatsword, crimson_lance, grey_spear, reaper_scythe,
               double_staff, keeper_staff):
        s, grip, px = fn()
        p = os.path.join(OUT, fn.__name__ + ".png")
        s.image().save(p)
        grips[fn.__name__] = {"grip": list(grip), "px": px}
        print("saved", p)
    for name, args in (
            ("beliy_bow", dict(wood="#e2d2a8", string="#7ae0f0", accent="#5ab8d0",
                               wings=("#e8f8ff", "#5ad0e0"))),
            ("knight_bow", dict(wood="#aab4d0", string="#9ae8ff", accent="#2a48c8"))):
        for st in ("", "_pulling_0", "_pulling_1", "_pulling_2"):
            im = recolor_bow(f"bow{st}.png", **args)
            p = os.path.join(OUT, f"{name}{st}.png")
            im.save(p)
            grips[f"{name}{st}"] = {"grip": [16.0, 16.0], "px": None}
        print("saved", name)
    k = katana()
    if k:
        grips["shadow_katana"] = {"grip": [2.0, 14.0], "px": None}
        print("saved", k)
    with open(os.path.join(OUT, "grips.json"), "w") as f:
        json.dump(grips, f, indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
