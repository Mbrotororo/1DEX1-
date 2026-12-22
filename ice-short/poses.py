"""Язык постановки боя: стойки, хваты, столкновения клинков, ключи движения."""
import atexit
import os
import pickle
import numpy as np
from scipy.spatial.transform import Rotation, Slerp
import move
from engine import CACHE

_P = os.path.join(CACHE, "aim_ice.pkl")
_C = pickle.load(open(_P, "rb")) if os.path.exists(_P) else {}
_V = "v4"                                                           # сменить, если поменялся move.aim
_n = [0]
BAD = []                                                            # хваты, которые рука не достала


def _save():
    if _n[0]:
        t = _P + f".{os.getpid()}"
        pickle.dump(_C, open(t, "wb"))
        os.replace(t, _P)


atexit.register(_save)


CASTW = dict(dex="axe", hero="sword", ten="katana", reap="scythe", red="lance")


def aim(d, grip, dirn, edge=None, prev=None, world=False, note="", wpn=None):
    q = lambda v: None if v is None else tuple(np.round(np.asarray(v, float), 4))       # noqa: E731
    b = tuple(round(float(d.get(k, move.BASE[k])), 4) for k in ("x", "y", "z", "gz", "hop", "yaw", "pitch", "roll", "cp", "cy", "cr", "dip"))
    a = tuple(round(float((prev or d).get(k, move.BASE[k])), 2) for k in move.ARM)
    k = (_V, b, a, q(grip), q(dirn), q(edge), prev is None, world, wpn)
    if k not in _C:
        r = move.aim(d, grip, dirn, edge, prev, world, wpn)
        _C[k] = ({m: r[m] for m in move.ARM}, r["_err"])
        _n[0] += 1
    v, e = _C[k]
    if e[0] > .04 or e[1] > 14:
        BAD.append((note, round(e[0] * 100, 1), round(e[1])))
    return dict(d, _e=e[0], **v)


# стойка: хват (вправо, вперёд, вверх), куда клинок, куда лезвие, корпус
S = dict(
    guard=((.14, .37, 1.02), (-.10, .32, .94), (0, 1, 0), dict(dip=.07, sf=.40, sw=.34, cp=9, cy=12, hp=-4, hy=-10, tw=1)),
    ready=((.30, .30, .98), (-.35, .62, .70), (0, 1, 0), dict(dip=.08, sf=.42, sw=.36, cp=10, cy=-14, hp=-4, hy=12, tw=0, alp=30, alo=24, alb=52)),
    high=((.38, .0, 1.70), (.05, -.72, .69), (0, .6, 1), dict(dip=.04, sf=.40, sw=.32, cp=-8, cy=-8, hp=4, hy=8, tw=0, alp=8, alo=34, alb=58)),
    rwind=((.46, .02, 1.40), (.30, -.62, .72), (.6, .3, 0), dict(dip=.08, sf=-.10, sw=.40, cp=4, cy=-38, hp=-2, hy=34, tw=1)),
    lwind=((-.20, .30, 1.34), (-.78, -.18, .60), (0, 1, 0), dict(dip=.08, sf=.40, sw=.36, cp=6, cy=40, hp=-4, hy=-36, tw=1)),
    chop=((.06, .50, .84), (0, .86, -.50), (0, -.4, -1), dict(dip=.17, sf=.55, sw=.36, cp=30, cy=0, hp=-18, hy=0, tw=1)),
    lcut=((-.10, .44, 1.00), (-.90, .40, -.12), (-.3, -1, 0), dict(dip=.12, sf=.10, sw=.40, cp=14, cy=38, hp=-8, hy=-30, tw=1)),
    rcut=((.44, .34, 1.04), (.92, .36, -.05), (.3, -1, 0), dict(dip=.12, sf=.45, sw=.40, cp=12, cy=-30, hp=-8, hy=26, tw=1)),
    block=((.30, .44, 1.32), (-.96, .10, .22), (0, 1, 0), dict(dip=.12, sf=.45, sw=.38, cp=2, cy=0, hp=-2, hy=0, tw=0, alp=88, alo=10, alb=52)),
    low=((.44, .06, .74), (.42, -.52, -.66), (0, 1, 0), dict(dip=.10, sf=.45, sw=.36, cp=14, cy=-18, hp=-10, hy=16, tw=0, alp=20, alo=26, alb=48)),
    side=((.38, .16, .80), (.26, .62, -.70), (0, 1, 0), dict(dip=.02, sf=.12, sw=.30, cp=2, cy=-4, hp=2, hy=4, tw=0, alp=4, alo=9, alb=14)),
    shoulder=((.24, .26, 1.24), (.18, -.66, .72), (0, -.5, 1), dict(dip=.02, sf=.14, sw=.32, cp=-2, cy=-8, hp=4, hy=8, tw=0, alp=0, alo=10, alb=16)),
    point=((.34, .52, 1.36), (.0, .99, .06), (0, 0, -1), dict(dip=.03, sf=.28, sw=.34, cp=4, cy=16, hp=0, hy=-16, tw=0, alp=-10, alo=16, alb=26)),
    thrust=((.30, .34, 1.08), (.0, 1., .02), (0, 0, -1), dict(dip=.14, sf=.60, sw=.34, cp=16, cy=20, hp=-12, hy=-18, tw=1, twy=-.42)),
    tback=((.42, -.10, 1.04), (.0, 1., .03), (0, 0, -1), dict(dip=.10, sf=.30, sw=.36, cp=6, cy=-30, hp=-6, hy=28, tw=1, twy=.40)),
    staff=((.42, .20, 1.06), (.03, .06, 1.), (0, 1, 0), dict(dip=.02, sf=.12, sw=.32, cp=0, cy=0, hp=2, hy=0, tw=0, alp=2, alo=8, alb=12)),
)


