"""Кровь и отрубленные части: капли летят по баллистике, на полу остаются пятна, лужи растут. Всё считается от времени t."""
import numpy as np
from assets import ARM_L, ARM_R, CHEST, HEAD, HIPS, LEG_L, LEG_R

PX = .9375 / 16
G = 9.8
LAY = {}
TONES = dict(red=((112, 7, 10), (88, 5, 8), (64, 3, 6)), dark=((128, 8, 20), (98, 5, 15), (62, 3, 10)))      # люди, демоны
# где у человека режем: кость → (точка среза в px, нормаль наружу от тела)
CUT = {ARM_R: ((-6, 0, 24.15), (0, 0, 1)), ARM_L: ((6, 0, 24.15), (0, 0, 1)), LEG_R: ((-2, 0, 12.15), (0, 0, 1)), LEG_L: ((2, 0, 12.15), (0, 0, 1)), HEAD: ((0, 0, 23.85), (0, 0, -1))}
MID = {ARM_R: (-6, 0, 18), ARM_L: (6, 0, 18), LEG_R: (-2, 0, 6), LEG_L: (2, 0, 6), HEAD: (0, 0, 28)}


def tiles(B):
    """Плитки крови и среза в набор блоков (до сборки текстур)."""
    from city import put
    r = np.random.default_rng(13)
    for n, t in TONES.items():
        for i, c in enumerate(t):
            LAY[n, i] = put(B, f"blood:{n}:{i}", np.array(c) * r.uniform(.78, 1.16, (16, 16, 1)))
        a = np.array(t[1]) * r.uniform(.8, 1.5, (16, 16, 1))         # срез: мясо, кость посередине
        a[r.random((16, 16)) < .16] = np.array(t[0]) * 1.45
        a[:1] = a[-1:] = a[:, :1] = a[:, -1:] = np.array(t[2])
        b = (222, 206, 176) if n == "red" else (150, 138, 132)
        a[6:10, 5:11], a[5:11, 6:10] = b, b
        a[7:9, 7:9] = (120, 40, 36) if n == "red" else (34, 10, 16)
        LAY[n, "cut"] = put(B, f"blood:{n}:cut", a)


def box(M, lay, wet=.5, tex=1.):
    """Одна коробка: M — 4×4 из куба ±½."""
    M = np.asarray(M, float)
    return [*M[0], *M[1], *M[2], lay, lay, -wet, tex]


def flat(x, y, w, h, z, lay, wet=.8, t=.010):
    return [w, 0, 0, x, 0, h, 0, y, 0, 0, t, z + t / 2, lay, lay, -wet, .5]


def pool(x, y, r, *, z=0., seed=0, tone="red", px=PX, stretch=(1., 1.), ang=0.):
    """Лужа из пикселей: неровный край, отдельные капли вокруг."""
    g = np.random.default_rng(seed)
    n = int(r * 1.9 / px) + 2
    i = np.arange(-n, n + 1)
    X, Y = np.meshgrid(i * px, i * px)
    c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    U, V = (X * c + Y * s) / stretch[0], (Y * c - X * s) / stretch[1]
    a = np.arctan2(V, U)
    e = 1 + sum(g.uniform(.05, .16) * np.sin(k * a + g.uniform(0, 7)) for k in (2, 3, 5, 7))
    d = np.hypot(U, V) / (r * e)
    m = (d < 1) | ((d < 1.5) & (g.random(d.shape) < .05 * (1.5 - d)))
    x0, y0 = np.round(x / px) * px, np.round(y / px) * px
    out = []
    for j in range(len(i)):                                         # соседние пиксели одного тона — одной полосой
        tn = np.where(d[j] > .82, 1, np.where(g.random(len(i)) < .12, 2, 0))
        k = 0
        while k < len(i):
            if not m[j, k]:
                k += 1
                continue
            q = k
            while q + 1 < len(i) and m[j, q + 1] and tn[q + 1] == tn[k] and q - k < 9:
                q += 1
            out.append(flat(x0 + (i[k] + i[q]) * px / 2, y0 + i[j] * px, (q - k + 1) * px, px, z, LAY[tone, int(tn[k])]))
            k = q + 1
    return out


