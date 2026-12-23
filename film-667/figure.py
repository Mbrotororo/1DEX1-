"""Позы: Хозяин (32 кости), плащ и фартук крестоносцев, обычные персонажи поверх move.py."""
import numpy as np
import models
import move
from assets import PX, HIPS, CHEST
from models import BOSS, BI, NB, CAPE0, FLAP0

for _k, _v in models.items().items():                               # точки нашего оружия — чтобы не задевало своё тело
    move._PTS[_k] = np.unique(np.round(_v[0][:, :3] / .06).astype(int), axis=0) * .06


def about(piv, R):
    m = np.eye(4)
    m[:3, :3] = R
    p = np.array(piv, float)
    m[:3, 3] = p - R @ p
    return m


def R3(rx=0., ry=0., rz=0.):
    return models.rot("z", rz) @ models.rot("y", ry) @ models.rot("x", rx)


# -------------------------------------------------------------- Хозяин
BS = .0745                                                          # метров в пикселе: сутулый — 3,4 м
STAND = dict(pelvis=(5, 0, 0), belly=(6, 0, 0), chest=(13, 0, 0), head=(-14, 0, 0),
             armR=(-30, 9, 0), foreR=(-12, 0, 0), handR=(4, 0, 0), armL=(-26, -9, 0), foreL=(-16, 0, 0), handL=(4, 0, 0),
             thighR=(-22, 5, 0), shinR=(30, 0, 0), footR=(-14, -5, 0), thighL=(-8, -6, 0), shinL=(22, 0, 0), footL=(-20, 6, 0))
for _s, _o in (("R", 1), ("L", -1)):
    for _i in range(3):
        STAND[f"f{_s}{_i}a"] = (-6 * (_i - 1) * -1, _o * -6, 0)
        STAND[f"f{_s}{_i}b"] = (0, _o * -22, 0)
    STAND[f"t{_s}a"], STAND[f"t{_s}b"] = (-10, _o * 4, 0), (0, _o * -8, 0)


def boss(x=0., y=0., yaw=0., z=0., ang=None, scale=BS, lock=True, base=STAND):
    """→ матрицы 32 костей (px → мир). ang: кость → (rx, ry, rz) поверх базовой позы; rx>0 — наклон вперёд."""
    a = dict(base)
    a.update(ang or {})
    M = []
    for n, p, piv in BOSS:
        m = about(piv, R3(*a.get(n, (0, 0, 0))))
        M.append(m if p < 0 else M[p] @ m)
    M = np.stack(M)
    dz = 0.
    if lock:                                                        # подошвы на полу
        c = np.array([(sx * q, y_, 0, 1.) for q in (1.1, 6.1) for sx in (1,) for y_ in (-4.6, 2.7)]) - np.array([0, 0, models.LG, 0])
        lo = min((M[BI["foot" + s]] @ (c * (k, 1, 1, 1)).T)[2].min() for s, k in (("R", -1), ("L", 1)))
        dz = -lo
    root = np.eye(4)
    root[:3, :3] = models.rot("z", yaw) * scale
    root[:3, 3] = (x, y, z + dz * scale)
    return root @ M


def claws(k, side="RL"):
    """Сжать пальцы: k 0 — раскрыты, 1 — кулак."""
    o = {}
    for s in side:
        w = 1 if s == "R" else -1
        for i in range(3):
            o[f"f{s}{i}a"] = (7 * (i - 1) * (1 - k), w * (14 - 74 * k), 0)
            o[f"f{s}{i}b"] = (0, w * (-14 - 70 * k), 0)
        o[f"t{s}a"], o[f"t{s}b"] = (-12, w * (-16 + 40 * k), 0), (0, w * (6 + 34 * k), 0)
    return o


def grab(k=1., side="R"):
    """Пальцы вокруг головы человека: k 0 — раскрыты шире, 1 — держит."""
    o = {}
    for s in side:
        w = 1 if s == "R" else -1
        for i in range(3):
            o[f"f{s}{i}a"], o[f"f{s}{i}b"] = (4 * (i - 1), w * (88 - 14 * k), 0), (0, w * (-50 - 26 * k), 0)
        o[f"t{s}a"], o[f"t{s}b"] = (0, w * (-86 + 12 * k), 0), (0, w * (48 + 30 * k), 0)
    return o


PALM = {"R": np.array([-8.4, 0, 9.2, 1.]), "L": np.array([8.4, 0, 9.2, 1.])}


