"""Режиссёрский модуль: актёры, демоны, камера, предметы с физикой, выстрелы, звук и реплики. Всё — функции времени сцены.

Сцена — файл scN.py со списком SHOTS = [(имя, с, до, сборка)]; сборка() → кадр(t) → словарь для eng.Engine.
Звуки ставим через cue(), реплики — через say(): номер из REPLIKI.md, начало; длину берём по тексту (или по записи)."""
import re
import os
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import least_squares
import models                                                       # noqa: F401  (пути к движку)
import assets as A_
import blood
import figure as F
import fx
import guns
import move
import scenes_still as SS
from assets import PX
from move import ez
from rig import _R, _about
from stills import cam, ROOM, fog                                   # noqa: F401

FPS = 60
CUES, LINES, CHECK = [], [], []
_S = dict(name="")
HERE = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------ звук и реплики
TWO = SS.TWO


def scene(name):
    """С какой сцены идут cue() и say()."""
    _S["name"] = name


def cue(t, name, g=1., pan=0., pitch=1., **k):
    """Звук name (рецепт из zvuk.py или путь игры) в момент t сцены."""
    CUES.append(dict(k, scene=_S["name"], t=float(t), name=name, g=g, pan=pan, pitch=pitch))


def _texts():
    o, who = {}, ""
    for ln in open(os.path.join(HERE, "REPLIKI.md"), encoding="utf-8"):
        m = re.match(r"#+ +(?:\d+\. *)?([А-ЯЁ1DEX]{4,})", ln)
        who = m.group(1) if m else who
        m = re.match(r"\| \*\*(\d+)\*\* \| [^|]+ \| ([^|]+) \|", ln)
        if m:
            o[int(m.group(1))] = (who, m.group(2).strip())
    return o


TEXT = _texts()


def dur(n):
    """Сколько звучит реплика: спокойная речь, паузы на точках."""
    s = TEXT[n][1]
    return .30 + len(re.sub(r"[^а-яёА-ЯЁ0-9 ]", "", s)) / 13.5 + .28 * len(re.findall(r"[.!?…,]+ ", s))


def say(n, t, fx="", d=None, g=1.):
    """Реплика № n с момента t. fx: phone — из трубки, radio, whisper, demon, far."""
    d = dur(n) if d is None else d
    LINES.append(dict(scene=_S["name"], n=n, t=float(t), d=float(d), who=TEXT[n][0], text=TEXT[n][1], fx=fx, g=g))
    return t + d


# --------------------------------------------------------------- числа
def ss(t, a, b):
    x = np.clip((t - a) / max(b - a, 1e-9), 0, 1)
    return x * x * (3 - 2 * x)


def kf(t, keys):
    """Значение по ключам [(время, число или вектор[, вход])]."""
    if t <= keys[0][0]:
        return np.array(keys[0][1], float) if np.ndim(keys[0][1]) else float(keys[0][1])
    for a, b in zip(keys, keys[1:]):
        if t < b[0]:
            w = ez(b[2] if len(b) > 2 else "io", np.array((t - a[0]) / (b[0] - a[0])))
            return np.array(a[1], float) * (1 - w) + np.array(b[1], float) * w if np.ndim(a[1]) else float(a[1] * (1 - w) + b[1] * w)
    return np.array(keys[-1][1], float) if np.ndim(keys[-1][1]) else float(keys[-1][1])


def wob(t, seed=0, f=1.):
    """Плавный шум −1…1."""
    r = np.random.default_rng(int(seed) + 1)
    a, b, c = r.uniform(0, 6.28, 3)
    return float(.5 * np.sin(t * f * 2.1 + a) + .32 * np.sin(t * f * 4.7 + b) + .18 * np.sin(t * f * 9.3 + c))


def flick(t, bad=(), base=1.):
    """Лампа с плохим контактом: bad — [(с, до)], когда моргает."""
    k = base * (1 + .015 * np.sin(t * 40))
    for a, b in bad:
        if a <= t < b:
            q = np.random.default_rng(int(a * 100)).random(64)
            k *= (.12 + .25 * q[(int(t * 60) + 7) % 64]) if q[int((t - a) * 21) % 64] < .55 else 1.
    return float(k)


# --------------------------------------------------------------- камера
class Cam:
    """keys: [(t, dict(eye, tgt, fov, roll, ap, f=точка резкости)[, вход])]. hand — дрожь руки, shake — удары [(t, сила, затухание)].
    path=True — через все ключи одной плавной кривой."""

    def __init__(s, *keys, hand=.6, seed=1, shake=(), path=False, follow=None):
        s.k, s.hand, s.seed, s.shake, s.path, s.follow = [], hand, seed, shake, path, follow
        cur = dict(fov=40., roll=0., ap=0., f=None)
        for k in keys:
            cur = {**cur, "f": cur["f"], **k[1]}
            s.k.append((k[0], dict(cur), k[2] if len(k) > 2 else "io"))

    def _v(s, t, n):
        K = [(k[0], k[1][n] if n != "f" or k[1]["f"] is not None else k[1]["tgt"], k[2]) for k in s.k]
        if callable(K[0][1]):
            return np.array(K[0][1](t), float)
        if s.path and len(K) > 2:
            T = np.array([q[0] for q in K])
            return PchipInterpolator(T, np.array([q[1] for q in K], float), axis=0)(np.clip(t, T[0], T[-1]))
        return kf(t, K)

    def at(s, t):
        e, g, f = np.array(s._v(t, "eye")), np.array(s._v(t, "tgt")), np.array(s._v(t, "f"))
        d = np.linalg.norm(g - e)
        h = s.hand
        e = e + np.array([wob(t, s.seed, .55), wob(t, s.seed + 1, .5), wob(t, s.seed + 2, .6)]) * .012 * h
        g = g + np.array([wob(t, s.seed + 3, .6), wob(t, s.seed + 4, .55), wob(t, s.seed + 5, .7)]) * .0075 * h * d
        r = float(s._v(t, "roll")) + .35 * h * wob(t, s.seed + 6, .5)
        for t0, a, k in s.shake:
            if t >= t0:
                q = a * np.exp(-(t - t0) * k)
                g = g + np.array([np.sin(61 * t + 1), np.sin(53 * t + 2), np.sin(71 * t)]) * .03 * q * d
                r += 2.2 * q * np.sin(47 * t)
        c = cam(e, g, float(s._v(t, "fov")), r, float(s._v(t, "ap")), None)
        c["focus"] = float(np.linalg.norm(f - e))
        return c


# ----------------------------------------------------------- руки по цели
_LA = ("alp", "alo", "alt", "alb")
_RA = ("arp", "aro", "art", "arb")


