"""Ночной город «Папки 667»: проспект к зданию ФБР, кварталы, витрины, фонари, машины. Метры, асфальт z = 0.

Свет гаснет волной: у окон, вывесок и фонарей вид 1.25 (см. off в eng.py). Проспект идёт по x = 0 от юга к площади ФБР (y > 11)."""
import json
import os
import numpy as np
from PIL import Image
from sets import Set, rot

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "minecraft-film", "minecraft_assets", "15_font")
AV, ST = 6, 4.5                                                     # полширины проезжей части: проспект и улицы
VX, HY = (-80, -40, 0, 40, 80), (-116, -76, -36, 4, 60, 100)        # оси улиц
R0 = 104                                                            # город из блоков; дальше — дома попроще
W, S_, F = 1.25, (0, 0, 0), None                                    # вид «гаснет волной»


# ------------------------------------------------------------------ картинки
def put(B, name, a):
    """Своя плитка 16×16 в набор блоков."""
    if name not in B.names:
        a = np.asarray(a)
        if a.shape[2] == 3:
            a = np.dstack([a, np.full(a.shape[:2], 255)])
        B.names[name] = len(B.img)
        B.img.append(np.clip(a, 0, 255).astype(np.uint8))
    return B.names[name]


def glyphs():
    if not hasattr(glyphs, "g"):
        g = {}
        for p in json.load(open(os.path.join(FONT, "font", "include", "default.json"), encoding="utf-8"))["providers"]:
            f = p.get("file", "").split("/")[-1]
            if f not in ("ascii.png", "nonlatin_european.png"):
                continue
            im = np.array(Image.open(os.path.join(FONT, "textures", "font", f)).convert("RGBA"))[..., 3] > 127
            for r, row in enumerate(p["chars"]):
                for c, ch in enumerate(row):
                    a = im[r * 8:r * 8 + 8, c * 8:c * 8 + 8]
                    if a.shape == (8, 8) and a.any():
                        g.setdefault(ch, a[:, :np.nonzero(a.any(0))[0].max() + 1])
        q = g["И"]                                                  # Й в шрифте лежит в другом файле — делаем из И
        n = np.zeros_like(q)
        n[0, 1:-1] = True
        n[2:7] = q[[0, 2, 3, 4, 6]]
        g.setdefault("Й", n)
        glyphs.g = g
    return glyphs.g


