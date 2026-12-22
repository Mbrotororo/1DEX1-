"""Скин Джони 64×64, снятый с картинки refs/jony.jpg.

На картинке видны: лицо, правый бок головы, спина, правый бок, внешняя сторона правой руки, ноги сзади и справа.
Их цвета берутся прямо с картинки по сетке пикселей; грудь, левая сторона и макушка не видны — дорисованы в том же стиле."""
import os
import numpy as np
from PIL import Image

H = os.path.dirname(os.path.abspath(__file__))
IM = np.asarray(Image.open(os.path.join(H, "refs", "jony.jpg")).convert("RGB")).astype(float)


def homo(q):
    """Единичный квадрат (u вправо, v вниз) → четыре точки картинки: ЛВ, ПВ, ПН, ЛН."""
    A, b = [], []
    for (u, v), (x, y) in zip(((0, 0), (1, 0), (1, 1), (0, 1)), q):
        A += [[u, v, 1, 0, 0, 0, -u * x, -v * x], [0, 0, 0, u, v, 1, -u * y, -v * y]]
        b += [x, y]
    h = np.linalg.solve(A, b)
    return lambda u, v: ((h[0] * u + h[1] * v + h[2]) / (h[6] * u + h[7] * v + 1), (h[3] * u + h[4] * v + h[5]) / (h[6] * u + h[7] * v + 1))


def grab(f, w, h, c, r):
    p = []
    for du in (.35, .5, .65):
        for dv in (.35, .5, .65):
            x, y = f((c + du) / w, (r + dv) / h)
            p.append(IM[int(round(y)), int(round(x))])
    return np.median(p, 0)


a = np.zeros((64, 64, 4), np.uint8)
g = lambda v: (int(v),) * 3                                         # noqa: E731


def put(x, y, c):
    a[y, x] = (*[int(np.clip(round(float(q)), 0, 255)) for q in c], 255)


def rect(x, y, w, h, c):
    for j in range(h):
        for i in range(w):
            put(x + i, y + j, c)


# ---------------------------------------------------------------- голова
n = np.array([11.3, 0.])                                            # второй слой: на полпикселя к зрителю
q = np.array([(624, 149), (801, 199), (773, 452), (593.5, 408)], float)
FB = homo(q)
u, v = (q[1] - q[0]) / 8, (q[3] - q[0]) / 8
FO = homo([q[0] - (u + v) / 2 + n, q[1] + (u - v) / 2 + n, q[2] + (u + v) / 2 + n, q[3] + (v - u) / 2 + n])
SO = homo([(419, 130), (626, 131), (593, 422), (390, 414)])         # правый бок, второй слой: слева — затылок
MASK = ["........", "PPPPPPP.", "PPPPPPP.", "PP.PP.P.", "PP.PP.PP", "P...P..P", "........", "........"]
HAIR, DARK, SKIN = 41, 27, (240, 228, 226)
rect(8, 0, 8, 8, g(38))                                             # макушка
rect(16, 0, 8, 8, SKIN)                                             # низ головы
rect(0, 8, 32, 8, g(DARK))
rect(8, 8, 8, 1, g(40))
fr = {}
for r in range(8):
    for c in range(8):
        if MASK[r][c] == "P":
            put(40 + c, 8 + r, grab(FO, 8, 8, c, r))
for c, r in [(3, 5), (4, 5)] + [(c, 6) for c in range(1, 7)]:
    put(8 + c, 8 + r, grab(FB, 8, 8, c, r))
print("кожа, ряды 5 и 6:", [[tuple(int(k) for k in a[8 + r, 8 + c, :3]) for c in range(1, 7)] for r in (5, 6)])
rect(8, 15, 7, 1, SKIN)                                             # подбородок
rect(6, 15, 2, 1, (242, 223, 222))
rect(16, 15, 2, 1, (242, 223, 222))
SM = ["PPP.....", ".PPPPPPP", ".PPPPPPP", "..PPPPPP", "PPPPPPPP", "PPPPPPPP", "PPPPPPP.", "PPPPPPP."]
SM[1] = "PPPPPPPP"
for r in range(8):
    for c in range(8):
        if SM[r][c] == "P":
            s = np.clip(grab(SO, 8, 8, c, r) * 1.08, 30, 52)        # бок на картинке в тени: 40 против 43 у лица
            put(32 + c, 8 + r, s)
            put(48 + 7 - c, 8 + r, s)                               # левый бок — зеркально
for c in range(8):                                                  # затылок: те же пряди вразнобой
    for r in range(8):
        k = a[8 + r, 32 + (c * 3 + 1) % 7]
        put(56 + c, 8 + r, k[:3] if k[3] else g(HAIR))
        put(40 + c, r, g(38 + 3 * ((c * 5 + r // 3) % 3))) if r < 5 else None

# ---------------------------------------------------------------- куртка (спина и бок — с картинки)
J = 24
rect(16, 16, 24, 16, g(J))
for r in range(12):                                                 # спина: верх темнее, середина светлее
    for c in range(8):
        put(32 + c, 20 + r, g(15 if r < 2 else 18 if c in (0, 7) else 21))
for r in range(12):                                                 # грудь: молния, тёмный ворот
    for c in range(8):
        put(20 + c, 20 + r, g(15 if r == 0 else 13 if c in (3, 4) and r > 0 else 18 if c in (0, 7) else J))
for c in (3, 4):
    put(20 + c, 20, SKIN)                                           # шея в вороте
rect(20, 36, 3, 12, g(27)), rect(25, 36, 3, 12, g(27))              # расстёгнутые полы куртки — второй слой
put(23, 36, (0, 0, 0)), put(24, 36, (0, 0, 0))
a[36:48, 23:25] = 0
for x, y, xo, yo in ((40, 16, 40, 32), (32, 48, 48, 48)):           # рукава
    rect(x, y, 16, 16, g(26))
    rect(x + 8, y, 4, 4, SKIN)
    for c in range(16):
        k = 26 if c // 4 in (0, 2) else 18
        for r in range(12):
            put(x + c, y + 4 + r, g(k - (2 if r in (6, 10) else 0)))
            if r in (4, 5, 7, 8, 9):
                put(xo + c, yo + 4 + r, g(k + 1))
rect(48, 16, 4, 4, g(24)), rect(40, 48, 4, 4, g(24))

# ---------------------------------------------------------------- штаны и ботинки (полосы сосчитаны по картинке)
P1, P0, BK, G1, G0 = (35, 14, 53), (30, 11, 47), g(24), g(42), g(39)
for x, y, xo, yo, ex in ((0, 16, 0, 32, False), (16, 48, 0, 48, True)):
    rect(x + 4, y, 4, 4, P0), rect(x + 8, y, 4, 4, g(30))
    for r in range(12):
        base = P0 if r < 6 or r == 8 else BK if r in (6, 7) else G0
        if r == 8:
            base = P1
        for c in range(16):
            put(x + c, y + 4 + r, base)
            o = P1 if r in (1, 2, 4, 5) or (r == 7 and ex) else G1 if r in (9, 11) else None
            if o:
                put(xo + c, yo + 4 + r, o)
    if x == 0:                                                      # сзади над правой ногой виден край куртки
        for c in range(12, 15):
            put(x + c, y + 4, g(20))
Image.fromarray(a).save(os.path.join(H, "skins", "jony.png"))