def reachh(d, side, p, world=True, prev=None, elbow=None):
    """Кулак человека (side R/L) в точку p. d — поза; → углы руки. Если не world — p в осях бойца (вправо, вперёд, вверх)."""
    q = {**move.BASE, **SS.N0, **d}
    P = move._pose(q)
    root, hips, chest = move._chest(P)
    C = (root @ chest)[0]
    if not world:
        p = np.array([q["x"], q["y"], q["gz"] + q["z"] + q["hop"]]) + move.local(q, p)
    p = np.array(p, float)
    s = -1 if side == "R" else 1
    K = _RA if side == "R" else _LA
    x0 = np.array([prev[k] if prev else v for k, v in zip(K, (60., 10., 0., 45.))])

    def fist(a):
        m = _about(1, (s * 5.4, 0, 22), _R("x", np.array([-a[0]])) @ _R("y", np.array([-s * a[1]])) @ _R("z", np.array([-s * a[2]])))[0]
        m = m @ _about(1, (s * 6, 0, 18), _R("x", np.array([-a[3]])))[0]
        return (C @ m @ np.array([s * 6, 0, 13.6, 1.]))[:3]

    def f(a):
        return np.concatenate([(fist(a) - p) * 10, (a - x0) * .0012, [(a[2]) * .002, 0 if elbow is None else (a[1] - elbow) * .01]])
    lo, hi = np.array([-70., -40., -80., 2.]), np.array([195., 110., 80., 135.])
    b = None
    for a0 in (x0, np.array([90., 15., 0., 40.]), np.array([140., 10., 0., 60.]), np.array([20., 20., 0., 80.])):
        r = least_squares(f, np.clip(a0, lo + 1, hi - 1), bounds=(lo, hi), max_nfev=60)
        if b is None or r.cost < b.cost - 1e-3:
            b = r
    o = {k: float(v) for k, v in zip(K, b.x)}
    o["_miss"] = float(np.linalg.norm(fist(b.x) - p))
    return o


def fistm(sol, side="R", i=0):
    """Матрица кулака (м): y — вдоль предплечья наружу, z — вперёд от ладони, x — вбок."""
    s = -1 if side == "R" else 1
    b = -np.degrees(sol["bend"][i][0 if side == "R" else 1])
    m = sol["M"][i][A_.ARM_R if side == "R" else A_.ARM_L] @ _about(1, (s * 6, 0, 18), _R("x", np.array([-b])))[0]
    W = np.eye(4)
    W[:3, 0], W[:3, 1], W[:3, 2] = np.array([1., 0, 0]) / PX, np.array([0, 0, -1.]) / PX, np.array([0, 1., 0]) / PX
    W[:3, 3] = (s * 6, 0, 13.6)
    return m @ W


def headm(sol, i=0):
    """Матрица головы (м), начало — середина головы, −y — вперёд."""
    m = np.array(sol["M"][i][A_.HEAD])
    m = m @ np.array([[1 / PX, 0, 0, 0], [0, 1 / PX, 0, 0], [0, 0, 1 / PX, 28.], [0, 0, 0, 1.]])
    return m


# ----------------------------------------------------------------- человек
_RND = {}


def _blinks(seed, n=200):
    if seed not in _RND:
        r = np.random.default_rng(seed)
        _RND[seed] = np.cumsum(r.uniform(1.3, 3.9, n)) - 3.
    return _RND[seed]


class Act:
    """Человек. keys: [(t, поза[, вход])]. В позе, кроме полей move.F:
      hold=(хват, куда ствол, низ/лезвие[, dict(world=…)]) — правая рука с оружием w;  free=True — снова просто углы;
      R=точка, L=точка — кулак в точку мира (Rl/Ll — в осях бойца).
    talk — [(с, до)] когда говорит, breath=(частота, размах), shiver — дрожь (градусы), kick — моменты отдачи, mod(t, p) — правка позы."""

    def __init__(s, model="std", keys=(), t0=None, t1=None, *, w=None, skin=None, vest=False, blink=True, eyes=1., idle=1., seed=0, talk=(), breath=None, shiver=0., kick=(), kickk=1.,
                 mod=None, ew=1.6, sway=(3., 6., 8., 10.), shield=False, left=None, extra=(), name=None, stride=1.9, phase=0., diss=None, head=True, size=None):
        s.model, s.w, s.skin, s.vest, s.blink, s.eyes, s.seed, s.talk, s.breath, s.shiver, s.kick, s.kickk, s.mod = model, w, skin, vest, blink, eyes, seed, talk, breath, shiver, kick, kickk, mod
        s.sway, s.shield, s.left, s.extra, s.name, s.diss, s.head = sway, shield, left, extra, name or (skin if isinstance(skin, str) else None) or model, diss, head
        s.size = size
        t0 = keys[0][0] if t0 is None else t0
        t1 = keys[-1][0] if t1 is None else t1
        cur, prev, pl, K = dict(move.BASE, **SS.N0), None, None, []
        w0 = w if isinstance(w, str) else (w[0][1] if w else None)
        for k in keys:
            d = dict(k[1])
            for a in ("hold", "R", "L", "Rl", "Ll"):
                if a in d:
                    cur.pop({"hold": "R", "R": "hold"}.get(a, ""), None)
                    cur.pop({"Rl": "R", "Ll": "L", "R": "Rl", "L": "Ll"}.get(a, ""), None)
            if d.pop("free", False):
                for a in ("hold", "R", "Rl"):
                    cur.pop(a, None)
            if d.pop("freeL", False):
                cur.pop("L", None), cur.pop("Ll", None)
            cur.update(d)
            q = {a: b for a, b in cur.items() if a not in ("hold", "R", "L", "Rl", "Ll")}
            wp = lambda p: p if size is None else (np.array(p, float) - (cur["x"], cur["y"], 0)) / size[0] + (cur["x"], cur["y"], 0)      # noqa: E731,B023
            if cur.get("hold"):
                h = cur["hold"]
                o = h[3] if len(h) > 3 else {}
                q = move.aim(q, wp(h[0]) if o.get("world") and not o.get("raw") else h[0], h[1], h[2] if len(h) > 2 else None, prev=prev, world=o.get("world", False), wpn=o.get("wpn", w0), ew=o.get("ew", ew))
                if q["_err"][0] > .06:
                    print(f"   {s.name} t={k[0]:.2f}: рука не дотянулась {q['_err'][0]:.2f} м")
                prev = q
            for a, sd, wd in (("R", "R", True), ("Rl", "R", False), ("L", "L", True), ("Ll", "L", False)):
                if cur.get(a) is not None:
                    o = reachh(q, sd, wp(cur[a]) if wd else cur[a], wd, prev=pl if sd == "L" else None)
                    if o["_miss"] > .06:
                        print(f"   {s.name} t={k[0]:.2f}: {sd} не дотянулась {o['_miss']:.2f} м")
                    q.update(o)
                    if sd == "L":
                        pl = o
            K.append((k[0], q, k[2] if len(k) > 2 else "io"))
        s.tr = move.Track(K, t0, t1, idle=idle, seed=seed, pre=.4, stride=stride, phase=phase)

    def pose(s, t):
        p = s.tr.at(t)
        if s.breath:
            f, a = s.breath if not callable(s.breath) else s.breath(t)
            q = np.sin(2 * np.pi * f * t)
            p["cp"] += a * q
            p["hp"] -= a * .7 * q
        for a, b in s.talk:
            k = float(ss(t, a - .05, a + .12) * (1 - ss(t, b - .1, b + .15)))
            if k > 0:
                p["hp"] += k * (2.6 * wob(t, s.seed + 11, 3.1) + 1.4 * wob(t, s.seed + 12, 6.))
                p["hy"] += k * 2.4 * wob(t, s.seed + 13, 1.6)
                p["hr"] += k * 2.0 * wob(t, s.seed + 14, 1.9)
        sh = s.shiver(t) if callable(s.shiver) else s.shiver
        if sh:
            for i, a in enumerate(("hp", "hy", "hr", "cp", "alp", "arp")):
                p[a] += sh * wob(t, s.seed + 20 + i, 9.)
        for q in s.kick:
            if t >= q:
                x = t - q
                k = s.kickk * np.exp(-x * 11) * min(x / .012, 1.)
                p["arp"] += 13 * k
                p["alp"] += 9 * k * (1 if p["tw"][0] > .5 else 0)
                p["cp"] -= 5 * k
                p["hp"] += 2 * k
                p["wp"] -= 7 * k
        if s.mod:
            s.mod(t, p)
        return p

    def sol(s, t):
        k = round(float(t), 6)
        if getattr(s, "_c", (None,))[0] != k:
            p = s.pose(t)
            s._c = (k, move.solve(p), p)
        return s._c[1], s._c[2]

    def lay(s, t):
        E = SS.E
        n = s.skin(t) if callable(s.skin) else s.skin
        if n is None:
            return 0
        if s.blink and n + "_blink" in E.skin:
            i = np.searchsorted(_blinks(s.seed), t)
            if i and t - _blinks(s.seed)[i - 1] < .12:
                n += "_blink"
        return E.skin[n]

    def wpn(s, t):
        if s.w is None or isinstance(s.w, str):
            return s.w
        n = None
        for a, b in s.w:
            if t >= a:
                n = b
        return n

    def at(s, t, clash=True):
        """→ (записи персонажа, предметы)."""
        so, p = s.sol(t)
        W, m = [], s.model
        v = np.linalg.norm([float(s.tr.at(t + e)[a][0] - s.tr.at(t - e)[a][0]) / (2 * e) for a, e in (("x", .03), ("y", .03))])
        kw = {}
        if m.split("_")[0] in ("master", "cook", "teach", "mute"):
            f = min(v * 9, 46)
            kw = dict(sway=tuple(np.array(s.sway) + f * np.array([.6, .5, .35, .3]) + 2.2 * np.sin(2.3 * t + s.seed + np.arange(4) * .9) * (1 + v)), wave=1.5 + v, ph=t * (2.4 + 2 * v))
        else:
            la = s.lay(t)
            m = SS.BODY(la) if m == "std" else m
            kw = dict(layer=la)
        d = 0. if s.diss is None else float(s.diss(t))
        if d < 1:
            C = F.ent(m, so, p, eyes=s.eyes(t) if callable(s.eyes) else s.eyes, diss=d, extra=(("vest",) if s.vest else ()) + tuple(s.extra), **kw)
        else:
            C = []
        if not s.head:
            for q in C:
                q["M"] = np.array(q["M"])
                q["M"][A_.HEAD] = 0
        n = s.wpn(t)
        if n:
            W.append((n, so["W"][0]))
        if s.shield:
            W.append(("shield", F.shield(so, low=3.4)))
        if s.left:
            W += s.left(t, so)
        if s.size:                                                  # рост: дети маленькие и головастые, Повар великан
            C, W = grown(C, W, so["root"][0][:3, 3], *s.size)
        if clash:
            CHECK.append((s, so, n))
        return C, W

    def eye(s, t, e=(0, -2.6, 28.2)):
        so, _ = s.sol(t)
        return (so["M"][0][A_.HEAD] @ np.append(np.array(e, float), 1))[:3]

    def muz(s, t):
        """Дуло: точка и направление."""
        so, _ = s.sol(t)
        M = so["W"][0]
        k = s.wpn(t)
        return M[:3, 3] + M[:3, :3] @ muzzle(k), M[:3, 1] / np.linalg.norm(M[:3, 1])


