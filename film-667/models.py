"""Модели фильма «Папка 667»: Хозяин, крестоносцы, обычные скины. Всё из коробок, как в Minecraft.

Вершина (как в army-short/assets.py): p3 (px), n3, uv2, костьA, костьB, вес B, № сгиба, вес сгиба, вид.
Персонаж смотрит на −Y, верх +Z, его право = −X."""
import os
import sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "ice-short"), os.path.join(HERE, "..", "army-short")]
import assets                                                       # noqa: E402
import blood
import clothes
import food
import gear                                                         # noqa: E402
import guns                                                         # noqa: E402
from assets import HIPS, CHEST, HEAD, ARM_R, ARM_L, LEG_R, LEG_L, bleed      # noqa: E402

NB = 32                                                             # костей у модели
FACES = [("f", (0, -1, 0), (1, 0, 0), (0, 0, 1)), ("b", (0, 1, 0), (-1, 0, 0), (0, 0, 1)), ("r", (-1, 0, 0), (0, -1, 0), (0, 0, 1)),
         ("l", (1, 0, 0), (0, 1, 0), (0, 0, 1)), ("t", (0, 0, 1), (1, 0, 0), (0, 1, 0)), ("d", (0, 0, -1), (1, 0, 0), (0, -1, 0))]


def rot(ax, deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[ax]
    m = np.eye(3)
    m[i, i] = m[j, j] = c
    m[i, j], m[j, i] = -s, s
    return m


class Atlas:
    """Полотно N×N: каждой грани — свой кусок, пиксель текстуры = K×K точек."""

    def __init__(self, n=1024, k=6):
        self.n, self.k = n, k
        self.im, self.em = np.zeros((n, n, 4), np.uint8), np.zeros((n, n), np.uint8)
        self.x = self.y = self.h = 0

    def skin(self, a):
        """Развёртка скина 64×64 в левом верхнем углу."""
        k = self.k
        q = bleed(a).repeat(k, 0).repeat(k, 1)
        self.im[:64 * k, :64 * k] = q
        self.y, self.h, self.x = 0, 0, 64 * k + 2
        self.x0, self.y0 = 64 * k + 2, 64 * k + 2

    def put(self, c, e=None):
        """c: h×w×3 (верхняя строка — верх грани) → u0, v0, u1, v1."""
        k = self.k
        h, w = c.shape[:2]
        W, H = w * k + 2, h * k + 2
        lim = getattr(self, "x0", 0) if self.y < getattr(self, "y0", 0) else 0
        if self.x + W > self.n:
            self.y += self.h
            lim = getattr(self, "x0", 0) if self.y < getattr(self, "y0", 0) else 0
            self.x, self.h = lim, 0
        assert self.y + H <= self.n, "атлас переполнен"
        x, y = self.x, self.y
        q = np.pad(np.clip(c, 0, 255).astype(np.uint8).repeat(k, 0).repeat(k, 1), ((1, 1), (1, 1), (0, 0)), "edge")
        self.im[y:y + H, x:x + W, :3] = q
        self.im[y:y + H, x:x + W, 3] = 255
        if e is not None:
            self.em[y:y + H, x:x + W] = np.pad((np.clip(e, 0, 1) * 255).astype(np.uint8).repeat(k, 0).repeat(k, 1), 1, "edge")
        self.x += W
        self.h = max(self.h, H)
        n = self.n
        return (x + 1.06) / n, (y + 1.06) / n, (x + W - 1.06) / n, (y + H - 1.06) / n


class Model:
    def __init__(self, seed=1, n=1024, k=6):
        self.v, self.at, self.rng = [], Atlas(n, k), np.random.default_rng(seed)

    def noise(self, h, w, pal, *, sc=1):
        """Пятнистый цвет: палитра [(цвет, доля)…]."""
        p = np.array([q[1] for q in pal], float)
        i = self.rng.choice(len(pal), (h, w), p=p / p.sum())
        c = np.array([q[0] for q in pal], float)[i]
        return c * self.rng.uniform(.93, 1.07, (h, w, 1))

    def box(self, lo, hi, mat, bone=0, *, res=1.0, bend=None, R=None, piv=None, skip="", paint=None, taper=1.0):
        """Коробка lo…hi. mat — палитра; bend=(№ сгиба, вес); R вокруг piv; paint(грань, цвета h×w×3) → цвета[, свечение]."""
        lo, hi = np.array(lo, float), np.array(hi, float)
        c, hf = (lo + hi) / 2, (hi - lo) / 2
        piv = c if piv is None else np.array(piv, float)
        bi, bw = bend or (-1, 0.)
        for f, n, a, b in FACES:
            if f in skip:
                continue
            n, a, b = (np.array(q, float) for q in (n, a, b))
            w, h = 2 * abs(a) @ hf, 2 * abs(b) @ hf
            tw, th = max(1, int(round(w * res))), max(1, int(round(h * res)))
            col, e = self.noise(th, tw, mat), None
            if paint:
                q = paint(f, col)
                col, e = q if isinstance(q, tuple) else (q if q is not None else col, None)
            u0, v0, u1, v1 = self.at.put(col, e)
            P = []
            for su, sv, u, v in ((-1, -1, u0, v1), (1, -1, u1, v1), (1, 1, u1, v0), (-1, 1, u0, v0)):
                p = n * hf + a * (abs(a) @ hf) * su + b * (abs(b) @ hf) * sv
                if taper != 1.0 and p[2] > 0:
                    p[:2] *= taper
                p = c + p
                nn = n
                if R is not None:
                    p, nn = piv + R @ (p - piv), R @ n
                P.append((*p, *nn, u, v, bone, bone, 0., bi, bw, 0))
            for i in (0, 1, 2, 0, 2, 3):
                self.v.append(P[i])

    def body(self, skin, over=False):
        """Обычное тело со сгибами: развёртка 64×64 в углу атласа."""
        self.at.skin(skin)
        v, r = assets.body_mesh()
        v = v[:r["over"][0] + (r["over"][1] if over else 0)].copy()
        v[:, 6:8] *= 64 * self.at.k / self.at.n
        self.v += [tuple(q) for q in v]

    def done(self):
        return dict(v=np.array(self.v, "f4"), im=self.at.im[None], em=self.at.em[None])


# ==================================================================== Хозяин
BLK = [((24, 22, 25), 4), ((30, 28, 31), 4), ((37, 34, 38), 3), ((46, 42, 46), 1.6), ((18, 17, 19), 2)]
EYE = (255, 255, 255)
# кость: (родитель, шарнир)
LG = 5.                                                             # запас высоты ног
BOSS = [("pelvis", -1, (0, 0, 20.)), ("belly", 0, (0, 0, 21.)), ("chest", 1, (0, 0, 26.)), ("head", 2, (0, -3., 34.5)),
        ("armR", 2, (-7.4, 0, 33.)), ("foreR", 4, (-8.6, 0, 23.5)), ("handR", 5, (-8.6, 0, 11.)), ("armL", 2, (7.4, 0, 33.)), ("foreL", 7, (8.6, 0, 23.5)), ("handL", 8, (8.6, 0, 11.)),
        ("thighR", 0, (-3.6, 0, 20.)), ("shinR", 10, (-3.6, 0, 9.5)), ("footR", 11, (-3.6, 0, 2.6 - LG)), ("thighL", 0, (3.6, 0, 20.)), ("shinL", 13, (3.6, 0, 9.5)), ("footL", 14, (3.6, 0, 2.6 - LG))]
for _s, _h, _x in (("R", 6, -8.6), ("L", 9, 8.6)):                 # пальцы: 3 длинных и большой, по 2 сустава
    for _i, _y in enumerate((-1.75, 0., 1.75)):
        BOSS.append((f"f{_s}{_i}a", _h, (_x, _y, 9.6)))
        BOSS.append((f"f{_s}{_i}b", len(BOSS) - 1, (_x, _y, 6.4)))
    _o = 1 if _s == "R" else -1
    BOSS.append((f"t{_s}a", _h, (_x + _o * 2.0, -1.2, 11.)))
    BOSS.append((f"t{_s}b", len(BOSS) - 1, (_x + _o * 2.6, -1.4, 8.4)))
BI = {b[0]: i for i, b in enumerate(BOSS)}


def boss(kind=0):
    """Высокий чёрный демон с картинки: рога из кубов, горб, огромные предплечья, пальцы.
    kind: 0 — Хозяин, 1 — Бык (рога в стороны, плечи шире), 2 — Шип (гребень и шипы, четыре глаза), 3 — Обломок (один рог сломан, другой закручен)."""
    m = Model(7 + kind, 1024, 5)
    B = lambda lo, hi, b, **k: m.box(lo, hi, BLK, BI[b], res=k.pop("res", .8), **k)      # noqa: E731

    def face(f, c):
        e = np.zeros(c.shape[:2])
        if f == "f":
            c[:] *= .62
            h, w = c.shape[:2]                                       # 7 рядов, 8 колонок при res 1 → рисуем ×2
            for y0, y1, x0, x1 in (((6, 8, 2, 6), (6, 8, 10, 14)), ((6, 8, 1, 4), (7, 9, 3, 6), (6, 8, 12, 15), (7, 9, 10, 13)), ((4, 6, 3, 6), (4, 6, 10, 13), (8, 10, 1, 5), (8, 10, 11, 15)), ((5, 9, 2, 6), (7, 8, 10, 14)))[kind]:
                c[y0:y1, x0:x1], e[y0:y1, x0:x1] = EYE, 1.
        return c, e
    B((-4, -4.4, 34), (4, 3.6, 41.4), "head", res=2.0, paint=face)
    for s in (-1, 1):                                               # рога: три куба лесенкой, верхний отставлен назад
        q = lambda a, b: ((min(s * a[0], s * b[0]), a[1], a[2]), (max(s * a[0], s * b[0]), b[1], b[2]))      # noqa: E731
        horn = (((3.6, -2., 38.6), (6.8, .6, 41.0)), ((4.4, -2.4, 40.9), (7.2, .4, 43.5)), ((5.0, -1.4, 43.3), (7.4, 1.0, 46.6)))
        if kind == 1:
            horn = (((3.6, -2., 37.4), (8.0, 1., 40.4)), ((7.6, -2.6, 38.2), (11.4, .6, 41.0)), ((9.8, -3.2, 40.8), (12.2, -.4, 44.2)), ((10.6, -3.8, 44.0), (12.4, -1.6, 47.0)))
        elif kind == 2:
            horn = (((2.4, -1., 41.0), (4.2, 1.2, 44.0)), ((3.0, .4, 43.8), (4.6, 2.2, 46.2)))
        elif kind == 3:
            horn = (((3.6, -2., 38.6), (6.9, 1., 41.2)), ((4.4, -2., 41.), (6.6, .4, 42.4))) if s < 0 else (
                ((3.6, -2., 38.2), (7.4, 1.2, 41.4)), ((5.4, -1.2, 41.0), (8.8, 2.2, 45.0)), ((5.8, 1.4, 44.0), (9.0, 5.2, 47.6)), ((6.2, 4.6, 41.4), (8.6, 7.0, 46.2)), ((6.4, 3.4, 39.8), (8.2, 5.2, 42.2)))
        for a, b in horn:
            B(*q(a, b), "head")
    if kind == 2:                                                   # гребень на голове и спине, шипы на руках
        for y0, z0, z1 in ((-3.4, 41.2, 44.6), (-1., 41.2, 47.0), (1.4, 40., 45.4)):
            B((-.8, y0, z0), (.8, y0 + 1.8, z1), "head", res=1.)
        for i, (y0, z0) in enumerate(((5.6, 34.5), (6.6, 31.5), (6.6, 28.), (3., 24.8))):
            B((-1., y0, z0), (1., y0 + 4.4 - .5 * i, z0 + 1.8), "chest", R=rot("x", 34), res=1.)
        for s, S in ((-1, "R"), (1, "L")):
            for z0, w in ((22.4, 3.4), (18.8, 2.8), (15.2, 2.2)):
                B((s * 8.6 - .8, 2.6, z0), (s * 8.6 + .8, 2.6 + w, z0 + 1.7), "fore" + S, R=rot("x", 26), res=1.)
            for x in (6.8, 9.6):
                B((s * x - .9, -1.2, 34.6), (s * x + .9, .8, 38.6 - .4 * abs(x - 8)), "arm" + S, R=rot("y", s * 12), piv=(s * 7.4, 0, 33), res=1.)
    if kind == 1:                                                   # бычий загривок и наплечники
        B((-6.8, .8, 33.6), (6.8, 6.4, 38.0), "chest", R=rot("x", 12))
        for s, S in ((-1, "R"), (1, "L")):
            B((min(s * 5.2, s * 13.4), -4.3, 31.4), (max(s * 5.2, s * 13.4), 4.3, 37.0), "arm" + S, R=rot("y", s * 12), piv=(s * 7.4, 0, 33))
    if kind == 3:                                                   # каменные наросты
        for a, b, k in (((-7.6, 1.2, 33.), (-2.4, 6.8, 38.6), "chest"), ((-1.8, 3.8, 34.), (3.4, 8.2, 38.), "chest"), ((-13.0, -3.0, 32.), (-8.6, 2.6, 38.2), "armR"), ((5.2, -3.6, 18.6), (12.4, 3.6, 24.2), "foreL")):
            B(a, b, k)
    B((-3, -2.6, 31), (3, 3.2, 35), "chest")                        # шея
    B((-6.2, -3.4, 27.5), (6.2, 3.6, 34), "chest")                  # грудь
    B((-5.6, -4.3, 28.6), (-.15, -3., 32.6), "chest", res=1.)       # грудные плиты
    B((.15, -4.3, 28.6), (5.6, -3., 32.6), "chest", res=1.)
    B((-5.4, -2.9, 24.6), (5.4, 3.2, 27.9), "chest")                # рёбра
    B((-4.6, 1.6, 30.), (4.6, 6.2, 37.), "chest", R=rot("x", 16))   # горб
    B((-3.2, 4.4, 27.), (3.2, 7.4, 33.4), "chest", R=rot("x", 12))
    B((-5.9, .4, 33.), (5.9, 4.6, 36.2), "chest", R=rot("x", 10))
    for z, w in ((23., 3.5), (21.2, 3.3), (19.6, 3.6)):             # живот сегментами
        B((-w, -2.6, z - .1), (w, 2.4, z + 1.9), "belly" if z > 20 else "pelvis", res=1.)
    B((-4.4, -2.7, 17.6), (4.4, 2.7, 20.4), "pelvis")
    for s, S in ((-1, "R"), (1, "L")):
        x = lambda a, b: (min(s * a, s * b), max(s * a, s * b))     # noqa: E731
        X = x(5.6, 12.0)
        B((X[0], -3.5, 28.6), (X[1], 3.5, 35.6), "arm" + S, R=rot("y", s * 9), piv=(s * 7.4, 0, 33))         # плечо-куб
        X = x(6.4, 10.8)
        B((X[0], -2.2, 22.4), (X[1], 2.2, 29.4), "arm" + S)
        X = x(5.7, 11.5)
        B((X[0], -2.9, 11.4), (X[1], 2.9, 24.6), "fore" + S)        # огромное предплечье
        X = x(6.5, 10.5)
        B((X[0], -2.6, 9.0), (X[1], 2.6, 11.8), "hand" + S)
        for i, y in enumerate((-1.75, 0., 1.75)):
            X = x(7.7, 9.4)
            B((X[0], y - .8, 6.1), (X[1], y + .8, 9.9), f"f{S}{i}a", res=1.)
            B((X[0] + .12, y - .7, 2.9 + .5 * abs(i - 1)), (X[1] - .12, y + .7, 6.6), f"f{S}{i}b", res=1.)
        X = x(5.5, 7.2)
        B((X[0], -2.2, 8.2), (X[1], -.5, 11.4), f"t{S}a", res=1.)
        X = x(5.3, 6.8)
        B((X[0], -2.2, 5.4), (X[1], -.7, 8.6), f"t{S}b", res=1.)
        X = x(.7, 6.7)
        B((X[0], -3.2, 9.0), (X[1], 3.2, 20.4), "thigh" + S)
        X = x(1.3, 5.9)
        B((X[0], -2.4, 2.2 - LG), (X[1], 2.4, 9.9), "shin" + S)
        X = x(1.1, 6.1)
        B((X[0], -4.6, -LG), (X[1], 2.7, 3.2 - LG), "foot" + S)
    d = m.done()                                                    # слои: глаза открыты / прищур / погасли
    im, em = d["im"][0], d["em"][0]
    ims, ems = [im], [em]
    on = em > 128
    ys, xs = np.nonzero(on)
    y0, y1 = ys.min(), ys.max() + 1
    for lo, hi in ((.45, .9), (0., 0.)):
        a, e = im.copy(), em.copy()
        cut = on.copy()
        cut[int(y0 + (y1 - y0) * lo):int(y0 + (y1 - y0) * hi)] = False
        a[cut, :3], e[cut] = (9, 8, 10), 0
        ims.append(a), ems.append(e)
    return dict(v=d["v"], im=np.stack(ims), em=np.stack(ems))


# ================================================================ крестоносцы
STEEL = [((66, 67, 70), 3), ((78, 79, 82), 3), ((92, 92, 94), 1.6), ((55, 56, 59), 2)]
LITE = [((104, 104, 104), 3), ((118, 117, 116), 2), ((92, 92, 93), 2)]
BRIGHT = [((132, 134, 138), 3), ((148, 150, 154), 2), ((116, 118, 122), 2)]
DARK = [((44, 45, 48), 3), ((54, 55, 58), 3), ((36, 37, 40), 2)]
GOLD = [((198, 138, 22), 3), ((180, 122, 16), 2), ((214, 154, 34), 1)]
RED = [((150, 16, 24), 3), ((132, 12, 20), 3), ((168, 20, 30), 1)]
CAPE = [((112, 10, 20), 3), ((92, 7, 15), 3), ((74, 5, 11), 2)]
WHITE = [((226, 219, 212), 4), ((208, 200, 192), 3), ((190, 182, 174), 1.5)]
LEATH = [((54, 40, 34), 3), ((44, 32, 28), 3), ((62, 47, 40), 1)]
BUCK = [((118, 119, 122), 2), ((104, 105, 108), 2)]
RUST = [((70, 62, 56), 3), ((92, 74, 60), 1.6), ((56, 54, 54), 3), ((112, 82, 58), .7)]
IRON = [((120, 120, 122), 2), ((104, 104, 106), 2)]
CW, CD, CH_ = 3.2, .5, 5.75                                         # полоса плаща: ширина, расширение книзу, длина звена
CAPE0, FLAP0 = 7, 19                                                # кости плаща 3×4 и фартука 1×2
TQ = 6.6 / 15                                                       # пиксель накидки: 15 столбцов


def cross(u, v):
    """Крест с накидки: u −7…7 от середины, v — ряд сверху (0…20)."""
    u = abs(u)
    return (u <= 1 and 2 <= v <= 18) or (u <= 3 and v in (2, 3, 17, 18)) or (u <= 6 and 6 <= v <= 8) or (5 <= u <= 6 and 4 <= v <= 10)


def skin_face(tone, hair, beard=None, stache=None, eye=(60, 80, 96), brow=None, scar=False, bald=False):
    """Лицо без шлема: 64×64, остальное — тёмный поддоспешник."""
    a = np.zeros((64, 64, 4), np.uint8)
    a[..., 3] = 0

    def r(x, y, w, h, c, j=5):
        g = np.random.default_rng(x * 71 + y).integers(-j, j + 1, (h, w, 1))
        a[y:y + h, x:x + w, :3] = np.clip(np.array(c) + g, 0, 255)
        a[y:y + h, x:x + w, 3] = 255
    r(0, 0, 32, 16, tone)
    r(8, 0, 8, 8, tone if bald else hair)
    r(24, 8, 8, 6, hair), r(0, 8, 8, 4, hair), r(16, 8, 8, 4, hair)
    r(8, 8, 8, 1 if not bald else 0, hair) if not bald else None
    b = brow or tuple(int(q * .8) for q in hair)
    for x in (9, 13):
        r(x, 11, 2, 1, b, 2)
        a[12, x, :3], a[12, x + 1, :3] = ((236, 234, 230), eye) if x == 9 else (eye, (236, 234, 230))
    d = tuple(int(q * .86) for q in tone)
    r(11, 13, 2, 1, d, 2)
    if beard:
        r(8, 14, 8, 2, beard), r(8, 13, 1, 1, beard), r(15, 13, 1, 1, beard), r(4, 13, 4, 3, beard), r(16, 13, 4, 3, beard), r(16, 0, 8, 3, beard)
        r(10, 14, 4, 1, tuple(int(q * .7) for q in tone), 2)
    if stache:
        r(9, 14, 6, 1, stache), r(8, 13, 1, 1, stache), r(15, 13, 1, 1, stache), r(8, 14, 1, 1, stache), r(15, 14, 1, 1, stache)
    if scar:
        for x, y in ((14, 10), (14, 12), (13, 13), (13, 14)):
            a[y, x, :3] = (196, 120, 108)
    for x, y in ((16, 16), (40, 16), (32, 48), (0, 16), (16, 48)):   # поддоспешник
        r(x, y, 24 if x == 16 and y == 16 else 16, 16, (46, 46, 50), 7)
    return a


LOOK = dict(master=dict(tone=(206, 164, 140), hair=(176, 174, 172), beard=(196, 194, 190), eye=(70, 104, 130)),
            cook=dict(tone=(214, 160, 130), hair=(98, 62, 38), stache=(112, 70, 42), bald=True, eye=(70, 50, 36)),
            teach=dict(tone=(222, 180, 154), hair=(92, 62, 40), eye=(74, 110, 84)),
            mute=dict(tone=(188, 146, 122), hair=(38, 34, 34), beard=(58, 52, 50), eye=(120, 130, 136), scar=True))                       # лица крестоносцев


def crusader(kind):
    """kind: master (Магистр), cook (Повар), teach (Учитель), mute (Молчун); с «_face» — без шлема."""
    kind, _, bare = kind.partition("_")
    face = LOOK[kind]
    m = Model(dict(master=11, cook=12, teach=13, mute=14)[kind], 1024, 4)
    m.body(skin_face(**face))
    st = dict(master=STEEL, cook=STEEL, teach=BRIGHT, mute=RUST)[kind]
    trim = IRON if kind == "mute" else GOLD
    wide = .7 if kind == "cook" else 0.
    cape = dict(master=CAPE, cook=None, teach=WHITE, mute=CAPE)[kind]

    def box(lo, hi, mat, bone, **k):
        m.box(lo, hi, mat, bone, **k)
    if not bare:                                                    # ---- шлем
        g = .55

        def helm(f, c):
            if f == "f":                                            # прорезь глаз: ряд 4
                h, w = c.shape[:2]
                y = int(round(h * .5))
                c[y:y + 1, 1:w - 1] = (6, 6, 7)
            return c
        box((-4 - g, -4 - g, 24 - .35), (4 + g, 4 + g, 32 + g), st, HEAD, paint=helm)
        z1 = 24 - .35 + (8.9 * (1 - .5) + .05)                      # верх прорези
        e = 4 + g
        box((-.75, -e - .38, 23.5), (.75, -e + .1, 32 + g + .22), trim, HEAD)                                # крест: стойка
        box((-.75, -e, 32 + g - .05), (.75, e * .4, 32 + g + .22), trim, HEAD)
        box((-e - .22, -e - .24, z1 - .05), (e + .22, e * .35, z1 + .95), trim, HEAD, skip="b")              # перекладина обручем
        for s in (-1, 1):
            a, b = sorted((s * (e + .2), s * (e - 1.0)))
            box((a, -e - .24, z1 - 1.05), (b, -e + .6, z1), trim, HEAD)
        if kind == "teach":                                         # невысокий гребень
            box((-.5, -2.4, 32.7), (.5, 4.2, 34.2), WHITE, HEAD)
    # ---- туловище
    CH = lambda lo, hi, mat, **k: box(lo, hi, mat, CHEST, **k)       # noqa: E731
    CH((-4.3, -2.35, 18.2), (4.3, 2.35, 24.05), DARK)
    box((-4.25, -2.3, 12.2), (4.25, 2.3, 18.6), DARK, HIPS)
    dirty = .72 if kind == "mute" else 1.

    def tab(v0):
        def f_(f, c):
            if f != "f":
                return c * dirty
            h, w = c.shape[:2]
            q = m.noise(h // 2 + 1, w // 2 + 1, WHITE).repeat(2, 0).repeat(2, 1)[:h, :w]
            rd = m.noise(h // 2 + 1, w // 2 + 1, RED).repeat(2, 0).repeat(2, 1)[:h, :w]
            for i in range(h):
                for j in range(w):
                    if cross(j - w // 2, v0 + i):
                        q[i, j] = rd[i, j]
            return q * dirty
        return f_
    CH((-3.3, -2.75, 18.3), (3.3, -2.2, 18.3 + 12 * TQ), WHITE, res=1 / TQ, paint=tab(0), skip="b")
    box((-3.3, -2.72, 18.32 - 9 * TQ), (3.3, -2.2, 18.32), WHITE, HIPS, res=1 / TQ, paint=tab(12), skip="b")
    CH((-3.3, 2.2, 18.3), (3.3, 2.6, 23.5), WHITE, paint=lambda f, c: c * dirty)
    CH((-2.4, -2.5, 23.3), (2.4, 2.4, 24.4), DARK)                  # ворот
    box((-4.5, -2.95, 12.9), (4.5, 2.6, 14.6), LEATH, HIPS)         # ремень
    box((-1.05, -3.2, 12.8), (1.05, -2.8, 14.8), BUCK, HIPS, res=2, paint=lambda f, c: (np.where(np.pad(np.ones((c.shape[0] - 2, c.shape[1] - 2)), 1)[..., None] > 0, (52, 40, 34), c) if f == "f" else c))
    for s in (-1, 1):                                               # подсумки
        a, b = sorted((s * 2.3, s * 4.75))
        box((a, -4.0, 11.6), (b, -2.6, 14.9), LEATH, HIPS)
        box((a - .1, -4.15, 13.4), (b + .1, -2.6, 15.05), LEATH, HIPS)
        c = s * 3.5
        box((c - .45, -4.4, 12.8), (c + .45, -4.05, 13.8), BUCK, HIPS)
    # ---- фартук спереди: две кости, края рваные
    rag = lambda k: m.rng.uniform(0, .9) if k else 0.                # noqa: E731
    for i, (z1, z0) in enumerate(((13.0, 9.0), (9.05, 5.0))):
        b = FLAP0 + i
        for x0, x1, mat in ((-3.0, -2.25, RED), (-2.25, -.75, WHITE), (-.75, .75, WHITE), (.75, 2.25, WHITE), (2.25, 3.0, RED)):
            z = z0 + (1.0 if abs(x0 + x1) < .1 and i else 0) + rag(i)
            box((x0, -3.02 + .02 * abs(x0 + x1), z), (x1, -2.72, z1), mat, b, res=1.2, paint=lambda f, c: c * dirty)
    # ---- руки
    for s, arm, bi in ((-1, ARM_R, 0), (1, ARM_L, 1)):
        x = lambda a, b: sorted((s * a, s * b))                      # noqa: E731
        UP, LOW = dict(bend=(bi, 0.)), dict(bend=(bi, 1.))

        def pl(x0, x1, y, z0, z1, mat, **k):
            a, b = x(x0, x1)
            box((a, -y, z0), (b, y, z1), mat, arm, **k)
        pl(3.7, 8.35 + wide, 2.4, 18.4, 24.1, DARK, **UP)
        pl(3.9, 8.9 + wide, 2.95 + wide * .5, 21.9, 24.75, st, R=rot("y", s * 10), piv=(s * 6, 0, 24), **UP)         # наплечник ступенями
        pl(4.6, 9.3 + wide, 3.15 + wide * .5, 20.7, 22.5, st, R=rot("y", s * 10), piv=(s * 6, 0, 24), **UP)
        pl(5.6, 8.95 + wide, 2.8 + wide * .4, 19.0, 21.0, st, R=rot("y", s * 7), piv=(s * 6, 0, 24), **UP)
        if kind != "cook":
            pl(3.6, 7.6, 3.25, 24.0, 25.35, cape, R=rot("y", s * 10), piv=(s * 6, 0, 24), **UP)  # край плаща на плече
            pl(4.2, 7.4, 3.22, 22.3, 22.95, RED, R=rot("y", s * 10), piv=(s * 6, 0, 24), skip="td", **UP)
        pl(3.75, 8.5, 2.5, 18.1, 18.9, trim, **UP)                   # золотой обруч
        if kind == "cook":                                          # рукава закатаны: голые предплечья
            skin = [((208, 154, 124), 3), ((198, 146, 116), 2)]
            pl(3.9, 8.1, 2.1, 14.4, 17.7, skin, **LOW)
            pl(3.7, 8.3, 2.35, 17.0, 18.2, WHITE, **LOW)
        else:
            pl(3.75, 8.3, 2.3, 12.4, 17.6, DARK, **LOW)
            pl(3.5, 8.6, 2.65, 15.6, 17.5, st, **LOW)
        pl(3.45, 8.65, 2.7, 11.7, 14.6, LITE if kind != "mute" else RUST, **LOW)
    # ---- ноги
    for s, leg, bi in ((-1, LEG_R, 2), (1, LEG_L, 3)):
        x = lambda a, b: sorted((s * a, s * b))                      # noqa: E731
        UP, LOW = dict(bend=(bi, 0.)), dict(bend=(bi, 1.))
        g = .10 if s > 0 else .06                                    # ноги не спорят за одну плоскость

        def pl(x0, x1, y0, y1, z0, z1, mat, **k):
            a, b = x(x0, x1)
            box((a, y0, z0), (b, y1, z1), mat, leg, **k)
        pl(g, 4.3, -2.3, 2.3, 6.2, 11.8, DARK, **UP)
        pl(g + .1, 4.75, -2.6, 2.6, 9.6, 12.4, st, **UP)             # набедренники
        pl(g + .1, 4.6, -2.5, 2.5, 7.6, 9.9, st, **UP)
        pl(g, 4.5, -2.45, 2.45, 5.6, 6.7, RED if kind != "mute" else RUST, **UP)
        pl(g, 4.3, -2.3, 2.3, .4, 5.9, DARK, **LOW)
        pl(g, 4.55, -2.55, 2.5, 4.7, 5.6, LITE, **LOW)
        pl(.8, 3.3, -2.8, -2.2, 2.5, 4.6, BUCK if kind != "mute" else RUST, **LOW)
        pl(g, 4.4, -3.7, 2.45, 0., 2.1, st, **LOW)                   # сапог с носком
        pl(g, 4.45, -3.75, 2.5, 0., .9, DARK, **LOW)
    # ---- плащ: 3 полосы × 4 звена
    if cape:
        CH((-5.2, .6, 23.7), (5.2, 3.5, 25.25), cape)                # накидка на плечах
        CH((-4.2, 1.2, 24.6), (4.2, 3.2, 25.9), cape)
        for s in (-1, 1):
            a, b = sorted((s * 2.6, s * 4.1))
            CH((a, -2.95, 22.9), (b, -2.2, 24.4), trim)              # застёжка
            a, b = sorted((s * 3.0, s * 4.5))
            CH((a, -2.6, 23.6), (b, 3.0, 24.95), cape)
        for i in range(3):
            for j in range(4):
                w = CW + CD * j
                xc = (i - 1) * w
                z1 = 24.6 - CH_ * j
                z0 = z1 - CH_ - .15 + (m.rng.uniform(0, 1.6) if j == 3 else 0) + (m.rng.uniform(0, 2.4) if j == 3 and kind == "mute" else 0)
                box((xc - w / 2 - .06, 2.9 + .06 * (i == 1), z0), (xc + w / 2 + .06, 3.35 + .06 * (i == 1), z1), cape, CAPE0 + i * 4 + j, res=.8)
    d = m.done()
    return d


LET = dict(F=["1111", "1000", "1110", "1000", "1000"], B=["1110", "1001", "1110", "1001", "1110"], I=["111", "010", "010", "010", "111"])


def vest():
    """Бронежилет ФБР поверх скина: плиты, лямки, подсумки, жёлтые буквы на спине и груди."""
    m = Model(21, 512, 5)
    NAVY = [((22, 26, 38), 3), ((27, 32, 46), 3), ((18, 21, 31), 2)]
    POCK = [((30, 35, 48), 3), ((25, 29, 41), 2)]

    def text(x0, y0):
        def f_(f, c):
            if f not in "fb":
                return c
            x = x0
            for ch in "FBI":
                for r, row in enumerate(LET[ch]):
                    for q, b in enumerate(row):
                        if b == "1" and y0 + r < c.shape[0] and x + q < c.shape[1]:
                            c[y0 + r, x + q] = (232, 190, 50)
                x += len(LET[ch][0]) + 1
            return c
        return f_
    for lo, hi, b in (((-4.42, -2.42, 17.9), (4.42, 2.42, 22.4), CHEST), ((-4.40, -2.40, 13.2), (4.40, 2.40, 18.2), HIPS)):
        m.box(lo, hi, NAVY, b)
    m.box((-3.4, -2.95, 18.2), (3.4, -2.3, 23.3), NAVY, CHEST)
    m.box((-3.9, 2.3, 17.2), (3.9, 2.95, 23.4), NAVY, CHEST, res=2., paint=text(1, 3), skip="f")
    for s in (-1, 1):
        a, b = sorted((s * 1.9, s * 3.4))
        m.box((a, -2.9, 22.9), (b, 2.9, 24.42), POCK, CHEST)
    m.box((-3.2, -3.25, 20.6), (.1, -2.9, 22.6), POCK, CHEST, res=4., paint=lambda f, c: (text(0, 2)(f, c) if f == "f" else c))
    for x in (-3.5, -1.15, 1.2):
        m.box((x, -3.3, 14.0), (x + 2.2, -2.3, 16.8), POCK, HIPS)
        m.box((x - .06, -3.42, 15.9), (x + 2.26, -2.3, 17.0), NAVY, HIPS)
    m.box((2.0, -3.35, 19.0), (3.2, -2.9, 21.6), [((20, 20, 22), 1), ((30, 30, 33), 1)], CHEST)      # рация
    m.box((2.9, -3.2, 21.5), (3.1, -3.0, 24.2), [((16, 16, 18), 1)], CHEST)
    return m.done()


# ===================================================================== скины
def std(skins):
    """Обычные персонажи: общий меш, слой = скин. skins: имя → (512×512×4, свечение)."""
    v, r = assets.body_mesh()
    v = v[:r["over"][0] + r["over"][1]]
    return dict(v=v, im=np.stack([s[0] for s in skins.values()]), em=np.stack([s[1] for s in skins.values()]), idx={k: i for i, k in enumerate(skins)})


# скины из интернета (skins/web, источники — в skins/web/README.md): имя → (строки глаз, столбцы левого глаза); правый симметричен
WEB = dict(girl=((13, 14), (9, 10)), husband=((13, 14), (9, 10)), cop=((12,), (9, 10)), anchor=((13, 14), (9, 10)), guard=((13,), (9, 10)), agent1=((12,), (9, 10)), agent2=((11, 12), (9, 10)), agent3=((12,), (9, 10)),
           agent4=((12,), (9, 10)), man1=((13, 14), (9, 10)), man2=((13, 14), (9, 10)), man3=((13, 14), (9, 10)), man4=((12, 13), (9, 10)), man5=((11, 12), (9, 10)), man6=((13, 14), (9, 10)), man7=((13, 14), (9, 10)), man8=((12, 13), (9, 10)),
           cop2=((12, 13), (9, 10)), cop3=((12, 13), (9, 10)), cop4=((12,), (9, 10)), cop5=((12,), (9, 10)), cop6=((12,), (9, 10)), cop7=((12,), (9, 10)), cop8=((12,), (9, 10)), cop9=((12,), (9, 10)), cop10=((12,), (9, 10)),
           cop11=((12, 13), (9, 10)), cop12=((12, 13), (9, 10)), cop13=((12, 13), (9, 10)),
           director=((11,), (10,)), kid1=((12, 13), (9, 10)), kid2=((12, 13), (9, 10)), kid3=((11, 12), (9, 10)), kid4=((12, 13), (9, 10)),
           kid5=((12, 13), (10,)), kid6=((13, 14), (9, 10)), kid7=((11, 12), (9, 10)), kid8=((13, 14), (9, 10)))
COPS = ["cop", *(f"cop{i}" for i in range(2, 14))]                  # тринадцать разных полицейских
SLIM = set()                                                        # у кого тонкие руки (модель Алекс)


def web_skins():
    """Скин, он же с закрытыми глазами и он же искажённый (белые глаза, бледнее)."""
    U, out = gear.UP, {}
    for n, (rows, cols) in WEB.items():
        q = np.array(Image.open(os.path.join(HERE, "skins", "web", n + ".png")).convert("RGBA"))
        if q[20, 54, 3] < 128 or q[24, 55, 3] < 128:
            SLIM.add(n)
        eye = [(r, c) for r in rows for c in (*cols, *(23 - c for c in cols))]
        hat = q[8:16, 40:48].copy()
        base, lid = q.copy(), q.copy()
        near = [q[r, c, :3] for r, c in ((rows[-1] + 1, 11), (rows[-1] + 1, 12))]
        skin = np.mean(near, 0)
        for r, c in eye:
            lid[r, c, :3] = skin * (.80 if r == rows[-1] else .92)
            lid[r, c + 32, 3] = 0 if hat[r - 8, c - 8, 3] else q[r, c + 32, 3]
        evil = q.copy()
        for x in (8, 40):
            evil[8:16, x:x + 8, :3] = (evil[8:16, x:x + 8, :3] * np.array([.70, .74, .80])).astype(np.uint8)
        for r, c in eye:
            evil[r, c, :3], evil[r, c + 32, 3] = 255, 0
        for k, a in (("", base), ("_blink", lid), ("_evil", evil), *([("_blood", blood.stain(base, len(out)))] if n in COPS else [])):
            b = gear._up(bleed(a))
            b = wide(b) if n in SLIM else b
            e = np.zeros(b.shape[:2], np.uint8)
            if k == "_evil":
                for r, c in eye:
                    e[r * U:(r + 1) * U, c * U:(c + 1) * U] = 255
            out[n + k] = (b, e)
    return out


def wide(a):
    """Увеличенная развёртка тонких рук (3 px) → на 4 px. На тонкой модели лишний пиксель сжимается обратно: рисунок точь-в-точь."""
    U = gear.UP
    a = a.copy()
    ix = ((np.arange(4 * U) + .5) * .75).astype(int)
    for x, y in ((40, 16), (40, 32), (32, 48), (48, 48)):
        s = a[y * U:(y + 16) * U, x * U:(x + 16) * U].copy()
        d = np.zeros_like(s)
        q = lambda r0, r1, c, thin: s[r0 * U:r1 * U, c * U:(c + (3 if thin else 4)) * U][:, ix if thin else slice(None)]      # noqa: E731,B023
        d[:4 * U, 4 * U:8 * U], d[:4 * U, 8 * U:12 * U] = q(0, 4, 4, 1), q(0, 4, 7, 1)
        for k, (c, t) in enumerate(((0, 0), (4, 1), (7, 0), (11, 1))):
            d[4 * U:, k * 4 * U:(k + 1) * 4 * U] = q(4, 16, c, t)
        a[y * U:(y + 16) * U, x * U:(x + 16) * U] = d
    return a


def slim(v):
    """Тот же меш с руками в 3 пикселя."""
    v = v.copy()
    for b, s in ((ARM_R, -1), (ARM_L, 1)):
        m = v[:, 8] == b
        v[m, 0] = s * (4 + (np.abs(v[m, 0]) - 4) * .75)
    return v


def film_skins():
    out = {}
    U = gear.UP
    z = lambda a: np.zeros(a.shape[:2], np.uint8)                    # noqa: E731
    d = np.array(Image.open(os.path.join(HERE, "..", "army-short", "skins", "1dex1.png")).convert("RGBA"))
    up = lambda a: gear._up(bleed(a))                                # noqa: E731
    out["dex"] = (up(d), z(up(d)))
    s = up(blood.stain(d, 4, .7))
    out["dex_blood"] = (s, z(s))
    a = d.copy()
    for x0 in (1, 5):
        a[13, 8 + x0:8 + x0 + 2, :3], a[14, 8 + x0:8 + x0 + 2, :3] = (0xca, 0x93, 0x78), (0x9a, 0x6c, 0x58)
    out["dex_blink"] = (up(a), z(up(a)))
    j = np.array(Image.open(os.path.join(HERE, "skins", "jony.png")).convert("RGBA"))
    for n, mode in (("jony", 0), ("jony_blink", 1), ("jony_evil", 2), ("jony_half", 3)):
        a = up(j)
        e = z(a)
        for c, on in ((2, mode in (2, 3)), (5, mode == 2)):          # глаза видны в просветах чёлки
            y, x = (8 + 3) * U, (8 + c) * U
            if on:
                a[y + 5:y + 13, x - 1:x + 9, :3], e[y + 5:y + 13, x - 1:x + 9] = 255, 255
            elif mode != 1:
                a[y + 5:y + 8, x - 1:x + 9, :3] = 44                 # светлая чёрточка, как на картинке
                a[y + 9:y + 13, x + 1:x + 7, :3] = 14
        out[n] = (a, e)
    for n, f in (("shade", "06_prizrak"),):
        q = np.array(Image.open(os.path.join(HERE, "..", "minecraft-film", "skins", f + ".png")).convert("RGBA"))
        a = up(q)
        out[n] = (a, z(a))
        b, e = q.copy(), np.zeros(q.shape[:2], np.uint8)            # глаза закрыты / горят (после титров)
        for x0 in (8, 40):
            m = (q[8:16, x0:x0 + 8, :3].max(-1) > 90) & (q[8:16, x0:x0 + 8, 3] > 0)
            b[8:16, x0:x0 + 8, :3][m] = 9
            e[8:16, x0:x0 + 8][m] = 255
        out[n + "_shut"] = (up(b), z(a))
        out[n + "_lit"] = (a, np.kron(e, np.ones((a.shape[0] // 64, a.shape[1] // 64), np.uint8)))
    out.update(web_skins())
    for n, f in clothes.WEAR.items():                               # крестоносцы дома, до сбора
        a = skin_face(**LOOK[n.split("_")[0]])
        f(a)
        b = a.copy()
        for c in (9, 13):
            b[12, c:c + 2, :3] = (a[11, 8, :3] * .84).astype(np.uint8)
        out[n], out[n + "_blink"] = (up(a), z(up(a))), (up(b), z(up(b)))
    return out


# ==================================================================== оружие
def item(rows, pal, px, grip, *, depth=None, seed=3, glow=()):
    """Предмет из пикселей: строки сверху вниз = вдоль предмета (y, остриё сверху), столбцы = поперёк (z).
    depth: символ → толщина в пикселях. grip — (столбец, строка снизу) кулака."""
    rng = np.random.default_rng(seed)
    n, w = len(rows), max(map(len, rows))
    rows = [r.ljust(w, ".") for r in rows]
    dp = lambda r, c: 0. if not (0 <= r < n and 0 <= c < w) or rows[r][c] in ". " else (depth or {}).get(rows[r][c], 1.)      # noqa: E731
    im = np.zeros((n, w, 4), np.uint8)
    out = []
    for r in range(n):
        for c in range(w):
            t = dp(r, c)
            if not t:
                continue
            col = np.array(pal[rows[r][c]], float) * (1 if rows[r][c] in glow else rng.uniform(.9, 1.08))
            im[r, c] = (*np.clip(col, 0, 255).astype(int), 255)
            uv = ((c + .5) / w, (r + .5) / n)
            y0, z0 = (n - 1 - r) - grip[1], c - grip[0]
            P = lambda x, y, z: (x * px, y * px, z * px)             # noqa: E731,B023

            def quad(p, nr):
                for i in (0, 1, 2, 0, 2, 3):
                    out.append((*p[i], *nr, *uv))                    # noqa: B023
            for s in (1, -1):
                x = s * t / 2
                quad([P(x, y0, z0), P(x, y0 + 1, z0), P(x, y0 + 1, z0 + 1), P(x, y0, z0 + 1)], (s, 0, 0))
            for dr, dc, a, b, nr in ((-1, 0, (1, 0), (1, 1), (0, 1, 0)), (1, 0, (0, 0), (0, 1), (0, -1, 0)), (0, 1, (0, 1), (1, 1), (0, 0, 1)), (0, -1, (0, 0), (1, 0), (0, 0, -1))):
                q = dp(r + dr, c + dc)
                if q >= t:
                    continue
                A, B = (y0 + a[0], z0 + a[1]), (y0 + b[0], z0 + b[1])
                for x0, x1 in ([(-t / 2, t / 2)] if q == 0 else [(-t / 2, -q / 2), (q / 2, t / 2)]):
                    quad([P(x0, *A), P(x0, *B), P(x1, *B), P(x1, *A)], nr)
    return np.array(out, "f4"), im


PAL = dict(S=(176, 180, 186), s=(140, 144, 150), d=(84, 88, 96), W=(224, 228, 234), w=(92, 62, 40), v=(70, 46, 30), g=(206, 146, 28), G=(236, 184, 60), r=(158, 18, 28), k=(34, 34, 38), K=(52, 53, 58),
           b=(118, 122, 130), c=(120, 220, 226), C=(180, 244, 246), t=(48, 150, 160), P=(240, 200, 252), p=(206, 130, 226), m=(150, 70, 190), n=(94, 40, 130), e=(230, 255, 255))


def items():
    """имя → (вершины, картинка, (блеск зачарования, свечение, порог яркости), длина клинка)."""
    axe = [".........gg.........", "........gGGg........", "...SS...gGGg...SS...", "..SWWs..gGGg..sWWS..", ".SWWsss.gwwg.sssWWS.", "SWWsssssgwwgsssssWWS", "SWsssrrssggssrrsssWS",
           "SWssrrrrrggrrrrrssWS", "SWsssrrssggssrrsssWS", "SWWsssssgwwgsssssWWS", ".SWWsss.gwwg.sssWWS.", "..SWWs...ww...sWWS..", "...SS....ww....SS...", ".........vv........."] + [".........ww.........", ".........wv........."] * 9 + ["........gggg........", ".........gg........."]
    sword = [".......W.......", "......SWs......", "......SWs......"] + ["......SWs......", "......Sbs......"] * 11 + ["......Sbs......", ".g...gGGGg...g.", ".gggggGrGggggg.", ".gGGGGrrrGGGGg.", ".gggggGrGggggg.", ".g...gGGGg...g.", "......wv.......".replace("wv.", "wwv"), "......vww......", "......wwv......", "......vww......", "......ggg......", ".....gGrGg.....", "......ggg......"]
    mace = ["....bb....", "...bSSb...", ".bbSWSsbb.", ".bSSWSssb.", "bbSrrrrsbb", "bSSWrrsssb", "bbSrrrrsbb", ".bSSWSssb.", ".bbSWSsbb.", "...bssb...", "....gg....", "....ww....", "....vw....", "....ww....", "....vw....", "....ww....", "....vw....", "....ww....", "....vw....", "....gg...."]
    rev = ["..SKKs......", "...SKs......", "...SKs......", "...Sbs......", "...Sbs......", "...Sbs......", "...Kbs......", "..KSbSK.....", "..KkbkK.....", "..KSbSK.....", "..KkrkKg....", "..KSbSK.g...", "...KKKk.g...", "...KKwwwg...", "....kwwwww..", ".....wvwrww.", "......wvwwww", ".......wvww."]
    blade = [".......C.......", "......cCt......"] + ["......cCt......", "......Cct......"] * 9
    pearl = [".....Pp..", "....PPpm."] + ["...pPpmn.", "...PPpmn."] * 10 + [".n.pPpmn.n", ".mppPpmmmn", "..nmpmmn..", "....vw....", "....wv....", "....vw....", "...nmmn...", "....mn...."]
    del blade
    sh = ["bbbbbbbbbbbbb", "bWWWWrrrWWWWb", "bWWWWrrrWWWWb", "bWWWWrrrWWWWb", "brrrrrrrrrrrb", "brrrrrGrrrrrb", "brrrrrrrrrrrb", "bWWWWrrrWWWWb", "bWWWWrrrWWWWb", "bWWWWrrrWWWWb", "bWWWWrrrWWWWb",
          ".bWWWrrrWWWb.", ".bWWWrrrWWWb.", "..bWWrrrWWb..", "...bWrrrWb...", "....brrrb....", ".....bbb....."]
    out = {}

    def add(n, rows, px, grip, gl=(0., 0., 1.), ln=1., **k):
        v, im = item(rows, PAL, px, grip, **k)
        out[n] = (v, im, gl, ln)
    add("crossaxe", axe, .052, (10., 7.), depth=dict(g=2.2, G=2.6, w=1.7, v=1.7, r=1.9, s=1.3, S=.7, W=1.), ln=1.35)
    add("crosssword", sword, .040, (7.5, 4.), depth=dict(g=2., G=2.6, r=3., w=1.6, v=1.6, b=1.5, W=1.4, S=.8, s=.8), ln=1.2)
    add("mace", mace, .046, (5., 5.5), depth=dict(b=2.6, S=3.6, W=4.2, s=3.6, r=4.8, g=2.4, w=1.6, v=1.6), ln=.8)
    add("revolver", rev, .021, (8.2, 1.6), depth=dict(K=2.8, k=3.4, S=2., b=3.6, s=2., w=2.4, v=2.4, r=3.0, g=1.), ln=.33)
    add("jonysword", pearl, .042, (5., 3.), (1.0, 0., 1.), depth=dict(P=1.2, p=1., m=1.2, n=1.4, w=1.4, v=1.4), ln=1.05)
    P2 = dict(k=(20, 21, 24), K=(38, 40, 45), g=(120, 200, 255), G=(170, 225, 255), r=(230, 60, 60), w=(108, 74, 46), v=(84, 56, 34), W=(236, 240, 248), f=(196, 158, 96), F=(214, 178, 114), o=(168, 130, 74), p=(236, 230, 214), R=(176, 34, 40), s=(150, 154, 160), y=(255, 236, 190), d=(70, 74, 80), c=(24, 26, 32))
    phone = ["kkkkk", "kGgGk", "kgGgk", "kGgGk", "kgGgk", "kGrGk", "kgGgk", "kkKkk"]
    lamp = [".yyy.", "kKKKk", "kKKKk", ".kKk.", ".kKk.", ".kKk.", ".kKk.", ".kKk.", ".kkk."]
    cross = ["...w...", "...v...", "...w...", "wvwwwvw", "...v...", "...w...", "...w...", "...v...", "...w...", "...w..."]
    fold = ["fffFFff.....", "fFfFffFo....", "fFFfFFfFfFfF", "FfFfFfFFfFFf", "fFfRRRRRRfFF", "FFfRppppRfFf", "fFFRppppRFfF", "FfFRRRRRRfFf", "fFfFFfFfFFfF", "FfFfFFfFfFfF", "fFFfFfFFfFfF", "oooooooooooo"]
    tube = ["kkkk...", "kKKk...", ".kKk...", "..Kk...", "..Kk...", "..Kk...", "..Kk...", ".kKk...", "kKKk...", "kkkk..."]

    def add2(n, rows, px, grip, gl=(0., 0., 1.), **k):
        v, im = item(rows, P2, px, grip, **k)
        out[n] = (v, im, gl, .2)
    add2("phone", phone, .044, (2.5, 1.6), (0., 0., 1.), depth=dict(k=1.1, K=1.1, g=.9, G=.9, r=.9))
    add2("phone_on", phone, .044, (2.5, 1.6), (0., 1.4, .30), depth=dict(k=1.1, K=1.1, g=.9, G=.9, r=.9))
    add2("lamp", lamp, .044, (2.5, 2.6), (0., 5., .75), depth=dict(y=2.6, k=3., K=3.4))
    add2("cross", cross, .036, (3.5, 1.2), depth=dict(w=1.5, v=1.5))
    add2("folder", fold, .042, (6., 1.2), depth=dict(f=1.3, F=1.3, o=1.3, R=1.4, p=1.4))
    add2("handset", tube, .036, (2.6, 5.), depth=dict(k=2.4, K=2.4))
    ck = np.array(Image.open(os.path.join(HERE, "..", "minecraft-film", "minecraft_assets", "12_items_all", "cookie.png")).convert("RGBA"))[:16, :16]
    out["cookie"] = (*gear.item_mesh(ck, (8, 5), .032), (0., 0., 1.), .2)
    ws = np.array(Image.open(os.path.join(HERE, "..", "minecraft-film", "minecraft_assets", "12_items_all", "wooden_sword.png")).convert("RGBA"))[:16, :16]
    out["woodsword"] = (*gear.item_mesh(ws, (3.2, 3.2), .046), (0., 0., 1.), .7)
    for n, (v, im) in food.items().items():
        out[n] = (v, im, (0., 0., 0.), .2)
    hf = ck.copy()
    jag = [8, 7, 8, 9, 8, 7, 7, 8, 9, 9, 8, 7, 8, 8, 9, 8]
    for i in range(16):
        hf[i, jag[i]:, 3] = 0
    out["halfcookie"] = (*gear.item_mesh(hf, (4, 6), .032), (0., 0., 1.), .2)
    pal = dict(PAL, b=(70, 66, 64), W=(196, 188, 174), r=(128, 24, 30))        # побитый щит Молчуна
    v, im = item(sh, pal, .052, (6.5, 9.), depth=dict(b=1.9, r=1.5, W=1., G=3.2), seed=9)
    out["shield"] = (v, im, (0., 0., 1.), .5)
    out.update(guns.guns(item))
    out.update(extra())
    return out


def extra():
    """Предметы для съёмки крупно: телефон со звонком (целый, треснул, погас), решётка вентиляции, пластинка, ноты."""
    P = dict(k=(20, 21, 24), K=(44, 46, 52), g=(38, 86, 120), G=(52, 112, 150), W=(235, 245, 255), a=(150, 205, 240), r=(255, 60, 52), R=(255, 205, 200), c=(225, 235, 245), d=(12, 15, 20), D=(18, 22, 30), x=(70, 76, 86),
             s=(142, 147, 152), S=(172, 177, 182), t=(108, 113, 119), T=(84, 88, 94), v=(16, 16, 19), V=(30, 30, 35), u=(44, 44, 50), m=(196, 44, 40), M=(232, 180, 60), n=(255, 255, 255))
    H, L = 24, 15
    q = np.full((H, L), "k")
    q[1:-1, 1:-1] = "g"
    q[1:12:2, 1:-1] = "G"
    f3 = ("010110010010111", "010110010010111", "110001010100111")     # 1 1 2
    for i, z in enumerate(f3):
        for j, ch in enumerate(z):
            if ch == "1":
                q[4 + j // 3, 2 + i * 4 + j % 3] = "W"
    q[11, 3], q[11, 5], q[11, 7], q[11, 9], q[11, 11] = "aaaaa"          # точки: идёт звонок
    q[16:21, 5:10] = "r"
    q[16, 5] = q[16, 9] = q[20, 5] = q[20, 9] = "g"
    q[18, 6:9] = "R"
    q[0, 6:9] = q[-1, 6:9] = "K"
    cr = [(1, 9), (2, 9), (3, 8), (4, 8), (5, 7), (6, 7), (6, 8), (7, 9), (7, 6), (8, 6), (8, 10), (9, 5), (9, 11), (10, 4), (10, 12), (11, 4), (12, 3), (13, 3), (13, 4), (14, 5), (15, 6), (16, 7), (17, 7), (18, 8), (19, 9), (20, 9), (21, 10), (22, 11),
          (12, 5), (11, 6), (12, 7), (13, 8), (12, 9), (13, 10), (14, 11), (15, 12), (15, 13)]
    b, o = q.copy(), q.copy()
    for y, x in cr:
        b[y, x], o[y, x] = "c", "x"
    o[np.isin(o, list("gGWarR"))] = "d"
    o[1:-1:3, 1:-1] = np.where(o[1:-1:3, 1:-1] == "d", "D", o[1:-1:3, 1:-1])
    out = {}
    dp = {**{c: 2.8 for c in "gGWarRcdDx"}, "k": 3.4, "K": 3.4}
    for n, a, gl in (("phoneA", q, (0., 1.5, .22)), ("phoneB", b, (0., 1.5, .22)), ("phoneC", o, (0., 0., 1.))):
        v, im = item(["".join(r) for r in a], P, .0147, (7.5, 4.8), depth=dp, glow="gGWarRcd")
        out[n] = (v, im, gl, .2)
    g = np.full((16, 32), ".")
    g[2:14:2, 2:30] = "s"
    g[3:14:4, 2:30] = "."
    for x in (2, 10, 11, 20, 21, 29):
        g[2:14, x] = "t"
    g[:2] = g[-2:] = "S"
    g[:, :2] = g[:, -2:] = "S"
    g[1, 1:-1] = g[-2, 1:-1] = "t"
    for y in (0, 15):
        for x in (0, 31):
            g[y, x] = "T"
    v, im = item(["".join(r) for r in g], P, 1 / 16, (16., 8.), depth=dict(S=1.0, t=.9, s=.6, T=1.3), seed=4)
    out["grille"] = (v, im, (0., 0., 1.), .5)
    n = 25
    y, x = np.mgrid[:n, :n] - (n - 1) / 2
    r, an = np.hypot(x, y), np.arctan2(y, x)
    d = np.where(r < 12.4, np.where((r.astype(int) % 2) == 0, "v", "V"), ".")
    d[(r < 12.4) & (r > 4.6) & (np.abs(np.sin(an * 1.0 + .5)) > .93)] = "u"
    d[r < 4.6] = "m"
    d[(r < 3.4) & (x > 0)] = "M"
    d[r < .8] = "k"
    v, im = item(["".join(z) for z in d], P, .034, (12.5, 12.5), depth=dict(v=.7, V=.6, u=.7, m=.9, M=.9, k=1.6))
    out["disc"] = (v, im, (0., 0., 1.), .4)
    for i, c in enumerate(((120, 255, 90), (255, 90, 200), (90, 190, 255))):   # ноты, как частицы у проигрывателя
        z = ["..nnn", "..n.n", "..n.n", "..n..", ".nn..", "nnn..", ".n..."]
        v, im = item(z, dict(n=c), .030, (2.5, 3.5), glow="n")
        out[f"note{i}"] = (v, im, (0., 1.7, .1), .1)
    out["folderopen"] = folder_open()
    kn = [".sSW", "ssSW", "ssSW", "ssSW"] + ["sSSW", "ssSW"] * 9 + [".sSW", "..tt", "..vV", "..Vv", "..vV", "..Vv", "..vV", "..vv"]     # длинный нож для пиццы
    v, im = item(kn, dict(P, W=(230, 236, 242), V=(92, 58, 34), v=(70, 42, 26)), .031, (2.8, 2.5), depth=dict(s=.7, S=.6, W=.3, t=1.6, v=1.2, V=1.2))
    out["pizzaknife"] = (v, im, (0., 0., 1.), .7)
    kn = ["..W.", ".SW.", ".SSW", ".SSW", ".SSW", ".SSW", ".SSW", ".SSW", "gGGg", ".vV.", ".Vv.", ".vV.", ".gG."]                   # кинжал Магистра
    v, im = item(kn, dict(P, W=(226, 232, 240), g=(196, 148, 58), G=(228, 186, 84), V=(92, 58, 34), v=(70, 42, 26)), .026, (2., 2.), depth=dict(S=.7, W=.4, g=2., G=2.2, v=1.5, V=1.5))
    out["dagger"] = (v, im, (0., 0., 1.), .7)
    out["photo"], out["page"], out["pagefold"], out["closed"] = photo_card(), old_page(), folded_page(), stamp_mark()
    import city                                                     # надпись на крышке коробки
    m = city.text("ПИЦЦА", 1, 0)[4:13]
    a = np.full((48, 48), ".")
    a[6:42, 6:42][np.abs(np.hypot(*np.mgrid[-18:18, -18:18]) - 16) < 1.6] = "r"
    x0 = (48 - m.shape[1]) // 2
    a[20:29, x0:x0 + m.shape[1]][m] = "r"
    v, im = item(["".join(z) for z in a], dict(r=(176, 30, 30)), .92 / 48, (24., 0.), depth=dict(r=.06))
    out["pizzalabel"] = (v, im, (0., 0., 1.), .5)
    return out


def horned(k):
    """Рисунок углём: один из четверых (0 Хозяин, 1 Бык, 2 Шип, 3 Обломок), 13×30 пикселей: k — уголь, W — глаза."""
    a = np.full((30, 13), ".")
    if k == 2:                                                      # Шип сидит на корточках, четыре глаза
        a[14:19, 4:9] = a[19:25, 3:10] = "k"
        a[17:28, 1:3] = a[17:28, 10:12] = a[24:30, 3:5] = a[24:30, 8:10] = "k"
        for x, y in ((3, 13), (5, 11), (7, 11), (9, 13), (6, 9)):
            a[y:15, x] = "k"
        a[15, 5] = a[15, 7] = a[17, 4] = a[17, 8] = "W"
        return a
    top = (5, 7, 0, 4)[k]
    a[top:top + 5, 4:9] = "k"
    a[top + 5:top + 14, (3, 1, 0, 3)[k]:(10, 12, 0, 10)[k]] = "k"
    a[top + 6:top + 19, (1, 0, 0, 1)[k]:(3, 2, 0, 3)[k]] = a[top + 6:top + 19, (10, 11, 0, 10)[k]:(12, 13, 0, 12)[k]] = "k"
    a[top + 14:, 4:6] = a[top + 14:, 7:9] = "k"
    a[top + 2, 5] = a[top + 2, 7] = "W"
    if k == 0:
        a[0:5, 3] = a[0:5, 9] = a[1:3, 2] = a[1:3, 10] = "k"
    if k == 1:
        a[6:8, 1:4] = a[6:8, 9:12] = a[3:7, 0] = a[3:7, 12] = "k"
    if k == 3:
        a[0:5, 3] = a[3:5, 9] = "k"
    return a


def sheet(a, px, grip, depth=1.4, lift=None):
    """Картинка (h, w, 3 или 4) → плоский предмет; lift — маска пикселей, которые чуть выступают."""
    P, rows, dp = {}, [], {}
    for y in range(a.shape[0]):
        r = ""
        for x in range(a.shape[1]):
            c = a[y, x]
            if len(c) > 3 and c[3] < 128:
                r += "."
                continue
            q = (tuple(int(v) for v in np.clip(c[:3], 0, 255) // 6 * 6 + 3), bool(lift is not None and lift[y, x]))
            if q not in P:
                P[q] = chr(0x100 + len(P))
                dp[P[q]] = depth * (1.6 if q[1] else 1.)
            r += P[q]
        rows.append(r)
    v, im = item(rows, {n: q[0] for q, n in P.items()}, px, grip, depth=dp)
    return v, im, (0., 0., 1.), .2


def photo_card():
    """Фото крестоносцев: пятеро, лицо пятого зачёркнуто, справа пустое место."""
    import places
    g = np.random.default_rng(5)
    p = places.photo_five().astype(int)
    e = p[:, 1:13].copy()
    e[1:17], e[17:-1] = (150, 128, 96), (112, 92, 66)
    e[1:-1] += g.integers(-6, 7, (24, 12, 1))
    return sheet(np.concatenate([p[:, :-1], e, p[:, -1:]], 1), .0066, (30., 13.))


def old_page():
    """Последняя страница: рогатый, рядом человек, в груди у него сердце; ниже строчки. Края рваные, пятна."""
    g = np.random.default_rng(66)
    H, W = 40, 30
    a = np.zeros((H, W, 4), int)
    a[:] = (*(206, 180, 126), 255)
    a[..., :3] += g.integers(-7, 8, (H, W, 1))
    y, x = np.mgrid[:H, :W]
    for cy, cx, r in ((34, 25, 6), (4, 3, 4), (22, 28, 4)):
        a[np.hypot(y - cy, x - cx) < r, :3] -= (30, 34, 34)
    a[H // 2 - 1:H // 2, :, :3] -= (34, 32, 26)                      # сгибы
    a[:, W // 2:W // 2 + 1, :3] -= (34, 32, 26)
    b = horned(0)[:, :]
    z = b[:22]
    for i in range(z.shape[0]):
        for j in range(z.shape[1]):
            if z[i, j] == "k":
                a[2 + i, 2 + j, :3] = (38, 30, 26)
            elif z[i, j] == "W":
                a[2 + i, 2 + j, :3] = (244, 236, 214)
    ink = (58, 42, 30)
    a[8:12, 20:24, :3], a[12:19, 19:25, :3], a[12:18, 18, :3], a[12:18, 25, :3], a[19:24, 20:22, :3], a[19:24, 22:24, :3] = ink, ink, ink, ink, ink, ink
    a[14:16, 21:24, :3], a[16, 22, :3], a[13, 21, :3], a[13, 23, :3] = (190, 22, 26), (190, 22, 26), (190, 22, 26), (190, 22, 26)
    for i, (r, n) in enumerate(((27, 24), (29, 22), (31, 25), (33, 14), (36, 19))):
        for q in range(3, 3 + n):
            if g.random() < .76:
                a[r, q, :3] = (150, 24, 22) if i == 4 else ink
    m = g.random((H, W)) < .5
    a[:1][m[:1]] = a[-1:][m[-1:]] = 0
    a[:, :1][m[:, :1]] = 0
    e = np.clip(np.cumsum(g.integers(-1, 2, H)) % 3, 0, 2)           # край, которым лист вырвали
    for i, w in enumerate(e):
        a[i, :w, 3] = 0
    return sheet(a, .0076, (15., 4.), .9)


def folded_page():
    """Тот же лист, сложенный вчетверо."""
    g = np.random.default_rng(67)
    a = np.zeros((20, 15, 3), int)
    a[:] = (200, 174, 120)
    a += g.integers(-7, 8, (20, 15, 1))
    a[:, -1:] = a[-1:] = (150, 124, 82)
    a[:, 0:1] = (222, 198, 146)
    a[13:18, 9:13] -= 26
    return sheet(a, .0076, (7.5, 5.), 3.)


def stamp_mark():
    """Оттиск печати «ДЕЛО ЗАКРЫТО» в рамке."""
    import city
    m = [city.text(t, 1, 0)[4:13] for t in ("ДЕЛО", "ЗАКРЫТО")]
    W = max(q.shape[1] for q in m) + 8
    a = np.zeros((28, W, 4), int)
    c = (176, 22, 26, 255)
    a[:2] = a[-2:] = a[:, :2] = a[:, -2:] = c
    for i, q in enumerate(m):
        n = np.nonzero(q.any(0))[0]
        q = q[:, n[0]:n[-1] + 1]
        x0 = (W - q.shape[1]) // 2
        a[4 + i * 11:4 + i * 11 + 9, x0:x0 + q.shape[1]][q] = c
    a[np.random.default_rng(1).random(a.shape[:2]) < .07] = 0
    return sheet(a, .0062, (W / 2, 14.), .5)


def folder_open():
    """Раскрытая папка 667: слева четыре рогатые фигуры углём, справа фото пятерых; последняя страница вырвана."""
    import places
    g = np.random.default_rng(667)
    H, W = 62, 112
    a = np.full((H, W), "f")
    a[1:-1, 1:-1] = "F"
    a[:, 55:57] = "o"
    for x0 in (4, 59):
        a[3:-3, x0:x0 + 49] = "p"
        m = g.random((H - 6, 49))
        a[3:-3, x0:x0 + 49][m < .10] = "q"
        a[H - 4, x0:x0 + 49] = a[3:-3, x0 + 48] = "Q"
    for i, k in enumerate((1, 0, 3, 2)):
        b = horned(k)
        z = a[14:44, 4 + 1 + i * 12:4 + 1 + i * 12 + 13]
        z[b != "."] = b[b != "."][: (z.shape[0] * z.shape[1])] if z.shape == b.shape else z[b != "."]
    a[44, 7:50] = "l"
    for y, x0, n in ((6, 7, 20), (8, 7, 34), (10, 7, 28), (48, 7, 40), (50, 7, 36), (52, 7, 41), (54, 7, 24)):      # строчки
        for x in range(x0, x0 + n):
            if g.random() < .78:
                a[y, x] = "l"
    P = dict(f=(150, 116, 70), F=(176, 138, 86), o=(120, 90, 54), p=(226, 214, 184), q=(210, 196, 164), Q=(176, 160, 128), k=(34, 30, 30), W=(250, 250, 250), l=(120, 108, 92), T=(244, 236, 214))
    ph = places.photo_five().astype(int)                            # фото 48×26 на правой странице
    ph = ph[:, 1:-1] // 26 * 26 + 13
    for y in range(26):
        for x in range(46):
            c = tuple(np.clip(ph[y, x], 0, 255))
            n = next((q for q, v in P.items() if v == c), None)
            if n is None:
                n = chr(0x100 + len(P))
                P[n] = c
            a[6 + y, 60 + x] = n
    for y, n in ((36, 40), (38, 44), (40, 30), (43, 42), (45, 38), (47, 43), (49, 22)):
        for x in range(62, 62 + n):
            if g.random() < .78:
                a[y, x] = "l"
    e = np.clip(np.cumsum(g.integers(-1, 2, H - 8)) % 5 + 1, 1, 5)     # огрызок вырванной страницы у корешка
    for i, w in enumerate(e):
        a[4 + i, 57:57 + w] = "T"
    v, im = item(["".join(r) for r in a], P, .0072, (56., 31.), depth=dict({c: 1.6 for c in P}, f=1., F=1., o=.8, T=2.6), glow="W")
    return v, im, (0., 0., 1.), .3


if __name__ == "__main__":
    b = boss()
    print("Хозяин", b["v"].shape, "костей", len(BOSS))
    for k in ("master", "cook", "teach", "mute", "master_face"):
        c = crusader(k)
        print(k, c["v"].shape)
    for k, q in items().items():
        print(k, q[0].shape)
