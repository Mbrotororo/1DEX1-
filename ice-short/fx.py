"""Эффекты: глыбы и осколки льда, искры, дым и ауры, следы клинков, летящие блоки, молнии.

Всё — функции мирового времени, поэтому замедление получается само собой."""
import numpy as np
from scipy.spatial import ConvexHull
import move

G9 = 9.81


def _hull(p):
    """Выпуклая глыба → треугольники с нормалями и барицентриками (для светлых рёбер)."""
    h = ConvexHull(p)
    c = p.mean(0)
    o = []
    for s in h.simplices:
        a, b, d = p[s]
        n = np.cross(b - a, d - a)
        n /= np.linalg.norm(n) + 1e-12
        if n @ (a - c) < 0:
            b, d, n = d, b, -n
        for q, e in ((a, (1, 0, 0)), (b, (0, 1, 0)), (d, (0, 0, 1))):
            o.append((*q, *n, *e))
    return np.array(o)


NSH = 12


def ice_shapes(seed=4):
    """12 форм осколков (≈1 м, тонкие) и 5 глыб в метрах (12–15 — вокруг пленников, 16 — шип)."""
    r = np.random.default_rng(seed)
    out = []
    for i in range(NSH):
        n = r.integers(5, 8)
        a = np.sort(r.uniform(0, 2 * np.pi, n))
        k = np.array([1., r.uniform(.35, .9), 1.])
        q = np.stack([np.cos(a), np.sin(a), 0 * a], 1) * r.uniform(.34, .5, (n, 1)) * k
        th = r.uniform(.05, .16) if i < 8 else r.uniform(.22, .4)
        p = np.vstack([q + (0, 0, th / 2), q * r.uniform(.7, 1.02, (n, 1)) - (0, 0, th / 2)]) + r.normal(size=(2 * n, 3)) * .018
        out.append(_hull(p))
    for i in range(4):
        p = []
        for z, k in ((0, 1.10), (.35, 1.05), (1.1, 1.0), (1.9, .92), (2.35, .62), (2.62, .22)):
            m = 7 if z < 2.3 else 4
            a = 2 * np.pi * (np.arange(m) + r.uniform(-.28, .28, m)) / m + r.uniform(0, 6)
            p.append(np.stack([np.cos(a) * .80 * k * r.uniform(.9, 1.1, m), np.sin(a) * .66 * k * r.uniform(.9, 1.1, m), z + r.uniform(-.08, .08, m) * (z > 0)], 1))
        out.append(_hull(np.vstack(p)))
    p = []
    for z, k in ((0, 1), (.5, .85), (1., .5), (1.35, .05)):
        a = 2 * np.pi * (np.arange(5) + r.uniform(-.3, .3, 5)) / 5
        p.append(np.stack([np.cos(a) * .24 * k, np.sin(a) * .24 * k, np.full(5, z)], 1))
    out.append(_hull(np.vstack(p)))
    return out


def rotv(ax, a):
    """Матрицы поворота вокруг осей ax (N×3) на углы a (N)."""
    c, s = np.cos(a)[:, None, None], np.sin(a)[:, None, None]
    x, y, z = ax.T
    o = np.zeros_like(x)
    K = np.stack([np.stack([o, -z, y], -1), np.stack([z, o, -x], -1), np.stack([-y, x, o], -1)], 1)
    return np.eye(3) + s * K + (1 - c) * (K @ K)


def inst(p, R, s, mi):
    """Экземпляры 3×4 + 4 своих числа."""
    n = len(p)
    m = R * np.reshape(s, (-1, 1, 1)) if np.ndim(s) < 2 else R * s[:, None, :]
    return np.hstack([np.concatenate([m, p[:, :, None]], 2).reshape(n, 12), mi])