def spray(p, v, n, *, spread=.35, t=.2, dt=0., size=(.008, .022), floor=0., seed=0, tone="red", drag=.5):
    """Брызги: вылетели из p со скоростью v (м/с) t секунд назад; dt — сколько длился выброс (струя). Упавшие — пятна на полу."""
    g = np.random.default_rng(seed)
    p, v = np.array(p, float), np.array(v, float)
    s = np.linalg.norm(v)
    V = v * g.uniform(.45, 1.15, (n, 1)) + g.normal(size=(n, 3)) * s * spread * .5
    T = t - g.random(n) * dt
    sz = g.uniform(*size, n) * g.choice([1, 1, 1.5], n)
    out = []
    for i in range(n):
        if T[i] <= 0:
            continue
        # падение до пола
        h = p[2] - floor
        tf = (V[i, 2] + np.sqrt(max(V[i, 2] ** 2 + 2 * G * h, 0))) / G
        q = min(T[i], tf)
        k = (1 - np.exp(-drag * q)) / drag
        x = p + V[i] * (k, k, q) - (0, 0, .5 * G * q * q)
        if T[i] >= tf:
            w = sz[i] * g.uniform(1.3, 2.8)
            out.append(flat(round(x[0] / PX * 2) * PX / 2, round(x[1] / PX * 2) * PX / 2, w, w * g.uniform(.7, 1.4), floor, LAY[tone, int(g.integers(3))], t=.006))
            continue
        u = V[i] - (0, 0, G * q)
        L = np.linalg.norm(u)
        a = u / max(L, 1e-6)
        b = np.cross(a, (0, 0, 1.) if abs(a[2]) < .95 else (1., 0, 0))
        b /= np.linalg.norm(b)
        M = np.eye(4)
        M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = b * sz[i], np.cross(a, b) * sz[i], a * sz[i] * (1 + min(L * .30, 2.6)), x
        out.append(box(M, LAY[tone, int(g.integers(3))], .6, .3))
    return out


def cap(M, p, n, size, tone="red", thick=.5):
    """Срез на кости M (px → мир): точка p, нормаль n, размер в px."""
    n = np.array(n, float) / np.linalg.norm(n)
    u = np.cross(n, (0, 1., 0) if abs(n[1]) < .9 else (1., 0, 0))
    u /= np.linalg.norm(u)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = u * size[0], np.cross(n, u) * size[1], n * thick, p
    return box(np.asarray(M) @ m, LAY[tone, "cut"], .35)


def place(M, mid, at, R):
    """Кость M перенести: точка mid (px) → at, ось поворота R (3×3, без масштаба)."""
    k = np.linalg.norm(np.asarray(M)[:3, 0])
    T = np.eye(4)
    T[:3, :3] = np.asarray(R) * k
    T[:3, 3] = np.array(at, float) - T[:3, :3] @ np.array(mid, float)
    return T


def sever(ent, bone, at, R, bend=0., tone="red", body=True):
    """Отрубить человеку руку, ногу или голову. ent — запись персонажа (правится на месте).
    → (записи отрубленной части, коробки срезов)."""
    piece, B = [], []
    for q in ent:
        M = np.array(q["M"], float)
        L = np.zeros_like(M)
        L[bone] = place(M[bone], MID[bone], at, R)
        b = np.zeros(4)
        i = {ARM_R: 0, ARM_L: 1, LEG_R: 2, LEG_L: 3}.get(bone)
        if i is not None:
            b[i] = bend
        if q["model"] != "vest" or bone == HEAD:
            piece.append(dict(q, M=L, bend=b))
        if q is ent[0]:
            c, n = CUT[bone]
            w = (7.2, 7.2) if bone == HEAD else (3.7, 3.7)
            B.append(cap(L[bone], c, n, w, tone))
            base = M[CHEST if bone in (ARM_R, ARM_L, HEAD) else HIPS]
            if bone in (ARM_R, ARM_L):
                s = -1 if bone == ARM_R else 1
                B.append(cap(base, (s * 4.1, 0, 21.9), (s, 0, 0), (3.8, 3.8), tone))
            elif bone == HEAD:
                B.append(cap(base, (0, 0, 24.1), (0, 0, 1), (3.6, 3.2), tone))
            else:
                B.append(cap(base, (CUT[bone][0][0], 0, 11.9), (0, 0, -1), (3.6, 3.6), tone))
        M[bone] = 0
        q["M"] = M
    return piece, B