def text(t, scale=1, pad=4):
    """Строка шрифтом игры → маска, высота 16, ширина кратна 16."""
    g = glyphs()
    c = [np.zeros((8, 3), bool) if ch == " " else np.hstack([g[ch], np.zeros((8, 1), bool)]) for ch in t]
    a = np.hstack(c)[:, :-1].repeat(scale, 0).repeat(scale, 1)
    h, w = 16 * ((8 * scale + 15) // 16), 16 * int(np.ceil((a.shape[1] + pad) / 16))
    o = np.zeros((h, w), bool)
    y, x = (h - a.shape[0] + scale) // 2, (w - a.shape[1]) // 2
    o[y:y + a.shape[0], x:x + a.shape[1]] = a[:h - y]
    return o


def window(rng, lit):
    """Окно 1×2 м: рама, шторы, жилец, цветок, лампа. → верхняя и нижняя плитки."""
    a = np.zeros((32, 16, 3))
    if lit:
        c = np.array([(255, 196, 120), (255, 210, 150), (255, 178, 96), (236, 226, 205), (170, 200, 255), (255, 160, 150)][rng.choice(6, p=[.3, .27, .18, .12, .08, .05])], float)
        v = np.linspace(1.0, .62, 32)[:, None, None]
        a[:] = c * v
        a[24:] *= .72                                               # мебель внизу
        a[24:27, 2:rng.integers(6, 14)] *= .55
        if rng.random() < .35:
            x = rng.integers(4, 11)
            a[3:6, x:x + 3] = np.minimum(c * 1.4, 255)              # люстра
            a[1:3, x + 1] *= .4
        k = rng.random()
        if k < .55:                                                 # шторы
            q = np.array([(190, 70, 60), (90, 110, 150), (200, 170, 110), (120, 90, 130), (210, 205, 190)][rng.integers(5)], float) / 255
            n = rng.integers(3, 6)
            for x in range(16):
                e = min(x, 15 - x)
                if e < n:
                    a[1:, x] = (c * v[1:, 0]) * q * (.75 if x % 2 else .95)
        elif k < .68:                                               # жалюзи
            a[1:22:2] *= .45
        if rng.random() < .16:                                      # силуэт у окна
            x = rng.integers(4, 9)
            a[12:18, x:x + 5] = (26, 20, 18)
            a[18:32, x - 1:x + 6] = (22, 17, 16)
        elif rng.random() < .3:                                     # цветок
            x = rng.integers(3, 11)
            a[28:31, x:x + 3] = (120, 62, 40)
            a[23:28, x:x + 3] = (40, 92, 44)
        fr = np.array((50, 40, 34.))
    else:
        g = np.linspace(1.35, .7, 32)[:, None, None]
        a[:] = np.array((20, 25, 36.)) * g
        for y in range(32):                                         # блик по диагонали
            for x in range(16):
                if (x + y * .5 + 3) % 19 < 3:
                    a[y, x] *= 1.5
        if rng.random() < .5:
            a[1:, 1:4] = a[1:, 12:15] = (34, 34, 42)
        fr = np.array((58, 58, 64.))
    a[0], a[-1], a[:, 0], a[:, -1] = fr, fr, fr, fr
    a[:, 7:9] = fr * .9 if rng.random() < .6 else a[:, 7:9]
    a[13] = fr * .9
    return a[:16], a[16:]


def shop(rng, k):
    """Витрина 3×3 м: полки, товар, стойка. → девять плиток [ряд][столбец]."""
    c = np.array([(255, 206, 140), (235, 240, 255), (255, 178, 120), (255, 226, 180)][k % 4], float)
    a = np.zeros((48, 48, 3))
    a[:] = c * np.linspace(1., .7, 48)[:, None, None]
    for y in (14, 24, 34):
        a[y:y + 1, 3:45] *= .35
        x = 4
        while x < 42:
            w, h = rng.integers(2, 5), rng.integers(3, 8)
            a[y - h:y, x:x + w] = np.array([(200, 60, 50), (60, 120, 190), (80, 160, 80), (220, 180, 60), (240, 240, 235), (150, 80, 170), (230, 130, 50)][rng.integers(7)]) * .8
            x += w + rng.integers(0, 3)
    a[37:47, 6:42] = np.array((112, 74, 44)) * np.linspace(1.1, .7, 10)[:, None, None]
    a[36, 5:43] = (190, 150, 100)
    a[:2] = a[-2:] = (36, 34, 36)
    a[:, :1] = a[:, -1:] = (36, 34, 36)
    a[2:46, 15:17] = a[2:46, 31:33] = (52, 48, 48)
    return [[a[i * 16:i * 16 + 16, j * 16:j * 16 + 16] for j in range(3)] for i in range(3)]


def far(rng, lit):
    """Стена далёкого дома 16×16 м: пиксель — метр, окна по этажам."""
    a = np.full((16, 16, 3), 9.) * np.array([1, 1.05, 1.25]) * rng.uniform(.8, 1.2, (16, 16, 1))
    for y in range(1, 16, 3):
        for x in range(1, 15, 2):
            if rng.random() < lit:
                c = np.array([(255, 196, 120), (255, 178, 96), (236, 226, 205), (170, 200, 255)][rng.choice(4, p=[.45, .3, .15, .1])], float) * rng.uniform(.45, 1.)
                a[y, x] = c
                a[y + 1, x] = c * .8
    return a


# ------------------------------------------------------------------ сборщик
class City(Set):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.bulk = []
        self.lz = 13                                                # свет фонарей считается только у земли

    def faces(self, P, n, uv, lay, ex=(0., 0.), ao=1.):
        """Много граней сразу: P (n,4,3)."""
        P = np.asarray(P, float).reshape(-1, 4, 3)
        m = len(P)
        q = lambda a, s: np.broadcast_to(np.asarray(a, float), (m, *s))      # noqa: E731
        n, uv = q(n if np.ndim(n) == 1 else n, (3,)), q(uv, (4, 2))
        lay, ex, ao = q(lay, ()), q(ex, (2,)), q(ao, ())
        c = P.mean(1) + n * .3
        V = np.concatenate([P, np.repeat(n[:, None], 4, 1), uv, np.repeat(lay[:, None, None], 4, 1), np.repeat(c[:, None], 4, 1), np.repeat(ao[:, None, None], 4, 1), np.repeat(ex[:, None], 4, 1)], 2)
        self.bulk.append(V[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 15))

    def slabs(self, c, h, top, side=None, ex=(0., 0.), bottom=False):
        """Много прямых коробок: c, h (n,3); текстура повторяется по метрам."""
        c, h = np.atleast_2d(np.asarray(c, float)), np.atleast_2d(np.asarray(h, float))
        h = np.broadcast_to(h, c.shape)
        t, s = self.B(top), self.B(side or top)
        for d, a, b in (((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((-1, 0, 0), (0, -1, 0), (0, 0, 1)), ((0, 1, 0), (-1, 0, 0), (0, 0, 1)), ((0, -1, 0), (1, 0, 0), (0, 0, 1)), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (1, 0, 0), (0, -1, 0))):
            if d[2] < 0 and not bottom:
                continue
            d, a, b = (np.array(q, float) for q in (d, a, b))
            hu, hv, hd = (np.abs(h @ np.abs(q)) for q in (a, b, d))
            P = np.stack([c + d * hd[:, None] + a * (hu * u)[:, None] + b * (hv * v)[:, None] for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1)
            U = np.stack([np.stack([x * 2 * hu, y * 2 * hv], -1) for x, y in ((0, 1), (1, 1), (1, 0), (0, 0))], 1)
            self.faces(P, d, U, t if d[2] else s, ex)

    def build(self):
        self.extra = np.vstack([np.array(self.extra).reshape(-1, 15), *self.bulk])
        keep = self.lamps                                           # запечённый свет фонаря — ниже плафона, чтобы лужа света легла на асфальт
        self.lamps = [((p[0], p[1], p[2] - 2.6 if 4. < p[2] < 5. else p[2]), c, k) for p, c, k in keep]
        v = super().build()
        self.lamps = keep
        return v

    def letters(self, t, c, right, px, d, block="white_concrete#b4dcff", ex=(4.2, W)):
        """Объёмные светящиеся буквы: c — середина надписи на стене, px — метров в пикселе, d — толщина."""
        m = text(t, 1, 0)
        m = m[np.ix_(m.any(1), m.any(0))]
        r, u = np.array(right, float), np.array((0, 0, 1.))
        n, C, H = np.cross(r, u), [], []
        for y, row in enumerate(m):
            e = np.flatnonzero(np.diff(np.r_[0, row.astype(int), 0]))
            for a, b in zip(e[::2], e[1::2]):
                C.append(np.array(c, float) + r * px * ((a + b) / 2 - m.shape[1] / 2) + u * px * (m.shape[0] / 2 - y - .5) + n * d / 2)
                H.append(np.abs(r) * px * (b - a) / 2 + u * px / 2 + np.abs(n) * d / 2)
        self.slabs(C, H, block, ex=ex, bottom=True)

    def sign(self, t, p, right, up=(0, 0, 1), px=1 / 16, col=(255, 240, 210), bg=(16, 16, 20), e=3.2, kind=W, scale=1, back=True, lamp=None):
        """Вывеска: p — левый нижний угол, right — куда идёт текст, px — метров в пикселе."""
        m = text(t, scale)
        a = np.where(m[..., None], np.array(col), np.array(bg)).astype(float)
        r, u = np.array(right, float), np.array(up, float)
        n = np.cross(r, u)
        p = np.array(p, float)
        H, L = m.shape
        s = 16 * px
        for i in range(H // 16):
            for j in range(L // 16):
                k = put(self.B, f"sign:{t}:{col}:{bg}:{scale}:{i}:{j}", a[i * 16:i * 16 + 16, j * 16:j * 16 + 16])
                q = p + r * s * j + u * s * (H // 16 - 1 - i)
                self.faces([[q, q + r * s, q + r * s + u * s, q + u * s]], n, [(0, 1), (1, 1), (1, 0), (0, 0)], k, (e, kind))
        w, h = L * px, H * px
        if back:
            c = p + r * w / 2 + u * h / 2 - n * .07
            self.slabs([c], [np.abs(r) * (w / 2 + .05) + np.abs(u) * (h / 2 + .05) + np.abs(n) * .06], "gray_concrete#6a6a70", bottom=True)
        if lamp:
            self.lamps.append((tuple(p + r * w / 2 + u * h / 2 + n * .8), lamp, .8))
        return w, h


STYLES = [  # стена, отделка, цоколь, рисунок окон (0 — стена), доля света, балконы, лестница
    dict(w="bricks#a89c98", t="stone_bricks#a8a8b0", b="stone_bricks#8c8c94", p=(0, 1, 0), lit=.46, esc=1),
    dict(w="light_gray_concrete#a2a8b2", t="gray_concrete#b0b4be", b="polished_andesite#9a9ea6", p=(0, 1, 1, 0), lit=.50, bal=1),
    dict(w="polished_deepslate#b4bccc", t="polished_deepslate", b="polished_blackstone#c0c4d0", p=(1, 1, 1, 0), lit=.34),
    dict(w="stone_bricks#a6a29c", t="chiseled_stone_bricks#b0aca6", b="andesite#9a9a9e", p=(0, 1, 0, 0), lit=.44),
    dict(w="brown_terracotta#d8c8be", t="smooth_stone#a8a8ac", b="polished_diorite#8e9096", p=(0, 1, 1, 0), lit=.48, bal=1),
    dict(w="cut_sandstone#a89a86", t="smooth_stone#b4aca0", b="stone_bricks#8c8c94", p=(0, 1, 0), lit=.42, esc=1),
    dict(w="nether_bricks#f0d0d0", t="polished_blackstone#e0e0e8", b="polished_blackstone#b0b0b8", p=(0, 1, 0), lit=.46, esc=1),
    dict(w="quartz_bricks#8e96a6", t="quartz_block_side#a4aab8", b="polished_andesite#8a8e98", p=(1, 1, 0), lit=.38),
]
SHOPS = [("ПИЦЦА", (255, 96, 60)), ("АПТЕКА", (90, 255, 140)), ("КОФЕ", (255, 206, 130)), ("ПРОДУКТЫ", (255, 240, 200)), ("КИНО", (255, 90, 170)), ("БАНК", (130, 190, 255)), ("ОТЕЛЬ", (255, 70, 80)), ("КНИГИ", (255, 210, 120)),
         ("ЦВЕТЫ", (255, 140, 210)), ("24 ЧАСА", (120, 220, 255)), ("ПОНЧИКИ", (255, 130, 190)), ("ИГРЫ", (170, 120, 255)), ("БУРГЕР", (255, 190, 50)), ("ТЕАТР", (255, 220, 140))]


def facade(s, g, tiles, x0, y0, w, d, h, st, main):
    """Окна, витрины, балконы одного дома. main — стороны, которые выходят на улицу."""
    lo = s.lo
    q0 = lambda a, b, c: s.g[a - lo[0], b - lo[1], c - lo[2]]        # noqa: E731
    lit_f = g.random(h) * .5 + .75
    for nx, ny, L in ((0, -1, w), (1, 0, d), (0, 1, w), (-1, 0, d)):
        n = np.array([nx, ny, 0])
        r = np.array([-ny, nx, 0])                                  # вдоль стены: слева направо, если смотреть на неё снаружи
        o = np.array([x0 if (nx < 0 or ny < 0) else x0 + w, y0 if (nx > 0 or ny < 0) else y0 + d, 0])
        cell = lambda q, z: (int(o[0] + r[0] * (q + .5) - n[0] * .5 // 1) if False else int(np.floor(o[0] + r[0] * (q + .5) - n[0] * .5)), int(np.floor(o[1] + r[1] * (q + .5) - n[1] * .5)), z)      # noqa: E731,B023
        c = cell(L // 2, 6)
        out = (c[0] + nx, c[1] + ny)
        if not (lo[0] <= out[0] < lo[0] + s.n[0] and lo[1] <= out[1] < lo[1] + s.n[1]):
            continue
        street = main(out[0] + nx * 2, out[1] + ny * 2)
        pat, k = st["p"], len(st["p"])
        off = (L - 2) % k // 2 + 1
        P, lay, ex, sill = [], [], [], []
        for z in range(5, h - 2, 3):
            q = 1
            while q < L - 1:
                if (q - off) < 0 or not pat[(q - off) % k]:
                    q += 1
                    continue
                m = 1
                while q + m < L - 1 and pat[(q + m - off) % k] and (q + m - off) % k:
                    m += 1
                cc = [cell(q + i, z) for i in range(m)]
                if all(q0(a + nx, b + ny, z) == 0 and q0(a + nx, b + ny, z + 1) == 0 for a, b, _ in cc):
                    lit = g.random() < st["lit"] * lit_f[z] * 1.25
                    tl = tiles["lit" if lit else "off"]
                    t = g.integers(len(tl))
                    e = g.uniform(1.3, 3.6) if lit else 0.
                    for i, (a, b, _) in enumerate(cc):
                        for j in (0, 1):
                            s.g[a - lo[0], b - lo[1], z + j - lo[2]] = 0
                            p = o + r * (q + i) - n * .17 + np.array([0, 0, z + j])
                            P.append([p, p + r, p + r + (0, 0, 1), p + (0, 0, 1)])
                            lay.append(tl[t][1 - j])
                            ex.append((e, W) if lit else (.35, 0.))
                    sill.append((o + r * (q + m / 2) + n * .03 + np.array([0, 0, z - .04]), np.abs(r) * (m / 2 + .08) + np.abs(n) * .09 + np.array([0, 0, .05])))
                    if st.get("bal") and street and m == 2 and (q - off) % (2 * k) < k:      # балкон
                        cb = o + r * (q + 1) + n * .55 + np.array([0, 0, z - .06])
                        s.slabs([cb], [np.abs(r) * 1.35 + np.abs(n) * .55 + np.array([0, 0, .06])], st["t"], bottom=True)
                        for aa, hh in ((cb + n * .5, np.abs(r) * 1.35 + np.abs(n) * .03), (cb + r * 1.32, np.abs(n) * .5 + np.abs(r) * .03), (cb - r * 1.32, np.abs(n) * .5 + np.abs(r) * .03)):
                            s.slabs([aa + np.array([0, 0, .98])], [hh + np.array([0, 0, .03])], "iron_block#5a5e66", bottom=True)
                            s.slabs([aa + np.array([0, 0, .50])], [hh * .985 + np.array([0, 0, .03])], "iron_block#5a5e66", bottom=True)
                q += m
        if P:
            s.faces(P, n, [(0, 1), (1, 1), (1, 0), (0, 0)], lay, ex)
            s.slabs([a for a, _ in sill], [b for _, b in sill], st["t"], bottom=True)
        if st.get("esc") and street and h > 13 and L >= 9:            # пожарная лестница
            a0 = L - 4.2
            for z in range(5, h - 3, 3):
                c = o + r * a0 + n * .55 + np.array([0, 0, z - .10])
                s.slabs([c], [np.abs(r) * 1.5 + np.abs(n) * .5 + np.array([0, 0, .035])], "iron_block#4a4c52", bottom=True)
                for zz in (.5, .95):
                    s.slabs([c + n * .48 + np.array([0, 0, zz])], [np.abs(r) * 1.5 + np.abs(n) * .025 + np.array([0, 0, .025])], "iron_block#4a4c52", bottom=True)
                if z > 5:                                           # марш: ступени наискось
                    sg = 1 if z % 2 else -1
                    st_ = np.array([c + r * sg * (1.1 - 2.2 * i / 9) + n * .15 + np.array([0, 0, -3 + 3 * i / 9]) for i in range(1, 9)])
                    s.slabs(st_, [np.abs(r) * .13 + np.abs(n) * .24 + np.array([0, 0, .02])], "iron_block#4a4c52", bottom=True)
        if not street:
            continue
        # первый этаж: витрины, двери, навесы, вывески
        q, first = 1, True
        while q + 4 <= L - 1:
            if not all(q0(*[int(v) for v in (*(np.array(cell(q + i, 0))[:2] + (nx, ny)), 1)]) == 0 for i in range(4)):
                q += 1
                continue
            v = tiles["shop"][g.integers(len(tiles["shop"]))]
            lit = g.random() < .72
            P, lay = [], []
            for i in range(3):
                for j in range(3):
                    a, b, _ = cell(q + i, 0)
                    s.g[a - lo[0], b - lo[1], j - lo[2]] = 0
                    p = o + r * (q + i) - n * .22 + np.array([0, 0, j])
                    P.append([p, p + r, p + r + (0, 0, 1), p + (0, 0, 1)])
                    lay.append(v[2 - j][i])
            s.faces(P, n, [(0, 1), (1, 1), (1, 0), (0, 0)], lay, (1.05, W) if lit else (.5, 0.))
            s.slabs([o + r * (q + 1.5) - n * .10 + np.array([0, 0, .28])], [np.abs(r) * 1.5 + np.abs(n) * .11 + np.array([0, 0, .28])], st["b"])
            if lit:
                s.lamps.append((tuple(o + r * (q + 1.5) + n * .9 + np.array([0, 0, 1.6])), (1., .78, .52), .85))
            p = o + r * (q + 3) - n * .12                             # дверь рядом с витриной
            dn = ("dark_oak", "spruce", "warped", "acacia")[g.integers(4)]
            for j, nm in enumerate((f"{dn}_door_bottom", f"{dn}_door_top")):
                p1 = p + np.array([0, 0, j])
                a, b, _ = cell(q + 3, 0)
                s.g[a - lo[0], b - lo[1], j - lo[2]] = 0
                s.faces([[p1, p1 + r, p1 + r + (0, 0, 1), p1 + (0, 0, 1)]], n, [(0, 1), (1, 1), (1, 0), (0, 0)], s.B(nm))
                s.faces([[p1 - n * .2, p1 + r - n * .2, p1 + r + (0, 0, 1) - n * .2, p1 + (0, 0, 1) - n * .2]], n, [(0, 1), (1, 1), (1, 0), (0, 0)], s.B("black_concrete"))
            if g.random() < .62 and first:                            # вывеска с названием
                t, col = SHOPS[(tiles["n"]) % len(SHOPS)]
                tiles["n"] += 1
                wd = text(t).shape[1] / 16
                if wd <= 5.2 and q + 2 - wd / 2 > .3:
                    s.sign(t, o + r * (q + 2 - wd / 2) + n * .20 + np.array([0, 0, 3.12]), r, col=col, bg=tuple(int(c_ * .08 + 8) for c_ in col), lamp=tuple(np.array(col) / 255))
            else:                                                   # полосатый навес
                cl = ("red", "green", "blue", "orange", "cyan", "purple")[g.integers(6)]
                for i in range(8):
                    c = o + r * (q + .25 + .5 * i) + n * .52 + np.array([0, 0, 3.12])
                    R = np.stack([r, np.cross((0, 0, 1), r), (0, 0, 1)], 1).astype(float)
                    s.box(c, (.25, .56, .03), R @ rot("x", 20), top="white_wool#a8a8a8" if i % 2 else f"{cl}_wool#b0b0b0")
            first = False
            q += 5


def lamp(s, x, y, dx, dy, k=1.):
    """Уличный фонарь: столб, дуга, плафон."""
    s.slabs([(x, y, .22), (x, y, 2.6), (x + dx * .6, y + dy * .6, 5.15)], [(.14, .14, .22), (.065, .065, 2.6), (abs(dx) * .65 + .05, abs(dy) * .65 + .05, .05)], "iron_block#4c5058", bottom=True)
    p = (x + dx * 1.25, y + dy * 1.25)
    s.slabs([(*p, 5.10)], [(.17 + abs(dx) * .13, .17 + abs(dy) * .13, .07)], "iron_block#4c5058")
    s.slabs([(*p, 5.0)], [(.13 + abs(dx) * .12, .13 + abs(dy) * .12, .05)], "white_concrete#ffd8a0", ex=(9., W), bottom=True)
    s.lamps.append(((*p, 4.4), (1., .70, .40), k))


def car(s, x, y, a, paint="black_concrete", kind=None, lights=True, z=0.):
    """Машина с салоном: a — куда смотрит нос (0 → −Y). kind: police, fbi, taxi."""
    R = rot("z", a)
    q = lambda v: np.array([x, y, z]) + R @ np.array(v, float)       # noqa: E731
    b = lambda c, h, top, side=None, r=None, ex=(0., 0.): s.box(q(c), h, R if r is None else R @ r, top=top, side=side or top, ex=ex)      # noqa: E731
    P2 = "white_concrete#70747c" if kind == "police" else paint
    dk, st = "black_concrete#9090a0", "gray_concrete#7a7a80"
    b((0, 0, .36), (.98, 2.15, .06), dk)
    b((0, -1.70, .72), (1.0, .62, .30), paint)                      # капот, багажник, двери
    b((0, -1.45, 1.03), (.86, .40, .03), paint)
    b((0, 1.86, .76), (1.0, .46, .34), paint)
    for sx in (-1, 1):
        b((sx * .97, .16, .72), (.055, 1.26, .32), P2)
        b((sx * 1.03, -.52, .82), (.012, .10, .02), "iron_block"), b((sx * 1.03, .62, .82), (.012, .10, .02), "iron_block")
        b((sx * .90, -.78, 1.45), (.045, .045, .50), paint, r=rot("x", -38))          # стойки
        b((sx * .92, .34, 1.45), (.04, .05, .42), paint)
        b((sx * .90, 1.42, 1.44), (.045, .05, .48), paint, r=rot("x", 32))
        b((sx * 1.10, -.92, 1.14), (.10, .05, .07), paint)          # зеркала
        for wy in (-1.42, 1.42):                                    # колёса
            for t in (0, 45):
                b((sx * .93, wy, .36), (.13, .30, .30), "black_concrete#b0b0b8", r=rot("x", t))
            b((sx * 1.065, wy, .36), (.010, .15, .15), "iron_block#8a8e96")
            b((sx * 1.075, wy, .36), (.010, .05, .05), "gray_concrete#50505a")
        on = (6., 1.) if lights else (0., 0.)
        b((sx * .70, -2.33, .80), (.20, .02, .10), "white_concrete#fff0d0", ex=on)
        b((sx * .74, 2.33, .84), (.18, .02, .09), "red_concrete", ex=(3.5, 1.) if lights else (0., 0.))
    b((0, .30, 1.87), (.93, .86, .045), paint)
    b((0, -2.33, .74), (.40, .02, .12), st)
    for yb, s_ in ((-2.38, 1), (2.36, 1)):
        b((0, yb, .46), (1.0, .06, .09), st)
    b((0, -2.40, .62), (.26, .01, .07), "white_concrete")
    b((0, 2.40, .66), (.26, .01, .07), "white_concrete")
    # салон
    b((0, -.92, .92), (.90, .18, .16), dk)
    ru = rot("x", -25)                                              # руль: обод и перекладина
    for o, h in (((0, 0, .15), (.17, .02, .025)), ((0, 0, -.15), (.17, .02, .025)), ((.15, 0, 0), (.025, .02, .13)), ((-.15, 0, 0), (.025, .02, .13)), ((0, 0, 0), (.13, .015, .03))):
        b(tuple(np.array([.45, -.66, 1.06]) + ru @ np.array(o, float)), h, "gray_concrete#50505a", r=ru)
    for sx in (-.45, .45):
        b((sx, .02, .445), (.36, .32, .03), "brown_wool#5a4c46")
        b((sx, .40, .92), (.34, .08, .42), "brown_wool#5a4c46", r=rot("x", -8))
    b((0, 1.06, .62), (.86, .30, .14), "brown_wool#5a4c46")
    b((0, 1.40, 1.0), (.86, .08, .36), "brown_wool#5a4c46")
    if kind == "police":
        b((0, .22, 1.95), (.62, .13, .035), dk)
        for sx, c, e in ((-1, "red_concrete", 1.42), (1, "blue_concrete", 1.47)):
            b((sx * .36, .22, 2.03), (.24, .11, .06), c, ex=(16., e))
    if kind == "taxi":
        b((0, .1, 2.0), (.30, .10, .10), "yellow_concrete", ex=(3., 1.))
    if kind in ("police", "fbi"):
        t, col = ("ПОЛИЦИЯ", (24, 40, 96)) if kind == "police" else ("FBI", (255, 214, 60))
        m = text(t)
        w = 1.55 if kind == "police" else .72
        px = w / m.shape[1]
        for sx in (-1, 1):
            rr = R @ np.array([0, -sx * -1., 0])
            p = q((sx * 1.034, -sx * w / 2 + .1 * 0 + .10, .60))
            s.sign(t, p, rr, px=px, col=col, bg=(120, 124, 130) if kind == "police" else (17, 18, 21), e=0., kind=0., back=False)


def tree(s, x, y, h, g):
    lo = s.lo
    lg, lf = s.block("oak_log#8a8078", "oak_log_top"), s.block("oak_leaves#4e6a3c")
    i, j = x - lo[0], y - lo[1]
    s.g[i, j, -lo[2]:-lo[2] + h] = lg
    for a in range(-2, 3):
        for b in range(-2, 3):
            for c in range(4):
                r = max(abs(a), abs(b)) + (c > 1)
                if r <= 2 and not (abs(a) == 2 and abs(b) == 2 and g.random() < .7):
                    if not (a == 0 and b == 0 and c < 2):
                        s.g[i + a, j + b, h - 2 + c - lo[2]] = lf


def lots(g):
    """Кварталы между улицами → участки (x0, y0, ширина, глубина)."""
    out = []
    ex = [-R0 + 1] + [v for v in VX] + [R0 - 1]
    ey = [-R0 + 1] + [v for v in HY if abs(v) < R0] + [R0 - 1]
    for a, b in zip(ex[:-1], ex[1:]):
        for c, d in zip(ey[:-1], ey[1:]):
            m = lambda v, k: 0 if abs(v) > R0 - 2 else (9 if v == 0 and k == "x" and d <= 4 else 7)      # noqa: E731,B023
            x0, x1, y0, y1 = a + m(a, "x"), b - m(b, "x"), c + m(c, "y"), d - m(d, "y")
            if x1 - x0 < 6 or y1 - y0 < 6:
                continue
            if c == 4 and a in (-40, 0):                            # площадь и здание ФБР
                continue
            n, k = max(1, round((x1 - x0) / 13)), max(1, round((y1 - y0) / 14))
            X, Y = np.linspace(x0, x1, n + 1).round().astype(int), np.linspace(y0, y1, k + 1).round().astype(int)
            out += [(X[i], Y[j], X[i + 1] - X[i], Y[j + 1] - Y[j]) for i in range(n) for j in range(k)]
    return out


def dist(x, y):
    """Расстояние до оси ближайшей улицы минус полширины дороги: < 0 — асфальт, 0…2,5(3) — тротуар."""
    v = np.min([np.abs(x - a) - ST for a in VX if a] + [np.where(np.asarray(y) < 4, np.abs(x) - AV, 99.)], 0)
    h = np.min([np.abs(y - b) - ST for b in HY], 0)
    return np.minimum(v, h)


def houses(s, g, tiles, L):
    """Дома на участках: коробки, фасады, крыши."""
    # дома: сначала коробки, потом фасады
    H = []
    for i, (x0, y0, w, d) in enumerate(L):
        c = np.hypot(x0 + w / 2, y0 + d / 2 - 20)
        near = abs(x0 + w / 2) < 24 and y0 < 0
        k = int(g.integers(len(STYLES)))
        h = int(g.integers(13, 27) if near else g.integers(12, 24) + max(0, 18 - c * .14) * g.random())
        if k in (2, 7):
            h = int(h * 1.35)
        h = min(5 + 3 * ((h - 5) // 3) + 2, 44)
        st = STYLES[k]
        a = (slice(x0 - s.lo[0], x0 - s.lo[0] + w), slice(y0 - s.lo[1], y0 - s.lo[1] + d))
        z = -s.lo[2]
        s.g[a[0], a[1], z:z + h] = s.block(st["w"])
        s.g[a[0], a[1], z:z + 4] = s.block(st["b"])
        s.g[a[0], a[1], z + 4] = s.block(st["t"])
        s.g[a[0], a[1], z + h - 1] = s.block(st["t"])
        rim = np.ones((w, d), bool)
        rim[1:-1, 1:-1] = False
        q = s.g[a[0], a[1], z + h]
        q[rim] = s.block(st["t"])
        q = s.g[a[0], a[1], z + h - 1]                              # крыша: тёмный гравий
        q[~rim] = np.where(g.random((~rim).sum()) < .7, s.block(st["w"], "gray_concrete#a2a8b6", refl=.6), s.block(st["w"], "gravel#7c828e", refl=.4))
        if st.get("esc") or k == 3:                                 # углы из отделки
            for u in (0, -1):
                for v in (0, -1):
                    s.g[a[0], a[1], z:z + h][u, v] = s.block(st["t"])
        H.append((x0, y0, w, d, h, st))
    main = lambda x, y: -.1 < float(dist(x + .5, y + .5)) < 3.2 or float(dist(x + .5, y + .5)) < 0      # noqa: E731
    for q in H:
        facade(s, g, tiles, *q, main)
    # крыши: баки, трубы, антенны
    for x0, y0, w, d, h, st in H:
        cx, cy = x0 + w / 2, y0 + d / 2
        r = g.random()
        if r < .3 and w > 8 and d > 8:                              # водяной бак на ножках
            for sx in (-1, 1):
                for sy in (-1, 1):
                    s.slabs([(cx + sx * 1.1, cy + sy * 1.1, h + .9)], [(.09, .09, .9)], "dark_oak_planks")
            for t in (0, 45):
                s.box((cx, cy, h + 3.1), (1.35, 1.35, 1.3), rot("z", t), top="spruce_planks#9a8878", side="barrel_side#9a8878")
            s.box((cx, cy, h + 4.6), (1.0, 1.0, .22), rot("z", 22), top="dark_oak_planks")
        elif r < .65:
            for _ in range(int(g.integers(1, 4))):
                a, b = g.uniform(x0 + 2, x0 + w - 2), g.uniform(y0 + 2, y0 + d - 2)
                s.slabs([(a, b, h + .5)], [(g.uniform(.5, 1.1), g.uniform(.5, .9), .5)], "iron_block#6a6e76", "iron_block#5a5e66")
        if h > 30 or g.random() < .12:
            s.slabs([(cx + 2, cy, h + 3)], [(.05, .05, 3)], "iron_block#5a5e66")
            s.slabs([(cx + 2, cy, h + 6.1)], [(.12, .12, .12)], "red_concrete", ex=(9., W), bottom=True)


def pictures(B):
    tiles = dict(lit=[], off=[], shop=[], n=0)
    for k, n in (("lit", 26), ("off", 5)):
        for i in range(n):
            a = window(np.random.default_rng(i * 7 + (k == "off") * 900), k == "lit")
            tiles[k].append([put(B, f"win:{k}:{i}:{j}", a[j]) for j in (0, 1)])
    for i in range(7):
        a = shop(np.random.default_rng(40 + i), i)
        tiles["shop"].append([[put(B, f"shop:{i}:{r}:{c}", a[r][c]) for c in range(3)] for r in range(3)])
    return tiles


def around(s, shift, keep, seed=667, far_=True):
    """Тот же город вокруг другой декорации. shift — где в ней начало города (x, y, асфальт); keep(x, y) — где ставить дома; far_=False — дальние дома построит skyline."""
    shift = np.array(shift)
    lo0, nb, ne, nl = s.lo.copy(), len(s.bulk), len(s.extra), len(s.lamps)
    g, tiles = np.random.default_rng(seed), pictures(s.B)
    s.lo = lo0 - shift                                              # дальше — в координатах города
    hi = s.lo + np.array(s.n)
    L = [q for q in lots(g) if q[0] > s.lo[0] and q[1] > s.lo[1] and q[0] + q[2] < hi[0] and q[1] + q[3] < hi[1] and keep(q[0] + q[2] / 2, q[1] + q[3] / 2)]
    houses(s, g, tiles, L)
    outer(s, g, (s.lo[0], s.lo[1], hi[0], hi[1]), keep, far_)
    for v in VX:                                                    # фонари на ближних улицах
        half = AV if v == 0 else ST
        for t in (-1, 1):
            for y in np.arange(s.lo[1] + 6, min(hi[1], 0 if v == 0 else 999) - 4, 13.):
                if s.lo[0] + 3 < v + t * half < hi[0] - 3 and keep(v, y) and np.min(np.abs(y - np.array(HY))) > ST + 1:
                    lamp(s, v + t * (half + .65), y, -t, 0)
    s.lo = lo0
    for i in range(nb, len(s.bulk)):
        s.bulk[i][:, 0:3] += shift
        s.bulk[i][:, 9:12] += shift
    s.extra[ne:] = [(q[0] + shift[0], q[1] + shift[1], q[2] + shift[2], *q[3:9], q[9] + shift[0], q[10] + shift[1], q[11] + shift[2], *q[12:]) for q in s.extra[ne:]]
    s.lamps[nl:] = [(tuple(np.array(p) + shift), c, k) for p, c, k in s.lamps[nl:]]
    s.solid = [q for q in s.solid if np.abs(q[0][:2]).max() < 13.5 and q[0][2] > -1]


def city(B):
    s = City((-R0, -R0, -3), (R0, R0, 50), B, 5)
    g = np.random.default_rng(667)
    tiles = pictures(B)
    X, Y = s.X[:, :, 0] + .5, s.Y[:, :, 0] + .5
    D = dist(X, Y)
    zi = -s.lo[2] - 1                                               # верхний слой земли
    road = [s.block("gray_concrete#5c5e66", refl=1.0), s.block("gray_concrete#666870", refl=.85), s.block("black_concrete#b8bcc8", refl=1.15), s.block("cobbled_deepslate#7a7e88", refl=.7)]
    gr = [s.block("dirt", "grass_block_top#4a6a3a")]
    pav = [s.block("polished_andesite#868a92", refl=.75), s.block("smooth_stone#7e828a", refl=.85), s.block("andesite#80848c", refl=.5)]
    s.g[:, :, :zi + 1] = s.block("stone")
    n = s.noise(5., 3)[:, :, zi] * .6 + g.random(X.shape) * .4
    s.g[:, :, zi] = np.select([n > .72, n > .52, n > .24], [road[2], road[1], road[0]], road[3])
    m = D > 0
    s.g[:, :, zi][m] = np.select([n > .62, n > .3], [pav[1], pav[0]], pav[2])[m]
    houses(s, g, tiles, lots(g))
    fbi(s, g, tiles)
    streets(s, g)
    outer(s, g)
    s.solid = []
    return s


def pane(kind, k):
    """Окно ФБР 2×2 м, 32×32 пикселя: тёмное стекло или кабинет с лампами."""
    r = np.random.default_rng(900 + k)
    if kind == "off":
        a = np.linspace(1.15, .6, 32)[:, None, None] * np.array(((26, 32, 46), (32, 40, 56), (22, 26, 38))[k % 3], float) * np.ones((32, 32, 3))
        a[:9, :] *= 1.25 if k % 2 else 1.
    else:
        c = np.array(((255, 236, 196), (236, 240, 255), (255, 224, 170))[k % 3], float)
        a = np.linspace(.92, .42, 32)[:, None, None] * c * np.ones((32, 32, 3))
        for y, w in ((3, 9), (7, 6)):                               # лампы на потолке уходят вглубь
            a[y:y + 2, 16 - w:16 - 2], a[y:y + 2, 18:16 + w] = 255, 255
        a[23:, :] *= .45                                            # столы
        for x in r.integers(3, 27, 2):
            a[19:24, x:x + 5] = (24, 26, 32)
            a[20:23, x + 1:x + 4] = (90, 150, 220)
        if k % 3 == 1:                                              # жалюзи
            a[2:18:2] *= .55
        if r.random() < .6:                                         # агент у окна
            x = r.integers(5, 23)
            a[11:16, x:x + 5], a[16:28, x - 1:x + 6] = (38, 28, 24), (20, 22, 30)
    a[:2] = a[-2:] = a[:, :2] = a[:, -2:] = (30, 30, 32)
    a[:, 15:17] = (34, 34, 36)
    return np.clip(a, 0, 255)


def fbi(s, g, tiles):
    """Здание ФБР, как настоящее в Вашингтоне: бежевый бетон, сетка глубоких окон, колоннада, башни по углам, сверху тяжёлый блок на опорах."""
    B, lo = s.B, s.lo
    X, Y, Z = s.X + .5, s.Y + .5, s.Z + .5
    R = np.random.default_rng(1974)
    pl = (np.abs(X) < 33) & (Y > 11) & (Y < 57) & (Z < 0) & (Z > -1)
    s.mix(pl, (s.block("bricks#8a7a74", refl=.9), 3), (s.block("bricks#7a6c68", refl=1.), 3), (s.block("polished_andesite#868b94", refl=.95), 1), seed=9, sc=2.5, grain=.7)
    s.g[pl & ((np.mod(s.X, 6) == 0) | (Y < 12))] = s.block("smooth_stone#8a8880", refl=1.)
    beton = [(s.block("white_concrete_powder#b9a78c"), 5), (s.block("white_concrete_powder#ad9b80"), 3), (s.block("smooth_stone#b4a68e"), 1)]
    cap, dark = s.block("smooth_stone#c2b296"), s.block("polished_deepslate#8c8a88")
    ax, solid = np.abs(X), np.zeros(X.shape, bool)
    A = (ax < 28) & (Y > 18) & (Y < 36) & (Z > 7) & (Z < 24)        # передний корпус
    A &= ~((ax > 27) & (Y < 19))                                    # срезанные углы
    T = (ax > 23) & (ax < 27.6) & (Y > 19) & (Y < 23) & (Z > 0) & (Z < 28)      # башни выше крыши
    V = (ax < 32) & (Y > 34) & (Y < 56) & (Z > 28) & (Z < 36)       # верхний блок нависает
    P = (ax > 26) & (ax < 31) & (Y > 39) & (Y < 45) & (Z > 0) & (Z < 28)      # опоры
    C = (ax < 24) & (Y > 35) & (Y < 53) & (Z > 0) & (Z < 28)
    K = (ax > 24) & (ax < 28) & (Y > 18) & (Y < 23) & (Z > 0) & (Z < 8) & ~((ax > 27) & (Y < 19))
    for q in (A, T, V, P, C, K):
        solid |= q
    s.mix(solid, *beton, seed=31, sc=5., grain=.35)
    s.g[(ax < 23) & (Y > 24) & (Y < 36) & (Z > 0) & (Z < 7)] = dark      # цоколь в глубине колоннады
    edge = lambda x1, y0, y1, z: (ax < x1) & (Y > y0) & (Y < y1) & (Z > z) & (Z < z + 1) & ((ax > x1 - 1) | (Y < y0 + 1) | (Y > y1 - 1))      # noqa: E731
    s.g[edge(28, 18, 36, 24) & ~((ax > 27) & (Y < 19)) & (Y < 35)] = cap
    s.g[edge(32, 34, 56, 36)] = cap
    s.g[(ax > 23) & (ax < 27.6) & (Y > 19) & (Y < 23) & (Z > 28) & (Z < 29)] = cap
    s.g[(ax < 28) & (Y > 18) & (Y < 36) & (Z > 7) & (Z < 8) & ~((ax > 27) & (Y < 19))] = cap      # карниз над колоннадой
    s.g[(ax > 7) & (ax < 14) & (Y > 42) & (Y < 50) & (Z > 36) & (Z < 39)] = beton[1][0]      # надстройки
    off = [[put(B, f"fbi:off{k}:{a}:{b}", q[b * 16:b * 16 + 16, a * 16:a * 16 + 16]) for a in (0, 1) for b in (0, 1)] for k in range(3) for q in [pane("off", k)]]
    lit = [[put(B, f"fbi:lit{k}:{a}:{b}", q[b * 16:b * 16 + 16, a * 16:a * 16 + 16]) for a in (0, 1) for b in (0, 1)] for k in range(9) for q in [pane("lit", k)]]

    def grid(o, r, n, cols, rows, p):
        """Окна 2×2 м в нишах глубиной в блок: o — угол стены, r — вдоль, n — наружу."""
        o, r, n = (np.array(q, float) for q in (o, r, n))
        F, lay, ex = [], [], []
        for z in rows:
            fl = R.random() < .8                                    # на этаже ещё работают
            for q in cols:
                on = fl and R.random() < p
                t = lit[R.integers(9)] if on else off[R.integers(3)]
                e = (float(R.uniform(.9, 1.7)), W) if on else (.7, 0.)
                for a in (0, 1):
                    for b in (0, 1):
                        c = np.floor(o + r * (q + a + .5) - n * .5).astype(int)
                        s.g[c[0] - lo[0], c[1] - lo[1], z + b - lo[2]] = 0
                        v = o + r * (q + a) - n * .92 + (0, 0, z + b)
                        F.append([v, v + r, v + r + (0, 0, 1), v + (0, 0, 1)])
                        lay.append(t[a * 2 + 1 - b])
                        ex.append(e)
        s.faces(F, n, [(0, 1), (1, 1), (1, 0), (0, 0)], lay, ex)
    rows = range(8, 22, 3)
    grid((-23, 18, 0), (1, 0, 0), (0, -1, 0), [q for q in range(0, 46, 3)], [z + 1 for z in rows], .55)
    grid((28, 23, 0), (0, 1, 0), (1, 0, 0), range(1, 11, 3), [z + 1 for z in rows], .5)
    grid((-28, 35, 0), (0, -1, 0), (-1, 0, 0), range(1, 11, 3), [z + 1 for z in rows], .5)
    for sx in (-1, 1):
        grid((24 * sx, 45 - 9 * sx, 0), (0, sx, 0), (sx, 0, 0), range(1, 16, 3), range(3, 27, 3), .4)
    grid((23, 53, 0), (-1, 0, 0), (0, 1, 0), range(0, 46, 3), range(3, 27, 3), .4)
    # верхний блок: решётки между рёбрами
    m = np.full((16, 16, 3), (74, 67, 60.))
    m[:, ::4], m[:, 1::4], m[:, 3::4] = (112, 102, 90), (92, 84, 74), (52, 47, 42)
    m2 = m.copy()
    m2[0:2] = (60, 54, 48)
    l1, l2 = put(B, "fbi:louver", m), put(B, "fbi:louver2", m2)
    for o, r, n, L in (((-32, 34, 0), (1, 0, 0), (0, -1, 0), 64), ((32, 34, 0), (0, 1, 0), (1, 0, 0), 22), ((-32, 56, 0), (0, -1, 0), (-1, 0, 0), 22), ((32, 56, 0), (-1, 0, 0), (0, 1, 0), 64)):
        o, r, n = (np.array(q, float) for q in (o, r, n))
        F, lay = [], []
        for q in range(L):
            for z in range(29, 35):
                v = o + r * q + n * .03 + (0, 0, z)
                F.append([v, v + r, v + r + (0, 0, 1), v + (0, 0, 1)])
                lay.append(l2 if z in (31, 34) else l1)
        s.faces(F, n, [(0, 1), (1, 1), (1, 0), (0, 0)], lay, (.25, 0.))
        q = np.arange(0, L + 1, 4.) if L == 64 else np.linspace(0, L, 6)
        s.slabs(o + r * q[:, None] + n * .10 + (0, 0, 32), [np.abs(r) * .22 + np.abs(n) * .13 + (0, 0, 4.)], "smooth_stone#c2b296", bottom=True)
        for z in (28.5, 35.5):
            s.slabs([o + r * L / 2 + n * .10 + (0, 0, z)], [np.abs(r) * L / 2 + np.abs(n) * .12 + (0, 0, .5)], "white_concrete_powder#b9a78c", bottom=True)
    # колоннада: столбы, светильники в потолке
    q = np.array([-21, -15, -9, -3, 3, 9, 15, 21.])
    s.slabs(np.stack([q, 0 * q + 18.75, 0 * q + 3.5], 1), [(.62, .72, 3.5)], "white_concrete_powder#c4b296")
    s.slabs(np.stack([q, 0 * q + 18.75, 0 * q + .25], 1), [(.74, .84, .25)], "smooth_stone#a09888")
    for sx in (-1, 1):
        s.slabs([(27.3 * sx, y, 3.5) for y in (26.5, 30.5, 35.)], [(.68, .62, 3.5)], "white_concrete_powder#c4b296")
    q = np.array([-18, -12, -6, 0, 6, 12, 18.])
    s.slabs(np.stack([q, 0 * q + 21.4, 0 * q + 6.95], 1), [(.9, .28, .06)], "quartz_block_side#fff0d8", ex=(3.4, W), bottom=True)
    s.lamps += [((x, 21.4, 6.0), (1., .80, .55), 1.) for x in q]
    # вестибюль
    s.g[(ax < 6) & (Y > 24) & (Y < 26) & (Z > 0) & (Z < 6)] = 0
    s.slabs([(0, 23.6, .10), (0, 23.95, .30), (0, 25., .5)], [(8., .9, .10), (7.4, .55, .10), (6, 1., .10)], "polished_diorite#a0a6b0")
    s.slabs([(-6.3, 23.9, 3.2), (6.3, 23.9, 3.2), (0, 23.9, 6.2)], [(.3, .16, 3.2), (.3, .16, 3.2), (6.6, .16, .35)], "iron_block#6a6e76", bottom=True)
    v = np.linspace(1., .62, 80)[:, None, None] * np.array((255, 222, 176.)) * np.ones((80, 192, 3))      # вестибюль за стеклом: 12×5 м, 16 px на метр
    v[56:, :] *= np.array((.62, .56, .52))                          # пол
    for x in range(8, 192, 44):                                     # колонны внутри, люстры, табло
        v[:60, x:x + 7] *= .62
        v[4:9, x + 18:x + 30] = 255
    v[44:58, 76:116] = (92, 62, 42)
    v[42:44, 74:118] = (190, 160, 120)
    v[14:30, 84:108] = (30, 60, 130)
    v[18:26, 90:102] = (230, 190, 80)
    for x in (52, 132, 150):                                        # люди внутри
        v[36:42, x:x + 6], v[42:52, x - 2:x + 8], v[52:62, x:x + 6] = (60, 44, 36), (30, 34, 48), (24, 26, 34)
    v[:, ::16] = v[:, 15::16] = (40, 42, 48)                        # стойки и импосты
    for y in (0, 31, 79):
        v[y] = (40, 42, 48)
    v[31:, 94:98] = (40, 42, 48)
    F, lay = [], []
    for x in range(12):
        for z in range(5):
            p = np.array([x - 6, 25.9, z + .6])
            F.append([p, p + (1, 0, 0), p + (1, 0, 1), p + (0, 0, 1)])
            lay.append(put(B, f"fbi:hall:{x}:{z}", v[64 - z * 16:80 - z * 16, x * 16:x * 16 + 16]))
    s.faces(F, (0, -1, 0), [(0, 1), (1, 1), (1, 0), (0, 0)], lay, (1.15, W))
    s.lamps += [((x, 23.4, 3.2), (1., .84, .62), 1.) for x in (-4, 0, 4)]
    # цоколь по сторонам от входа: тёмные витрины
    F, lay = [], []
    for sx in (-1, 1):
        for x in range(8, 22, 3):
            for a in (0, 1):
                for z in (1, 2, 3, 4):
                    p = np.array([sx * (x + 1) - 1 + a, 23.96, z])
                    F.append([p, p + (1, 0, 0), p + (1, 0, 1), p + (0, 0, 1)])
                    lay.append(off[x % 3][a * 2 + (z % 2)])
    s.faces(F, (0, -1, 0), [(0, 1), (1, 1), (1, 0), (0, 0)], lay, (.9, 0.))
    # буквы: объёмные FBI на верхнем блоке и столбиком на углах, полное имя над колоннадой
    s.slabs([(0, 33.68, 32.)], [(7.6, .16, 2.75)], "black_concrete#5c6070", bottom=True)
    s.letters("FBI", (0, 33.52, 32.), (1, 0, 0), .66, .34)
    s.lamps.append(((0, 32.0, 31.6), (.45, .65, 1.), .9))
    for x in (-25., 25.):
        s.slabs([(x, 17.95, 16.)], [(1.62, .09, 6.7)], "black_concrete#5c6070", bottom=True)
        for i, ch in enumerate("FBI"):
            s.letters(ch, (x, 17.86, 20.2 - 4.2 * i), (1, 0, 0), .46, .26)
        s.lamps.append(((x, 16.6, 16.), (.45, .65, 1.), .7))
    t = "FEDERAL BUREAU OF INVESTIGATION"
    m, px = text(t, 1, 0), .085
    s.sign(t, (-m.shape[1] * px / 2, 17.86, 7.02), (1, 0, 0), px=px, col=(255, 232, 190), bg=(20, 18, 17), e=1.5)
    for x in (-8.2, 8.2):                                           # флагштоки
        s.slabs([(x, 14.6, 5.)], [(.06, .06, 5.)], "iron_block")
        for i in range(8):
            s.box((x + .16 + .28 * i, 14.6 + .10 * np.sin(i * 1.1), 9.1 + .03 * i), (.15, .015, .62), rot("z", 18 * np.cos(i * 1.1)), top="blue_wool#8090c0", side="blue_wool#8090c0")
    s.slabs([(-10.5, 46., 41.5), (18, 44, 38.5)], [(.10, .10, 3.5), (.07, .07, 2.5)], "iron_block#6a7078")
    s.slabs([(-10.5, 46., 45.1)], [(.14, .14, .14)], "red_concrete", ex=(9., W), bottom=True)
    # деревья вдоль улицы, вазоны, фонари
    for x, y in [(k * q, 14) for k in (-1, 1) for q in (15, 25)] + [(k * 31 - (k < 0), y) for k in (-1, 1) for y in (20, 26, 32, 50)]:
        tree(s, x, y, 5, g)
        for a, b in ((-.9, 0), (.9, 0), (0, -.9), (0, .9)):
            s.slabs([(x + .5 + a, y + .5 + b, .14)], [(.10 if a else 1., .10 if b else 1., .14)], "smooth_stone#a09888")
    for i, x in enumerate(np.arange(-32., 32.1, 3.2)):              # вазоны с цветами по краю тротуара
        if abs(x) > 5:
            s.slabs([(x, 11.7, .30)], [(.52, .52, .30)], "smooth_stone#a89c8a")
            s.slabs([(x, 11.7, .70)], [(.42, .42, .14)], ("flowering_azalea_leaves#9a9aa0", "azalea_leaves#7a8a6a", "oak_leaves#5a7a40")[i % 3])
    for x in (-4.2, -2.1, 0, 2.1, 4.2):
        s.slabs([(x, 11.8, .42)], [(.13, .13, .42)], "iron_block#8a8e96")
    for x in (-26, -20, -14, -7, 7, 14, 20, 26):
        lamp(s, x, 12.9, 0, 1)


def streets(s, g):
    """Разметка, бордюры, фонари, светофоры, машины, деревья, мелочи."""
    V = [v for v in VX]
    Hs = [h for h in HY if abs(h) < R0]
    wht, yel = "white_concrete#a6a8ae", "yellow_concrete#b0a070"

    def runs(axis, c, half, a, b, cross):
        """Куски улицы между перекрёстками."""
        cut = sorted([(k - w, k + w) for k, w in cross if a < k + w and k - w < b])
        out, p = [], a
        for u, v in cut:
            if u > p:
                out.append((p, u))
            p = max(p, v)
        if p < b:
            out.append((p, b))
        return out
    cars = []
    for axis, cs, others in (("y", V, Hs), ("x", Hs, V)):
        for c in cs:
            half = AV if (axis == "y" and c == 0) else ST
            hi = 4 - ST if (axis == "y" and c == 0) else R0
            cr = [(o, AV if (axis == "x" and o == 0) else ST) for o in others if not (axis == "x" and o == 0 and c > 4)]
            for a, b in runs(axis, c, half, -R0, hi, cr):
                n = np.arange(a + 3.2, b - 3.2, 3.0)
                f = (lambda q, t: (c + t, q)) if axis == "y" else (lambda q, t: (q, c + t))      # noqa: E731,B023
                hh = (lambda l, w: (w, l)) if axis == "y" else (lambda l, w: (l, w))      # noqa: E731,B023
                if len(n):
                    if half == AV:
                        for t in (-.16, .16):
                            s.slabs([(*f((a + b) / 2, t), .004)], [(*hh((b - a) / 2 - 3, .07), .004)], yel)
                        for t in (-3, 3):
                            s.slabs([(*f(q + .75, t), .004) for q in n], [(*hh(.75, .07), .004)], wht)
                    else:
                        s.slabs([(*f(q + .75, 0), .004) for q in n], [(*hh(.75, .07), .004)], wht)
                for t in (-1, 1):                                   # бордюр
                    s.slabs([(*f((a + b) / 2, t * (half + .10)), .06)], [(*hh((b - a) / 2, .10), .06)], "smooth_stone#a0a4ac", "smooth_stone#a0a4ac")
                for e, sg in ((a, 1), (b, -1)):                      # зебра
                    if abs(e) < R0 - 1 and b - a > 12:
                        k = np.arange(-half + .6, half - .3, 1.0)
                        s.slabs([(*f(e + sg * 1.5, q + .1), .004) for q in k], [(*hh(1.1, .25), .004)], wht)
                for t in (-1, 1):                                   # фонари через 13 м
                    for i, q in enumerate(np.arange(a + 5.5 + (3 if t > 0 else 0), b - 3, 13.)):
                        if axis == "x" and c == 4 and t > 0 and abs(q) < 31:
                            continue
                        lamp(s, *f(q, t * (half + .65)), *((-t, 0) if axis == "y" else (0, -t)))
                    for q in np.arange(a + 11 + (2 if t > 0 else 0), b - 4, 13.):      # деревья, урны, гидранты
                        if axis == "x" and c == 4 and t > 0 and abs(q) < 31:
                            continue
                        x, y = f(q, t * (half + 1.05))
                        r = g.random()
                        if r < .25 and half == AV:
                            s.slabs([(x, y, .42)], [(.24, .24, .42)], "green_concrete#6a7a6a", "green_concrete#5a6a5a")
                            s.slabs([(x, y, .88)], [(.27, .27, .04)], "gray_concrete")
                        elif r < .45:
                            s.slabs([(x, y, .34), (x, y, .74), (x, y, .52)], [(.12, .12, .34), (.15, .15, .06), (.22, .09, .07)], "red_concrete#b08080")
                        elif r < .6:
                            hx, hy = hh(.8, .24)
                            s.slabs([(x, y, .46)], [(hx, hy, .04)], "spruce_planks")
                            bx, by = f(q, t * (half + 1.28))
                            s.slabs([(bx, by, .74)], [(*hh(.8, .04), .20)], "spruce_planks")
                    for q in np.arange(a + 7.5, b - 6, 6.2):         # припаркованные машины
                        if g.random() < (.42 if half == AV else .30) and not (abs(f(q, 0)[0]) < 10 and -40 < f(q, 0)[1] < 12):
                            cars.append((*f(q, t * (half - 1.25)), (0 if t < 0 else 180) if axis == "y" else (90 if t < 0 else -90)))
    cars = [q for q in cars if not (-39 < q[0] < -33 and 10 < q[1] < 40)]
    for y in (15.5, 21.8, 28.1, 34.4):                              # патрульные вдоль ФБР
        car(s, -36.75, y, 180, "white_concrete#9aa0a8", "police", lights=False)
    pal = ["red_concrete#b0a0a0", "blue_concrete#a0a8c0", "white_concrete#a8acb4", "gray_concrete#a0a0a8", "green_concrete#90a090", "black_concrete#c0c0c8", "cyan_concrete#90a0a8", "light_gray_concrete#a0a4ac"]
    for x, y, a in cars:
        if max(abs(x), abs(y)) < 84:
            if g.random() < .15:
                car(s, x, y, a, "yellow_concrete#c0b090", "taxi", lights=False)
            else:
                car(s, x, y, a, pal[g.integers(len(pal))], lights=False)
    for x, y, sx, sy in ((-7.2, -31, 1, 0), (7.2, -41, -1, 0), (-7.2, 9.1 - 10, 1, 0), (7.2, -.9, -1, 0), (-7.2, -71, 1, 0), (7.2, -81, -1, 0)):      # светофоры
        s.slabs([(x, y, 2.6), (x + sx * 1.6, y, 5.1)], [(.07, .07, 2.6), (1.7, .05, .05)], "iron_block#4c5058", bottom=True)
        for q in (x + sx * 1.6, x + sx * 3.1):
            s.slabs([(q, y, 4.55)], [(.17, .13, .48)], "black_concrete#a0a0a8", bottom=True)
            for k, (z, c) in enumerate(((4.86, "red_concrete"), (4.55, "yellow_concrete#403810"), (4.24, "lime_concrete#103010"))):
                for yy in (-.14, .14):
                    s.slabs([(q, y + yy, z)], [(.10, .015, .10)], c, ex=(9., W) if k == 0 else (0., 0.), bottom=True)
        s.lamps.append(((x + sx * 2.4, y, 4.4), (1., .12, .08), .55))
    # проспект у перекрёстка: полиция поперёк дороги, машина ФБР у подъезда
    car(s, 2.1, -24.5, 62, "blue_concrete#5a6274", "police")
    car(s, -4.55, -13.5, 180, "gray_concrete#5c606a", "fbi")
    car(s, -3.05, -22.2, -66, "blue_concrete#5a6274", "police")
    car(s, 4.3, -31.2, 168, "white_concrete#9aa0a8", "police")
    car(s, -4.4, -39.8, 14, "white_concrete#9aa0a8", "police")
    s.lamps.append(((1.0, -26.0, 1.0), (1., .92, .75), .7))


def outer(s, g, box=(-R0, -R0, R0, R0), keep=lambda x, y: True, houses_=True):
    """Дальние кварталы до горизонта: дом — пять граней, окна в картинке."""
    B = s.B
    tl = [put(B, f"far:{i}", far(np.random.default_rng(300 + i), (.26, .38, .50, .62)[i % 4])) for i in range(12)]
    st = np.zeros((16, 16, 3)) + 7
    yy, xx = np.mgrid[0:16, 0:16]
    for x, y in ((4, 2), (12, 13)):
        st += np.exp(-((xx - x) ** 2 + ((yy - y + 8) % 16 - 8) ** 2) / 9.)[..., None] * np.array([210, 142, 76])
    sk = put(B, "far:street", st)
    gd = put(B, "far:roof", np.full((16, 16, 3), 16.) * g.uniform(.8, 1.2, (16, 16, 1)))
    R1 = 560
    far_st = box[0] != -R0                                          # у соседних декораций и ближние улицы — картинкой
    P, N, U, Ly, E = [], [], [], [], []

    def quad(p, n, u, v, l, e):
        P.append(p), N.append(n), U.append([(0, v), (u, v), (u, 0), (0, 0)]), Ly.append(l), E.append(e)
    for bx in range(-560, 560, 40):
        for by in range(-556, 564, 40):
            q = np.hypot(bx + 20, by + 20)
            if q > R1:
                continue
            for i in (0, 1):
                for j in (0, 1):
                    x0, y0 = bx + 7 + 13 * i, by + 7 + 13 * j
                    if not houses_ or box[0] - 5 < x0 + 6 < box[2] + 5 and box[1] - 5 < y0 + 6 < box[3] + 5 or not keep(x0 + 6, y0 + 6):
                        continue
                    w, d = g.integers(9, 14, 2)
                    h = int(g.integers(9, 26) + (g.random() < .10) * g.integers(12, 34) + 14 * np.exp(-((q - 180) / 90) ** 2) * g.random())
                    t = tl[g.integers(len(tl))]
                    e = (g.uniform(1.8, 3.4), W)
                    a, b = x0 + w, y0 + d
                    o = g.integers(0, 16)
                    for p, n, u in (([(x0, y0), (a, y0)], (0, -1, 0), w), ([(a, y0), (a, b)], (1, 0, 0), d), ([(a, b), (x0, b)], (0, 1, 0), w), ([(x0, b), (x0, y0)], (-1, 0, 0), d)):
                        quad([(*p[0], 0), (*p[1], 0), (*p[1], h), (*p[0], h)], n, u / 16, h / 16, t, e)
                        U[-1] = [(c + o / 16, r) for c, r in U[-1]]
                    quad([(x0, y0, h), (a, y0, h), (a, b, h), (x0, b, h)], (0, 0, 1), 1, 1, gd, (0., 0.))
            for p, n, u in (([(bx - 4.5, by - 4), (bx + 4.5, by - 4), (bx + 4.5, by + 36), (bx - 4.5, by + 36)], 0, (9, 40)), ([(bx - 4, by + 40.5 - 45 + 0), (bx + 36, by - 4.5), (bx + 36, by + 4.5), (bx - 4, by + 4.5)], 1, (40, 9))):
                cx, cy = np.mean(p, 0)
                if (far_st or not (box[0] + 2 < cx < box[2] - 2 and box[1] + 2 < cy < box[3] - 2)) and keep(cx, cy):
                    quad([(*k, .02 + .01 * n) for k in p], (0, 0, 1), 1, 1, sk, (2.2, W))
                    U[-1] = [(0, 0), (.56, 0), (.56, 2.5), (0, 2.5)] if n == 0 else [(0, 0), (0, 2.5), (.56, 2.5), (.56, 0)]
    for a, b, c, d in (((-R1, -R1, R1, R1),) if far_st else ((-R1, -R1, R1, -R0), (-R1, R0, R1, R1), (-R1, -R0, -R0, R0), (R0, -R0, R1, R0))):
        quad([(a, b, -.02), (c, b, -.02), (c, d, -.02), (a, d, -.02)], (0, 0, 1), 40, 40, gd, (0., 0.))
    s.faces(P, np.array(N, float), np.array(U, float), np.array(Ly), np.array(E, float))