class Bodies:
    """Твёрдые обломки: полёт, вращение, отскоки от пола, отталкивание от бойцов. Считаем заранее."""

    def __init__(self, p, v, size, w, t0, dur=4., *, e=.28, drag=.25, fric=.55, avoid=(), floor=0., low=.32, hz=120, seed=0):
        r = np.random.default_rng(seed)
        n = len(p)
        self.t0, self.hz, self.n = t0, hz, n
        self.ax = r.normal(size=(n, 3))
        self.ax /= np.linalg.norm(self.ax, axis=1, keepdims=True)
        p, v, w = p.copy(), v.copy(), w.copy()
        a = r.uniform(0, 6.28, n) * 1.
        h = size * low
        P, A = [p.copy()], [a.copy()]
        dt = 1 / hz
        for k in range(int(dur * hz)):
            v[:, 2] -= G9 * dt
            v *= 1 - drag * dt
            p = p + v * dt
            hit = p[:, 2] < floor + h
            p[hit, 2] = (floor + h)[hit] if np.ndim(floor) else floor + h[hit]
            f = hit & (v[:, 2] < 0)
            v[f, 2] *= -e
            v[f, :2] *= fric
            w[f] *= .45
            st = f & (np.abs(v[:, 2]) < .5)
            v[st] = 0
            w[st] *= .5
            for q, rad in avoid:                                    # не пролетать сквозь людей
                q = np.asarray(q(t0 + k * dt) if callable(q) else q, float)
                d = p[:, :2] - q[:2]
                l = np.hypot(*d.T)
                R = rad + size * .5
                m = (l < R) & (p[:, 2] < q[2] + 2.0) & (p[:, 2] > q[2] - .2)
                if m.any():
                    u = d[m] / np.maximum(l[m], 1e-3)[:, None]
                    p[m, :2] += u * (R[m] - l[m])[:, None]
                    vn = (v[m, :2] * u).sum(1)
                    v[m, :2] -= u * np.minimum(vn, 0)[:, None] * 1.3
            a = a + w * dt
            P.append(p.copy())
            A.append(a.copy())
        self.P, self.A, self.size = np.array(P, "f4"), np.array(A, "f4"), size

    def at(self, t):
        x = np.clip((t - self.t0) * self.hz, 0, len(self.P) - 1.001)
        i = int(x)
        f = x - i
        return self.P[i] * (1 - f) + self.P[i + 1] * f, rotv(self.ax, self.A[i] * (1 - f) + self.A[i + 1] * f)


class Burst:
    """Глыбы лопаются: осколки разлетаются от каждого пленника."""

    def __init__(self, centers, t0, n=230, seed=1, power=1.0, avoid=()):
        r = np.random.default_rng(seed)
        P, V, S = [], [], []
        for c in centers:
            a = r.uniform(0, 2 * np.pi, n)
            z = r.uniform(.05, 2.4, n)
            u = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
            P.append(np.asarray(c) + u * r.uniform(.45, .8, (n, 1)) + np.stack([0 * z, 0 * z, z], 1))
            sp = r.gamma(2.2, 1.25, n) * power
            v = u * sp[:, None] + r.normal(size=(n, 3)) * .7
            v[:, 2] = (z - .7) * 1.7 * power + r.uniform(.2, 3.6, n) * power
            V.append(v)
            S.append(np.clip(.055 * (r.random(n) + .02) ** -.62, .06, .62))
        self.S = np.concatenate(S)
        m = len(self.S)
        self.b = Bodies(np.vstack(P), np.vstack(V), self.S, r.normal(size=m) * 7 / (1 + self.S * 4), t0, avoid=avoid, low=.20, seed=seed + 1, e=.25)
        self.k = r.integers(0, NSH, m)
        self.mi = np.stack([r.random(m) * 9, np.zeros(m), r.uniform(.05, .34, m), r.uniform(.05, .12, m)], 1)
        # ледяная крошка
        q = 1700
        i = r.integers(0, len(centers), q)
        a = r.uniform(0, 2 * np.pi, q)
        u = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        self.dp = np.array(centers)[i] + u * r.uniform(.3, .9, (q, 1)) + np.stack([0 * a, 0 * a, r.uniform(0, 2.5, q)], 1)
        self.dv = u * r.gamma(1.8, 1.6, (q, 1)) * power + r.normal(size=(q, 3)) * .9 + np.array([0, 0, 1.6])
        self.dr = r.uniform(.003, .0095, q)
        self.db = r.uniform(.35, 2.6, q)
        self.t0 = t0

    def ice(self, t):
        p, R = self.b.at(t)
        a = inst(p, R, self.S, self.mi)
        return {k: a[self.k == k] for k in range(NSH)}

    def dust(self, t, gain=1.0):
        d = max(t - self.t0, 0)
        k = 1.4
        p = self.dp + self.dv * (1 - np.exp(-k * d)) / k
        p[:, 2] = np.abs(p[:, 2] - 1.1 * d * d) + .02
        n = len(p)
        c = np.array([.62, .86, 1.0]) * (self.db * gain * 2.2)[:, None]
        return np.hstack([p, self.dr[:, None], np.zeros((n, 4)), c, np.zeros((n, 1))])