_MZ = {}


def muzzle(k):
    """Где у оружия дуло: верх самой дальней по y кромки."""
    if k not in _MZ:
        P = move.weapon_points(k)
        y = P[:, 1].max()
        Q = P[P[:, 1] > y - .08]
        _MZ[k] = np.array([0, y, Q[:, 2].min() + .03 if "pistol" in k else Q[:, 2].mean()])
    return _MZ[k]


# ------------------------------------------------------------------- демон
def _dead(a):
    return {k: v for k, v in a.items() if k in F.BI}


class Dem:
    """Демон k (0…3). keys: [(t, dict(x, y, z, yaw, кость=(rx, ry, rz)…, grip=сила сжатия, reach=[dict(S, p, tip, wide, face, palm)])[, вход])].
    walk=True — ноги шагают по пройденному пути. eyes(t) — сила глаз, lid(t) — 0 открыты, 1 прищур, 2 закрыты."""

    def __init__(s, k, keys, *, eyes=5., lid=0, walk=True, lock=True, idle=1., seed=0, mod=None, talk=(), diss=None, cut=(), scale=None, model=None, post=None):
        s.k, s.eyes, s.lid, s.walk, s.lock, s.idle, s.seed, s.mod, s.talk, s.diss, s.cut = k, eyes, lid, walk, lock, idle, seed + k * 7, mod, talk, diss, cut
        s.model, s.scale, st = F.FOUR[k]
        s.model, s.scale, s.post = model or s.model, scale or s.scale, post
        cur, s.K = dict(x=0., y=0., z=0., yaw=0., grip=.2), []
        ang = {**F.STAND, **st}
        ang = {k_: v for k_, v in ang.items()}
        for q in keys:
            d = dict(q[1])
            rc = d.pop("reach", ())
            for a in ("x", "y", "z", "yaw", "grip", "gripR", "gripL"):
                if a in d:
                    cur[a] = d.pop(a)
            ang = dict(ang, **F.claws(cur.get("gripR", cur["grip"]), "R"), **F.claws(cur.get("gripL", cur["grip"]), "L"))
            ang.update(d)
            for r in ([rc] if isinstance(rc, dict) else rc):
                r = dict(r)
                S_ = r.pop("S")
                kw = dict(x=cur["x"], y=cur["y"], z=cur["z"], yaw=cur["yaw"], scale=s.scale, lock=lock, ang={k_: v for k_, v in ang.items()})
                o = F.reach(kw, S_, r.pop("p"), **r)
                ang.update(o)
            s.K.append((q[0], np.array([cur[a] for a in ("x", "y", "z", "yaw")], float), dict(ang), q[2] if len(q) > 2 else "io"))
        s.names = [b[0] for b in F.BOSS]
        s.A = [np.array([a.get(n, (0, 0, 0)) for n in s.names], float) for _, _, a, _ in s.K]
        T = np.linspace(s.K[0][0], s.K[-1][0], 400) if len(s.K) > 1 else np.array([s.K[0][0], s.K[0][0] + 1])
        P = np.array([s._pos(t)[:2] for t in T])
        s.T, s.path = T, np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])

    def _pos(s, t):
        return kf(t, [(k[0], k[1], k[3]) for k in s.K])

    def ang(s, t):
        a = kf(t, [(k[0], q, k[3]) for k, q in zip(s.K, s.A)])
        i = {n: j for j, n in enumerate(s.names)}
        q = 2 * np.pi * t / 3.1 + s.seed
        a = np.array(a)
        a[i["chest"], 0] += 1.6 * s.idle * np.sin(q)
        a[i["head"], 0] -= 1.2 * s.idle * np.sin(q + .5)
        a[i["head"], 2] += 2.0 * s.idle * wob(t, s.seed + 1, .5)
        for S_, w in (("R", 1), ("L", -1)):
            a[i["arm" + S_], 0] += 2.2 * s.idle * wob(t, s.seed + 2 + w, .5)
            for f in range(3):
                a[i[f"f{S_}{f}a"], 1] += 3. * s.idle * wob(t, s.seed + 5 + f + w, .9)
        if s.walk and s.path[-1] > .3:
            d = np.interp(t, s.T, s.path)
            v = (np.interp(t + .05, s.T, s.path) - np.interp(t - .05, s.T, s.path)) / .1
            k = np.clip(v / 1.2, 0, 1) * min(1. + max(v - 3, 0) * .10, 1.5)
            ph = 2 * np.pi * d / (34 * s.scale * (1 + .10 * max(v - 2, 0))) + s.seed
            for S_, w in (("R", 0.), ("L", np.pi)):
                c = ph + w
                a[i["thigh" + S_], 0] += k * (4 - 25 * np.sin(c))
                a[i["shin" + S_], 0] += k * (26 * max(np.cos(c), 0) ** 1. + 2)
                a[i["foot" + S_], 0] += k * (10 * np.sin(c) - 6 * max(np.cos(c), 0))
                a[i["arm" + S_], 0] += k * 13 * np.sin(c)
            a[i["pelvis"], 0] += k * 3
            a[i["chest"], 2] += k * 5 * np.sin(ph)
            a[i["head"], 2] -= k * 4 * np.sin(ph)
        for t0, t1 in s.talk:
            k = float(ss(t, t0 - .1, t0 + .2) * (1 - ss(t, t1 - .1, t1 + .3)))
            a[i["head"], 0] += k * 3.5 * wob(t, s.seed + 30, 1.5)
            a[i["head"], 1] += k * 4. * wob(t, s.seed + 31, .9)
        return {n: a[j] for n, j in i.items()}

    def M(s, t):
        k = round(float(t), 6)
        if getattr(s, "_c", (None,))[0] != k:
            x, y, z, yaw = s._pos(t)
            a = s.ang(t)
            if s.mod:
                r = s.mod(t, a)
                if r:
                    x, y, z = np.array([x, y, z]) + r
            M = F.boss(x=x, y=y, z=z, yaw=yaw, ang=a, scale=s.scale, lock=s.lock)
            if s.post:
                M = s.post(t, M, (x, y, z))
            s._c = (k, M)
        return s._c[1]

    def at(s, t):
        e = s.eyes(t) if callable(s.eyes) else s.eyes
        for a, b in s.talk:
            if a <= t < b + .1:
                e = e * (1 + .45 * abs(wob(t, s.seed + 33, 3.5)))
        d = 0. if s.diss is None else float(s.diss(t))
        if d >= 1:
            return []
        li = s.lid(t) if callable(s.lid) else s.lid
        return [dict(model=s.model, M=np.array(s.M(t)), tex=(int(li), 0, float(e), d))]

    def bone(s, t, b, px=(0, 0, 0)):
        return (s.M(t)[F.BI[b]] @ np.append(np.array(px, float), 1))[:3]

    def face(s, t):
        return s.bone(t, "head", F.FACE)


