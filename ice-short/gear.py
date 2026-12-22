"""Скины с живыми глазами, оружие злодеев и блоки для ролика «Побег из льда».

Скины и текстуры Minecraft берём из minecraft-film (в git их здесь нет), меш тела — из army-short."""
import os
import sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "..", "army-short"))
import assets                                                       # noqa: E402
from assets import PX, bleed, load                                  # noqa: E402,F401

FILM = os.path.join(HERE, "..", "minecraft-film")
UP = 8                                                              # во сколько раз крупнее скин: глаза рисуем мельче пикселя


# ------------------------------------------------------------------- лица
def _up(a):
    return a.repeat(UP, 0).repeat(UP, 1)


def _eye(img, em, col, row, w, h, *, slant=0., top=0., bot=0., rgb=(255, 255, 255), glow=1., lid=None, brow=None, inner=1):
    """Светящийся глаз (в пикселях лица). top/bot — насколько веки закрыли глаз (доли высоты),
    slant — наклон верхнего века к переносице (злость), inner: +1 — переносица справа, −1 — слева."""
    for ox in (8, 40):                                              # лицо и второй слой
        x0, y0 = int((ox + col) * UP), int(round((8 + row) * UP))
        W, H = int(w * UP), int(h * UP)
        y, x = np.mgrid[0:H, 0:W]
        u = (x + .5) / W
        k = u if inner > 0 else 1 - u                               # 0 — внешний угол, 1 — у переносицы
        hi = (top + slant * k) * H
        on = (y + .5 > hi) & (y + .5 < H * (1 - bot))
        s = (slice(y0, y0 + H), slice(x0, x0 + W))
        vis = np.ones((H, W), bool) if ox == 8 else img[s][..., 3] > 127
        img[s][on & vis] = (*rgb, 255)
        em[s][on & vis] = int(255 * glow)
        if lid is not None:
            img[s][~on & vis] = (*lid, 255)
            em[s][~on & vis] = 0
        if brow is not None:                                        # бровь: толстая черта над веком
            bw = int(.55 * UP)
            for i in range(-2, W + 2):
                kk = np.clip((i + .5) / W if inner > 0 else 1 - (i + .5) / W, -.1, 1.1)
                yy = int(y0 + (top + slant * kk) * H - bw)
                q = (slice(yy, yy + bw), x0 + i)
                if ox == 8 or (img[q][..., 3] > 127).all():
                    img[q] = (*brow, 255)
                    em[q] = 0


def skins():
    """→ (слои N×512×512×4, свечение N×512×512, имя → слой)."""
    out, ems, idx = [], [], {}

    def add(name, a, em=None):
        idx[name] = len(out)
        out.append(a)
        ems.append(np.zeros(a.shape[:2], np.uint8) if em is None else em)

    def skin(n):
        return bleed(np.array(Image.open(os.path.join(FILM, "skins", n + ".png")).convert("RGBA")))
    # 1DEX1: лицо ровно как на скине; моргание — веки цвета кожи
    d = np.array(Image.open(os.path.join(HERE, "..", "army-short", "skins", "1dex1.png")).convert("RGBA"))
    add("dex", _up(bleed(d)))
    a = d.copy()
    for x0 in (1, 5):
        a[13, 8 + x0:8 + x0 + 2, :3] = (0xca, 0x93, 0x78)
        a[14, 8 + x0:8 + x0 + 2, :3] = (0x9a, 0x6c, 0x58)
    add("dex_blink", _up(bleed(a)))
    # злодеи: глаза светятся и двигаются
    V = dict(hero=("01_herobrine", 4, (255, 255, 255), (0xb4, 0x84, 0x6d), (0x33, 0x20, 0x0e)),
             ten=("05_ten", 3, (255, 255, 255), (0, 0, 0), None),
             red=("08_bagroviy", 4, (255, 60, 40), (0x1f, 0x1f, 0x1f), None))
    mood = dict(calm=dict(slant=.12, top=0., bot=0.), mad=dict(slant=.62, top=.02, bot=0.), slit=dict(slant=.50, top=.34, bot=.10),
                wide=dict(slant=.0, top=-.0, bot=0.), shut=dict(slant=0., top=.86, bot=0.))
    for k, (f, row, rgb, lid, brow) in V.items():
        b = _up(skin(f))
        for m, kw in mood.items():
            im, em = b.copy(), np.zeros(b.shape[:2], np.uint8)
            g = .0 if m == "shut" else 1.
            h = 1.3 if m == "wide" else 1.0
            for c, inn in ((1, 1), (5, -1)):
                _eye(im, em, c, row - (h - 1), 2, h, rgb=rgb if g else tuple(int(q * .55) for q in lid), glow=g, lid=lid, brow=brow, inner=inn, **kw)
            add(f"{k}_{m}", im, em)
    b = _up(skin("07_zhnec"))                                       # Жнец: огоньки в глазницах
    for m, (s, y) in dict(calm=(5, 1.5), mad=(6, 4.), slit=(4, 2.5), wide=(7, 2.), shut=(0, 0)).items():
        im, em = b.copy(), np.zeros(b.shape[:2], np.uint8)
        for cx in (1.92, 6.08):
            for ox in (8, 40):
                x0, y0 = int((ox + cx) * UP - s / 2), int((8 + 4) * UP + y)
                q = (slice(y0, y0 + max(s - (2 if m == "mad" else 0), 0)), slice(x0, x0 + s))
                if ox == 8 or (s and (im[q][..., 3] > 127).all()):
                    im[q] = (196, 120, 255, 255)
                    em[q] = 255
        add(f"reap_{m}", im, em)
    return np.stack(out), np.stack(ems), idx