def motes(t, eye, fwd, n=120, col=(.6, .8, 1.), k=1.0, size=(.002, .006), box=7., v=(.12, .05, -.06), seed=5):
    """Пылинки/снежинки в воздухе вокруг камеры."""
    r = np.random.default_rng(seed)
    p = r.random((n, 3)) * box + np.array(v) * t + .10 * np.sin(t * r.uniform(.5, 1.6, (n, 3)) + r.uniform(0, 6, (n, 3)))
    c = np.asarray(eye) + np.asarray(fwd) * box * .5 - box / 2
    p = (p - c) % box + c
    a = r.uniform(.3, 1.6, n) * k
    o = (p[:, 2] > .03) & (np.linalg.norm(p - np.asarray(eye), axis=1) > 1.1)
    q = np.hstack([p, r.uniform(*size, (n, 1)), np.zeros((n, 4)), np.array(col) * a[:, None], np.zeros((n, 1))])
    return q[o]


SPK = dict(fire=((6., 3.2, 1.1), (3.2, .7, .10)), ice=((3.2, 5., 6.5), (.5, 1.4, 3.2)), violet=((5., 3.2, 7.), (1.4, .3, 3.2)), red=((7., 2.4, 1.6), (3.2, .25, .10)), white=((6., 6., 6.4), (2.2, 2.6, 3.4)))


def sparks(t, t0, p, *, n=110, d=(0, 0, .5), spread=1.0, speed=(2, 11), kind="fire", life=.6, seed=0, w=.0075):
    """Сноп искр из точки удара: чертой вдоль скорости, с отскоком от пола."""
    a = t - t0
    if a < 0 or a > life * 1.3:
        return np.zeros((0, 12))
    r = np.random.default_rng(seed + int(t0 * 977) % 9999)
    v = r.normal(size=(n, 3)) * spread + np.asarray(d, float) * 1.6
    v = v / np.linalg.norm(v, axis=1, keepdims=True) * (speed[0] + (speed[1] - speed[0]) * r.random((n, 1)) ** 1.8)
    k = 3.4
    L = life * r.uniform(.35, 1.25, n)
    q = np.asarray(p, float) + v * (1 - np.exp(-k * a)) / k
    q[:, 2] -= 4.2 * a * a
    vv = v * np.exp(-k * a) - np.array([0, 0, 8.4 * a])
    fl = q[:, 2] < .015
    q[fl, 2] = .015 + np.abs(q[fl, 2] - .015) * .3
    f = np.clip(1 - a / L, 0, 1)
    o = f > 0
    c0, c1 = (np.array(c) for c in SPK[kind])
    c = c1 + (c0 - c1) * (f[:, None] ** 2)
    return np.hstack([q, np.full((n, 1), w), vv * .014, np.zeros((n, 1)), c * f[:, None] ** .7, np.zeros((n, 1))])[o]