def ceiling(h):
    """Вниз головой на потолке высотой h."""
    def f(t, M, p):
        X = np.diag([-1., 1, -1, 1])
        X[:3, 3] = (2 * p[0], 0, h + p[2])
        return X @ M
    return f


# ------------------------------------------------------- твёрдое тело с углами
class Rigid:
    """Коробка с настоящими ударами углов: пол, стены, ящики. h — полуразмеры по осям предмета, c — где её середина в осях предмета."""

    def __init__(s, h, M, v=(0, 0, 0), w=(0, 0, 0), t0=0., dur=3., *, c=(0, 0, 0), e=.25, mu=.5, boxes=(), planes=(), floor=0., hz=480, m=1., drag=.15):
        h = np.array(h, float)
        R = np.array(M[:3, :3], float)
        R = R / np.linalg.norm(R, axis=0)
        s.c, s.t0, s.hz = np.array(c, float), t0, hz
        p = np.array(M[:3, 3], float) + R @ s.c
        v, w = np.array(v, float), np.array(w, float)
        I = m / 3 * np.array([h[1] ** 2 + h[2] ** 2, h[0] ** 2 + h[2] ** 2, h[0] ** 2 + h[1] ** 2])
        K = np.array([(a, b, d) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)], float) * h
        PL = [((0, 0, 1.), floor)] + [(np.array(n, float), d) for n, d in planes]
        BX = [(np.array(a, float), np.array(b, float)) for a, b in boxes]
        s.P, s.R, dt, s.hits, quiet = [p.copy()], [R.copy()], 1 / hz, [], 0
        for k in range(int(dur * hz)):
            if quiet < hz // 5:
                v[2] -= 9.81 * dt
                v *= 1 - drag * dt
                w *= 1 - .6 * dt
                p = p + v * dt
                a = np.linalg.norm(w)
                if a > 1e-9:
                    u = w / a
                    q = a * dt
                    X = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]])
                    R = (np.eye(3) + np.sin(q) * X + (1 - np.cos(q)) * X @ X) @ R
                C = []
                r = K @ R.T
                Q = p + r
                for n, d in PL:
                    n = np.asarray(n, float)
                    dp = d - Q @ n
                    for i in np.flatnonzero(dp > 0):
                        C.append((r[i], n, dp[i]))
                for lo, hi in BX:
                    ins = ((Q > lo) & (Q < hi)).all(1)
                    for i in np.flatnonzero(ins):
                        g = np.concatenate([Q[i] - lo, hi - Q[i]])
                        j = int(g.argmin())
                        n = np.zeros(3)
                        n[j % 3] = -1 if j < 3 else 1
                        C.append((r[i], n, g[j]))
                Ii = R @ np.diag(1 / I) @ R.T
                big = 0.
                for it in range(4 if C else 0):
                    for ri, n, dp in C:
                        u = v + np.cross(w, ri)
                        vn = u @ n
                        if vn >= 0:
                            continue
                        rn = np.cross(ri, n)
                        jn = -(1 + (e if vn < -.35 else 0)) * vn / (1 / m + rn @ Ii @ rn)
                        big = max(big, -vn)
                        tv = u - vn * n
                        tl = np.linalg.norm(tv)
                        J = jn * n
                        if tl > 1e-6:
                            tv = tv / tl
                            rt = np.cross(ri, tv)
                            J = J - min(mu * jn, tl / (1 / m + rt @ Ii @ rt)) * tv
                        v = v + J / m
                        w = w + Ii @ np.cross(ri, J)
                if C:
                    dm = max(q[2] for q in C)
                    n = next(q[1] for q in C if q[2] == dm)
                    p = p + n * max(dm - .0008, 0) * .6
                    w *= 1 - 3.5 * dt
                    if big > .8 and (not s.hits or k * dt + t0 - s.hits[-1][0] > .06):
                        s.hits.append((k * dt + t0, big))
                quiet = quiet + 1 if C and np.linalg.norm(v) < .06 and np.linalg.norm(w) < .35 else 0
            s.P.append(p.copy())
            s.R.append(R.copy())
        s.P, s.R = np.array(s.P), np.array(s.R)

    def at(s, t):
        x = np.clip((t - s.t0) * s.hz, 0, len(s.P) - 1.001)
        i = int(x)
        f = x - i
        R = s.R[i] * (1 - f) + s.R[i + 1] * f
        u, _, vt = np.linalg.svd(R)
        R = u @ vt
        M = np.eye(4)
        M[:3, :3] = R
        M[:3, 3] = s.P[i] * (1 - f) + s.P[i + 1] * f - R @ s.c
        return M