def boss_sever(ent, bone, at=None, R=None, tone="dark"):
    """Отрубить демону часть вместе со всем, что на ней висит. at=None — часть исчезла. → (запись части, срезы)."""
    from models import BI, BOSS
    q = ent[0]
    M = np.array(q["M"], float)
    k = BI[bone]
    ids = [k]
    for i, b in enumerate(BOSS):
        if b[1] in ids:
            ids.append(i)
    piv = np.array(BOSS[k][2], float)
    x = piv[0]
    # (высота среза на теле, размер), (высота среза на отрубленной части, размер)
    (z0, w0), (z1, w1), s = dict(fore=((22.3, (4., 4.)), (24.7, (5.2, 5.2)), -1), shin=((9.4, (3.6, 3.8)), (9.8, (3.6, 3.8)), -1), arm=((32., (5., 5.)), (32., (5., 5.)), 0), hand=((11.3, (5.2, 5.2)), (11.9, (3.6, 4.8)), -1), head=((35.1, (5.4, 5.2)), (34.4, (5.4, 5.2)), 1))[bone.rstrip("RL")]
    y = .3 if bone == "head" else 0.
    e = float(np.sign(x))
    B = [cap(M[BOSS[k][1]], (x, y, z0), (0, 0, s), w0, tone, .9) if s else cap(M[BOSS[k][1]], (e * 5.6, 0, 30.6), (e, 0, 0), w0, tone, 1.4)]
    piece = []
    if at is not None:
        L = np.zeros_like(M)
        T = place(M[k], piv, at, R) @ np.linalg.inv(M[k])
        for i in ids:
            L[i] = T @ M[i]
        piece = [dict(q, M=L)]
        B.append(cap(L[k], (x, y, z1), (0, 0, -s), w1, tone, .9) if s else cap(L[k], (e * 6.2, 0, 31.4), (-e, 0, 0), w1, tone, 1.4))
    M[ids] = 0
    q["M"] = M
    return piece, B


def stain(a, seed=0, k=1., face=True):
    """Скин 64×64 в крови: пятна и подтёки на груди, руках, ногах, лице."""
    g = np.random.default_rng(seed)
    a = a.copy()
    c = np.array(TONES["red"][0]), np.array(TONES["red"][1])
    spots = [(20, 20, 8, 12, 20, 36, 7), (44, 20, 4, 12, 44, 36, 3), (36, 52, 4, 12, 52, 52, 3), (4, 20, 4, 12, 4, 36, 2), (20, 52, 4, 12, 4, 52, 2)] + ([(8, 8, 8, 8, 40, 8, 2)] if face else [])
    for x, y, w, h, ox, oy, n in spots:
        for _ in range(max(1, int(round(n * k)))):
            i, j, L = g.integers(w), g.integers(max(1, h - 4)), int(g.integers(1, 6))
            for q in range(L):
                for s in ((0, 1) if q < 2 and g.random() < .7 else (0,)):
                    if j + q < h and i + s < w:
                        z = c[int(g.random() < .5)] * g.uniform(.85, 1.1)
                        a[y + j + q, x + i + s, :3] = z
                        if a[oy + j + q, ox + i + s, 3] > 127:
                            a[oy + j + q, ox + i + s, :3] = z
    return a