def flash(t, t0, p, *, r=.5, col=(3, 4, 6), life=.12):
    """Вспышка-звезда в точке удара."""
    a = t - t0
    if a < 0 or a > life:
        return np.zeros((0, 12))
    f = (1 - a / life) ** 2
    out = [[*p, r * (.5 + .7 * a / life), 0, 0, 0, 0, *(np.array(col) * f * .55), 0]]
    rg = np.random.default_rng(int(t0 * 1000) % 7919)
    for _ in range(7):
        d = rg.normal(size=3)
        d /= np.linalg.norm(d)
        out.append([*p, .012, *(d * r * rg.uniform(1.6, 3.4) * (.6 + a / life)), 0, *(np.array(col) * f * 1.5), 0])
    return np.array(out)


AURA = dict(ten=((.010, .012, .018), .62, 0., 1.0), reap=((.26, .07, .55), .42, .72, 1.0), red=((.42, .035, .02), .30, .75, .7), hero=((.55, .75, 1.0), .10, .9, .5))


def aura(t, tr, kind, k=1.0, *, rate=30., life=1.15, seed=0):
    """Клубы дыма с тела бойца: рождаются на нём и отстают, когда он двигается."""
    col, al, em, up = AURA[kind]
    i = np.arange(int((t - life) * rate), int(t * rate) + 1)
    b = i / rate
    a = t - b
    ok = (a >= 0) & (a < life)
    i, b, a = i[ok], b[ok], a[ok]
    if not len(i):
        return np.zeros((0, 12))
    h = lambda q: np.modf(np.abs(np.sin(i * 12.9898 + q * 78.233 + seed * 3.1) * 43758.5453))[0]       # noqa: E731
    P, yaw = tr.pos(b)
    an = 2 * np.pi * h(1)
    z = .15 + 1.65 * h(2) ** .8
    o = np.stack([np.cos(an) * .27, np.sin(an) * .20, z], 1)
    c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    p = P + np.stack([c * o[:, 0] - s * o[:, 1], s * o[:, 0] + c * o[:, 1], o[:, 2]], 1)
    x = a / life
    p = p + np.stack([np.cos(an) * .22 * a + .10 * np.sin(a * 4 + h(3) * 6), np.sin(an) * .22 * a + .10 * np.cos(a * 3.3 + h(4) * 6), (.32 + .55 * h(5)) * a * up], 1)
    f = np.minimum(x / .16, 1) * (1 - x) ** 1.3
    n = len(i)
    return np.hstack([p, (.11 + .27 * x)[:, None], np.broadcast_to(np.array(col), (n, 3)), (al * k * f)[:, None], (h(6) * 9)[:, None], (h(7) * 6.28 + a * (h(8) - .5) * 2)[:, None], np.full((n, 1), em), np.full((n, 1), 1.7)])


def puffs(t, t0, p, *, n=40, r=.3, speed=1.6, up=.5, life=1.4, size=(.16, .7), col=(.20, .19, .24), al=.5, seed=0, ring=False, em=0., k=2.6):
    """Пыль: облако или расходящееся кольцо."""
    a = t - t0
    if a < 0 or a > life * 1.2:
        return np.zeros((0, 12))
    g = np.random.default_rng(seed + int(t0 * 311) % 5000)
    an = np.arange(n) / n * 2 * np.pi + g.uniform(0, .3, n)
    u = np.stack([np.cos(an), np.sin(an), np.zeros(n)], 1)
    s = speed * (g.uniform(.8, 1.1, n) if ring else g.uniform(.1, 1.0, n))
    L = life * g.uniform(.65, 1.2, n)
    x = np.clip(a / L, 0, 1)
    q = np.asarray(p, float) + u * (r + s * (1 - np.exp(-k * a)) / k)[:, None]
    q[:, 2] += .10 + (g.uniform(.1, 1, n) * up) * (1 - np.exp(-1.6 * a)) / 1.6 + g.uniform(0, .2, n)
    f = np.minimum(x / .06 + .2, 1) * (1 - x) ** 1.5
    return np.hstack([q, (size[0] + (size[1] - size[0]) * x ** .6 * g.uniform(.7, 1.2, n))[:, None], np.broadcast_to(np.array(col, float), (n, 3)), (al * f)[:, None], g.uniform(0, 9, (n, 1)),
                      (g.uniform(0, 6.28, n) + a * g.uniform(-.6, .6, n))[:, None], np.full((n, 1), em), np.full((n, 1), 1.5)])