def mat4(p, x=(1, 0, 0), y=(0, 1, 0), z=None):
    """Матрица предмета: где кулак (начало), куда смотрят его оси x (толщина) и y (вверх по рисунку)."""
    x, y = np.array(x, float), np.array(y, float)
    y /= np.linalg.norm(y)
    x = x - y * (x @ y)
    x /= np.linalg.norm(x)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, np.cross(x, y) if z is None else z, p
    return M


def blend4(A, B, k):
    """Плавно из матрицы A в матрицу B (жёсткие, без масштаба)."""
    k = float(np.clip(k, 0, 1))
    if k <= 0 or k >= 1:
        return np.array(A if k <= 0 else B)
    D = B[:3, :3] @ A[:3, :3].T
    from scipy.spatial.transform import Rotation
    q = Rotation.from_matrix(D).as_rotvec() * k
    M = np.eye(4)
    M[:3, :3] = Rotation.from_rotvec(q).as_matrix() @ A[:3, :3]
    M[:3, 3] = A[:3, 3] * (1 - k) + B[:3, 3] * k
    return M


# ------------------------------------------------------------------ выстрелы
def bang(t, t0, p, d, k=1., col=(1., .62, .26), seed=0):
    """Вспышка у дула: → (glow, lights, smoke)."""
    a = t - t0
    gl, li, sm = [], [], []
    if 0 <= a < .075:
        f = (1 - a / .075) ** 1.6 * k
        c = np.array(col)
        r = np.random.default_rng(int(t0 * 1000) % 9973 + seed)
        gl.append([*(p + d * .10), .15 * k, *(d * .30 * k), 0, *(c * 5. * f), 0])
        gl.append([*(p + d * .04), .07 * k, 0, 0, 0, 0, *(np.array([1., .9, .7]) * 12 * f), 0])
        for _ in range(6):
            u = d + r.normal(size=3) * .55
            u /= np.linalg.norm(u)
            gl.append([*(p + u * .1 * k), .014 * k, *(u * r.uniform(.12, .34) * k), 0, *(c * 9 * f), 0])
        li.append((tuple(p + d * .25), 7.5 * k ** .5, tuple(c * 9. * f * k), .12))
    if 0 <= a < 1.1:
        n = 7
        r = np.random.default_rng(int(t0 * 777) % 9973 + seed)
        x = a / 1.1
        q = p + d * (.08 + .5 * (1 - np.exp(-5 * a)))[None] * r.uniform(.3, 1., (n, 1)) + r.normal(size=(n, 3)) * .05 * (1 + 3 * x) + np.array([0, 0, .22]) * a
        sm = np.hstack([q, (.05 + .28 * x * r.uniform(.6, 1., n))[:, None], np.full((n, 3), .10), np.full((n, 1), .30 * k * (1 - x) ** 1.6 * min(a / .02, 1)), r.uniform(0, 9, (n, 1)), r.uniform(0, 6, (n, 1)) + a, np.zeros((n, 1)), np.full((n, 1), 1.4)])
    return gl, li, sm


def tracer(t, t0, p, d, L=14., v=90., col=(1., .72, .36), k=1.):
    """След пули."""
    a = t - t0
    s = a * v
    if a < 0 or s - 1.6 > L:
        return []
    m, h = min(s, L), .8
    return [[*(p + d * (m - h)), .010, *(d * h), 0, *(np.array(col) * 4.5 * k), 0]]


class Shells:
    """Гильзы: вылетают из окна затвора, падают, звенят. shots: [(t, точка, куда вбок, скорость)]."""

    def __init__(s, shots, item=None, size=(.016, .034, .016), seed=0, floor=0.):
        r = np.random.default_rng(seed)
        s.item, s.B = item, []
        for t0, p, side in shots:
            u = np.array(side, float)
            u = u / np.linalg.norm(u)
            M = mat4(p, r.normal(size=3), r.normal(size=3))
            s.B.append(Rigid(np.array(size) / 1., M, u * r.uniform(1.6, 2.5) + (0, 0, r.uniform(1.6, 2.4)) + r.normal(size=3) * .2, r.normal(size=3) * 22, t0, 1.6, e=.42, mu=.35, floor=floor, hz=240))
        s.size = size

    def at(s, t):
        """→ (предметы, коробочки debris)."""
        W, D = [], []
        for b in s.B:
            if t >= b.t0:
                M = b.at(t)
                if s.item:
                    W.append((s.item, M))
                else:
                    q = M.copy()
                    q[:3, :3] = M[:3, :3] * (np.array(s.size) * 2)
                    D.append(blood.box(q, SS.E.B("gold_block"), .4, .3))
        return W, D


# ----------------------------------------------------------------- сборка кадра
def V(*a):
    a = [np.asarray(q, float).reshape(-1, 12) for q in a if len(q)]
    return np.vstack(a) if a else np.zeros((0, 12))


class Frame:
    """Собирает словарь кадра: f = Frame(t, S, cam); f.add(актёры…); f.fire(…); return f.out(…)."""

    def __init__(s, t, S, c, ts=None):
        s.t, s.S, s.c, s.ts = t, dict(S), c, t if ts is None else ts
        s.C, s.W, s.L, s.sp, s.sm, s.gl, s.db, s.rb = [], [], [], [], [], [], [], []

    def add(s, *A):
        for a in A:
            r = a.at(s.t)
            if isinstance(r, tuple):
                s.C += r[0]
                s.W += r[1]
            else:
                s.C += r
        return s

    def fire(s, act, times, k=1., L=14., col=(1., .62, .26), trace=True):
        for i, t0 in enumerate(times):
            if -.001 <= s.t - t0 < 1.2:
                p, d = act.muz(t0)
                g, l, m = bang(s.t, t0, p, d, k, col, i)
                s.gl += g
                s.L = l + s.L
                if len(m):
                    s.sm.append(m)
                if trace:
                    s.gl += tracer(s.t, t0, p, d, L, col=col, k=k)
        return s

    def out(s, post=None, **k):
        g = [q for q in s.gl if len(q)]
        g = V(*[np.asarray(q).reshape(-1, 12) for q in g]) if g else np.zeros((0, 12))
        d = dict(t=s.t, ts=s.ts, set=s.S, L=k.pop("L", SS_L0), cam=s.c, chars=s.C, weapons=s.W, post=dict(dict(expo=1.1, con=.2, shad=(0, .001, .003)), **(post or {})), lights=s.L, spots=s.sp, smoke=V(*s.sm), glow=g, debris=s.db)
        if len(s.rb):
            d["ribbon"] = np.vstack(s.rb)
        d.update(k)
        return d