def reach(kw, S, p, tip=None, wide=None, palm=None, seed=None, w=1., face=None):
    """Рука Хозяина в точку мира p. tip — куда смотрят пальцы, wide — вдоль чего они в ряд, palm — точка ладони в пикселях, face — куда смотрит ладонь.
    kw — аргументы boss(); → углы руки {arm, fore, hand} для ang."""
    from scipy.optimize import least_squares
    kw = dict(kw)
    base = dict(STAND)
    base.update(kw.get("ang") or {})
    ids = [BI[q + S] for q in ("arm", "fore", "hand")]
    pv = [np.array(BOSS[i][2]) for i in ids]
    M0 = boss(**kw)
    chest = M0[BI["chest"]]
    q = PALM[S] if palm is None else np.append(np.array(palm, float), 1)
    p = np.array(p, float)
    un = lambda v: None if v is None else np.array(v, float) / np.linalg.norm(v)      # noqa: E731
    tip, wide, face = un(tip), un(wide), un(face)

    def f_(x):
        m = chest @ about(pv[0], R3(x[0], x[1], x[2])) @ about(pv[1], R3(x[3], 0, 0)) @ about(pv[2], R3(x[4], x[5], x[6]))
        e = [((m @ q)[:3] - p) * 10]
        k = np.linalg.norm(m[:3, 2])
        if tip is not None:
            e.append((-m[:3, 2] / k - tip) * 1.6 * w)
        if wide is not None:
            v = m[:3, 1] / k
            e.append((v * np.sign(v @ wide + 1e-9) - wide) * .8 * w)
        if face is not None:
            e.append((m[:3, 0] / k * (1 if S == "R" else -1) - face) * 1.6 * w)
        return np.concatenate(e + [(x - x0) * np.array([1, 1, 1, .4, 1, 1, 1]) * .0016])
    s = 1 if S == "R" else -1
    x0 = np.array([-40., s * 8., 0., -30., 0., 0., 0.]) if seed is None else np.array(seed, float)
    lo, hi = np.array([-190., -100., -95., -140., -55., -50., -100.]), np.array([70., 100., 95., 0., 55., 50., 100.])
    best = None
    for a in (x0, np.array([-90., s * 20., 0., -50., 0., 0., 0.]), np.array([-150., s * 15., 0., -30., 0., 0., 0.]), np.array([-60., s * 40., s * 40., -80., 0., 0., 0.])):
        o = least_squares(f_, np.clip(a, lo + 1, hi - 1), bounds=(lo, hi), max_nfev=80)
        if best is None or o.cost < best.cost - 1e-3:
            best = o
    x = best.x
    return {"arm" + S: tuple(x[:3]), "fore" + S: (x[3], 0, 0), "hand" + S: tuple(x[4:])}


# Лист зажат в щепоти: спереди большой палец, сзади три остальных. Всё в пикселях кисти, для левой руки (правая — зеркало).
LEAF = dict(x=7.43, y=.35, z=7.3, t=.50, a=-5.)                     # середина толщины, середина ширины, нижний край, толщина, поворот в плоскости


def _pads():
    """Коробки фаланг левой кисти, повёрнутые позой: имя → (низ, верх, цепочка шарниров)."""
    o = {}
    for i, y in enumerate((-1.75, 0., 1.75)):
        o[f"f{i}a"] = ((7.7, y - .8, 6.1), (9.4, y + .8, 9.9))
        o[f"f{i}b"] = ((7.82, y - .7, 2.9 + .5 * abs(i - 1)), (9.28, y + .7, 6.6))
    o["ta"], o["tb"] = ((5.5, -2.2, 8.2), (7.2, -.5, 11.4)), ((5.3, -2.2, 5.4), (6.8, -.7, 8.6))
    return o


def press(ang, q):
    """На сколько пикселей фаланга q («f1b», «tb»…) левой кисти зашла в плоскость листа: + вошла, − зазор."""
    lo, hi = np.array(_pads()[q])
    n = q[0] + "L" + q[1:]
    M = np.eye(4)
    for b in ([n[:-1] + "a"] if n[-1] == "b" else []) + [n]:
        M = M @ about(BOSS[BI[b]][2], R3(*ang[b]))
    g = np.stack(np.meshgrid(*[np.linspace(a, b, 9) for a, b in zip(lo, hi)]), -1).reshape(-1, 3)
    P = g @ M[:3, :3].T + M[:3, 3]
    P = P[P[:, 2] < LEAF["z"]]                                      # ниже края листа (к пальцам) — там, где лист есть
    if not len(P):
        return -9.
    return float(LEAF["x"] + LEAF["t"] / 2 - P[:, 0].min()) if q[0] == "f" else float(P[:, 0].max() - (LEAF["x"] - LEAF["t"] / 2))