# вид: (начало кромки вдоль, конец, сторона) в метрах оружия
EDGE = dict(axe=(.55, 1.02, .10), sword=(.30, 1.36, .04), katana=(.35, 1.45, .03), scythe=(.55, .88, .45), lance=(.9, 1.55, .0))


def trail(tr, kind, t, col, *, dur=.085, n=36, gain=1.0, vmin=5., vmax=15., path=1.5):
    """Светлый след за клинком — только на быстрых взмахах."""
    ts = t - np.linspace(0, dur, n)
    W = move.solve(tr.at(ts))["W"]
    y0, y1, z = EDGE[kind]
    a = (W @ np.array([0, y0, z * .4, 1.]))[:, :3]
    b = (W @ np.array([0, y1, z, 1.]))[:, :3]
    v = np.linalg.norm(np.diff(b, axis=0), axis=1) / (dur / (n - 1))
    al = np.clip((np.concatenate([v[:1], v]) - vmin) / (vmax - vmin), 0, 1) * (1 - np.arange(n) / (n - 1)) ** 1.4 * gain
    al *= np.clip(1 - np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(b, axis=0), axis=1))]) / path, 0, 1) ** 1.2 * np.clip(28. / np.maximum(np.concatenate([v[:1], v]), 1.), 0, 1)     # не длиннее полутора метров
    if al.max() < .02:
        return np.zeros((0, 9))
    out = []
    for i in range(n - 1):
        q = [(a[i], al[i], 0.), (b[i], al[i], 1.), (b[i + 1], al[i + 1], 1.), (a[i + 1], al[i + 1], 0.)]
        for j in (0, 1, 2, 0, 2, 3):
            p, k, u = q[j]
            out.append((*p, *col, k, i / n, u))
    return np.array(out)


def bolt(p, q, t, *, amp=.05, w=.006, col=(6, 1.2, .8), n=9, seed=0, hz=24.):
    """Дрожащий электрический разряд между двумя точками."""
    r = np.random.default_rng(seed + int(t * hz) * 131)
    k = np.linspace(0, 1, n)[:, None]
    m = np.asarray(p) * (1 - k) + np.asarray(q) * k
    m[1:-1] += r.normal(size=(n - 2, 3)) * amp
    c = (m[1:] + m[:-1]) / 2
    d = m[1:] - m[:-1]
    f = r.uniform(.3, 1.2)
    return np.hstack([c, np.full((n - 1, 1), w), d, np.zeros((n - 1, 1)), np.broadcast_to(np.array(col, float) * f, (n - 1, 3)), np.zeros((n - 1, 1))])


def ring(t, t0, p, *, r=7., life=.45, col=(1.5, 2.2, 3.2), n=72, w=.03, k=6., tilt=None):
    """Расходящееся светлое кольцо — ударная волна."""
    a = t - t0
    if a < 0 or a > life:
        return np.zeros((0, 9))
    R = r * (1 - np.exp(-k * a))
    f = (1 - a / life) ** 1.6
    an = np.linspace(0, 2 * np.pi, n + 1)
    u = np.stack([np.cos(an), np.sin(an), 0 * an], 1)
    if tilt is not None:
        u = u @ tilt.T
    b = R * .30 + w * 6
    o, i = np.asarray(p) + u * (R + w), np.asarray(p) + u * max(R - b, 0)
    q = np.stack([i[:-1], o[:-1], o[1:], i[:-1], o[1:], i[1:]], 1).reshape(-1, 3)
    v = np.tile([0, 1, 1, 0, 1, 0], n)
    m = len(q)
    return np.hstack([q, np.broadcast_to(np.array(col, float) * .55, (m, 3)), np.full((m, 1), f), np.zeros((m, 1)), v[:, None]])