class C:
    """Ключи одного бойца. t — мировое время."""

    def __init__(self, x, y, yaw, name="", **kw):
        self.d = dict(x=x, y=y, yaw=yaw, **kw)
        self.k, self.name = [], name

    def st(self, t, s, e="io", *, grip=None, dir=None, edge=None, dg=(0, 0, 0), **kw):
        """Стойка s в момент t; dg — сдвиг хвата."""
        g, r, ed, body = S[s]
        old = dict(self.d)
        self.d.update(dict(twy=-.23, lro=2., llo=2.), **body)
        self.d.update(kw)
        self.d = aim(self.d, np.array(grip or g) + dg, dir or r, edge or ed, prev=self.d if self.k else None, note=f"{self.name} {s}@{t:.2f}", wpn=CASTW.get(self.name))
        self._arc(old)
        self.k.append((t, dict(self.d), e, self.m))
        return self

    def _arc(self, old):
        """Промежуточные хваты: клинок идёт по дуге (кратчайший поворот), а не как попало."""
        self.m = []
        if not self.k:
            return
        W = [move.solve(move._pose(q))["W"][0] for q in (old, self.d)]
        B0 = [np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.]]) for a in (np.radians(q["yaw"]) for q in (old, self.d))]
        o = [np.array([q["x"], q["y"], q.get("gz", 0) + q.get("z", 0) + q.get("hop", 0)]) for q in (old, self.d)]
        L = [b.T @ w[:3, :3] for b, w in zip(B0, W)]
        g = [b.T @ (w[:3, 3] - p) for b, w, p in zip(B0, W, o)]
        R = Rotation.from_matrix(np.stack(L))
        if (R[0].inv() * R[1]).magnitude() < .5 and np.linalg.norm(g[1] - g[0]) < .22:
            return
        sl = Slerp([0, 1], R)
        prev = old
        for u in (.25, .5, .75):
            q = {k: old.get(k, move.BASE[k]) * (1 - u) + self.d.get(k, move.BASE[k]) * u for k in move.F}
            a = np.radians(q["yaw"])
            b = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.]])
            m = b @ sl(u).as_matrix()
            h = g[0] * (1 - u) + g[1] * u
            r0 = np.hypot(*g[0][:2]) * (1 - u) + np.hypot(*g[1][:2]) * u        # кулак обходит тело по дуге
            c = np.hypot(*h[:2])
            if c > .05:
                h[:2] *= min(max(r0, .30) / c, 1.8)
            n0 = len(BAD)
            prev = aim(q, b @ h + np.array([q["x"], q["y"], q["gz"] + q["z"] + q["hop"]]), m[:, 1], m[:, 2], prev=prev, world=True, wpn=CASTW.get(self.name))
            del BAD[n0:]
            self.m.append((u, [prev[k] for k in move.ARM]))
        v, w = np.array([self.d[k] for k in move.ARM]), np.array([prev[k] for k in move.ARM])
        if np.abs(v - w).max() > 60:                                # последняя поза — в той же ветви, что и дуга
            f = move.solve(move._pose(self.d))["W"][0]
            q = aim(self.d, f[:3, 3], f[:3, 1], f[:3, 2], prev=prev, world=True, wpn=CASTW.get(self.name))
            if q["_e"] < .06:
                self.d = q

    def to(self, t, e="io", **kw):
        """Просто изменить поля (рука едет с телом)."""
        self.d.update(kw)
        self.k.append((t, dict(self.d), e))
        return self

    def at(self, t, P, D, edge=None, e="in", *, l=0., **kw):
        """Клинок проходит через мировую точку P (l метров от кулака) в направлении D."""
        old = dict(self.d)
        self.d.update(kw)
        D = np.array(D, float) / np.linalg.norm(D)
        G = np.array(P, float) - D * l
        prev = self.d if self.k else None
        n0 = len(BAD)
        for i in range(5):                                          # не достаёт — подшагиваем и приседаем
            del BAD[n0:]
            q = aim(self.d, G, D, edge, prev=prev, world=True, note=f"{self.name} удар@{t:.2f}", wpn=CASTW.get(self.name))
            if q["_e"] < .025:
                break
            r = G - move.solve(move._pose(q))["W"][0, :3, 3]
            self.d.update(x=self.d["x"] + r[0] * 1.15, y=self.d["y"] + r[1] * 1.15)
            dz = r[2] * 1.1
            if self.d.get("hop", 0) > .3:
                self.d["hop"] += dz
            else:
                self.d["dip"] = float(np.clip(self.d.get("dip", .02) - dz, .0, .55))
        self.d = q
        self._arc(old)
        self.k.append((t, dict(self.d), e, self.m))
        return self

    def hold(self, t, e="lin", **kw):
        return self.to(t, e, **kw)

    def track(self, t0, t1, **kw):
        kw.setdefault("wpn", CASTW.get(self.name))
        return move.Track(self.k, t0, t1, **kw)