SS_L0 = (0.3, -.5, .8)


def shell_side(act, t):
    so, _ = act.sol(t)
    return -so["W"][0][:3, 0]


# ------------------------------------------------------------ общие приёмы сцен
LENS = np.array([0, .33, -.085])                                    # линза фонарика под стволом


def torch(act, t, k=1., c=(17., 16.6, 15.6), a=48, r=18, up=.0):
    """Луч фонарика под стволом актёра → прожектор."""
    so, _ = act.sol(t)
    M = so["W"][0]
    d = M[:3, 1] / np.linalg.norm(M[:3, 1])
    return dict(p=tuple(M[:3, 3] + M[:3, :3] @ LENS + d * .06), d=tuple(d + (0, 0, up)), a=a, r=r, c=tuple(np.array(c) * k), soft=.7)


def spot(p, to, a, r, c, soft=.8):
    """Прожектор из точки в точку."""
    p, to = np.array(p, float), np.array(to, float)
    return dict(p=tuple(p), d=tuple(to - p), a=a, r=r, c=tuple(np.array(c, float)), soft=soft)


def T4(p, R=None):
    M = np.eye(4)
    M[:3, 3] = p
    if R is not None:
        M[:3, :3] = R
    return M


def moved(C, T):
    """Записи персонажа, перенесённые матрицей T."""
    return [dict(q, M=T @ np.array(q["M"])) for q in C]


def unscale(M):
    """Матрица кости без масштаба пикселя."""
    M = np.array(M, float)
    M[:3, :3] /= np.linalg.norm(M[:3, :3], axis=0)
    return M


def infist(so, side, k, off=(0, 0, .03), y=(0, 0, 1), x=(1, 0, 0), s=1.):
    """Предмет k в кулаке: середина в off, длина вдоль y, толщина вдоль x — всё в осях кулака."""
    import scenes_places as SP
    F_ = fistm(so, side)
    R = F_[:3, :3]
    return (k, SP.lay(k, (F_ @ np.append(np.array(off, float), 1))[:3], R @ np.array(y, float), R @ np.array(x, float), s))


def mouth(so, k="halfcookie", s=.62, side=1.):
    """Печенье во рту."""
    import scenes_places as SP
    H = so["M"][0][A_.HEAD]
    return (k, SP.lay(k, (H @ np.array([0, -5.3, 25.4, 1.]))[:3], H[:3, :3] @ np.array([side, 0, 0]), H[:3, :3] @ np.array([0, -.45, 1.]), s))


def steps(t0, t1, n, name="шаг", g=.4, pan=0.):
    """n шагов между t0 и t1."""
    for i, t in enumerate(np.linspace(t0, t1, n)):
        cue(t, name, g * (1 - .12 * (i % 2)), pan=pan)


def rainy(t, eye, n=2000, k=.8, cut=None, **kw):
    """Дождь вокруг камеры; cut(p) — где он не идёт."""
    r = SS.rain(t, np.array(eye, float), n, k=k, **kw)
    return r[~cut(r[:, :3])] if cut else r


def drops(p, v, n, t, t0, dt=.12, **k):
    """Брызги крови, начавшиеся в момент t0."""
    return blood.spray(p, v, n, t=t - t0, dt=dt, **k) if t > t0 else []


class Held:
    """Человек в кисти демона: act решён в позе «как держат», дальше едет вместе с костью руки и чуть качается."""

    def __init__(s, act, dem, side, t0, swing=(4., .55), p=None):
        s.act, s.dem, s.side, s.sw, s.t0 = act, dem, side, swing, t0
        s.H0 = unscale(dem.M(t0)[F.BI["hand" + side]])
        so, _ = act.sol(t0)
        s.p = (so["M"][0][A_.HEAD] @ np.array([0, 0, 30., 1.]))[:3] if p is None else np.array(p)

    def T(s, t):
        T = unscale(s.dem.M(t)[F.BI["hand" + s.side]]) @ np.linalg.inv(s.H0)
        a = np.radians(s.sw[0]) * np.sin(2 * np.pi * s.sw[1] * t)
        b = np.radians(s.sw[0] * .6) * np.sin(2 * np.pi * s.sw[1] * 1.3 * t + 1)
        R = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]) @ np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
        Q = np.eye(4)
        Q[:3, :3] = R
        Q[:3, 3] = s.p - R @ s.p
        q = T @ Q
        q[:3, 3] = T[:3, 3] + T[:3, :3] @ s.p - q[:3, :3] @ s.p
        # тело висит вниз: поворот кисти передаётся только наполовину
        return q

    def at(s, t):
        C, W = s.act.at(t)
        T = s.T(t)
        return moved(C, T), [(k, T @ m) for k, m in W]


def neck(so, t=0., item="cross", k=1.):
    """Крестик на груди, на шнурке: слегка качается."""
    import scenes_places as SP
    H = so["M"][0][A_.CHEST]
    R = H[:3, :3] / np.linalg.norm(H[:3, 0])
    d = np.array([.10 * wob(t, 3, .8), .05, -1.])
    d /= np.linalg.norm(d)
    return (item, SP.lay(item, (H @ np.array([0, -2.95, 18.6, 1.]))[:3], R @ -d, R @ np.array([0, -1., 0]), .62 * k))


def cord(so):
    """Шнурок крестика: две тонкие полоски от шеи."""
    H = so["M"][0][A_.CHEST]
    out = []
    for s in (-1, 1):
        p, q = np.array([s * 2.6, -2.75, 23.8]), np.array([s * .25, -2.95, 19.9])
        y = (q - p) / np.linalg.norm(q - p)
        z = np.array([0, -1., 0])
        M = np.eye(4)
        M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(y, z) * .22, y * np.linalg.norm(q - p), z * .12, (p + q) / 2
        out.append(blood.box(H @ M, SS.E.B("black_concrete"), .1, .2))
    return out


def digits(s, p, r, u, px, c=(5., .25, .2), k=1.):
    """Цифры табло светящимися точками: p — середина, r — вправо, u — вверх."""
    import titles
    m = titles.mask(s)
    y, x = np.nonzero(m)
    P_ = np.array(p, float) + np.outer(x - (m.shape[1] - 1) / 2, np.array(r, float)) * px - np.outer(y - (m.shape[0] - 1) / 2, np.array(u, float)) * px
    n = len(P_)
    return np.hstack([P_, np.full((n, 1), px * .62), np.zeros((n, 4)), np.tile(np.array(c) * k, (n, 1)), np.zeros((n, 1))])


def grown(C, W, root, k, head=1.):
    """Персонаж и его предметы, увеличенные в k раз от точки на полу; голова ещё в head раз."""
    T = np.diag([k, k, k, 1.])
    T[:3, 3] = root * (1, 1, 0) * (1 - k)
    H = np.diag([head, head, head, 1.])
    H[:3, 3] = np.array([0, 0, 24.]) * (1 - head)
    o = []
    for q in C:
        M = np.array([T @ m for m in q["M"]])
        M[A_.HEAD] = M[A_.HEAD] @ H
        o.append(dict(q, M=M))
    return o, [(n, T @ m) for n, m in W]