def pinch(S="L", deep=.06):
    """Поза пальцев, держащих лист: пальцы чуть выгнуты и прижаты к листу подушечками."""
    from scipy.optimize import brentq
    a = {}
    for i in range(3):
        a[f"fL{i}a"] = (15 * (i - 1), -13 - 2 * abs(i - 1), 0)                                     # веером: крайние видны по бокам листа
        f = lambda v, i=i: press({**a, f"fL{i}b": (0, v, 0)}, f"f{i}b") - deep                      # noqa: E731
        a[f"fL{i}b"] = (0, brentq(f, 0, 60), 0)
    a["tLa"] = (0, 13, 0)
    a["tLb"] = (0, brentq(lambda v: press({**a, "tLb": (0, v, 0)}, "tb") - deep, -70, 0), 0)
    if S == "L":
        return a
    return {k.replace("L", "R"): (v[0], -v[1], -v[2]) for k, v in a.items()}


def leaf(D, S="L"):
    """Матрица папки, зажатой в кисти S: идёт за костью кисти, номером в сторону большого пальца."""
    s = 1 if S == "L" else -1
    M = D[0]["M"][BI["hand" + S]]
    k = np.linalg.norm(M[:3, 0])
    a = np.radians(LEAF["a"])
    m = np.eye(4)
    up, rt = np.array([0, np.sin(a) * s, -np.cos(a)]), np.array([0, s * np.cos(a), np.sin(a)])
    m[:3, 0], m[:3, 1], m[:3, 2] = (s, 0, 0), up, rt
    m[:3, 3] = np.array([s * LEAF["x"], LEAF["y"], LEAF["z"]])
    m[:3, :3] /= k                                                  # предмет в метрах, кость — в пикселях
    return M @ m


def put(M, bone, px, target):
    """Сдвинуть всё тело так, чтобы точка px кости bone оказалась в target."""
    M = np.array(M)
    M[:, :3, 3] += np.array(target, float) - (M[BI[bone]] @ np.append(np.array(px, float), 1))[:3]
    return M


# четверо: (модель, рост, поза стоя)
FOUR = (("boss", BS, {}),
        ("boss1", .0715, dict(pelvis=(8, 0, 0), chest=(20, 0, 0), head=(-26, 0, 0), armR=(-34, 20, 0), armL=(-30, -20, 0), foreR=(-34, 0, 0), foreL=(-30, 0, 0))),
        ("boss2", .0660, dict(pelvis=(12, 0, 0), belly=(14, 0, 0), chest=(22, 0, 0), head=(-40, 0, 6), armR=(-58, 14, 0), armL=(-50, -14, 0), foreR=(-46, 0, 0), foreL=(-52, 0, 0), thighR=(-40, 10, 0), shinR=(62, 0, 0), footR=(-24, -8, 0), thighL=(-30, -10, 0), shinL=(58, 0, 0), footL=(-32, 8, 0))),
        ("boss3", .0800, dict(pelvis=(2, 0, 0), chest=(10, 0, 0), head=(-12, 0, -9), armR=(-14, 14, 0), armL=(-30, -10, 0), foreR=(-10, 0, 0), foreL=(-22, 0, 0))))


def demon(k, x=0., y=0., yaw=0., ang=None, eyes=5., grip=.2, **kw):
    """Один из четырёх: 0 Хозяин, 1 Бык, 2 Шип, 3 Обломок → запись для кадра."""
    m, sc, st = FOUR[k]
    return [dict(model=m, M=boss(x=x, y=y, yaw=yaw, scale=sc, ang={**st, **claws(grip), **(ang or {})}, **kw), tex=(0, 0, eyes, 0))]


FACE = (0, -4.4, 37.6)                                              # между глаз


# ------------------------------------------------------- плащ и фартук
def cloth(sol, i, p, sway=(2., 3., 4., 5.), fan=(4., 2., 2., 1.), wave=0., ph=0.):
    """Кости плаща и фартука человека i. sway — отклонение звеньев назад (сверху вниз)."""
    M = np.zeros((NB, 4, 4))
    M[:, 3, 3] = 1
    M[:7] = sol["M"][i]
    ch, hp = M[CHEST], M[HIPS]
    lean = float(p["pitch"][i] + p["cp"][i])
    legb = max(0., -float(p["lrp"][i]), -float(p["llp"][i]))        # нога назад толкает плащ
    for s in range(3):
        m = ch
        for j in range(4):
            w = models.CW + models.CD * j
            xc, z1 = (s - 1) * w, 24.6 - models.CH_ * j
            a = sway[j] + (max(-lean, -26.) + (legb * .55 if j == 0 else 0) if j == 0 else 0) + wave * np.sin(1.7 * j + 2.1 * s - ph)
            m = m @ about((xc, 3.1, z1), R3(a, -(s - 1) * fan[j], 0))
            M[CAPE0 + s * 4 + j] = m
    f = max(0., float(p["lrp"][i]), float(p["llp"][i]))
    m = hp @ about((0, -2.7, 13.), R3(-min(f * 1.02 + 2, 88), 0, 0))
    M[FLAP0] = m
    b = max(float(p["lrb"][i]) if p["lrp"][i] >= p["llp"][i] else float(p["llb"][i]), 0)
    M[FLAP0 + 1] = m @ about((0, -2.7, 9.05), R3(min(b * .45, 40), 0, 0))
    return M


