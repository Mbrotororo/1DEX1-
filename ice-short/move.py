"""Движение бойцов: ключевые позы, хват оружия по цели, шаги с упором ног, хват двумя руками.

Всё «запекается» на отрезок шота с шагом 1/240 с, потом читается в любой момент —
поэтому кадры можно считать в любом порядке. Углы и меш — из army-short/rig.py.
Местные оси бойца: r — вправо от него, f — вперёд, u — вверх (метры)."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
import gear                                                         # noqa: F401
import rig
from rig import _R, _T, _about
from assets import PX, HIPS, CHEST, HEAD, ARM_R, ARM_L, LEG_R, LEG_L      # noqa: F401

HZ = 240
HIP = 12 * PX                                                       # высота таза стоя
EXTRA = dict(gz=0., dip=.02, foot=1., sf=.0, sw=.30, skid=0., tw=0., twy=-.23, twx=0., twz=0., run=0., rp=1.0, rl=20., lift=0., spin=0., fr=1., fl=1., ox=0., oz=0.)
BASE = dict(rig.FIELDS, wy=0., **EXTRA)
F = list(BASE)
FI = {k: i for i, k in enumerate(F)}
ARM = ("arp", "aro", "art", "arb", "wp", "wy", "wr")
LO = np.array([-75., -25., -80., 2., -75., -75., -420.])
HI = np.array([200., 115., 80., 138., 118., 75., 420.])


def ez(k, x):
    x = np.clip(x, 0, 1)
    return {"io": lambda: x * x * (3 - 2 * x), "in": lambda: x ** 2.4, "out": lambda: 1 - (1 - x) ** 2.4, "lin": lambda: x,
            "up": lambda: 1 - (1 - x) ** 2, "dn": lambda: x * x, "in3": lambda: x ** 3.4, "back": lambda: 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2,
            "sin": lambda: .5 - .5 * np.cos(np.pi * x)}[k]()


def _pose(d, n=1):
    return {k: np.broadcast_to(np.asarray(d.get(k, BASE[k]), float), (n,)).copy() for k in F}


def _chest(p):
    """Матрицы корня и груди (px → мир) по позе."""
    n = len(p["x"])
    hips = _about(n, (0, 0, 12), _R("x", p["pitch"]) @ _R("y", p["roll"]))
    chest = hips @ _about(n, (0, 0, 15), _R("z", p["cy"]) @ _R("x", p["cp"]) @ _R("y", p["cr"]))
    root = _T(n, p["x"], p["y"], p["gz"] + p["z"] + p["hop"] - p["dip"]) @ _R("z", p["yaw"]) @ np.diag([PX, PX, PX, 1.0])
    return root, hips, chest


def _weapon(armM, p):
    n = len(p["x"])
    hand = armM @ _about(n, (-6, 0, 18), _R("x", -p["arb"])) @ _T(n, -6, 0, 14.05)
    ax = np.zeros((n, 4, 4))
    ax[:, 0, 0], ax[:, 1, 1], ax[:, 2, 2], ax[:, 3, 3] = 1, -1, -1, 1
    W = hand @ np.diag([1 / PX, 1 / PX, 1 / PX, 1.0]) @ _R("x", p["wp"]) @ _R("z", p["wy"]) @ ax @ _R("y", p["wr"])
    if "spin" in p and np.any(p["spin"] != 0):
        W = W @ _R("x", p["spin"])
    if "lift" in p and np.any(p["lift"] != 0):
        W = W.copy()
        W[:, :3, :3] = _lift(W, p["lift"]) @ W[:, :3, :3]
    if "ox" in p and (np.any(p["ox"] != 0) or np.any(p["oz"] != 0)):
        W = W.copy()
        W[:, :3, :3] = W[:, :3, :3] @ Rotation.from_rotvec(np.radians(np.stack([p["ox"], 0 * p["ox"], p["oz"]], 1))).as_matrix()
    return W


def _lift(W, deg):
    """Поворот оружия вокруг кулака вверх на deg градусов."""
    y = W[:, :3, 1]
    ax = np.stack([y[:, 1], -y[:, 0], np.zeros(len(y))], 1)
    ax /= np.maximum(np.linalg.norm(ax, axis=1, keepdims=True), 1e-6)
    a = np.radians(deg)
    c, s = np.cos(a)[:, None, None], np.sin(a)[:, None, None]
    x, y_, z = ax.T
    o = np.zeros_like(x)
    K = np.stack([np.stack([o, -z, y_], -1), np.stack([z, o, -x], -1), np.stack([-y_, x, o], -1)], 1)
    return np.eye(3) + s * K + (1 - c) * (K @ K)


_PTS = {}


def weapon_points(k):
    """Редкая сетка точек предмета (м, начало в кулаке)."""
    if k not in _PTS:
        im, grip, px = gear.weapons()[k][:3]
        v = gear.item_mesh(im, grip, px)[0][12:, :3]                # первые 12 вершин — две большие грани с прозрачными углами
        _PTS[k] = np.unique(np.round(v / .06).astype(int), axis=0) * .06
    return _PTS[k]


def local(p, v):
    """(r, f, u) бойца → мир (направление)."""
    a = np.radians(p["yaw"])
    r, f, u = v
    x, y = -r, -f                                                   # его право = −X, вперёд = −Y при yaw 0
    return np.array([np.cos(a) * x - np.sin(a) * y, np.sin(a) * x + np.cos(a) * y, u])


def aim(d, grip, dirn, edge=None, prev=None, world=False, wpn=None, ew=.5):
    """Углы правой руки, чтобы кулак был в grip, клинок смотрел по dirn (edge — куда лезвием).
    d — поза корпуса; grip/dirn в осях бойца (grip от точки под тазом) или мира."""
    q = dict(BASE, **d)
    p = _pose(q)
    if world:
        G, D, E = np.array(grip, float), np.array(dirn, float), None if edge is None else np.array(edge, float)
    else:
        o = np.array([q["x"], q["y"], q["gz"] + q["z"] + q["hop"]])
        G, D, E = o + local(q, grip), local(q, dirn), None if edge is None else local(q, edge)
    D = D / np.linalg.norm(D)
    root, hips, chest = _chest(p)
    C = root @ chest
    Cp = C[0]
    Hi = np.linalg.inv(Cp @ (_about(1, (0, 0, 24), _R("z", p["hy"]) @ _R("x", p["hp"]) @ _R("y", p["hr"])))[0])
    Ci = np.linalg.inv(Cp)
    WP = None
    if wpn:
        WP = np.unique(np.round(weapon_points(wpn) / .10).astype(int), axis=0) * .10
        WP = np.hstack([WP[np.hypot(WP[:, 1], WP[:, 2]) > .14], np.ones((np.sum(np.hypot(WP[:, 1], WP[:, 2]) > .14), 1))])
    x0 = np.array([q[k] for k in ARM]) if prev is None else np.array([prev[k] for k in ARM])
    ref = np.array([x0[0], 12., 0., x0[3], 25., 0., 0.])

    def f(x):
        a = {k: np.array([v]) for k, v in zip(ARM, x)}
        a["x"] = p["x"]
        M = C @ _about(1, (-5.4, 0, 22), _R("x", -a["arp"]) @ _R("y", a["aro"]) @ _R("z", a["art"]))
        W = _weapon(M, a)[0]
        e = [(W[:3, 3] - G) * 9, (W[:3, 1] - D) * 2.2]
        if E is not None:
            e.append((W[:3, 2] - E) * ew)
        if WP is not None:                                          # оружие не сквозь свою голову и грудь
            w = W @ WP.T
            h, c = (Hi @ w)[:3], (Ci @ w)[:3]
            dh = np.minimum(np.minimum(4.9 - np.abs(h[0]), 4.9 - np.abs(h[1])), 4.9 - np.abs(h[2] - 28))
            dc = np.minimum(np.minimum(4.6 - np.abs(c[0]), 2.7 - np.abs(c[1])), 6.5 - np.abs(c[2] - 18))
            e.append(np.array([np.sum(np.clip(dh, 0, 9) ** 2) ** .5, np.sum(np.clip(dc, 0, 9) ** 2) ** .5]) * PX * 9)
        return np.concatenate(e + [(x - x0) * .0009, (x - ref) * np.array([0, 9, 9, 0, 3, 9, 1.5]) * 1e-4])
    best, bc = None, 1e9
    for i, s in enumerate((x0, np.array([90., 20., 0., 50., 40., 0., x0[6]]), np.array([150., 20., 0., 60., 20., 0., x0[6]]), np.array([40., 30., 0., 70., 30., 0., x0[6]]), np.array([90., 20., 0., 50., 40., 0., x0[6] + 150]))):
        r = least_squares(f, np.clip(s, LO + .1, HI - .1), bounds=(LO, HI), max_nfev=60)
        k = r.cost + (.05 * np.abs(r.x - x0).max() / 90 if prev is not None else 0)       # не перескакивать в другую позу
        if k < bc - 1e-4:
            best, bc = r, k
        if best.cost < (.03 if prev is not None and i == 0 else .004):
            break
    e = f(best.x)
    err = np.linalg.norm(e[:3]) / 9
    d = dict(d, **{k: float(v) for k, v in zip(ARM, best.x)})
    d["_err"] = (float(err), float(np.degrees(np.linalg.norm(e[3:6]) / 2.2)))
    return d


# ------------------------------------------------------------------ запекание
class Track:
    """keys: [(время, {поля}, вход)], время — мировое; непоименованные поля держатся с прошлого ключа.
    Вход — как приезжаем В этот ключ: io, in (удар), out, lin, up/dn (полёт)."""

    def __init__(self, keys, t0, t1, *, phase=0., pre=.9, idle=1.0, seed=0, stride=1.9, wpn=None):
        self.wpn = wpn
        T = np.array([k[0] for k in keys], float)
        V = np.zeros((len(keys), len(F)))
        cur = dict(BASE)
        for i, k in enumerate(keys):
            cur.update({a: b for a, b in k[1].items() if a in FI})
            V[i] = [cur[a] for a in F]
        self.t0 = t0 - pre
        n = int((t1 - self.t0 + .15) * HZ) + 2
        t = self.t0 + np.arange(n) / HZ
        if len(T) == 1:
            A = np.repeat(V, n, 0)
        else:
            i = np.clip(np.searchsorted(T, t, "right") - 1, 0, len(T) - 2)
            x = np.clip((t - T[i]) / np.maximum(T[i + 1] - T[i], 1e-6), 0, 1)
            w = np.zeros(n)
            for j in range(len(T) - 1):
                m = i == j
                w[m] = ez(keys[j + 1][2] if len(keys[j + 1]) > 2 else "io", x[m])
            A = V[i] * (1 - w[:, None]) + V[i + 1] * w[:, None]
            ia = [FI[a] for a in ARM]
            for j in range(len(T) - 1):                             # рука с оружием идёт по дуге через промежуточные хваты
                k = keys[j + 1]
                if len(k) > 3 and k[3]:
                    m = i == j
                    us = np.array([0.] + [q[0] for q in k[3]] + [1.])
                    vs = np.vstack([V[j, ia], [q[1] for q in k[3]], V[j + 1, ia]])
                    A[np.ix_(m, ia)] = PchipInterpolator(us, vs, axis=0)(np.clip(w[m], 0, 1))
        # лёгкое сглаживание рывков скорости (не сдвигает удар больше чем на пару мс)
        k = np.array([1, 2, 3, 2, 1.]) / 9
        for c in range(A.shape[1]):
            if np.ptp(A[:, c]) > 1e-9:
                A[:, c] = np.convolve(np.pad(A[:, c], 2, "edge"), k, "valid")
        P = {a: A[:, i].copy() for a, i in FI.items()}
        # дыхание и живость
        q = 2 * np.pi * (t / 2.3 + seed * .37)
        P["cp"] += idle * 1.1 * np.sin(q)
        P["hp"] -= idle * .8 * np.sin(q + .4)
        P["alp"] += idle * 1.6 * np.sin(q * .7 + 1)
        P["hy"] += idle * 1.2 * np.sin(q * .43 + 2)
        # бег: фаза — из пройденного пути
        vx, vy = np.gradient(P["x"], 1 / HZ), np.gradient(P["y"], 1 / HZ)
        sp = np.hypot(vx, vy)
        self.phase = phase + np.cumsum(sp / HZ) / stride
        R = rig.run(self.phase, power=1.0, lean=1.0)
        pw = P["rp"]
        R["lrp"], R["llp"] = 12 + (R["lrp"] - 12) * pw, 12 + (R["llp"] - 12) * pw
        ln = P["rl"]
        w = P["run"]
        for a in ("lrp", "llp", "lrb", "llb"):
            P[a] = P[a] * (1 - w) + R[a] * w
        P["pitch"] += w * ln * .45
        P["cp"] += w * (ln * .45 + 3 * np.cos(4 * np.pi * self.phase))
        P["cy"] += w * R["cy"]
        P["cr"] += w * R["cr"]
        P["hy"] += w * R["hy"]
        P["hp"] -= w * (ln * .75 + 3 * np.cos(4 * np.pi * self.phase))
        lf = w * (1 - P["tw"])
        P["alp"] = P["alp"] * (1 - lf) + R["alp"] * lf
        P["alb"] = P["alb"] * (1 - lf) + R["alb"] * lf
        P["foot"] *= 1 - w
        self.t, self.n, self.P = t, n, P
        self._steps(vx, vy)
        self.deep = 0
        self._solve(R["hop"] * w)

    # --- шаги: нога стоит на месте, пока тело не уйдёт, потом переступает
    def _steps(self, vx, vy):
        P, n = self.P, self.n
        a = np.radians(P["yaw"])
        c, s = np.cos(a), np.sin(a)
        home = np.zeros((n, 2, 2))
        for i, sg in enumerate((-1, 1)):                            # правая: −X, назад; левая: +X, вперёд
            lx, ly = sg * P["sw"] * .5, -sg * P["sf"] * .5
            home[:, i] = np.stack([P["x"] + c * lx - s * ly, P["y"] + s * lx + c * ly], -1)
        fw = P["foot"]
        out = np.zeros((n, 2, 3))
        pos = home[0].copy()
        sw = [None, None]
        for k in range(n):
            if fw[k] < .5 or P["skid"][k] > .5:                     # в воздухе/бегом/юзом — ноги с телом
                pos[:] = home[k]
                sw = [None, None]
                out[k, :, :2] = home[k]
                continue
            dev = np.hypot(*(home[k] - pos).T)
            spd = np.hypot(vx[k], vy[k])
            for i in (0, 1):
                if sw[i] is not None:
                    k0, dur, p0, h = sw[i]
                    x = (k - k0) / dur
                    j = min(k0 + dur + int(.05 * HZ), n - 1)
                    tg = home[j]
                    e = x * x * (3 - 2 * x)
                    out[k, i, :2] = p0 * (1 - e) + tg[i] * e
                    out[k, i, 2] = h * np.sin(np.pi * min(x, 1)) ** 1.0
                    if x >= 1:
                        pos[i] = tg[i]
                        out[k, i] = (*tg[i], 0)
                        sw[i] = None
            for i in np.argsort(-dev):
                if sw[i] is None:
                    if dev[i] > .10 + .02 * (spd < .3) and (sw[1 - i] is None or dev[i] > .55):
                        dur = int(HZ * np.interp(spd, [0, 1.5, 4], [.24, .17, .11]))
                        sw[i] = (k, dur, pos[i].copy(), np.interp(dev[i], [.1, .6], [.05, .13]))
                    out[k, i, :2] = pos[i] if sw[i] is None else out[k, i, :2] if sw[i][0] != k else pos[i]
        self.feet = out

    def _solve(self, rhop):
        P, n = self.P, self.n
        w = P["run"]
        hips = _about(n, (0, 0, 12), _R("x", P["pitch"]) @ _R("y", P["roll"]))
        # бег: стопа на земле
        lr = hips @ _about(n, (-2, 0, 12), _R("x", -P["lrp"]) @ _R("y", P["lro"]))
        ll = hips @ _about(n, (2, 0, 12), _R("x", -P["llp"]) @ _R("y", -P["llo"]))
        low = None
        for M, x, b in ((lr, -2, P["lrb"]), (ll, 2, P["llb"])):
            sh = M @ _about(n, (x, 0, 6), _R("x", b))
            for y in (-2, 2):
                z = (sh @ np.array([x, y, 0, 1.0]))[:, 2]
                low = z if low is None else np.minimum(low, z)
        # хватит ли длины ноги: приседаем сами, если шаг широкий
        base = _R("z", P["yaw"])
        need = np.zeros(n)
        J = []
        for i, x in enumerate((-2, 2)):
            j = (base @ hips @ np.array([x, 0, 12, 1.0]))[:, :3] * PX
            J.append(j)
            d = np.hypot(P["x"] + j[:, 0] - self.feet[:, i, 0], P["y"] + j[:, 1] - self.feet[:, i, 1])
            L = 12 * PX * .995
            need = np.maximum(need, P["fr" if i == 0 else "fl"] * (j[:, 2] - self.feet[:, i, 2] - np.sqrt(np.maximum(L * L - np.minimum(d, L * .92) ** 2, 0))))
        k = np.ones(25) / 25
        need = np.convolve(np.pad(need, 12, "edge"), k, "valid")
        dip = np.maximum(P["dip"], need * P["foot"])
        P["dip"] = dip * (1 - w) + w * (low * PX)                   # на бегу корень держит нижнюю стопу на земле
        P["hop"] = P["hop"] + rhop
        # углы ног по целям стоп
        root = _T(n, P["x"], P["y"], P["gz"] + P["z"] + P["hop"] - P["dip"]) @ base @ np.diag([PX, PX, PX, 1.0])
        inv = np.linalg.inv(root @ hips)
        F0 = P["foot"].copy()
        up = np.zeros((n, 2))
        low_z = np.full(n, 9.)
        for it, i, (x, a, o, b) in [(it, i, q) for it in (0, 1, 2) for i, q in enumerate(((-2, "lrp", "lro", "lrb"), (2, "llp", "llo", "llb")))]:
            if it == 0:
                self._leg0 = getattr(self, "_leg0", {})
                self._leg0[a, i] = (P[a].copy(), P[o].copy(), P[b].copy())
            else:
                P[a], P[o], P[b] = (q.copy() for q in self._leg0[a, i])
            t = np.concatenate([self.feet[:, i, :2], (P["gz"] + self.feet[:, i, 2] + up[:, i])[:, None], np.ones((n, 1))], 1)
            v = np.einsum("nij,nj->ni", inv, t)[:, :3] - np.array([x, 0, 12.])
            L = np.linalg.norm(v, axis=1)
            u = v / L[:, None]
            kn = np.degrees(2 * np.arccos(np.clip(L / 12, .2, .9995)))
            h = np.radians(kn / 2)
            so = np.clip(-u[:, 0] / np.cos(h), -.9, .9)
            oo = np.arcsin(so)
            an = np.arctan2(u[:, 2], u[:, 1]) - np.arctan2(-np.cos(h) * np.cos(oo), np.sin(h))
            an = (an + np.pi) % (2 * np.pi) - np.pi
            f = P["foot"] * P["fr" if i == 0 else "fl"]
            P[a] = P[a] * (1 - f) + -np.degrees(an) * f
            P[o] = P[o] * (1 - f) + np.degrees(oo) * (1 if i == 0 else -1) * f
            P[b] = P[b] * (1 - f) + kn * f
            if it < 2:                                              # голень наклонена — ребро подошвы не должно уйти в пол
                M = root @ hips @ _about(n, (x, 0, 12), _R("x", -P[a]) @ _R("y", P[o] * (1 if i == 0 else -1))) @ _about(n, (x, 0, 6), _R("x", P[b]))
                q = np.min([(M @ np.array([x + ex, ey, 0, 1.]))[:, 2] for ex in (-2, 2) for ey in (-2, 2)], 0)
                low_z = np.minimum(low_z, (M @ np.array([x, 0, 6, 1.]))[:, 2] - P["gz"])
                up[:, i] = np.maximum(np.maximum((M @ np.array([x, 0, 0, 1.]))[:, 2] - q - .015, up[:, i]), 0) * F0
        v = np.maximum(2.1 * PX - low_z, 0) * F0                    # колено ниже пола — приседаем меньше
        if v.max() > .004 and self.deep < 5:
            r = int(.03 * HZ)
            v = np.convolve(np.pad(np.lib.stride_tricks.sliding_window_view(np.pad(v, r, "edge"), 2 * r + 1).max(1), r, "edge"), np.ones(2 * r + 1) / (2 * r + 1), "valid")
            self.deep += 1
            for (a, i), (q0, q1, q2) in self._leg0.items():
                P[a], P[a[:2] + "o"], P[a[:2] + "b"] = q0, q1, q2
            del self._leg0
            P["dip"] = P["dip"] - v * .8
            P["hop"] = P["hop"] - rhop
            return self._solve(rhop)
        # оружие не уходит в пол: доворачиваем его в кулаке вверх
        if self.wpn:
            C0 = root @ hips @ _about(n, (0, 0, 15), _R("z", P["cy"]) @ _R("x", P["cp"]) @ _R("y", P["cr"]))
            W = _weapon(C0 @ _about(n, (-5.4, 0, 22), _R("x", -P["arp"]) @ _R("y", P["aro"]) @ _R("z", P["art"])), P)
            q = weapon_points(self.wpn)
            need = P["gz"] + .012 - W[:, 2, 3]

            def low_(d):
                return (np.einsum("nj,mj->nm", (_lift(W, d) @ W[:, :3, :3])[:, 2], q)).min(1)
            sg = np.where(W[:, 2, 1] < 0, 1., -1.)                  # остриё вниз — вверх; торец вниз — наоборот
            a, b = np.zeros(n), np.full(n, 88.)
            bad = low_(a) < need
            for _ in range(11):
                m = (a + b) / 2
                ok = low_(m * sg) >= need
                b, a = np.where(ok, m, b), np.where(ok, a, m)
            d = np.where(bad, b * sg, 0.)
            if bad.any():
                r = int(.05 * HZ)
                e = np.pad(np.abs(d), r, "edge")
                e = np.lib.stride_tricks.sliding_window_view(e, 2 * r + 1).max(1)
                k = np.hanning(2 * r + 1)
                e = np.convolve(np.pad(e, r, "edge"), k / k.sum(), "valid")
                s0 = np.sign(np.convolve(np.pad(np.where(bad, sg, 0.), r, "edge"), np.ones(2 * r + 1), "valid"))
                P["lift"] = P["lift"] + e * np.where(s0 == 0, 0, s0)
        self._arm0 = {k: P[k].copy() for k in ("alp", "alo", "alt", "alb")}
        self._rh = root, hips
        self._left()

    def _left(self):
        """Левая рука на рукояти: Ньютон сразу для всех моментов."""
        P, n = self.P, self.n
        root, hips = self._rh
        for k, v in self._arm0.items():
            P[k] = v.copy()
        if P["tw"].max() > 0:
            chest = hips @ _about(n, (0, 0, 15), _R("z", P["cy"]) @ _R("x", P["cp"]) @ _R("y", P["cr"]))
            C = root @ chest
            W = _weapon(C @ _about(n, (-5.4, 0, 22), _R("x", -P["arp"]) @ _R("y", P["aro"]) @ _R("z", P["art"])), P)
            G = W[:, :3, 3] + sum(W[:, :3, j] * P[k][:, None] for j, k in enumerate(("twx", "twy", "twz")))

            def hand(q):
                M = C @ _about(n, (5.4, 0, 22), _R("x", -q[0]) @ _R("y", -q[1]) @ _R("z", -q[2])) @ _about(n, (6, 0, 18), _R("x", -q[3]))
                return (M @ np.array([6, 0, 14.05, 1.0]))[:, :3]
            q = np.stack([np.full(n, 70.), np.full(n, 0.), np.full(n, 0.), np.full(n, 45.)])
            rf = q.copy()
            lo, hi = np.array([-60., -48., -60., 2.])[:, None], np.array([190., 80., 60., 135.])[:, None]
            for _ in range(14):
                e = (G - hand(q)) * 10
                J = np.stack([(hand(q + np.eye(4)[j][:, None] * .5) - hand(q)) * 20 for j in range(4)], -1)
                A_ = np.einsum("nki,nkj->nij", J, J) + np.eye(4) * 4e-4
                g = np.einsum("nki,nk->ni", J, e) + 4e-4 * np.array([.05, 1, 1, .05]) * (rf - q).T
                q = np.clip(q + np.clip(np.linalg.solve(A_, g[..., None])[..., 0].T, -25, 25), lo, hi)
            self.reach = np.linalg.norm(G - hand(q), axis=1) * P["tw"]
            tw = P["tw"].copy()
            # предплечье не сквозь своё лицо: рука отпускает рукоять и опускается
            H = np.linalg.inv(_about(n, (0, 0, 24), _R("z", P["hy"]) @ _R("x", P["hp"]) @ _R("y", P["hr"])))
            pt = np.array([(x, y, z, 1.) for x in (4.2, 6, 7.8) for y in (-1.9, 0, 1.9) for z in (12.3, 14, 16, 17.7)])
            b0 = [P[k_].copy() for k_ in ("alp", "alo", "alt", "alb")]
            for _ in range(5):
                a = [b0[j] * (1 - tw) + q[j] * tw for j in range(4)]
                M = H @ _about(n, (5.4, 0, 22), _R("x", -a[0]) @ _R("y", -a[1]) @ _R("z", -a[2])) @ _about(n, (6, 0, 18), _R("x", -a[3]))
                v = np.einsum("nij,mj->nmi", M, pt)[..., :3] - np.array([0, 0, 28.])
                bad = ((4.0 - np.abs(v)).min(-1).max(-1) > .35) & (tw > .01)
                if not bad.any():
                    break
                r = int(.05 * HZ)
                e = np.lib.stride_tricks.sliding_window_view(np.pad(bad.astype(float), 2 * r), 4 * r + 1).max(1)
                k = np.hanning(2 * r + 3)[1:-1]
                tw *= 1 - np.convolve(np.pad(e, r, "edge"), k / k.sum(), "valid")
            for j, k_ in enumerate(("alp", "alo", "alt", "alb")):
                P[k_] = P[k_] * (1 - tw) + q[j] * tw
        else:
            self.reach = np.zeros(n)
        self.A = np.stack([P[a] for a in F], 1)

    # --- чтение
    def at(self, t):
        """Поза (словарь массивов) в моменты t."""
        x = np.clip((np.atleast_1d(np.asarray(t, float)) - self.t0) * HZ, 0, self.n - 1.001)
        i = x.astype(int)
        f = (x - i)[:, None]
        a = self.A[i] * (1 - f) + self.A[i + 1] * f
        return {k: a[:, j] for j, k in enumerate(F)}

    def pos(self, t):
        p = self.at(t)
        return np.stack([p["x"], p["y"], p["gz"] + p["z"] + p["hop"]], -1), p["yaw"]


def solve(p):
    """Поза → матрицы костей и оружия (как rig.solve, но высота уже решена)."""
    n = len(p["x"])
    root, hips, chest = _chest(p)
    head = chest @ _about(n, (0, 0, 24), _R("z", p["hy"]) @ _R("x", p["hp"]) @ _R("y", p["hr"]))
    ar = chest @ _about(n, (-5.4, 0, 22), _R("x", -p["arp"]) @ _R("y", p["aro"]) @ _R("z", p["art"]))
    al = chest @ _about(n, (5.4, 0, 22), _R("x", -p["alp"]) @ _R("y", -p["alo"]) @ _R("z", -p["alt"]))
    lr = hips @ _about(n, (-2, 0, 12), _R("x", -p["lrp"]) @ _R("y", p["lro"]))
    ll = hips @ _about(n, (2, 0, 12), _R("x", -p["llp"]) @ _R("y", -p["llo"]))
    M = np.stack([root @ m for m in (hips, chest, head, ar, al, lr, ll)], 1)
    bend = np.radians(np.stack([-p["arb"], -p["alb"], p["lrb"], p["llb"]], 1))
    return dict(M=M, bend=bend, W=_weapon(M[:, ARM_R], p), root=root)


def clean(L, hz=120, eps=.010):
    """Оружие обходит тела: если клинок задел чью-то коробку, кисть плавно доворачивает его мимо. L: [(Track, вид оружия)]."""
    L = [q for q in {id(tr): (tr, w) for tr, w in sorted(L, key=lambda q: q[1] is not None)}.values()]
    if not L or all(getattr(tr, "_clean", False) for tr, _ in L):
        return
    for tr, _ in L:
        tr._clean = True
    t = np.arange(max(tr.t[0] for tr, _ in L), min(tr.t[-1] for tr, _ in L), 1 / hz)
    al = np.arange(12) * np.pi / 6
    dirs = np.stack([np.cos(al), 0 * al, np.sin(al)], 1)
    angs = np.array([3., 6, 9, 13, 18, 24, 31])
    for rnd in range(4):
        any_ = False
        for i, (tr, w) in enumerate(L):
            if w is None:
                continue
            ps = [q.at(t) for q, _ in L]
            so = [solve(p) for p in ps]
            bx = [(c, ax, h) for j, q in enumerate(so) for k, (c, ax, h) in rig.boxes(q).items() if not (i == j and k in ("armR_lo", "armR_up", "armL_lo"))]
            v = gear.item_mesh(*gear.weapons()[w][:3])[0][12:, :3]
            pt = np.unique(np.round(v / .05).astype(int), axis=0) * .05
            pt = pt[np.hypot(pt[:, 1], pt[:, 2]) > .15]
            W, gz = so[i]["W"], ps[i]["gz"]

            fl0 = np.maximum(gz - .03 - np.einsum("nb,mb->nm", W[:, 2, :3], pt).min(1) - W[:, 2, 3], 0)

            def depth(ix, R=None):
                M = W[ix, :3, :3] if R is None else W[ix, :3, :3] @ R
                q = np.einsum("nab,mb->nma", M, pt) + W[ix, None, :3, 3]
                d = np.maximum(gz[ix] - .03 - q[..., 2].min(1) - fl0[ix], 0)
                for c, ax, h in bx:
                    r = q - c[ix, None]
                    if (np.linalg.norm(r, axis=-1).min(-1) > .36).all():
                        continue
                    d = np.maximum(d, (h - np.abs(np.einsum("nma,nab->nmb", r, ax[ix]))).min(-1).max(-1))
                return d
            d0 = depth(np.arange(len(t)))
            bad = np.flatnonzero(d0 > eps)
            if not len(bad):
                continue
            any_ = True
            ox, oz = np.zeros(len(t)), np.zeros(len(t))
            r = int(.04 * hz)
            h_ = np.hanning(2 * r + 3)[1:-1]
            for ev in np.split(bad, np.flatnonzero(np.diff(bad) > .10 * hz) + 1):
                ix = np.arange(max(ev[0] - 2 * r - 1, 0), min(ev[-1] + 2 * r + 2, len(t)))
                best = (np.maximum(d0[ix] - eps, 0).sum(), None, None)
                for k in dirs:
                    need, left = np.zeros(len(ev)), d0[ev].copy()
                    for a in angs:
                        m = np.flatnonzero(left > eps * .8)
                        if not len(m):
                            break
                        d = depth(ev[m], Rotation.from_rotvec(np.radians(a) * k).as_matrix())
                        g = d < left[m]
                        need[m[g]], left[m[g]] = a, d[g]
                    if not need.any():
                        continue
                    e = np.zeros(len(ix) + 2 * r)
                    e[ev - ix[0] + r] = need
                    e = np.lib.stride_tricks.sliding_window_view(e, 2 * r + 1).max(1)
                    e = np.convolve(np.pad(e, r), h_ / h_.sum(), "valid")
                    for f in (1., .6, 1.2):                        # проверяем весь доворот целиком, вместе с разгоном и возвратом
                        c = np.maximum(depth(ix, Rotation.from_rotvec(np.radians(e * f)[:, None] * k).as_matrix()) - eps, 0).sum() + 8e-4 * need.max() * f
                        if c < best[0]:
                            best = (c, k, e * f)
                if best[1] is not None:
                    ox[ix] += best[2] * best[1][0]
                    oz[ix] += best[2] * best[1][2]
            tr.P["ox"] = tr.P["ox"] + np.interp(tr.t, t, ox)
            tr.P["oz"] = tr.P["oz"] + np.interp(tr.t, t, oz)
            q = np.minimum(1, 38 / np.maximum(np.hypot(tr.P["ox"], tr.P["oz"]), 1e-6))      # больше кисть не гнётся
            tr.P["ox"], tr.P["oz"] = tr.P["ox"] * q, tr.P["oz"] * q
            tr._left()
        if not any_:
            break


def join(ps):
    return {k: np.concatenate([p[k] for p in ps]) for k in ps[0]}


class Warp:
    """Замедление: скорость мира по ключам экранного времени [(t, v), …], мир = якорь в t0."""

    def __init__(self, keys, t0, s0=None):
        self.T = np.linspace(keys[0][0], keys[-1][0], 4000)
        v = np.interp(self.T, [k[0] for k in keys], [k[1] for k in keys])
        S = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(self.T))])
        self.S = S - np.interp(t0, self.T, S) + (t0 if s0 is None else s0)
        self.v0, self.v1 = v[0], v[-1]

    def __call__(self, t):
        t = np.asarray(t, float)
        o = np.interp(t, self.T, self.S)
        return o + np.minimum(t - self.T[0], 0) * self.v0 + np.maximum(t - self.T[-1], 0) * self.v1


if __name__ == "__main__":
    d = aim(dict(x=0, y=0, yaw=0), (.30, .34, 1.25), (0, .5, .85), (0, 1, 0))
    print({k: round(d[k], 1) for k in ARM}, d["_err"])
    T = Track([(0, dict(d, tw=1.)), (.5, dict(y=-1.2, sf=.5, dip=.08)), (1., dict(yaw=50))], 0, 1.2)
    s = solve(T.at(np.linspace(0, 1.2, 7)))
    print("клинок", s["W"][0, :3, 1].round(2), "кулак", s["W"][0, :3, 3].round(2), "хват левой, см", round(float(T.reach.max() * 100), 1))
    for t in (0, .2, .4, .6, 1.):
        s = solve(T.at(t))
        out = []
        for b, x, k in ((LEG_R, -2, 2), (LEG_L, 2, 3)):
            M = s["M"][0, b] @ _about(1, (x, 0, 6), _R("x", np.degrees(s["bend"][:, k])))[0]
            out.append((M @ np.array([x, 0, 0, 1.0]))[:3].round(3).tolist())
        print(t, out)