def clash(a, b, t, P, da, db, la, lb, *, gap=.045, ea=None, eb=None, e="in", ka=None, kb=None):
    """Два клинка встречаются в точке P: оси расходятся на толщину, чтобы не проходить насквозь."""
    da, db = (np.array(v, float) / np.linalg.norm(v) for v in (da, db))
    P = np.array(P, float)
    n = np.cross(da, db)
    n /= np.linalg.norm(n) + 1e-9
    pa, pb = (np.array([c.d["x"], c.d["y"], 0]) for c in (a, b))
    if ka and "x" in ka or ka and "y" in ka:
        pa = np.array([ka.get("x", pa[0]), ka.get("y", pa[1]), 0])
    if kb and "x" in kb or kb and "y" in kb:
        pb = np.array([kb.get("x", pb[0]), kb.get("y", pb[1]), 0])
    if n @ (pb - pa) < 0:
        n = -n
    a.at(t, P - n * gap / 2, da, pb - pa if ea is None else ea, e, l=la, **(ka or {}))
    b.at(t, P + n * gap / 2, db, pa - pb if eb is None else eb, e, l=lb, **(kb or {}))


def yaw_to(ax, ay, bx, by):
    """Разворот из a лицом к b."""
    return float(np.degrees(np.arctan2(bx - ax, -(by - ay))))