def human(d):
    """Поза-словарь → (решение, поза): ноги стоят на полу."""
    tr = move.Track([(0., d, "io"), (1., d, "io")], 0., 1., idle=0.)
    p = tr.at(.5)
    return move.solve(p), p


def ent(model, sol, p, i=0, layer=0, eyes=1., diss=0., extra=(), **kw):
    """Запись персонажа для eng.Engine: модель + накладки (бронежилет)."""
    M = cloth(sol, i, p, **kw) if model.split("_")[0] in ("master", "cook", "teach", "mute") else sol["M"][i]
    b = sol["bend"][i]
    return [dict(model=model, M=M, bend=b, tex=(layer, 0, eyes, diss))] + [dict(model=e, M=sol["M"][i], bend=b, tex=(0, 0, 0, diss)) for e in extra]


def shield(sol, i=0, out=2.75, up=15.2, low=0.):
    """Щит на левом предплечье: лицом наружу от руки, верх щита держится ближе к вертикали."""
    b = -float(sol["bend"][i][1])
    m = sol["M"][i][4] @ about((6, 0, 18), R3(-np.degrees(b), 0, 0))
    u = np.array([0, -np.sin(b), np.cos(b)])
    f = np.array([1., 0, 0])
    W = np.eye(4)
    W[:3, 0], W[:3, 1], W[:3, 2] = f / PX, u / PX, np.cross(f, u) / PX
    W[:3, 3] = np.array([6 + out, 0, up]) - u * low
    return m @ W


# ---------------------------------------------------------- проверка кадра
def clash(chars, weapons, boxes=(), eps=.02):
    """Что сквозь что проходит. chars: [(имя, решение, номер)], weapons: [(вид, матрица, чей)], boxes: коробки декорации."""
    import rig
    out = []
    dep = lambda P, c, a, h: float((h - np.abs((P - c) @ a)).min(1).max())      # noqa: E731
    bx = {n: {k: (v[0][i], v[1][i], v[2]) for k, v in rig.boxes(s).items()} for n, s, i in chars}
    g = np.array([(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, -.33, .33, 1)]) * .97
    for k, M, who in weapons:
        P = move.weapon_points(k)
        far = np.hypot(P[:, 1], P[:, 2]) > .16
        P = P @ M[:3, :3].T + M[:3, 3]
        for n, B in bx.items():
            for part, q in B.items():
                if n == who and (part.startswith("armR") or k == "shield" and part.startswith("armL")):
                    continue
                Q = P[far] if n == who else P
                if n == who and part == "armL_lo" and k in ("sg_master", "sg_cook", "sg_teach", "pistol", "pistol_cross", "jonypistol"):      # левый кулак держит цевьё или рукоять
                    Q = Q[np.abs((Q - q[0]) @ q[1]).max(1) < q[2].max() * .35]
                if len(Q) and (d := dep(Q, *q)) > eps:
                    out.append((k, who, n, part, round(d * 100, 1)))
        for j, (c, h, R) in enumerate(boxes):
            if (d := dep(P, c, R, h)) > eps:
                out.append((k, who, "декорация", tuple(np.round(c, 1)), round(d * 100, 1)))
        if P[:, 2].min() < -eps:
            out.append((k, who, "пол", "", round(-P[:, 2].min() * 100, 1)))
    N = list(bx)
    for a in N:
        for part, (c, A, h) in bx[a].items():
            P = c + (g * h) @ A.T
            for b in N:
                if a < b:
                    for p2, q in bx[b].items():
                        if (d := dep(P, *q)) > eps + .01:
                            out.append(("тело", a, b, part + "/" + p2, round(d * 100, 1)))
            for j, (c2, h2, R2) in enumerate(boxes):
                if (d := dep(P, c2, R2, h2)) > eps + .01:
                    out.append(("тело", a + "/" + part, "декорация", tuple(np.round(c2, 1)), round(d * 100, 1)))
    return out


__all__ = ["boss", "demon", "claws", "human", "ent", "cloth", "PX"]