# ----------------------------------------------------------------- оружие
def _ac(n):
    """Повёрнутые координаты пикселей: a — вдоль (0 у рукояти), c — поперёк (− — сторона лезвия)."""
    y, x = np.mgrid[0:n, 0:n].astype(float)
    return (x + n - 1 - y) / 2, (x - (n - 1) + y) / 2


def scythe():
    """Коса Жнеца 64×64: те же цвета, что на картинке 1DEX1, но лезвие целиком."""
    n = 64
    a, c = _ac(n)
    im = np.zeros((n, n, 4), np.uint8)

    def put(m, col):
        im[m] = (*col, 255)
    h = (np.abs(c) <= .5) & (a >= 3) & (a <= 45)
    put(h, (74, 38, 120))
    put(h & (c > 0), (48, 22, 84))
    put(h & (np.floor(a / 2) % 3 == 0), (108, 62, 168))
    for r in (10, 20, 30, 40):
        put((np.abs(c) <= 1.0) & (np.abs(a - r) <= .8), (216, 170, 92))
    put((np.abs(c) <= 1.5) & (a >= 1.5) & (a <= 3.5), (222, 208, 170))
    # серп: между двумя окружностями
    o = np.hypot(a - 26.5, c + 2.0)
    i = np.hypot(a - 22.0, c + 3.2)
    bl = (o < 19.3) & (i > 18.6) & (c < 1.6) & (a > 27)
    put(bl, (138, 88, 220))
    put(bl & (i < 19.8), (208, 178, 255))                           # острая кромка
    put(bl & (o > 18.2), (92, 52, 160))
    put(bl & (o > 16.6) & (o <= 18.2) & (i > 20.6), (112, 66, 190))
    put((np.abs(a - 43.4) <= 1.8) & (np.abs(c + .2) <= 1.8), (190, 142, 64))
    return im


def katana():
    """Катана Тени 48×48: чёрная рукоять, золотая гарда, светлая кромка."""
    n = 48
    a, c = _ac(n)
    im = np.zeros((n, n, 4), np.uint8)

    def put(m, col):
        im[m] = (*col, 255)
    q = c - .0016 * (a - 13) ** 2 * 1.15 + .0                         # лёгкий изгиб
    g = (np.abs(c) <= .75) & (a >= 1.5) & (a <= 11.5)
    put(g, (26, 16, 20))
    put(g & (np.floor(a) % 3 == 0), (104, 20, 26))
    b = (q >= -.8) & (q <= 1.0) & (a > 12.5) & (a < 44.6) & ~((a > 43.2) & (q > .2))
    put(b, (96, 104, 122))
    put(b & (q < 0), (236, 244, 255))
    put((np.abs(a - 12) <= .8) & (np.abs(c) <= 2.2), (222, 178, 56))
    return im


def _spr(n):
    return np.array(Image.open(os.path.join(FILM, "weapons", n + ".png")).convert("RGBA"))


