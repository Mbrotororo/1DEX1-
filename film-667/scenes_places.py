"""Кадры в новых местах: сбор крестоносцев, вход в ФБР, кабинет, кладбище, машина, бег от лица 1DEX1."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import least_squares
import fx
import figure as F
import blood
import assets as A_
import guns
import models
import places as P
import scenes_still as S
from scenes_still import man, me, gunner, rain, NIGHT, CITY, MOON, TWO, halos
from stills import ROOM, cam, fr, fog

FADE = dict(expo=1.1, con=.2, shad=(0, .001, .003))


def lay(k, c, y, up=(0, 0, 1.), s=1.):
    """Положить предмет k плашмя: середина в c, длина вдоль y, толщина вдоль up."""
    if k not in lay.c:
        v = np.array(models.items()[k][0])[:, :3] if not lay.v else np.array(lay.v[k][0])[:, :3]
        lay.c[k] = (v.min(0) + v.max(0)) / 2
    y, x = np.array(y, float), np.array(up, float)
    y /= np.linalg.norm(y)
    x = x - y * (x @ y)
    x /= np.linalg.norm(x)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2] = x * s, y * s, np.cross(x, y) * s
    m[:3, 3] = np.array(c, float) - m[:3, :3] @ lay.c[k]
    return m


lay.c, lay.v = {}, {}


def grow(C, s, W=(), k=1., head=1.):
    """Изменить рост персонажа (дети, великан Повар). head — насколько голова крупнее тела."""
    if S.LOG and S.LOG[-1][1] is s:                                 # столкновения считаются до изменения роста
        S.LOG[-1] = (S.LOG[-1][0], dict(s, M=np.array(s["M"]), W=np.array(s["W"])), 0)
        if S.ARMS and S.ARMS[-1][2] == S.LOG[-1][0]:
            S.ARMS[-1] = (S.ARMS[-1][0], np.array(S.ARMS[-1][1]), S.ARMS[-1][2])
    r = s["root"][0][:3, 3] * (1, 1, 0)
    T = np.eye(4)
    T[:3, :3] *= k
    T[:3, 3] = r * (1 - k)
    H = np.diag([head, head, head, 1.])
    H[:3, 3] = np.array([0, 0, 24.]) * (1 - head)
    for q in C:
        q["M"] = np.array([T @ m for m in q["M"]])
        q["M"][A_.HEAD] = q["M"][A_.HEAD] @ H
    out = [(n, T @ m) for n, m in W]                                # до правки s["W"]: в списке та же самая матрица
    s["M"][0] = [T @ m for m in s["M"][0]]
    s["W"][0] = T @ s["W"][0]
    return out


def wire(pts, sag=.2, loops=16, amp=.020, r=.0075, n=170, tone="black_concrete"):
    """Витой провод телефонной трубки через точки pts; sag — провис, если точек две."""
    pts = np.array(pts, float)
    t = np.linspace(0, 1, n)
    if len(pts) == 2:
        p = pts[0] + (pts[1] - pts[0]) * t[:, None] - np.array([0, 0, 1.]) * (sag * 4 * t * (1 - t))[:, None]
    else:
        k = np.append(0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1)))
        p = PchipInterpolator(k / k[-1], pts)(t)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    u = np.cross(d, (.31, .17, .93))
    u /= np.linalg.norm(u, axis=1)[:, None]
    v = np.cross(d, u)
    w = (t * loops * 2 * np.pi)[:, None]
    p = p + (u * np.cos(w) + v * np.sin(w)) * amp * np.clip(np.minimum(t, 1 - t) * 20, 0, 1)[:, None]
    return [blood.box(rod(p0, p1, r), S.E.B(tone), .3, .3) for p0, p1 in zip(p[:-1], p[1:])]


def tip(m, y=0.):
    """Точка предмета на расстоянии y от кулака."""
    return (m @ np.array([0, y, 0, 1.]))[:3]


SIT = dict(dip=.345, lrp=88, lrb=86, llp=88, llb=90, lro=5, llo=7)    # сидит: сиденье 0,24 м


def ear(d, k="phone_on", layer=0, model="std", **kw):
    """Персонаж с телефоном или трубкой у правого уха: место берётся от головы, как бы она ни была наклонена."""
    s, _ = F.human(dict(S.N0, **d))
    H = s["M"][0][A_.HEAD]
    p, y, z = (((-6.3, -4.0, 25.2), (0, .10, 1.), (0, 1., -.1)) if k == "phone_on" else ((-7.4, -1.8, 26.6), (0, .42, .91), (-1., 0, 0)))
    n = lambda v: H[:3, :3] @ np.array(v, float) / np.linalg.norm(H[:3, 0])      # noqa: E731
    return man(model, d, k, (H @ np.array([*p, 1.]))[:3], n(y), n(z), world=True, layer=layer, ew=1.2, **kw)


HOME = dict(NIGHT, name="room", emk=1., blk=1.5, haze=.012, ssr=1.0, skyc=(.050, .054, .066), gnd=(.030, .028, .026))


def armour():
    """Доспех Магистра в витрине, рядом его дробовик и шесть патронов."""
    x, y = P.CASE
    K, _, _ = man("master", dict(x=x + .02, y=y - .32, z=.14, yaw=90, hp=6, arp=2, alp=2, aro=3, alo=3, arb=4, alb=4), eyes=0., sway=(0, 0, 0, 0))
    W = [("sg_master", lay("sg_master", (x - .20, y + .76, 1.52), (0, .10, 1), (0, 1, 0)))]
    for i in range(6):
        W.append(("shell", lay("shell", (x + .16 * (i // 3), y + .62 + .13 * (i % 3), .72), (0, 0, 1), (1, 0, 0))))
    return K, W, [dict(p=(x + .30, y - .1, 2.5), d=(-.12, 0, -1), a=120, r=4.5, c=(8., 7.4, 6.4), soft=.8)]


def magister():
    """Магистр снял трубку: экран освещает лицо, за окном ночной город, в витрине ждёт доспех."""
    S.E.need("room")
    A, wa, s = ear(dict(SIT, x=-.60, y=-.90, yaw=90, cp=2, hp=5, hy=8, alp=36, alo=13, alb=46), layer=S.E.skin["master_home"])
    K, wk, sk = armour()
    sp = [dict(p=(3.6, -.9, 1.55), d=(-1, 0, -.06), a=110, r=9, c=(5.2, 6.6, 10.), soft=.7)] + sk
    L = [((-2.0, 1.9, 1.3), 5., (1.9, 1.35, .8), .3), ((1.2, 1.2, 2.6), 5., (.9, .78, .60), .5), ((-4.6, -2.98, 1.95), 2.2, (.35, .30, .22), .3)]
    return fr(HOME, cam((2.05, 1.05, 1.34), (-1.35, -1.05, 1.05), 50, 0, 10, 3.3), [A, K], wa + wk, spots=sp, lights=L, glow=fx.motes(1., (2., 1., 1.3), (-1, -.6, 0), col=(1., .85, .65), k=.35), post=dict(FADE, expo=1.2))


def news():
    """Из-за плеча Магистра: большой экран, студия гаснет, четыре пары глаз."""
    S.E.need("room")
    A, wa, s = man("std", dict(SIT, x=-.60, y=-.90, yaw=90, cp=2, hp=4, arp=30, aro=13, arb=42, alp=34, alo=13, alb=44), layer=S.E.skin["master_home"])
    sp = [dict(p=(3.7, -.9, 1.55), d=(-1, 0, -.10), a=120, r=9, c=(4.2, 5.4, 8.6), soft=.7)]
    L = [((1.2, 1.8, 2.6), 5., (.8, .66, .48), .5), ((-1.9, .4, 2.0), 3., (.5, .46, .42), .5)]
    return fr(HOME, cam((-2.45, .15, 1.62), (3.6, -1.15, 1.28), 48, 0, 8, 5.4), [A], wa, spots=sp, lights=L, post=dict(FADE, expo=1.2))


def doorway():
    """Молчун уже на пороге: трубка в руке, провод тянется по лестнице, меч длиннее двери."""
    S.E.need("room")
    x, y = P.DOOR
    d = dict(x=x - .14, y=y - .52, yaw=-20, cp=4, hp=6, hy=-14, alp=6, alo=8, alb=14, sf=.2)
    C_, wc, s = man("mute", d, "handset", (.36, .40, 1.10), (.80, .10, .60), (0, 0, -1), eyes=1.6)
    T = np.eye(4)
    T[1, 3] = .11
    wc = [("handset", wc[0][1] @ T)]                                # держит за нижний конец
    M = s["M"][0][A_.CHEST]
    u = lambda v: M[:3, :3] @ np.array(v, float)                     # noqa: E731
    sw = np.eye(4)
    Y = u((.20, .02, .97))
    Y /= np.linalg.norm(Y)
    X = u((0, 1., 0))
    X -= Y * (X @ Y)
    X /= np.linalg.norm(X)
    sw[:3, 0], sw[:3, 1], sw[:3, 2], sw[:3, 3] = X, Y, np.cross(X, Y), (M @ np.array([-3., 7.4, 4.6, 1.]))[:3]
    print("   меч: верх", round(float(tip(sw, np.array(models.items()["godsword"][0])[:, 1].max())[2]), 2), "потолок 3.0, дверь 2.25")
    A, wa, _ = man("std", dict(x=.30, y=1.15, yaw=136, hp=-4, foot=0., lrp=4, llp=-4, alb=14, arb=14), layer=S.E.skin["master_home"])
    sp = [dict(p=(x - .4, 6.2, 2.9), d=(.10, -.8, -.62), a=100, r=8, c=(12, 13, 15), soft=.7), dict(p=(-1.0, -1., 2.7), d=(.6, .75, -.34), a=80, r=9, c=(5.2, 4.4, 3.4), soft=.8)]
    L = [((1.2, 1.4, 2.4), 4., (1.0, .84, .62), .5), ((3.4, -.9, 1.5), 4., (.35, .5, .9), .4)]
    return fr(HOME, cam((1.05, -1.75, 1.35), (1.42, 3.1, 1.28), 46, 0, 9, 4.9), [C_, A], wc + [("godsword", sw)], spots=sp, lights=L,
              debris=np.array(wire([tip(wc[0][1], -.19), (x - .62, y - .72, .40), (x - .56, y - .20, .05), (x - .30, y + .9, .035), (x - .1, y + 2.6, .035)], n=330, loops=44)), post=dict(FADE, expo=1.2))


def flat_(k, c, a=0., s=1.):
    """Положить еду верхом вверх, a — поворот."""
    m = np.eye(4)
    m[:3, :3] = models.rot("z", a) * s
    m[:3, 3] = c
    return m


def pie(pull=.075, k=3, turn=-4.):
    """Горячая пицца на доске: кусок k отодвинут, за ним тянется сыр. → (куски, нити, пар)"""
    c = P.PIE
    d = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)][k]) / 2 ** .5
    W = [(f"slice{i}", flat_(f"slice{i}", c + np.append(d * (pull if i == k else .003), 0), turn if i == k else 0.)) for i in range(4)]
    g = np.random.default_rng(4)
    B = []
    for ax in (0, 1):                                               # сырные нити через оба разреза
        for i in range(6):
            q = .05 + .052 * i + g.uniform(-.018, .018)
            p0 = np.array([q * np.sign(d[0]), 0.]) if ax == 0 else np.array([0., q * np.sign(d[1])])
            n = np.array([0., np.sign(d[1])]) if ax == 0 else np.array([np.sign(d[0]), 0.])
            t = np.linspace(0, 1, 7)
            L, w = pull * .74, g.uniform(.0026, .0062)
            pts = np.array([np.append(c[:2] + p0 + n * (u * (L + .02) - .008) + d * u * .02, c[2] + .021 - 4 * u * (1 - u) * g.uniform(.006, .016)) for u in t])
            for a, b in zip(pts[:-1], pts[1:]):
                B.append(blood.box(rod(a, b, w * (1.3 - .5 * np.sin(np.pi * .5))), S.E.B("yellow_concrete#ffe8a0"), 0., 1.))
    sm = fog(26, c + (-.26, -.24, .10), c + (.26, .24, .62), (.05, .15), (.30, .27, .23), .10, 5)
    return W, B, sm


def rod(a, b, r):
    e = b - a
    L = np.linalg.norm(e)
    z = e / L
    x = np.cross(z, (.3, .5, .81))
    x /= np.linalg.norm(x)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x * 2 * r, np.cross(z, x) * 2 * r, z * (L + r), (a + b) / 2
    return M


def table():
    """Что лежит на рабочем столе: тесто, помидоры, базилик."""
    W = [(f"dough{i}", flat_("", (x, y, .935), a)) for i, (x, y, a) in enumerate(((-1.62, .26, 20), (-2.02, .52, 50), (-1.62, .74, 5)))]
    W += [("tomato", flat_("", (x, y, .935), a)) for x, y, a in ((-.02, .86, 0), (.10, .74, 40), (-.16, .73, 70), (-1.24, -.08, 15))]
    return W + [("basil", flat_("", (x, y, z), a)) for x, y, z, a in ((-1.33, .10, .936, 30), (-1.26, .18, .938, 100), (-1.36, .20, .940, -20), (.02, -.10, .936, 60))]


def lid(open_=-104.):
    """Крышка той самой коробки, открытая на угол. → (предметы, коробочки)"""
    w, h = .46, P.BOXH
    T = models.rot("x", open_)
    g = P.BOX + (0, w, 2 * h)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = T @ (0, 0, -1.), T @ (0, 1., 0), T @ (1., 0, 0), g + T @ np.array([0, -2 * w, .0125])
    D = []
    for z, c in ((.008, "white_concrete#e6dcc8"), (-.004, "white_terracotta#b89468")):
        Q = np.eye(4)
        Q[:3, :3], Q[:3, 3] = T * (np.array([w, w, .004]) * 2)[None], g + T @ np.array([0, -w, z])
        D.append(blood.box(Q, S.E.B(c), .1, .5))
    return [("pizzalabel", M)], D


def pizzeria():
    """Повар открыл верхнюю коробку: внутри четырёхствольный дробовик."""
    S.E.need("kitchen")
    A, wa, s = ear(dict(x=-.38, y=1.52, yaw=-6, cp=13, hp=10, hy=16, alp=74, alo=-2, alt=0, alb=16, sf=.3), "handset", S.E.skin["cook_work"])
    wa = grow(A, s, wa, 1.13)
    b = P.BOX
    G = ("sg_cook", lay("sg_cook", b + (0, 0, .062), (-.93, .36, 0)))
    sp = [dict(p=(.3, .1, 3.1), d=(.02, .08, -1), a=110, r=6, c=(8.4, 6.6, 4.6), soft=.7), dict(p=(-2., 4.2, 1.5), d=(.25, -1, -.05), a=120, r=9, c=(20, 9, 2.6), soft=.6)]
    L = [((-2., 3.5, 1.6), 5., (4.5, 1.8, .4), .3), ((.5, -.7, 1.9), 3.6, (1.5, 1.3, 1.1), .5), ((-1.7, -.6, 2.0), 3.6, (1.5, 1.35, 1.2), .5), ((3.6, .4, 2.8), 4., (.9, .66, .4), .4)]
    g = np.random.default_rng(1)
    n = 40
    v = g.random(n)
    f = np.hstack([np.stack([-2.35 + g.uniform(-.45, .5, n), 4.8 + g.uniform(-.3, .3, n), 1.12 + v * .55], 1), (.10 * (1 - v) + .02)[:, None], np.zeros((n, 4)), np.array([3.4, 1.3, .25]) * ((1 - v) ** 1.2)[:, None], np.zeros((n, 1))])
    W, B, sm = pie()
    lw, lb = lid()
    B += lb
    W += table() + [G] + lw
    for i, x in enumerate((-2.62, -2.30, -1.98)):                   # огонь в печи
        m = np.eye(4)
        m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = (0, 1.1, 0), (0, 0, 1.15), (-1.1, 0, 0), (x + .1, 4.75 + .12 * i, 1.08)
        W.append((f"flame{(i * 3) % guns.FN}", m))
    return fr(dict(ROOM, name="kitchen", haze=.012, svol=1., emk=1., blk=.8, skyc=(.05, .046, .042), gnd=(.03, .026, .022)), cam((.98, -2.35, 1.98), (.02, .9, 1.22), 47, 0, 9, 2.7), [A], wa + W, spots=sp, lights=L,
              smoke=sm, debris=np.array(B + wire([tip(wa[0][1], -.19), (-1.5, 2.2, .9)], sag=.30, n=220, loops=22)), glow=np.vstack([f, fx.motes(1., (.9, -2.3, 1.9), (0, 1, -.2), col=(1., .85, .65), k=.8)]), post=dict(FADE, expo=1.15))


def pizza():
    """Крупно: пицца из печи, кусок только что отрезан."""
    S.E.need("kitchen")
    W, B, sm = pie(.10)
    c = P.PIE
    sp = [dict(p=(.3, .9, 2.6), d=(-.42, -.32, -1), a=80, r=5, c=(8.5, 6.8, 4.8), soft=.7)]
    L = [((-2., 3.5, 1.6), 5., (5.0, 2.0, .5), .3), ((-1.3, -1.0, 1.7), 3., (.9, .85, .80), .5)]
    return fr(dict(ROOM, name="kitchen", haze=.012, svol=1., emk=1., blk=.8, skyc=(.05, .046, .042), gnd=(.03, .026, .022)), cam(c + (.44, -.98, .56), c + (-.02, -.02, .02), 42, 0, 16, 1.18), [], W + table(), spots=sp, lights=L,
              smoke=sm, debris=np.array(B), post=dict(FADE, expo=1.2))


def fists(d, R=None, L=None, layer=0, model="std", **kw):
    """Кулаки в точки мира: R — правый, L — левый; точка или (точка, куда смотрит предплечье). → то же, что man()."""
    d = dict(d)
    for on, x, m, k in ((R, -6, 3, ("arp", "aro", "art", "arb")), (L, 6, 4, ("alp", "alo", "alt", "alb"))):
        if on is None:
            continue
        on, to = (on[0], np.array(on[1], float)) if isinstance(on, tuple) and np.ndim(on[0]) else (np.array(on, float), None)
        to = None if to is None else to / np.linalg.norm(to)

        def at(q, x=x, m=m, k=k):
            s, _ = F.human(dict(S.N0, **dict(d, **dict(zip(k, map(float, q))))))
            b = -float(s["bend"][0][0 if m == 3 else 1])
            N = s["M"][0][m] @ F.about((x, 0, 18), F.R3(-np.degrees(b), 0, 0))
            return (N @ np.array([x, 0, 13.2, 1.]))[:3], -N[:3, 2] / np.linalg.norm(N[:3, 2])
        dr = (lambda v: np.zeros(3)) if to is None else (lambda v, to=to: (v - to) * 3)
        f = lambda q: np.concatenate([(at(q)[0] - on) * 40, dr(at(q)[1]), (q - np.array([50, 4, 0, 50])) * (.004, .012, .012, .004)])      # noqa: E731
        r = min((least_squares(f, q0, bounds=((-60, -75, -80, 2), (170, 90, 80, 112)), diff_step=.01, max_nfev=30) for q0 in ((50, 4, 0, 50), (75, -40, 0, 40))), key=lambda r: r.cost)
        e = np.linalg.norm(at(r.x)[0] - on)
        if e > .05:
            print("   кулак не дотянулся", model, k[0], round(float(e), 2))
        d.update(zip(k, map(float, r.x)))
    return man(model, d, layer=layer, **kw)


def kid(skin, x, y, yaw, sword=None, k=.68, **d):
    """Ребёнок: маленький, голова крупнее, деревянный меч."""
    g, D, e = sword or ((.30, .34, .98), (.10, .30, .95), (0, 1., -.3))
    A, w, s = man(S.BODY(S.E.skin[skin]), dict(d, x=x, y=y, yaw=yaw), "woodsword", g, D, e, ew=1., layer=S.E.skin[skin])
    return A, grow(A, s, w, k, 1.22)


GYM = dict(ROOM, name="gym", sky="city", haze=.012, svol=1.1, emk=1., blk=1.05, skyc=(.07, .075, .09), gnd=(.055, .045, .035), fogc=(.020, .024, .040), fog=.002, ssr=1.)


def teacher():
    """Спортзал: Учитель вешает трубку, дети с деревянными мечами замерли."""
    S.E.need("gym")
    p = P.PHONE
    A, wa, s = man("std", dict(x=p[0] + .78, y=p[1] + .30, yaw=34, hy=52, hp=8, cy=-8, alp=8, alo=8, alb=20), "handset", p + (.16, -.07, .02), (0, .05, 1.), (-1, 0, 0), world=True, layer=S.E.skin["teach_gym"], ew=1.)
    C, W = [A], list(wa)
    G1, G2 = ((.20, .42, 1.08), (-.12, .42, .90), (0, .90, -.42)), ((.24, .40, 1.02), (-.16, .58, .80), (0, .80, -.58))      # меч перед собой
    SH, LO = ((.36, .26, 1.16), (.14, -.46, .88), (0, .88, .46)), ((.36, .24, .88), (-.10, .80, -.40), (0, -.40, -.90))      # на плече; опущен
    TH, UP = ((.12, .38, .96), (.30, .46, .84), (0, .90, -.40)), ((.34, .34, .98), (.22, .12, .96), (0, 1., 0))      # двумя руками; клинок вверх
    for q in (("kid1", -3.95, 1.2, -44, G1, dict(cp=2, hy=-10)), ("kid7", -2.81, 1.0, -42, LO, dict(hy=-14, sf=.3)), ("kid2", -1.67, 1.2, -40, TH, dict(tw=1., cp=6, cy=10, hy=-28, sf=.36)), ("kid4", -.30, 1.9, -46, UP, dict(hy=-14)),
              ("kid3", -5.0, 3.3, -30, G2, dict(sf=.3, hy=-10)), ("kid6", -3.2, 3.0, -38, SH, dict(hy=-10)), ("kid8", -1.60, 3.2, -42, G1, dict(hy=-10)), ("kid5", -.05, 3.5, -46, LO, dict(hy=-12, sf=.3))):
        a, w = kid(q[0], q[1], q[2], q[3], q[4], **q[5])
        C.append(a), W.extend(w)
    for i in range(9):                                              # мечи на стойке
        W.append(("woodsword", lay("woodsword", (-1.92 + i * .38, 9.68, .96), (0, 0, -1.), (0, -1., .10), 1.)))
    sp = [dict(p=(-3.0, -3.6, 5.6), d=(-.10, .84, -.72), a=96, r=17, c=(34, 30, 24), soft=.8), dict(p=(6.6, 7.6, 5.0), d=(-.80, -.52, -.42), a=84, r=19, c=(46, 58, 88), soft=.7)]
    L = [((-4.6, -1.4, 2.0), 4.5, (1.2, 1.05, .85), .5)]
    return fr(GYM, cam((-3.95, -3.85, 1.20), (-3.83, 4.2, 1.80), 43, 0, 8, 5.2), C, W, L=(.3, .8, .5), spots=sp, lights=L,
              debris=np.array(wire([tip(wa[0][1], -.19), p + (.02, .02, -.45), p + (.0, .0, -.20)], n=170, loops=24, amp=.016)), post=dict(FADE, expo=1.35))


def turnstile():
    """Вход в ФБР: Джони проходит турникет, охранник рад, двери открылись, на площади сотни белых глаз и четверо."""
    S.E.need("gate")
    J, _, _ = man("std", dict(x=0., y=4.55, yaw=180, hp=30, cp=6, lrp=16, llp=-14, llb=18, foot=0., arp=-8, alp=8, aro=5, alo=5, arb=12, alb=12), layer=S.E.skin["jony_evil"], vest=True, eyes=2.4)
    G, _, _ = man("std", dict(x=-1.75, y=6.05, yaw=58, hy=-8, hp=-2, alp=104, alo=46, alb=44, arp=6, arb=18, sf=.3), layer=S.E.skin["guard"])
    D = [F.demon(k, x, y, yaw, eyes=6.) for k, x, y, yaw in ((0, -.1, -3.2, 180), (1, -3.6, -5.2, 168), (3, 3.5, -4.8, 190), (2, 6.2, -7.4, 204))]
    g = np.random.default_rng(3)
    E_ = []
    T = []
    for i, (x, y) in enumerate(((-6.4, -2.0), (-5.1, -2.7), (-1.7, -1.9), (1.75, -2.2), (2.7, -3.0), (4.9, -2.3), (6.3, -3.1), (-2.2, -3.6), (-7.3, -3.5), (1.1, -4.4), (-1.2, -5.0), (7.6, -2.2), (-4.4, -7.0), (4.6, -6.6), (2.6, -6.2), (-6.2, -6.2))):
        a, _, q = man("std", dict(x=x, y=y, yaw=180 + g.uniform(-14, 14), hp=g.uniform(4, 20), hr=g.uniform(-14, 14), cp=6, arp=g.uniform(-4, 14), alp=g.uniform(-4, 14), arb=14, alb=14, sf=.2), layer=S.E.skin["shade"], eyes=3.)
        T.append(a)
        for k in (-2, 2):
            c = (q["M"][0][A_.HEAD] @ np.array([k, -4.6, 28.2, 1.]))[:3]
            E_.append([*c, .050, 0, 0, 0, 0, 3.4, 3.6, 4.0, 0]), E_.append([*c, .15, 0, 0, 0, 0, .12, .13, .16, 0])
    for i in range(420):                                            # дальше в темноте видно одни глаза
        y = -7.0 - 19 * g.random()
        x = g.uniform(-1, 1) * (6 + abs(y) * .75)
        h = g.uniform(0, 8.5) * (g.random() < .72) * np.clip(-(y + 9) / 8, 0, 1)      # сидят и на стенах
        if any(np.hypot(x - q[0]["M"][F.BI["chest"], 0, 3], y - q[0]["M"][F.BI["chest"], 1, 3]) < 1.0 for q in D):
            continue
        z, a = g.uniform(1.30, 2.10) + h, g.normal(0, .25)
        for k in (-1, 1):
            c = (x + k * .118 * np.cos(a), y + k * .118 * np.sin(a), z)
            E_.append([*c, .034 + .0016 * abs(y), 0, 0, 0, 0, 3.2, 3.4, 3.8, 0]), E_.append([*c, .13, 0, 0, 0, 0, .10, .11, .13, 0])
    SS = dict(ROOM, name="gate", sky="city", emk=1., blk=1.1, haze=.020, svol=1., skyc=(.030, .034, .044), gnd=(.02, .02, .022), fogc=(.010, .011, .016), fog=.02)
    sp = [dict(p=(.4, 7.6, 4.6), d=(-.06, -.95, -.90), a=70, r=12, c=(44, 40, 34), soft=.8), dict(p=(-1.4, 9.4, 4.4), d=(-.40, -.50, -.60), a=70, r=12, c=(16, 14.6, 12.4), soft=.8), dict(p=(0, -16, 7), d=(0, 1, -.42), a=80, r=26, c=(9, 11, 17), soft=.9)]
    L = [((.6, 6.3, 1.5), 3.0, (2.4, 2.2, 2.0), .4), ((-2.6, 7.6, 1.8), 3., (.8, .74, .64), .5)]
    r_ = rain(1., np.array((0., -5., 1.)), 2600, k=.7)
    return fr(SS, cam((2.35, 9.1, 1.36), (-.62, 1.6, 1.46), 50, 0, 9, 5.2), [J, G] + D + T, [], L=(.1, -.6, .8), spots=sp, lights=L, glow=np.vstack([np.array(E_), r_[r_[:, 1] < -1.2]]),
              smoke=fog(60, (-10, -20, .1), (10, -3, 1.2), (1.0, 2.6), (.05, .055, .07), .30, 6), post=dict(FADE, expo=1.2))


def director():
    """Кабинет Директора: 1DEX1 кладёт крестик на стол."""
    S.E.need("office")
    p = np.array([-1.88, -.24, .80])
    A, wa, s = fists(dict(x=-1.34, y=-.52, yaw=-94, cp=20, hp=6, hy=4, alp=8, alo=8, alb=18, sf=.35), p + (.02, 0, .15), layer=S.E.skin["dex"], vest=True)
    K = ("cross", lay("cross", p + (0, .0, .025), (-1., .22, 0)))
    B, _, _ = man("std", dict(x=-3.24, y=-.2, z=.17, yaw=90, dip=.345, lrp=88, lrb=86, llp=88, llb=90, lro=6, llo=6, cp=10, hp=6, hy=-4, arp=48, arb=46, aro=2, alp=50, alb=50, alo=2), layer=S.E.skin["director"])
    sp = [dict(p=(-.6, .8, 3.8), d=(-.48, -.30, -1), a=96, r=9, c=(15, 13, 10), soft=.8), dict(p=(1.2, -3.8, 3.0), d=(-.62, .72, -.30), a=60, r=9, c=(4.0, 5.2, 8.0), soft=.8)]
    L = [((-2.05, -1.12, 1.06), 2.2, (.55, .45, .25), .2), ((-1.4, 1.6, 1.9), 3.6, (1.0, .9, .74), .5), ((-3.9, -.2, 3.3), 3., (1.1, .92, .66), .4)]
    return fr(dict(HOME, name="office"), cam((.15, 2.15, 1.62), (-2.45, -.55, 1.12), 50, 0, 9, 2.9), [A, B], [K], spots=sp, lights=L, post=dict(FADE, expo=1.2))


MORN = dict(ROOM, name="grave", sky="dawn", emk=.35, blk=.8, sun=(3.4, 2.5, 1.6), skyc=(.30, .34, .46), gnd=(.10, .10, .08), fogc=(.56, .46, .42), haze=.004, fog=.0034, svol=1., ssr=0., skyg=1.25, sh1=60., shafts=.6, offl=0.)


def things():
    """Что лежит и висит у могилы: жетон, крестик, половинка печенья."""
    x, y, _ = P.GRAVE
    return [("badge", lay("badge", (x - .40, y - .125, 1.045), (0, 0, 1), (0, -1, 0), 1.)), ("cross", lay("cross", (x + .40, y - .125, 1.00), (0, 0, 1), (0, -1, 0), .9)), ("halfcookie", lay("halfcookie", (x + .30, y - .22, .14), (1, .3, 0)))]


def dexgrave(**k):
    """1DEX1 на колене справа от надписи, кулак на камне."""
    x, y, _ = P.GRAVE
    d = dict(x=x + .79, y=y - .64, yaw=214, dip=.34, lrp=92, lrb=92, llp=-6, llb=88, cp=12, hp=8, foot=0., alp=20, alo=6, alb=30)
    d.update(k)
    return fists(d, (x + .42, y - .26, .80), layer=S.E.skin["dex"])


def cemetery():
    """Утро, холм над городом: 1DEX1 стукает кулаком о камень."""
    S.E.need("grave")
    A, _, s = dexgrave()
    sp = [dict(p=(-3.0, -4.6, 3.4), d=(.55, .80, -.40), a=60, r=12, c=(24, 22, 22), soft=.9)]
    return fr(MORN, cam((-1.30, -1.95, 1.42), (.42, 1.9, .82), 52, 0, 8, 3.0), [A], things(), L=(.34, .92, .20), spots=sp, lights=[((-.7, -.6, 1.2), 2.8, (1.3, 1.2, 1.1), .5)],
              glow=fx.motes(1., (-1.3, -1.9, 1.2), (.4, .8, 0), col=(1., .8, .5), k=.8), post=dict(FADE, expo=1.05, shad=(.001, .001, .002)))


def farewell():
    """Обратная сторона: 1DEX1 у камня, за спиной четверо без шлемов."""
    S.E.need("grave")
    A, _, s = dexgrave(hp=14)
    C, W = [A], []
    for k, x, y, yaw in (("mute", 1.15, -3.7, 196), ("master", 2.25, -3.1, 204), ("cook", 3.35, -2.5, 214), ("teach", 4.25, -1.6, 224)):
        a, w, _ = man(k + "_face", dict(x=x, y=y, yaw=yaw, hp=10, arp=4, alp=4, aro=6, alo=6, arb=12, alb=12, sf=.12))
        C.append(a), W.extend(w)
    sp = [dict(p=(2.6, 8., 6.), d=(-.32, -1, -.52), a=70, r=24, c=(20, 15, 10), soft=.9)]
    return fr(dict(MORN, sun=(2.2, 1.6, 1.05)), cam((-2.15, .72, 1.28), (1.35, -.62, 1.12), 50, 0, 8, 3.2), C, W + things(), L=(.34, .92, .30), spots=sp, lights=[((-.5, .5, 1.6), 2.8, (1.1, .95, .8), .5)],
              glow=fx.motes(1., (-2.1, .7, 1.), (.9, -.3, 0), col=(1., .8, .5), k=.8), post=dict(FADE, expo=1.0, shad=(.001, .001, .002)))


CY, HY = -56, 24


def cookie():
    """В машине у входа ФБР: печенье пополам, кулак о кулак. Дождь."""
    S.E.need("city")
    cx, cy = -4.55, -13.5                                           # машина носом к +y
    w = lambda x, y, z: np.array([cx - x, cy - y, z])                # noqa: E731
    hit = w(0., -.36, 1.12)                                         # повёрнуты друг к другу, стукаются дальними руками
    st = dict(yaw=180, dip=0., z=-.12, foot=0., lrp=84, lrb=22, llp=84, llb=22, lro=-3, llo=-3)
    x, y, _ = w(.42, .02, 0)
    A, _, sa = fists(dict(st, x=x, y=y, cy=CY, hy=HY, hp=2, cp=2), w(.24, -.34, .74), (hit + (-.075, 0, 0), (1., .10, .10)), layer=S.E.skin["dex"], vest=True)
    x, y, _ = w(-.42, .02, 0)
    B, _, sb = fists(dict(st, x=x, y=y, cy=-CY, hy=-HY, hp=2, cp=2), (hit + (.075, 0, 0), (-1., .10, .10)), w(-.24, -.34, .74), layer=S.E.skin["jony"], vest=True)
    H = sa["M"][0][A_.HEAD]                                         # своя половинка во рту
    W = [("halfcookie", lay("halfcookie", (H @ np.array([0, -5.3, 25.4, 1.]))[:3], H[:3, :3] @ np.array([1., 0, 0]), H[:3, :3] @ np.array([0, -.45, 1.]), .62))]
    H = sb["M"][0][A_.HEAD]                                         # и у Джони тоже
    W.append(("halfcookie", lay("halfcookie", (H @ np.array([0, -5.3, 25.4, 1.]))[:3], H[:3, :3] @ np.array([-1., 0, 0]), H[:3, :3] @ np.array([0, -.45, 1.]), .62)))
    e = w(.0, -2.65, 1.78)
    L = [(tuple(w(-.45, -1.05, 1.02)), 1.3, (.50, .47, .44), .3), (tuple(w(0, -.20, 1.74)), 1.8, (.75, .60, .42), .3), (tuple(w(0, -1.7, 1.55)), 2.8, (.55, .51, .46), .4), (tuple(w(2.2, .2, 1.8)), 3., (.3, .6, 2.2), .3), (tuple(w(-2.2, .2, 1.8)), 3., (2.0, .25, .2), .3)]
    sp = [dict(p=tuple(w(.3, -3.4, 2.7)), d=(.05, -1, -.42), a=44, r=9, c=(2.6, 2.45, 2.3), soft=.8)]
    r_ = rain(1., e, 1600, k=.8)
    q = np.array([[cx - a[0], cy - a[1], a[2]] for a in r_[:, :3]])
    r_ = r_[~((np.abs(q[:, 0]) < 1.05) & (np.abs(q[:, 1]) < 2.4) & (q[:, 2] < 1.95))]
    return fr(dict(CITY, blk=2.4, haze=.006), cam(tuple(e), tuple(w(0, .2, 1.32)), 33, 0, 8, 2.8), [A, B], W, L=(-.5, -.35, .8), spots=sp, lights=L, glow=np.vstack([r_, halos(None, .10, .9, 90., e)]), post=dict(expo=1.3, con=.2, shad=(0, .001, .004)))


def run():
    """От лица 1DEX1: бежит по коридору, луч фонаря скачет, в ванной Хозяин держит Джони за голову."""
    NS = dict(NIGHT, emk=.0, blk=.0, haze=.030, svol=1.3)
    J, _, sj = man("std", dict(x=3.80, y=9.08, z=.66, yaw=280, foot=0., hp=-6, arp=10, aro=16, arb=26, alp=-8, alo=22, alb=34, lrp=6, lrb=22, llp=-8, llb=34, art=20), None, layer=S.E.skin["jony_half"], vest=True, eyes=2.)
    hd = sj["M"][0, 2] @ np.array([0, 0, 32.8, 1.])
    ang = dict(pelvis=(10, 0, 0), belly=(6, 0, 0), chest=(16, 0, 0), head=(-20, 0, -8), **F.claws(.2, "R"), **F.grab(1., "L"))
    ang["armR"], ang["foreR"] = (-20, 24, 0), (-34, 0, 0)
    kw = dict(x=5.0, y=10.75, yaw=288, ang=ang)
    ang.update(F.reach(kw, "L", hd[:3], tip=(-.30, -.05, -.95), wide=(-1, .1, 0), palm=(7.6, 0, 9.0), w=1.6))
    b = F.boss(**kw)
    A, wa, e, _ = me(dict(x=-.62, y=8.50, yaw=103, foot=0., cr=4, lrp=26, llp=-22, llb=34, **TWO), "pistol", (.14, .42, 1.30), (-.02, 1., .06), (0, 0, -1), eye=(0, 3.0, 29.6))
    m = wa[0][1]
    f = m[:3, 1] / np.linalg.norm(m[:3, 1])
    return fr(NS, cam(e, tuple(e + np.array([1., .24, .08])), 66, 4, 5, 4.6), [A, J, [dict(model="boss", M=b, tex=(0, 0, 5., 0))]], wa,
              spots=[dict(p=tuple(m[:3, 3] + f * .42 + (0, 0, -.03)), d=tuple(f + (0, .02, .06)), a=50, r=16, c=(17., 16.6, 15.6), soft=.7), dict(p=(5.7, 11.6, 3.9), d=(-.62, -.62, -.45), a=90, r=10, c=(12, 17, 26), soft=.8)],
              lights=[((2.6, 11.0, 2.6), 3.6, (.5, .7, .95), .4), (tuple(e + (-.3, -.3, .3)), 1.6, (.8, .88, 1.05), .4)], glow=fx.motes(1., tuple(e), (.9, .5, 0), col=(.8, .9, 1.), k=.7), post=dict(expo=1.5, con=.18, shad=(0, .001, .003)))


ALL = dict(teacher=teacher, turnstile=turnstile, director=director, cemetery=cemetery, farewell=farewell, cookie=cookie, run=run, pizza=pizza, magister=magister, news=news, doorway=doorway, pizzeria=pizzeria)