def ear(d, k="phone_on"):
    """Хват телефона (phone_on) или трубки (handset) у правого уха для позы d → значение для hold."""
    s, _ = F.human(dict(SS.N0, **{a: b for a, b in d.items() if a in move.BASE or a in SS.N0}))
    H = s["M"][0][A_.HEAD]
    p, y, z = (((-6.3, -4.0, 25.2), (0, .10, 1.), (0, 1., -.1)) if k == "phone_on" else ((-7.4, -1.8, 26.6), (0, .42, .91), (-1., 0, 0)))
    n = lambda v: H[:3, :3] @ np.array(v, float) / np.linalg.norm(H[:3, 0])      # noqa: E731
    return (tuple((H @ np.array([*p, 1.]))[:3]), tuple(n(y)), tuple(n(z)), dict(world=True, raw=True, ew=1.2))


def gun(model, how="CARRY", tilt=0., **d):
    """Поза крестоносца с дробовиком в двух руках (CARRY — у груди, AIM — у плеча)."""
    H = getattr(SS, how)["sg_" + model]
    return dict(H[2], tw=1., **{**dict(hold=(H[0], tuple(np.array(H[1], float) + (0, 0, tilt)), (-.58, 0, -.80) if how == "CARRY" else (0, 0, -1), dict(ew=1.6))), **d})


def xf(D, T):
    """Коробочки debris, перенесённые матрицей T."""
    o = []
    for q in D:
        M = np.eye(4)
        M[:3] = np.reshape(q[:12], (3, 4))
        M = T @ M
        o.append([*M[0], *M[1], *M[2], *q[12:]])
    return o


def bx(c, h, lay, R=None, wet=.1, tex=.5):
    """Коробочка debris: середина, полуразмеры, материал."""
    M = np.eye(4)
    M[:3, :3] = (np.eye(3) if R is None else R) * (np.array(h, float) * 2)[None]
    M[:3, 3] = c
    return blood.box(M, SS.E.B(lay) if isinstance(lay, str) else lay, wet, tex)


def hang(h):
    """Вниз головой: подошвы на высоте h (число или h(t)). Точка мира (x, y, z) ↔ в осях демона inv(x, y, z)."""
    def f(t, M, p):
        X = np.diag([-1., 1, -1, 1])
        X[:3, 3] = (2 * p[0], 0, h(t) if callable(h) else h)
        return X @ M
    return f


def ash(t, t0, p, seed=0, n=26, k=1.):
    """Тень рассыпалась: облако пепла и гаснущие искры. → (дым, искры)"""
    if not 0 <= t - t0 < 1.6:
        return np.zeros((0, 12)), np.zeros((0, 12))
    p = np.array(p, float)
    return (fx.puffs(t, t0, p, n=n, r=.32, speed=1.3 * k, up=.35, life=1.5, size=(.08, .42), col=(.012, .012, .014), al=.7, seed=seed),
            fx.sparks(t, t0, p, n=26, d=(0, 0, .6), spread=.8, speed=(1, 4), kind="fire", life=.7, seed=seed, w=.006))


def shade(keys, t0=None, t1=None, *, die=None, seed=0, **k):
    """Тень: чёрный силуэт с белыми глазами; die — когда рассыпается пеплом."""
    d = None if die is None else (lambda t: float(ss(t, die, die + .42)))
    e = 3. if die is None else (lambda t: 3. * (1 - float(ss(t, die, die + .1))))
    return Act("std", keys, t0, t1, skin="shade", eyes=e, diss=d, seed=seed, blink=False, shiver=1.6, name=f"тень{seed}", **k)


def walkto(p, q, t0, t1, run=1., **d):
    """Ключи: пройти или пробежать из p в q."""
    y = np.degrees(np.arctan2(q[0] - p[0], -(q[1] - p[1])))
    return [(t0, dict(dict(run=run, foot=1. - min(run, 1.), cp=8 * run, hp=-4), x=p[0], y=p[1], yaw=y, **d)), (t1, dict(x=q[0], y=q[1]), "lin")]


def horns(C, W, D, t, tilt=(0., 0., 0.), at=(0., 1.5, 44.)):
    """Человек на рогах демона D: середина тела висит на голове."""
    H = unscale(D.M(t)[F.BI["head"]])
    p = D.bone(t, "head", at)
    q = (C[0]["M"][A_.CHEST] @ np.array([0, 0, 15., 1.]))[:3]
    R = H[:3, :3] @ models.rot("z", tilt[2]) @ models.rot("x", tilt[0]) @ models.rot("y", tilt[1])
    T = np.eye(4)
    T[:3, :3], T[:3, 3] = R, p - R @ q
    return moved(C, T), [(k, T @ m) for k, m in W]


def fling(C, W, t, t0, v, w=(1, 0, 0), wz=300., floor=.25, drag=.4, q=None):
    """Тело летит кувырком с момента t0: v — скорость, w — ось, wz — градусов в секунду, q — вокруг чего крутится."""
    a = max(t - t0, 0.)
    q = (C[0]["M"][A_.CHEST] @ np.array([0, 0, 13., 1.]))[:3] if q is None else np.array(q, float)
    v = np.array(v, float)
    k = (1 - np.exp(-drag * a)) / drag
    tf = (v[2] + np.sqrt(v[2] ** 2 + 2 * 9.8 * max(q[2] - floor, 0))) / 9.8
    b = min(a, tf)
    p = q + v * (k, k, 0) + (0, 0, v[2] * b - 4.9 * b * b)
    an = np.radians(wz) * (b + .12 * (1 - np.exp(-6 * max(a - tf, 0))))
    w = np.array(w, float) / np.linalg.norm(w)
    X = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
    R = np.eye(3) + np.sin(an) * X + (1 - np.cos(an)) * X @ X
    T = np.eye(4)
    T[:3, :3], T[:3, 3] = R, p - R @ q
    return moved(C, T), [(n, T @ m) for n, m in W], tf + t0


def halves(act, t, tc, d, seed=0, tone="dark"):
    """Человек разрублен поперёк пояса в момент tc, d — куда прошёл клинок. Верх слетает, ноги стоят миг и падают. → (записи, срезы)."""
    if t < tc:
        return act.at(t)[0], []
    g = np.random.default_rng(seed)
    C, _ = act.at(tc, clash=False)
    M = np.array(C[0]["M"], float)
    H, Z = M[A_.HIPS], np.zeros((4, 4))
    c = (H @ np.array([0, 0, 12., 1.]))[:3]
    up, lo = [], []
    for e in C:
        m = np.array(e["M"], float)
        a, b = m.copy(), m.copy()
        a[A_.HIPS] = a[A_.CHEST]                                    # торс — одна сетка: целиком уходит верхней половине
        a[[A_.LEG_R, A_.LEG_L]] = Z
        b[[A_.HIPS, A_.CHEST, A_.HEAD, A_.ARM_R, A_.ARM_L]] = Z
        up.append(dict(e, M=a)), lo.append(dict(e, M=b))
    d = np.array(d, float)
    ax = np.cross((0, 0, 1.), d)
    U, _, _ = fling(up, [], t, tc, (*(d[:2] * g.uniform(1.0, 1.9)), g.uniform(1.2, 2.2)), ax + g.normal(size=3) * .25, g.uniform(110, 170), floor=.20, q=c + (0, 0, .35))
    k = min(max(t - tc - .22, 0) / .55, 1.) ** 2                     # ноги постояли и упали
    L_ = lo
    if k > 0:
        an = np.radians(86) * k
        f = -d / max(np.linalg.norm(d), 1e-6)
        w = np.cross((0, 0, 1.), f)
        X = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
        T, o = np.eye(4), np.array([c[0], c[1], .06])
        T[:3, :3] = np.eye(3) + np.sin(an) * X + (1 - np.cos(an)) * X @ X
        T[:3, 3] = o - T[:3, :3] @ o + (0, 0, .06 * k)
        L_ = moved(lo, T)
    B = [blood.cap(U[0]["M"][A_.CHEST], (0, 0, 11.9), (0, 0, -1), (7.6, 3.8), tone), *[blood.cap(L_[0]["M"][i], (x, 0, 12.1), (0, 0, 1), (3.8, 3.8), tone) for i, x in ((A_.LEG_R, -2), (A_.LEG_L, 2))]]
    return U + L_, B


