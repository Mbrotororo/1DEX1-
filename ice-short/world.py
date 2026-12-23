"""Декорации из блоков: ледяной зал с лавой и руины под северным сиянием.

Сетка 1 м: грани, мягкий свет от огней (как в игре, но цветной) и затенение в углах
считаются по блокам. Пол — z = 0, герои смотрят по ±Y."""
import numpy as np
from scipy import ndimage
import gear

DIRS = [((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((-1, 0, 0), (0, -1, 0), (0, 0, 1)), ((0, 1, 0), (-1, 0, 0), (0, 0, 1)),
        ((0, -1, 0), (1, 0, 0), (0, 0, 1)), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (1, 0, 0), (0, -1, 0))]
AOV = np.array([.42, .60, .80, 1.0])


def rot(ax, deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[ax]
    m = np.eye(3)
    m[i, i] = m[j, j] = c
    m[i, j], m[j, i] = -s, s
    return m


def vnoise(x, y, z, sc, seed):
    """Плавный шум 0..1 в точках (массивы одинаковой формы)."""
    g = np.random.default_rng(seed).random((32, 32, 32))
    q = [np.asarray(a, float) / sc for a in (x, y, z)]
    i = [np.floor(a).astype(int) for a in q]
    f = [a - b for a, b in zip(q, i)]
    f = [a * a * (3 - 2 * a) for a in f]
    o = 0
    for c in np.ndindex(2, 2, 2):
        w = np.prod([f[k] if c[k] else 1 - f[k] for k in range(3)], axis=0)
        o = o + w * g[tuple((i[k] + c[k]) % 32 for k in range(3))]
    return o


class Set:
    def __init__(self, lo, hi, B, seed=1):
        self.lo, self.B = np.array(lo), B
        self.n = tuple(np.array(hi) - self.lo)
        self.g = np.zeros(self.n, np.int16)                         # 0 — воздух
        self.defs = [None]
        self.ids = {}
        self.extra, self.lamps = [], []                             # готовые грани; огни для персонажей
        self.rng = np.random.default_rng(seed)
        self.X, self.Y, self.Z = np.meshgrid(*[np.arange(a, a + k) for a, k in zip(self.lo, self.n)], indexing="ij")

    def block(self, side, top=None, bot=None, light=None, e=0., refl=0., anim=False):
        """Номер вида блока. light — цвет света, e — собственное свечение, refl — отражения сверху."""
        k = (side, top, bot, light, e, refl, anim)
        if k not in self.ids:
            self.ids[k] = len(self.defs)
            s = self.B(side)
            t = self.B(top) if top else s
            self.defs.append(dict(s=s, t=t, b=self.B(bot) if bot else t, light=light, e=e, refl=refl, anim=anim))
        return self.ids[k]

    def noise(self, sc, seed):
        return vnoise(self.X + .5, self.Y + .5, self.Z + .5, sc, seed)

    def mix(self, m, *pal, seed=0, sc=3.0, grain=.5):
        """Заполнить маску смесью блоков: pal — (номер, доля), пятнами."""
        w = np.array([p[1] for p in pal], float)
        c = np.concatenate([[0], np.cumsum(w / w.sum())])
        v = self.noise(sc, 100 + seed) * (1 - grain) + self.rng.random(self.n) * grain
        r = v[m].argsort().argsort() / max(m.sum(), 1)
        self.g[m] = np.array([p[0] for p in pal])[np.clip(np.searchsorted(c, r, "right") - 1, 0, len(pal) - 1)]

    # -------------------------------------------------------- отдельные детали
    def quad(self, P, n, uv, layer, ex=(0., 0.), ao=1.0):
        P = np.asarray(P, float)
        c = P.mean(0) + np.asarray(n) * .3
        for i in (0, 1, 2, 0, 2, 3):
            self.extra.append((*P[i], *n, *uv[i], layer, *c, ao, *ex))

    def box(self, c, half, R=None, top="stone_bricks", side=None, ex=(0., 0.), uvs=None, ao=1.0):
        """Повёрнутая коробка (обломок, плита, балка); текстура — по размеру."""
        R = np.eye(3) if R is None else R
        c, h = np.asarray(c, float), np.asarray(half, float)
        t, s = self.B(top), self.B(side or top)
        for d, a, b in DIRS:
            d, a, b = (np.array(q, float) for q in (d, a, b))
            hu, hv, hd = (abs(q) @ h for q in (a, b, d))
            P = [c + R @ (d * hd + a * hu * u + b * hv * v) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            u, v = (min(2 * hu, 1), min(2 * hv, 1)) if uvs is None else uvs
            self.quad(P, R @ d, [(0, v), (u, v), (u, 0), (0, 0)], t if d[2] else s, ex, ao)

    def cross(self, x, y, z, name, h=1.0, w=1.0, ex=(0., 0.)):
        """Растение/цепь крест-накрест."""
        k = self.B(name)
        for a in (45, 135):
            d = np.array([np.cos(np.radians(a)), np.sin(np.radians(a)), 0]) * w * .5
            p = np.array([x, y, z])
            up = np.array([0, 0, h])
            self.quad([p - d, p + d, p + d + up, p - d + up], (-d[1] * 2, d[0] * 2, .4), [(0, 1), (1, 1), (1, 0), (0, 0)], k, ex)

    def chain(self, x, y, z1, z0):
        for z in np.arange(z0, z1 - .01, 1.0):
            self.cross(x, y, z, "iron_chain", min(1.0, z1 - z))

    def lantern(self, x, y, z, soul=True, k=1.0):
        """Фонарь: коробка с текстурой игры; светит бирюзовым (души) или оранжевым."""
        n = "soul_lantern" if soul else "lantern"
        L = self.B(n)
        s, h = 3 / 16, 7 / 16
        c = np.array([x, y, z + h / 2])
        for d, a, b in DIRS:
            d, a, b = (np.array(q, float) for q in (d, a, b))
            hv = abs(b) @ np.array([s, s, h / 2])
            hd = abs(d) @ np.array([s, s, h / 2])
            P = [c + d * hd + a * s * u + b * hv * v for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            r = (0, 2, 6, 9) if not d[2] else (0, 9, 6, 15)
            u0, v0, u1, v1 = (q / 16 for q in r)
            self.quad(P, d, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], L, (4.5, 1.))
        self.box((x, y, z + h + .06), (2 / 16, 2 / 16, 1 / 16), top="polished_blackstone")
        self.lamps.append(((x, y, z + .2), (.25, .95, 1.0) if soul else (1., .55, .2), k))

    # ------------------------------------------------------------------ сборка
    def build(self, sky=(0, 0, 0)):
        """→ вершины: p3 n3 uv2 слой свет3 ao ex2 (15 чисел) и свет-сетка."""
        g = np.pad(self.g, 1)
        solid = g > 0
        L = np.zeros((*g.shape, 3))
        for i, d in enumerate(self.defs):
            if d and d["light"]:
                L[g == i] = d["light"]
        for p, c, k in self.lamps:
            q = tuple(np.floor(np.array(p) - self.lo).astype(int) + 1)
            if all(0 <= a < b for a, b in zip(q, g.shape)):
                L[q] = np.maximum(L[q], np.array(c) * k)
        lz = getattr(self, "lz", None)                              # большой город: свет считается только у земли
        Lz, so = (L[:, :, :lz].astype("f4"), solid[:, :, :lz]) if lz else (L, solid)
        src = Lz.copy()
        for _ in range(22):
            m = Lz.copy()
            for ax in range(3):
                for s in (1, -1):
                    m = np.maximum(m, np.roll(Lz, s, ax) * .80)
            m[so] = src[so]
            Lz = m
        if lz:
            L[:, :, :lz] = Lz
        else:
            L = Lz
        self.L = L
        out = []
        lo = self.lo - 1
        E = np.array([d["e"] if d else 0 for d in self.defs])
        RF = np.array([d["refl"] if d else 0 for d in self.defs])
        AN = np.array([d["anim"] if d else 0 for d in self.defs])
        inner = np.zeros_like(solid)
        inner[1:-1, 1:-1, 1:-1] = True
        for d, a, b in DIRS:
            d, a, b = (np.array(q) for q in (d, a, b))
            f = solid & inner & ~np.roll(solid, tuple(-d), (0, 1, 2))
            c = np.argwhere(f)
            if not len(c):
                continue
            k = g[f]
            lay = np.array([0 if q is None else (q["t"] if d[2] > 0 else q["b"] if d[2] < 0 else q["s"]) for q in self.defs])[k]
            o = c + d
            at = lambda A, q: A[np.clip(q[:, 0], 0, g.shape[0] - 1), np.clip(q[:, 1], 0, g.shape[1] - 1), np.clip(q[:, 2], 0, g.shape[2] - 1)]     # noqa: E731
            V = []
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                q = [o, o + a * su, o + b * sv, o + a * su + b * sv]
                s = [at(solid, r) for r in q]
                ao = np.where(s[1] & s[2], 0, 3 - s[1].astype(int) - s[2] - s[3])
                w = np.stack([~r for r in s], -1).astype(float) + 1e-6
                li = sum(at(L, r) * w[:, i:i + 1] for i, r in enumerate(q)) / w.sum(1, keepdims=True)
                p = c + lo + .5 + d * .5 + a * .5 * su + b * .5 * sv
                uv = np.broadcast_to([(su + 1) / 2, 1 - (sv + 1) / 2], (len(c), 2))
                ex = np.stack([np.where(E[k] > 0, E[k], RF[k] * (d[2] > 0)), np.where(E[k] > 0, 1 + AN[k], 0)], 1)
                V.append(np.hstack([p, np.broadcast_to(d, p.shape), uv, lay[:, None], li, AOV[ao][:, None], ex]))
            V = np.stack(V, 1)
            flip = V[:, 0, 12] + V[:, 2, 12] < V[:, 1, 12] + V[:, 3, 12]           # диагональ — чтобы тень в углу не ломалась
            T = np.where(flip[:, None, None], V[:, [1, 2, 3, 1, 3, 0]], V[:, [0, 1, 2, 0, 2, 3]])
            out.append(T.reshape(-1, 15))
        if len(self.extra):
            e = np.asarray(self.extra)
            q = np.clip(np.floor(e[:, 9:12] - self.lo).astype(int) + 1, 0, np.array(g.shape) - 1)
            li = L[q[:, 0], q[:, 1], q[:, 2]]
            out.append(np.hstack([e[:, :9], li, e[:, 12:15]]))
        return np.vstack(out).astype("f4")


# ================================================================== зал
def hall(B):
    s = Set((-18, -16, -4), (18, 18, 16), B, 3)
    X, Y, Z = s.X + .5, s.Y + .5, s.Z + .5
    db, dc = s.block("deepslate_bricks"), s.block("cracked_deepslate_bricks")
    dt, dk = s.block("deepslate_tiles"), s.block("cracked_deepslate_tiles")
    cob, dp = s.block("cobbled_deepslate"), s.block("deepslate", "deepslate_top")
    pb, ch = s.block("polished_blackstone_bricks"), s.block("chiseled_deepslate")
    fl = [(s.block("deepslate_tiles", refl=.75), 5), (s.block("polished_deepslate", refl=1.0), 4), (s.block("cracked_deepslate_tiles", refl=.6), 2),
          (s.block("polished_blackstone", refl=1.1), 1.5)]
    lava = s.block("lava", light=(1.0, .36, .07), e=2.7, anim=True)
    mag = s.block("magma", light=(.45, .11, .02), e=.9)
    pi, bi, ic = s.block("packed_ice#a08d7c", refl=1.6), s.block("blue_ice#a08d7c", refl=1.6), s.block("packed_ice#7c6e64", refl=1.6)
    W = (-14, 14, -13, 10)
    ins = (X > W[0]) & (X < W[1]) & (Y > W[2]) & (Y < W[3])
    s.mix(Z < 0, *fl, seed=1, sc=2.2, grain=.65)
    s.mix((Z > 0) & ~ins, (db, 5), (dc, 2), (dt, 2), (cob, 1.5), (dp, 1.5), seed=2)
    # свод с проломом: сверху бьёт холодный свет
    vault = 12.5 - 3.2 * (np.abs(X) / 14) ** 2.2
    hole = np.hypot((X + 1.) / 1.15, Y + 2.5) + 1.6 * (s.noise(2.2, 8) - .5) * 2
    s.mix(ins & (Z > vault) & (hole > 4.4), (db, 4), (dc, 2), (dt, 3), (cob, 2), seed=3)
    # пилястры
    for y in (-10, -4, 2, 8):
        for x in (-13, 12):
            m = (s.X >= x) & (s.X < x + 2) & (s.Y >= y) & (s.Y < y + 2) & (Z > 0) & (Z < 11)
            s.mix(m, (s.block("polished_basalt_side", "polished_basalt_top"), 5), (pb, 1), seed=4)
            m2 = m & ((Z < 1) | (Z > 8.9))
            s.g[m2] = ch
    # задняя стена: рваные проломы, за ними лава
    nz = s.noise(3.4, 21) * .65 + s.noise(1.7, 22) * .35
    back = (Y > 9) & (Y < 12) & (np.abs(X) < 14) & (Z > 0) & (Z < 12)
    cut = nz + .16 * np.exp(-((np.abs(X) - 4.6) / 3.4) ** 2) - .02 * np.abs(Z - 5)
    open_ = back & (cut > .585)
    s.g[open_] = 0
    s.mix(back & (cut > .545) & (cut <= .585), (mag, 3), (s.block("blackstone", "blackstone_top"), 4), seed=5)
    s.g[(Y > 12) & (Y < 14) & (np.abs(X) < 14) & (Z > -1) & (Z < 12)] = lava
    s.g[(Y > 14)] = db
    # лавопады и русло
    for x, w in ((-9, 2), (6, 2), (10, 1)):
        m = (s.X >= x) & (s.X < x + w) & (s.Y == 9) & (Z > -1) & (Z < 9.5 + .6 * (s.X - x))
        s.g[m] = lava
    riv = (Z < 0) & (Z > -1) & (np.abs(Y - 8.4 - .9 * np.sin(X * .55)) < 1.1) & (np.abs(X) < 14)
    s.g[riv] = lava
    s.mix((Z < 0) & (Z > -1) & (np.abs(Y - 8.4 - .9 * np.sin(X * .55)) >= 1.1) & (np.abs(Y - 8.4 - .9 * np.sin(X * .55)) < 1.9) & (np.abs(X) < 14),
          (mag, 2), (s.block("blackstone", "blackstone_top"), 3), seed=6)
    # наледь на полу вокруг пленников и по стенам
    r = np.hypot(X, Y - .5)
    icy = (Z < 0) & (Z > -1) & (r + 3.4 * (s.noise(2.0, 31) - .5) * 2 < 5.4) & ~riv
    s.mix(icy, (pi, 4), (bi, 3), (ic, 2), seed=7, sc=2.)
    w = (Z > 0) & (Y < 7) & (s.g > 0) & (s.noise(2.6, 41) + .05 * (Z < 3) > .70)
    s.mix(w, (pi, 3), (bi, 2), seed=8)
    # сосульки, цепи, фонари
    rg = s.rng
    for _ in range(46):
        x, y = rg.uniform(-12, 12), rg.uniform(-11, 6)
        if np.hypot((x + 1) / 1.15, y + 2.5) < 5.0:
            continue
        z1 = 12.0 - 3.2 * (abs(x) / 14) ** 2.2
        h = rg.uniform(.8, 2.8)
        n = 5
        for i in range(n):
            a = .30 * (1 - i / n) + .03
            s.box((x, y, z1 - h * (i + .5) / n), (a, a, h / n / 2), rot("z", 13 * i), top="packed_ice#7f97b8", ex=(0, 0))
    for x, y, z in ((-6.5, 3.5, 5.2), (5.2, 5.6, 4.4), (8.5, -1.5, 5.8), (-9.5, -3., 4.6)):
        s.chain(x, y, 11, z)
    for x, y in ((-3.2, 6.2), (3.6, 6.6), (11, 3), (-11, .5), (-6, 6.8), (7.6, 4.2), (10, -7), (-10.4, -7.6)):           # обломки стен
        for _ in range(6):
            q = rg.uniform(.16, .5)
            s.box((x + rg.normal() * .8, y + rg.normal() * .7, q * .72), (q, q * rg.uniform(.7, 1.1), q), rot("z", rg.uniform(0, 90)) @ rot("x", rg.uniform(-28, 28)) @ rot("y", rg.uniform(-28, 28)),
                  top=rg.choice(["deepslate_bricks", "cracked_deepslate_tiles", "cobbled_deepslate", "deepslate_tiles"]))
    return s


# ================================================================== руины
CRATER = (0.0, 1.0, 2.5)                                             # куда ударит Херобрин: x, y, радиус


def ruins(B, crater=False):
    s = Set((-26, -30, -7), (26, 40, 26), B, 11)
    X, Y, Z = s.X + .5, s.Y + .5, s.Z + .5
    sb, sc = s.block("stone_bricks"), s.block("cracked_stone_bricks")
    ms, cs = s.block("mossy_stone_bricks"), s.block("chiseled_stone_bricks")
    pa, an = s.block("polished_andesite"), s.block("andesite")
    tb, ct = s.block("tuff_bricks"), s.block("chiseled_tuff_bricks", "chiseled_tuff_bricks_top")
    w1 = [(sb, 6), (sc, 2.5), (tb, 3), (an, 1.5), (ms, 1.2)]
    # остров под руинами
    edge = np.maximum(np.abs(X) / 21, np.abs(Y - 4) / 29) + .10 * (s.noise(5, 3) - .5) * 2
    base = (Z < 0) & (edge < 1 + .06 * Z)
    s.mix(base, (s.block("stone_bricks"), 3), (an, 2), (s.block("tuff"), 2), seed=1)
    fl = (Z < 0) & (Z > -1) & (edge < 1)
    s.mix(fl, (s.block("stone_bricks", refl=.55), 5), (s.block("smooth_stone", refl=.95), 4), (s.block("polished_andesite", refl=.9), 3),
          (s.block("cracked_stone_bricks", refl=.4), 2), (s.block("polished_tuff", refl=.8), 2), seed=2, sc=2.6, grain=.55)
    g1 = s.block("dirt", "grass_block_top#6a9a78")
    s.mix(fl & (s.noise(3.2, 17) + .012 * np.abs(X) > .73), (g1, 4), (s.block("moss_block#a8c0b4"), 3), seed=3)
    # фиолетовая дорожка, местами истлела
    car = fl & (np.abs(X) < 2.5) & (s.noise(2.4, 23) < .66)
    s.g[car] = s.block("purple_wool#9a8fb0")
    s.g[car & (np.abs(X) > 1.5) & (s.rng.random(s.n) < .9)] = s.block("purple_concrete#a79ac0", refl=.5)
    # ступени и помост
    for i in range(3):
        s.mix((Z > i) & (Z < i + 1) & (Y > 13 + 1.0 * i) & (Y < 30) & (np.abs(X) < 9.5 - .8 * i), (sb, 5), (sc, 2), (s.block("polished_andesite"), 3), seed=4 + i)
    s.g[(Z > 2) & (Z < 3) & (Y > 15) & (Y < 30) & (np.abs(X) < 1.6)] = s.block("purple_wool#9a8fb0")
    for i in range(2):
        s.g[(Z > i) & (Z < i + 1) & (Y > 13 + i) & (Y < 14 + i) & (np.abs(X) < 2)] = s.block("purple_wool#9a8fb0")
    # стены: столбы, арки, рваный верх
    for sx in (-1, 1):
        x0 = 13.0
        ax = np.abs(X) * (np.sign(X) == sx)
        wall = (ax > x0) & (ax < x0 + 2) & (Y > -22) & (Y < 32) & (Z > 0)
        top = 7.5 + (6.5 if sx < 0 else 4.0) * np.sin(Y * .16 + (0 if sx < 0 else 2.2)) + 5 * (s.noise(4.5, 51 + sx) - .5) * 2 + 2.2 * s.rng.random(s.n[:2])[:, :, None]
        per = np.mod(Y + 1, 6.0)
        arch = (per > 1.5) & (per < 5.5) & (Z < 4.5 + np.sqrt(np.clip(4 - (per - 3.5) ** 2, 0, 4)))
        win = (per > 2.5) & (per < 4.5) & (Z > 8.5) & (Z < 11.5)
        fall = s.noise(3.1, 61 + sx) > .80
        m = wall & (Z < top) & ~arch & ~win & ~fall
        s.mix(m, *w1, seed=10 + sx, grain=.6)
        pil = (ax > x0 - 1) & (ax < x0 + 2) & (per < 1.5 + .01) & (Y > -22) & (Y < 32) & (Z > 0) & (Z < top + 1.5)
        s.mix(pil, (tb, 4), (sb, 4), (sc, 1), seed=20 + sx)
        s.g[pil & ((Z < 1) | ((Z > 6) & (Z < 7)))] = cs
        back = (ax > x0 + 4) & (ax < x0 + 6) & (Z > 0) & (Z < top * .6) & (s.noise(5, 71 + sx) > .5) & (Y > -14) & (Y < 26)
        s.mix(back, *w1, seed=30 + sx)
    # разбитое кольцо врат за помостом
    cx, cz, R = 0.0, 11.0, 7.6
    q = np.hypot(X - cx, Z - cz)
    an_ = np.degrees(np.arctan2(Z - cz, X - cx))
    ring = (np.abs(q - R) < 1.15) & (Y > 27) & (Y < 29) & (Z > 3) & ~((an_ > 18) & (an_ < 62) & (s.noise(1.6, 81) > .32))
    s.mix(ring, (s.block("blackstone", "blackstone_top"), 3), (s.block("polished_blackstone_bricks"), 4), (s.block("nether_bricks"), 3), (s.block("crying_obsidian", light=(.30, .10, .55), e=.7), 1.2), seed=40)
    sp = (np.abs(q - R - 1.8) < .75) & (Y > 27) & (Y < 28) & (np.mod(an_, 30) < 9) & (Z > 3)
    s.g[sp] = s.block("polished_blackstone_bricks")
    for x, y, z, h in ((8.6, 27.6, 15.6, .8), (9.6, 28.3, 14.2, .5), (7.2, 28., 17.4, .6), (10.6, 27.8, 16.6, .35), (8.4, 27.4, 18.6, .4), (6.1, 27.7, 16.2, .3), (11.4, 28.2, 18.2, .25)):
        s.box((x, y, z), (h, h * .8, h), rot("z", 31 * x) @ rot("x", 17 * z), top="blackstone")       # осколки кольца висят в воздухе
    # сломанные столбы вдоль дорожки
    for x, y, h in ((-7, -14, 3), (6, -14, 5), (-7, 9, 6), (6, 9, 2), (-7, -3, 1), (6, -6, 1)):
        m = (s.X >= x) & (s.X < x + 2) & (s.Y >= y) & (s.Y < y + 2) & (Z > 0) & (Z < h + s.rng.integers(0, 2, s.n[:2])[:, :, None])
        s.mix(m, (sb, 3), (tb, 3), (sc, 2), seed=50 + y)
        s.g[m & (Z < 1)] = ct
    p = (s.X == -14) & (s.Y == -9) & (Z > 0) & (Z < 8)               # столб под фонарь: стена тут обвалилась
    s.g[p] = np.where((Z[p] // 1) % 3 == 1, tb, sb)
    # куски стен, которые ни на чём не держатся, — убрать (кроме кольца врат)
    lab, n = ndimage.label(s.g > 0)
    for k, c in enumerate(ndimage.find_objects(lab), 1):
        m = lab[c] == k
        if m.sum() < 10 and c[1].start + s.lo[1] < 16 + 3:
            s.g[c][m] = 0
    # фонари душ
    for x, y in ((-3.5, 12.4), (3.5, 12.4)):
        s.box((x, y, .5), (.5, .5, .5), top="chiseled_stone_bricks")
        s.lantern(x, y, 1.0, k=1.0)
    for x, y, z in ((-12.4, -8.5, 4.4), (12.4, 3.5, 4.8), (-12.4, 3.5, 4.2), (12.4, -8.5, 5.)):
        s.chain(x, y, z + 2.6, z + .55)
        s.lantern(x, y, z, k=1.0)
        s.box((np.sign(x) * 12.72, y, z + 2.68), (.52, .14, .14), top="polished_blackstone_bricks")                # балка из стены держит цепь
    rg = s.rng
    names = ["stone_bricks", "cracked_stone_bricks", "andesite", "tuff_bricks", "mossy_stone_bricks"]
    for _ in range(150):                                             # обломки у стен
        sx = rg.choice([-1, 1])
        x, y = sx * (11.6 - abs(rg.normal()) * 1.6), rg.uniform(-21, 12)
        q = rg.uniform(.14, .5)
        s.box((x, y, q * .7), (q, q * rg.uniform(.6, 1.1), q * rg.uniform(.6, 1)), rot("z", rg.uniform(0, 90)) @ rot("x", rg.uniform(-30, 30)) @ rot("y", rg.uniform(-30, 30)), top=rg.choice(names))
    for x, y, a, l in ((-9.2, -9.5, 24, 2.6), (8.8, 5.5, -32, 2.2)):   # поваленные колонны
        s.box((x, y, .62), (l, .62, .62), rot("z", a) @ rot("y", 3), top="tuff_bricks", side="chiseled_tuff_bricks")
    G = s.g[:, :, -s.lo[2] - 1]
    for i, j in np.argwhere((G == g1) | (G == s.block("moss_block#a8c0b4"))):
        if s.g[i, j, -s.lo[2]] == 0 and rg.random() < .42:
            x, y = i + s.lo[0] + .5, j + s.lo[1] + .5
            if abs(x) > 3.4 or abs(y) > 11:
                s.cross(x, y, 0, "fern#8fd6a0" if rg.random() < .5 else "short_grass#8fd6a0", rg.uniform(.6, .95))
    # лианы на стенах
    V = s.B("vine#6fae84")
    for sx in (-1, 1):
        for y in np.arange(-21, 30):
            for z in range(1, 11):
                i = tuple(np.array([(-14 if sx < 0 else 13) - s.lo[0], y - s.lo[1], z - s.lo[2]]))
                if s.g[i] and vnoise(np.array(y), np.array(z * .45), np.array(sx * 7.), 2.3, 91) > .62:
                    x = sx * (13 - .03)
                    s.quad([(x, y, z), (x, y + 1, z), (x, y + 1, z + 1), (x, y, z + 1)], (-sx, 0, 0), [(0, 1), (1, 1), (1, 0), (0, 0)], V)
    if crater:
        x0, y0, R = CRATER
        r = np.hypot(X - x0, Y - y0) + .7 * (s.noise(1.3, 95) - .5) * 2
        s.g[(r < R) & (Z < 0) & (Z > -1)] = 0
        for ring_, m, up in ((R + .15, 16, .05), (R + .95, 15, .0), (R - .55, 11, -.72)):
            for i in range(m):                                       # вздыбленные плиты вокруг
                a = 2 * np.pi * (i + rg.uniform(-.25, .25)) / m
                t = rg.uniform(14, 34) if up > -.1 else rg.uniform(-10, 24)
                q = rg.uniform(.30, .50)
                s.box((x0 + ring_ * np.cos(a), y0 + ring_ * np.sin(a), up + q * np.sin(np.radians(t)) * .55 - .02), (q, q * rg.uniform(.7, 1.), .22),
                      rot("z", np.degrees(a)) @ rot("y", -t) @ rot("x", rg.uniform(-9, 9)), top=rg.choice(["smooth_stone", "stone_bricks", "polished_andesite", "cracked_stone_bricks", "purple_wool#9a8fb0"]), side="stone_bricks")
    return s


# --------------------------------------------------------------- дали
def hills(seed=5):
    """Тёмный лес и горы вокруг руин: pos3 nrm3 rgb3, секторы по азимуту."""
    rng = np.random.default_rng(seed)
    C, N = 6, 160
    xs = (np.arange(N) - N / 2) * C
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    z = np.zeros_like(X)
    R = np.hypot(X, Y)
    k = np.clip((R - 60) / 300, 0, 1)
    ridge = 1 - np.abs(vnoise(X, Y, z, 130., 3) - .5) * 2
    H = np.round((k * k * (3 - 2 * k) * (120 * ridge ** 2.2 + 26 * vnoise(X, Y, z, 45., 4)) + 9 * vnoise(X, Y, z, 30., 6)) / 2) * 2 - 19
    out = []

    def quads(P, n, c):
        t = P[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3)
        out.append(np.hstack([t, np.broadcast_to(np.array(n, float), t.shape), np.repeat(c, 6, 0)]))
    v = .85 + .3 * rng.random(H.shape)
    col = np.stack([.13 * v, .20 * v, .17 * v], -1)
    rock = H > 34 + 14 * vnoise(X, Y, z, 20., 8)
    col[rock] = (np.array([.27, .28, .33]) * v[..., None])[rock]
    snow = H > 62 + 16 * vnoise(X, Y, z, 24., 9)
    col[snow] = (np.array([.72, .78, .90]) * v[..., None])[snow]
    m = (R < 480) & (R > 34)
    i, j = np.nonzero(m)
    x, y, h = xs[i], xs[j], H[i, j]
    quads(np.stack([np.stack([x + a * C, y + b * C, h], -1) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], 1), (0, 0, 1), col[i, j])
    for di, dj, (a, b) in ((1, 0, ((1, 0), (1, 1))), (-1, 0, ((0, 1), (0, 0))), (0, 1, ((1, 1), (0, 1))), (0, -1, ((0, 0), (1, 0)))):
        nb = H[(i + di) % N, (j + dj) % N]
        s = h > nb
        P = np.stack([np.stack([x + p[0] * C, y + p[1] * C, zz], -1) for p, zz in ((a, nb), (b, nb), (b, h), (a, h))], 1)[s]
        quads(P, (di, dj, 0), col[i, j][s] * .8)
    # ели: сужающиеся ярусы
    tm = m & ~snow & (R < 270) & (rng.random(H.shape) < np.where(rock, .12, .80) * np.clip(1.25 - R / 300, .3, 1))
    i, j = np.nonzero(tm)
    n = len(i)
    sc = rng.uniform(1.0, 2.1, n)
    cx, cy, h = xs[i] + C / 2 + rng.uniform(-2, 2, n), xs[j] + C / 2 + rng.uniform(-2, 2, n), H[i, j]
    q = .7 + .6 * rng.random(n)
    for w, z0, z1, sh in ((2.1, .6, 4., .8), (1.45, 4., 6.6, .95), (.8, 6.6, 9.4, 1.15)):
        c = np.stack([.060 * q, .115 * q, .105 * q], -1) * sh
        for nr, cs in (((0, 0, 1), ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))), ((1, 0, 0), ((1, -1, 0), (1, 1, 0), (1, 1, 1), (1, -1, 1))),
                       ((-1, 0, 0), ((-1, 1, 0), (-1, -1, 0), (-1, -1, 1), (-1, 1, 1))), ((0, 1, 0), ((1, 1, 0), (-1, 1, 0), (-1, 1, 1), (1, 1, 1))), ((0, -1, 0), ((-1, -1, 0), (1, -1, 0), (1, -1, 1), (-1, -1, 1)))):
            quads(np.stack([np.stack([cx + e[0] * w * sc, cy + e[1] * w * sc, h + (z1 if e[2] else z0) * sc], -1) for e in cs], 1), nr, c)
    # башни вдали
    for x, y, w, ht in ((-70, 120, 5, 46), (-58, 126, 4, 30), (92, 150, 6, 58), (104, 140, 4, 34), (40, 190, 5, 44), (-130, 60, 6, 40)):
        for (a, b, z0, z1) in ((w, w, -12, ht), (w + 1.2, w + 1.2, ht, ht + 3)):
            for nr, cs in (((0, 0, 1), ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))), ((1, 0, 0), ((1, -1, 0), (1, 1, 0), (1, 1, 1), (1, -1, 1))),
                           ((-1, 0, 0), ((-1, 1, 0), (-1, -1, 0), (-1, -1, 1), (-1, 1, 1))), ((0, 1, 0), ((1, 1, 0), (-1, 1, 0), (-1, 1, 1), (1, 1, 1))), ((0, -1, 0), ((-1, -1, 0), (1, -1, 0), (1, -1, 1), (-1, -1, 1)))):
                quads(np.array([[(x + e[0] * a, y + e[1] * b, z1 if e[2] else z0) for e in cs]], float), nr, np.array([[.11, .12, .16]]))
    v = np.vstack(out).astype("f4")
    c = v.reshape(-1, 6, 9)
    az = ((np.arctan2(c[:, 0, 0], c[:, 0, 1]) / (2 * np.pi) + .5) * 24).astype(int) % 24
    o = np.argsort(az, kind="stable")
    return c[o].reshape(-1, 9), np.searchsorted(az[o], np.arange(25))


if __name__ == "__main__":
    import time
    B = gear.Blocks()
    for f in (hall, ruins, lambda b: ruins(b, True)):
        t = time.time()
        q = f(B)
        v = q.build()
        print(v.shape, "граней", len(v) // 6, "отдельных", len(q.extra) // 6, round(time.time() - t, 1), "с")
    print(hills()[0].shape, len(B.img))