# имя: (картинка, хват в px от левого нижнего угла, пиксель в метрах, блеск зачарования, свечение, порог, цвет следа)
def weapons():
    d = np.array(Image.open(os.path.join(assets.MC, "01_weapons", "diamond_axe.png")).convert("RGBA"))
    return dict(
        axe=(d, (4., 4.), 1.28 * PX, (1., 0., 1.), (.35, .75, 1.0)),
        sword=(_spr("herobrine_greatsword"), (6., 5.6), .0350, (0., 1.1, .55), (1.0, .16, .10)),
        katana=(katana(), (6.6, 6.6), .0290, (0., .75, .80), (.72, .84, 1.0)),
        scythe=(scythe(), (17., 17.), .0325, (0., 1.0, .62), (.62, .30, 1.0)),
        lance=(_spr("crimson_lance"), (10., 10.6), .0480, (0., .7, .72), (1.0, .32, .18)),
    )


def item_mesh(im, grip, px):
    """Спрайт → объёмный предмет: x — толщина, y — вдоль, z — сторона лезвия; метры, начало в кулаке."""
    gx, gy = grip
    on = im[..., 3] > 127
    n = im.shape[0]
    s = 1 / np.sqrt(2)
    th = min(px, .045) / px
    out = []
    P = lambda x, y, t: (t * px * th, (x - gx + y - gy) * s * px, (gx - x + y - gy) * s * px)       # noqa: E731

    def quad(p, nr, uv):
        for i in (0, 1, 2, 0, 2, 3):
            out.append((*p[i], *nr, *uv[i]))
    for t, nx in ((.5, 1), (-.5, -1)):
        quad([P(0, 0, t), P(n, 0, t), P(n, n, t), P(0, n, t)], (nx, 0, 0), [(0, 1), (1, 1), (1, 0), (0, 0)])
    for r, c in zip(*np.nonzero(on)):
        x, y = c, n - 1 - r
        uv = [((c + .5) / n, (r + .5) / n)] * 4
        for dx, dy, a, b in ((1, 0, (1, 0), (1, 1)), (-1, 0, (0, 0), (0, 1)), (0, 1, (0, 1), (1, 1)), (0, -1, (0, 0), (1, 0))):
            cc, rr = c + dx, r - dy
            if 0 <= cc < n and 0 <= rr < n and on[rr, cc]:
                continue
            A, B = (x + a[0], y + a[1]), (x + b[0], y + b[1])
            quad([P(*A, -.5), P(*B, -.5), P(*B, .5), P(*A, .5)], (0, (dx + dy) * s, (dy - dx) * s), uv)
    return np.array(out, "f4"), bleed(im)


# ------------------------------------------------------------------ блоки
class Blocks:
    """Слои текстур блоков; «имя#rrggbb» — подкраска (трава, лианы), «имя@k» — кадр анимации."""

    def __init__(self):
        self.names, self.img = {}, []

    def __call__(self, name):
        if name in self.names:
            return self.names[name]
        if name == "lava":                                          # 20 кадров подряд
            a = load("11_blocks", "lava_still.png")
            k = len(self.img)
            n = a.shape[0] // 16
            for i in range(20):
                self.img.append(a[(i % n) * 16:(i % n) * 16 + 16, :16].copy())
            self.names[name] = k
            return k
        f, _, tint = name.partition("#")
        a = load("11_blocks", f + ".png")[:16, :16].copy()
        if a.shape[1] < 16:
            a = np.pad(a, ((0, 0), (0, 16 - a.shape[1]), (0, 0)))
        if tint:
            c = np.array([int(tint[i:i + 2], 16) for i in (0, 2, 4)]) / 255
            a[..., :3] = (a[..., :3] * c).astype(np.uint8)
        if (a[..., 3] < 128).any():
            a = bleed(a)
        self.names[name] = len(self.img)
        self.img.append(a)
        return self.names[name]

    def stack(self):
        return np.stack(self.img)


if __name__ == "__main__":
    a, e, i = skins()
    print(a.shape, e.max(), list(i))
    w = weapons()
    W = Image.new("RGB", (330 * 5, 330 * 2), (110, 115, 130))
    for k, (n, v) in enumerate(w.items()):
        q = Image.fromarray(v[0]).resize((320, 320), 0)
        W.paste(q, (k * 330 + 5, 5), q)
        print(n, item_mesh(*v[:3])[0].shape, "длина", round(float(np.ptp(item_mesh(*v[:3])[0][6 * 2:, 1])), 2))
    for k, n in enumerate(["hero_mad", "ten_mad", "reap_calm", "red_mad", "hero_slit"]):
        f = a[i[n]]
        q = Image.fromarray(f[64:128, 64:128]).convert("RGBA")
        q.alpha_composite(Image.fromarray(f[64:128, 320:384]))
        W.paste(q.resize((320, 320), 0), (k * 330 + 5, 335))
    W.save(sys.argv[1])