def fade(C, d):
    """Записи рассыпаются: d 0…1."""
    return [] if d >= 1 else [dict(e, tex=(*tuple(e["tex"])[:3], float(d))) for e in C] if d > 0 else C


def table(c, h, n="oak_planks", leg="gray_concrete#8a8a90"):
    """Стол: столешница и две боковины. c — середина пола, h — (полдлины по x, полдлины по y, высота)."""
    c = np.array(c, float)
    s = (1, 0) if h[0] >= h[1] else (0, 1)
    o = [bx(tuple(c + (0, 0, h[2] - .03)), (h[0], h[1], .03), n)]
    for k in (-1, 1):
        o.append(bx(tuple(c + (s[0] * k * (h[0] - .08), s[1] * k * (h[1] - .08), h[2] / 2 - .03)), (.04 if s[0] else h[0] * .85, .04 if s[1] else h[1] * .85, h[2] / 2 - .03), leg))
    return o


def papers(t, t0, p, seed=0, up=(1.2, 3.0), spread=1.2, floor=0.):
    """Листы бумаги взлетают из точек p и порхают вниз."""
    a = np.atleast_1d(t - np.asarray(t0, float))
    p = np.atleast_2d(p)
    o = []
    for i in range(len(p)):
        k = a[i % len(a)]
        g = np.random.default_rng(seed * 100 + i)
        v, q, w = np.array([*g.normal(0, spread, 2), g.uniform(*up)]), g.uniform(0, 6.28, 3), g.uniform(2, 5, 2)
        k = max(k, 0.)
        z = p[i, 2] + v[2] * (1 - np.exp(-2.2 * k)) / 2.2 - .62 * k * (1 - np.exp(-1.5 * k)) * 1.2
        c = p[i] + np.array([*v[:2] * (1 - np.exp(-1.6 * k)) / 1.6, 0]) + np.array([np.sin(w[0] * k + q[0]) - np.sin(q[0]), np.cos(w[1] * k + q[1]) - np.cos(q[1]), 0]) * .10
        c[2] = max(z, floor + .006 + i * .0004)
        f = min((c[2] - floor) * 4, 1.) * min(k * 8, 1.)
        R = models.rot("z", np.degrees(q[2]) + 40 * k * f) @ models.rot("x", f * 38 * np.sin(w[0] * 1.6 * k + q[0])) @ models.rot("y", f * 38 * np.sin(w[1] * 1.6 * k + q[1]))
        o.append(bx(tuple(c), (.10, .14, .002), "white_concrete", R, wet=.0, tex=.15))
    return o


def office_chair(M, lay=("gray_concrete#3a3f48", "iron_block#8f959c")):
    """Офисное кресло на колёсиках из коробочек; M — место (низ колёс, спинка сзади по +y)."""
    a, b = (SS.E.B(k) for k in lay)
    D = [bx((0, 0, .49), (.24, .24, .045), a, tex=.5), bx((0, .235, .86), (.21, .035, .30), a, models.rot("x", -6), tex=.5), bx((0, .24, .58), (.035, .02, .12), b), bx((0, 0, .27), (.03, .03, .18), b)]
    for i in range(5):
        an = np.radians(72 * i + 18)
        u = np.array([np.cos(an), np.sin(an), 0])
        D += [bx(tuple(u * .14 + (0, 0, .09)), (.14, .022, .018), b, models.rot("z", 72 * i + 18)), bx(tuple(u * .27 + (0, 0, .04)), (.022, .03, .04), "black_concrete", models.rot("z", 72 * i + 18))]
    for s in (-1, 1):
        D += [bx((s * .27, .04, .70), (.025, .15, .02), b), bx((s * .27, .10, .60), (.018, .02, .10), b)]
    return xf(D, M)


def extinguisher(M):
    """Огнетушитель: дно в нуле, вверх по z, раструб вперёд по −y."""
    r, k, w = "red_concrete", "black_concrete", "white_concrete"
    return xf([bx((0, 0, .21), (.075, .055, .20), r, wet=.5), bx((0, 0, .21), (.055, .075, .20), r, wet=.5), bx((0, -.077, .24), (.045, .002, .06), w), bx((0, 0, .43), (.04, .04, .025), k), bx((0, .05, .475), (.02, .09, .012), k), bx((0, -.07, .46), (.018, .06, .018), k), bx((0, -.18, .45), (.032, .06, .032), k)], M)


def fists(so):
    """Кулаки в мире: (правый, левый)."""
    return fistm(so, "R")[:3, 3], fistm(so, "L")[:3, 3]


def between(so, y, up=(0, 0, 1.)):
    """Предмет в двух руках: x — от левого кулака к правому, y — куда смотрит, середина между кулаками."""
    r, l = fists(so)
    x = (r - l) / np.linalg.norm(r - l)
    y = np.array(y, float) - x * np.dot(x, y)
    y /= np.linalg.norm(y)
    return T4((r + l) / 2, np.stack([x, y, np.cross(x, y)], 1))


def twoh(d=(0, 1., .02), g=(.14, .41, 1.30), **k):
    """Пистолет в двух руках у глаз."""
    return dict(TWO, **{**dict(hold=(g, d, (0, 0, -1), dict(ew=1.6)), sf=.3), **k})


def rows(X, t, lay, wet=.1, tex=.6, stretch=None):
    """Обломки fx.Bodies → коробочки debris; stretch — доли размера по осям каждого куска."""
    p, R = X.at(t)[:2]
    o = []
    for i in range(len(p)):
        s = np.array([X.size[i]] * 3) * ((1., .7, .8) if stretch is None else stretch[i])
        M = np.eye(4)
        M[:3, :3], M[:3, 3] = np.asarray(R[i]) * s[None], p[i]
        o.append(blood.box(M, lay[i % len(lay)], wet, tex))
    return o


def lerp_ent(A, B, k):
    """Люди на полпути между двумя положениями одного тела (для рывка в пару кадров)."""
    return [dict(b, M=np.array(a["M"], float) * (1 - k) + np.array(b["M"], float) * k) for a, b in zip(A, B)]
