"""Сцена 8 «Крыша», вторая половина: 1DEX1 против Джони, кулак, последний патрон, «Всё поровну», рассвет."""
import numpy as np
import assets as A_
import blood
import figure as F
import fx
import guns
import models
import play as P
import scenes_places as SP
import scenes_still as SS
from play import Act, Cam, Dem, Frame, Held, Rigid, cue, flick, fog, gun, kf, neck, ss, twoh, wob
from sc8 import BACK, LS, T42, T43, T44, T45, T46, flash, out, storm, weather



def blinkw(t):
    """Белое в глазу то гаснет, то возвращается."""
    return float(np.clip(.62 + .55 * wob(t, 4, 3.) + .35 * wob(t, 9, 11.), .12, 1.))


SITD = dict(z=-.52, lrp=82, llp=74, lrb=14, llb=24, lro=8, llo=8, foot=0., cp=-16)      # сидит на полу
KNEE = dict(z=-.34, lrp=4, lrb=94, llp=4, llb=94, lro=5, llo=5, foot=0.)               # на обоих коленях
RUN = dict(pelvis=(24, 0, 0), chest=(30, 0, 0), head=(-20, 0, 0), armR=(-40, 30, 0), armL=(-40, -30, 0), foreR=(-50, 0, 0), foreL=(-50, 0, 0))


def jerk(seed=3, k=1.):
    """Сломанная кукла: голова и корпус дёргаются рывками и застывают."""
    r = np.random.default_rng(seed).normal(size=(400, 4))

    def f(t, p):
        u = t * 5.5
        i = int(u)
        e = float(ss(u - i, 0., .22))
        v = (r[i % 400] * (1 - e) + r[(i + 1) % 400] * e) * k
        p["hr"] += 9 * v[0]
        p["hy"] += 7 * v[1]
        p["hp"] += 5 * v[2]
        p["cy"] += 3.0 * v[3]
    return f


def jony(keys, a, b, skin="jony_evil", w="jonypistol", eyes=3., k=1., **q):
    return Act("std", keys, a, b, w=w, skin=skin, vest=True, eyes=eyes, blink=False, seed=5, mod=jerk(3, k), **q)


def dex(keys, a, b, **q):
    return Act("std", keys, a, b, **{**dict(skin="dex", vest=True, seed=1, left=lambda t, so: [neck(so, t)]), **q})


def captive(t0, t1, x=1.1, y=5.6, yaw=-8., more=(), talk=(), **k):
    """Хозяин держит Магистра за шлем левой лапой. → (Хозяин, пленник)."""
    d = yaw - 288.
    R = models.rot("z", d)[:3, :3]
    off = R @ np.array([-1.2, -1.67, 0])
    b = dict(foot=0., hp=-6, z=.66, x=x + off[0], y=y + off[1], yaw=280 + d - 360, hold=((.38, .04, .76), (.10, .35, -.93), (0, -.9, -.35), dict(ew=1.)))
    K = []
    for i in range(int((t1 - t0) / .55) + 2):
        s = 1 if i % 2 else -1
        K.append((t0 + i * .55, dict(b, alp=70 + 8 * s, alo=16, alb=92, lrp=6 + 16 * s, lrb=30, llp=-8 - 14 * s, llb=34 - 8 * s)))
    M = Act("master", K, t0, t1, w="sg_master", idle=.4, seed=2)
    so, _ = M.sol(t0)
    hd = (so["M"][0, 2] @ np.array([0, 0, 32.8, 1.]))[:3]
    ang = dict(pelvis=(10, 0, 0), belly=(6, 0, 0), chest=(16, 0, 0), head=(-20, 0, -8), **F.claws(.2, "R"), **F.grab(1., "L"))
    ang["armR"], ang["foreR"] = (-20, 24, 0), (-34, 0, 0)
    ang.update(F.reach(dict(x=x, y=y, yaw=yaw, ang=ang), "L", hd, tip=R @ np.array([-.30, -.05, -.95]), wide=R @ np.array([-1, .1, 0]), palm=(7.6, 0, 9.0), w=1.6))
    D = Dem(0, [(t0, dict(x=x, y=y, yaw=yaw, **ang)), *more] if more else [(t0, dict(x=x, y=y, yaw=yaw, **ang)), (t1, dict(head=(-14, 0, 6)))], idle=.5, talk=talk, seed=1, walk=bool(more), **k)
    return D, Held(M, D, "L", t0, swing=(3.5, .6)), M


# ------------------------------------------------------------------ дуэль
GRD = dict(Ll=(-.24, .36, 1.20))
AIM = dict(hold=((.27, .32, 1.35), (-.22, 1., .10), (0, 0, -1)), cy=-6)
OUTW = dict(hold=((.36, .26, 1.36), (.66, .78, .20), (0, -.1, -1)), cy=10)
UPW = dict(hold=((.26, .28, 1.42), (-.02, .55, .85), (0, -.9, -.5)), cp=-8)
DOWN = dict(hold=((.28, .30, 1.08), (.10, .80, -.62), (0, -.6, -.8)), cp=8)
CHIN = dict(hold=((.16, .28, 1.14), (-.14, .66, .75), (0, -.75, -.66)), cp=2)
LOW = dict(hold=((.28, .22, 1.00), (.05, .62, -.72), (0, -.7, -.65)), cp=6)
S_O, S_U, S_D = dict(Ll=(-.36, .52, 1.42), cy=14), dict(Ll=(-.24, .56, 1.42)), dict(Ll=(-.28, .54, 1.06))
PK = [(33.6, -74., 4.4), (34.75, -70., 1.10), (36.1, -44., 1.06), (37.4, -30., 1.10), (38.5, -12., 1.08), (39.02, -8., 1.00), (39.34, -4., 2.0), (40.2, 0., 2.0)]
FJ, FD = [35.02, 36.18, 37.72], [35.60]
for _t in FJ:
    cue(_t, "фиолетовый пистолет Джони", 1.1)
cue(FD[0], "пистолет", 1.1)
for _t in (34.94, 35.50, 36.10, 37.62, 39.0):
    cue(_t, "кулак по железу", .8)
cue(34.0, "бег", .7, d=.8), cue(37.4, "сердце", .5, d=2.6)


def pair(t, who):
    """Где стоит боец: пара медленно кружит вокруг середины крыши. who 0 — 1DEX1, 1 — Джони."""
    f = kf(t, [(a, b) for a, b, _ in PK])
    d = kf(t, [(a, b) for a, _, b in PK])
    f, d = float(f), float(d)
    v = np.array([-np.sin(np.radians(f)), np.cos(np.radians(f))])
    p = v * d / 2 * (1 if who else -1)
    return dict(x=p[0], y=p[1], yaw=f if who else 180 + f)


def j_duel():
    """В упор: ладонью по стволу, выстрел в дождь. 1DEX1 дважды целится и дважды опускает."""
    a, b = 33.6, 40.3
    D, J = [], []
    d = lambda t, e="io", **k: D.append((t, dict(pair(t, 0), **k), e))      # noqa: E731
    j = lambda t, e="io", **k: J.append((t, dict(pair(t, 1), **k), e))      # noqa: E731
    d(33.6, run=.9, foot=0., **LOW, **GRD), d(34.2), d(34.6), d(34.76, run=0., foot=1., cp=4, sf=.35)
    j(33.6, run=.7, foot=0., **LOW, **GRD), j(34.2), j(34.6), j(34.74, run=0., foot=1., sf=.35)
    j(34.84, "out", **AIM), j(34.90), d(34.86), d(34.95, "in", **S_O), j(34.97, "out", **OUTW), j(35.22), d(35.22)      # 1: Джони
    d(35.38, "out", **AIM, **GRD), j(35.36, **LOW), j(35.50, "in", **S_O), d(35.52, "out", **OUTW), d(35.78), j(35.80)      # 2: 1DEX1
    j(35.98, "out", **AIM, **GRD), d(35.96, **LOW), d(36.10, "in", **S_U), j(36.12, "out", **UPW), j(36.35), d(36.32)      # 3: вверх
    d(36.55, "out", **CHIN), j(36.55, hp=-20), d(37.05), d(37.34, **LOW, **GRD), j(37.20), j(37.36, hp=0)      # первый раз не смог
    j(37.50, "out", **AIM, **GRD), d(37.50), d(37.62, "in", **S_D), j(37.64, "out", **DOWN), j(37.95), d(37.86), j(38.2, **LOW)      # 4: в пол
    d(38.02, "out", **AIM), d(38.45), d(38.72, **LOW), j(38.70)      # второй раз
    j(38.86, "out", Ll=(-.20, .22, 1.20), cp=-4), j(39.0, "in", Ll=(-.06, .70, 1.24), cp=16, cy=16), d(38.98), d(39.12, "out", cp=-20, hp=16, Ll=(-.45, .30, 1.35)), d(39.4, cp=10), j(39.4, **LOW, **GRD), d(39.9, **twoh()), j(40.0, "out", **AIM)
    d(40.3), j(40.3)
    A, B = dex(D, a, b, w="pistol", kick=FD), jony(J, a, b, kick=FJ, k=1.2)
    H, C_, _ = captive(a, b)
    c = Cam((34.2, dict(eye=(.55, -3.5, 1.42), tgt=(.0, .1, 1.35), fov=50, ap=4, f=(0, 0, 1.4))), (35.4, dict(eye=(1.25, -2.5, 1.50), tgt=(0, 0, 1.38), fov=48)), (36.8, dict(eye=(1.95, -1.55, 1.38), tgt=(0, .05, 1.40), fov=46)), (38.4, dict(eye=(2.45, -.75, 1.42), tgt=(0, 0, 1.36), fov=48)), (39.9, dict(eye=(2.9, -.35, 1.45), tgt=(0, 0, 1.30), fov=54)), hand=1.6, seed=10, shake=[(t0, .55, 7) for t0 in FJ + FD] + [(39.0, .7, 6)])

    def f(t):
        q = Frame(t, storm(t), c.at(t)).add(A, B, H, C_)
        q.fire(B, FJ, k=.9, L=9, col=(.75, .28, 1.5))
        q.fire(A, FD, k=.9, L=9)
        p, v = B.muz(FJ[2])                                         # пуля в плиты
        g = p + v * (p[2] / max(-v[2], .1))
        q.gl.append(fx.sparks(t, FJ[2] + .01, g, n=46, d=(0, 0, 1), spread=.9, speed=(1, 5), kind="fire", life=.4, seed=3))
        q.sm.append(fx.puffs(t, FJ[2] + .01, g, n=8, r=.05, speed=1.4, up=.4, life=.6, size=(.03, .22), col=(.10, .10, .11), al=.4, seed=2))
        for i, t0 in enumerate((34.95, 35.50, 36.10, 37.62)):       # брызги от ударов ладонью
            w = (A if i % 2 else B).sol(t0)[0]["W"][0]
            q.gl.append(fx.sparks(t, t0, w[:3, 3] + w[:3, 1] * .2, n=30, d=(0, 0, .4), spread=1.2, speed=(1, 3.4), kind="fire", life=.3, seed=i, w=.004) * np.array([1, 1, 1, 1, 1, 1, 1, 1, .12, .24, .8, 1.]))
        e = np.array(q.c["eye"], float)
        q.sp = [BACK, P.spot(tuple(e + (-.6, -1.6, 2.6)), (0, 0, 1.3), 60, 12, (34, 37, 46))]
        q.L += [((e[0] * .6, e[1] * .6, 1.9), 3.2, (.72, .76, .88), .5)]
        weather(q, t, 2000)
        return out(q, t)
    return f


# ---------------------------------------------------------- «Джони, это я!»
KN = 41.75                                                          # выбил пистолет
cue(KN, "кулак по железу", 1.1), cue(42.25, "глухой удар", .9), cue(42.7, "упал на пол", .9), cue(42.85, "скольжение", .9, d=1.1), cue(43.85, "глухой удар", .5)


def k_call():
    """Третий раз целится и третий раз опускает. «Джони, это я!» Джони выбивает пистолет."""
    a, b = 39.6, 43.4
    A = dex([(a, twoh(x=.06, y=-.86, yaw=182, foot=1., cp=6)), (40.7, dict()), (41.25, dict(tw=0., hold=((.30, .30, 1.08), (.02, .9, -.40), (0, -.4, -.9)), cp=0, Ll=(-.24, .30, 1.0))), (KN, dict(hp=-4)), (KN + .1, dict(free=True, arp=70, aro=50, arb=30, hy=-20, cy=-14), "out"), (42.22, dict(hy=0, cy=0, arp=30, aro=20)), (42.42, dict(y=-1.3, cp=26, hp=10, arp=70, freeL=True, alp=70), "out"), (42.8, dict(y=-2.0, foot=0., z=-.50, cp=-16, lrp=84, llp=70, lrb=14, llb=26), "in"), (b, dict(y=-2.1))], a, b, w=[(a, "pistol"), (KN, None)], talk=[(40., T42)])
    J = jony([(a, dict(AIM, x=-.06, y=.92, yaw=-2, sf=.35, foot=1.)), (41.3, dict()), (41.55, dict(y=.50, hold=((.10, .22, 1.30), (-.70, .70, .1), (0, 0, -1)), cy=-24)), (KN, dict(y=.28, hold=((.40, .34, 1.12), (.80, .60, -.1), (0, 0, -1)), cy=20), "in"), (42.0, dict(cy=26)), (42.1, dict(foot=0., llp=70, llb=70, cp=-6)), (42.24, dict(llp=88, llb=6, cp=-20), "in"), (42.5, dict(llp=40, llb=50)), (42.8, dict(LOW, llp=0, llb=0, foot=1., cp=4)), (b, dict())], a, b, k=1.3)
    W0 = A.sol(KN)[0]["W"][0]
    RB = Rigid((.03, .24, .13), W0, (2.2, -2.4, 2.2), (3., 9., 14.), KN, 2.5, c=SP.lay.c["pistol"] if "pistol" in SP.lay.c else (0, .1, .06), e=.2, mu=.25)
    c = Cam((40., dict(eye=(.92, 1.62, 1.74), tgt=(.0, -.86, 1.50), fov=40, ap=6, f=(.05, -.86, 1.6))), (41.3, dict(eye=(.86, 1.42, 1.72), tgt=(.02, -.86, 1.50), fov=37)), (41.8, dict(eye=(1.75, 1.25, 1.62), tgt=(.0, -.5, 1.25), fov=50)), (42.6, dict(eye=(1.95, 1.1, 1.50), tgt=(.0, -1.0, .95), fov=52, f=(.05, -1.6, 1.))), hand=1.2, seed=11, shake=[(KN, .7, 6), (42.24, .9, 6)])

    def f(t):
        q = Frame(t, storm(t), c.at(t)).add(A, J)
        if t >= KN:
            q.W.append(("pistol", RB.at(t)))
        q.gl.append(fx.sparks(t, KN, W0[:3, 3] + W0[:3, 1] * .2, n=50, d=(1, -.3, .5), spread=.9, speed=(1, 6), kind="fire", life=.35, seed=3))
        q.sp = [dict(BACK, p=(-9., -15., 12.), d=(.55, 1., -.80), c=(150, 190, 280)), P.spot((2.6, 2.4, 3.6), (0, -.9, 1.3), 46, 12, (30, 32, 38))]
        q.L += [((.6, .1, 1.9), 2.6, (.74, .76, .84), .5)]
        weather(q, t, 2000)
        return out(q, t)
    return f


def l_edge():
    """Пистолет скользит по мокрым плитам к краю крыши."""
    a = 42.6
    from sc8 import T4
    RB = Rigid((.03, .24, .13), T4((2.9, -7.2, .05), models.rot("z", 20) @ models.rot("y", 90)), (-.75, -6.6, 0.), (0, 0, 7.), 42.8, 2.5, c=SP.lay.c["pistol"] if "pistol" in SP.lay.c else (0, .1, .06), e=.2, mu=.24, planes=[((0, 1., 0), -12.92)])
    c = Cam((42.8, dict(eye=(1.35, -12.3, .42), tgt=lambda t: RB.at(t)[:3, 3] + (0, 0, .05), fov=40, ap=7, f=lambda t: RB.at(t)[:3, 3])), (43.7, dict(eye=(1.25, -12.1, .46), fov=34)), hand=.8, seed=12)

    def f(t):
        q = Frame(t, storm(t), c.at(t))
        M = RB.at(max(t, 42.8))
        q.W.append(("pistol", M))
        v = (RB.at(t + .02)[:3, 3] - M[:3, 3]) / .02
        s = float(np.linalg.norm(v))
        g = np.random.default_rng(int(t * 60))
        n = int(min(s * 14, 80))
        if n > 3:
            p = M[:3, 3] + np.stack([g.normal(0, .14, n), g.normal(0, .14, n) + .1, g.uniform(.0, .16, n) ** 1.4], 1)
            q.gl.append(np.hstack([p, np.full((n, 1), .004), -v[None] * .012 * g.uniform(.4, 1.5, (n, 1)) + (0, 0, .015), np.zeros((n, 1)), np.tile([.45, .52, .68], (n, 1)), np.zeros((n, 1))]))
        q.sp = [BACK, P.spot((3.4, -9.4, 3.2), (1.9, -11.4, .1), 60, 9, (26, 29, 38))]
        q.L += [((1.35, -11.6, .7), 2.0, (1.0, 1.1, 1.35), .3)]
        weather(q, t, 1500)
        return out(q, t)
    del a
    return f


# --------------------------------------------------------- глазами 1DEX1
J0 = dict(x=-.14, y=1.25, yaw=-4, sf=.4, hr=9, hp=20, cp=10, alp=-4, alo=10, alb=14, foot=1.)
JAIM = dict(hold=((.24, .42, 1.06), (-.12, .90, -.40), (0, -.40, -.90)))
cue(44.0, "дыхание в шлеме", .5, d=4.4), cue(44.2, "сердце", .9, d=5.), cue(44.7, "шаг", .7), cue(45.2, "шаг", .7), cue(46.0, "плащ", .4)
WH, DR = 49.55, 50.45


def m_pov():
    """От лица 1DEX1: лежит без оружия, фиолетовый ствол в лицо. Он поднимает кулак."""
    a, b = 43.6, 49.2
    A = dex([(a, dict(SITD, x=0., y=-.70, yaw=180, cp=-24, arp=6, aro=26, arb=20, alp=-30, alo=44, alb=10)), (45.5, dict()), (46.4, dict(R=(.10, -.12, .99), cp=-14)), (b, dict(R=(.09, -.10, 1.0)))], a, b, head=False, idle=1.4, breath=(1.1, 1.6))
    J = jony([(a, dict(J0, y=2.6, x=-.35, **LOW)), (44.3, dict(y=2.25)), (44.7, dict(y=1.75, x=-.2)), (45.0, dict(JAIM, y=1.6)), (45.3, dict(y=1.25, x=-.14)), (b, dict())], a, b, k=.9, shiver=lambda t: .4 + 2.6 * float(ss(t, 46.6, 48.4)))
    H, C_, _ = captive(a, b)
    e = lambda t: A.eye(t, (0, -2.6, 28.2))                          # noqa: E731
    c = Cam((43.9, dict(eye=(0, 0, 0), tgt=(-.10, 1.9, .82), fov=66, ap=5, f=(-.1, 1.4, 1.4))), (45.2, dict(tgt=(.02, 1.25, 1.20), fov=64)), (47.0, dict(tgt=(.0, 1.25, 1.24), fov=62)), (48.8, dict(tgt=(-.04, 1.25, 1.34), fov=56)), hand=1.5, seed=13, shake=[(43.9, .5, 4)])

    def f(t):
        C = c.at(t)
        C["eye"] = np.array(C["eye"], float) + e(t)
        q = Frame(t, storm(t), C).add(A, J, H, C_)
        q.W = [w for w in q.W if w[0] != "cross"]
        q.L += [((-.8, .1, 1.7), 3.4, (.95, 1.0, 1.2), .4), ((.6, .0, 1.1), 2.6, (.7, .66, .66), .5), ((1.1, 5.0, 2.8), 2.6, (.4, .45, .6), .3)]
        q.sp = [BACK, P.spot((-1.6, -1.8, 3.4), (-.1, 1.2, 1.3), 40, 9, (13, 14, 17))]
        weather(q, t, 1800)
        return out(q, t, expo=1.2, black=float(1 - ss(t, 43.9, 44.15)) * .8)
    return f


def n_eye():
    """Рука дрожит. Белое уходит из одного глаза, пистолет выпадает."""
    a, b = 48.4, 51.6
    J = jony([(a, dict(J0, **JAIM)), (49.3, dict()), (WH + .1, dict(hr=-8, hp=26)), (50.1, dict(hr=4, hp=14)), (DR, dict(hold=((.24, .40, 1.02), (-.12, .90, -.55), (0, -.55, -.85)))), (DR + .4, dict(free=True, arp=34, aro=0, arb=40, hp=18)), (b, dict(arp=20))], a, b, w=[(a, "jonypistol"), (DR, None)], skin=lambda t: "jony_evil" if t < WH else "jony_half", eyes=lambda t: 3.2 if t < WH - .5 else 3.2 * (.25 + .75 * float(np.sin(t * 60) > -.2)) if t < WH else 2.2, k=.6, shiver=lambda t: 3.4 * float(1 - ss(t, 50.2, 50.8)))
    W0 = J.sol(DR)[0]["W"][0]
    RB = Rigid((.03, .24, .13), W0, (.1, -.25, .1), (1.6, .4, 1.), DR, 2., c=SP.lay.c["jonypistol"] if "jonypistol" in SP.lay.c else (0, .1, .06), e=.2, mu=.5)
    c = Cam((48.8, dict(eye=(.52, -.10, 1.18), tgt=(-.16, 1.14, 1.42), fov=46, ap=9, f=(-.14, 1.02, 1.6))), (50.2, dict(eye=(.40, .02, 1.26), tgt=(-.15, 1.14, 1.50), fov=38)), (51.2, dict(eye=(.40, .02, 1.24), tgt=(-.15, 1.14, 1.44), fov=42)), hand=.9, seed=14)

    def f(t):
        q = Frame(t, storm(t), c.at(t)).add(J)
        if t >= DR:
            q.W.append(("jonypistol", RB.at(t)))
        h = J.sol(t)[0]["M"][0][A_.HEAD]
        k = float(ss(t, WH, WH + .1) * (1 - ss(t, WH + .9, WH + 1.6)))
        if k > 0:                                                   # чёрный дым выходит из глаза
            q.sm.append(fx.puffs(t, WH, (h @ np.array([2., -4.6, 28., 1.]))[:3], n=16, r=.04, speed=.5, up=.6, life=1.4, size=(.02, .16), col=(.01, .01, .012), al=.7, seed=2))
        q.L += [((.35, .25, 1.75), 2.2, (.85, .88, 1.0), .5), ((-.7, .3, 1.2), 2., (.45, .30, .62), .4)]
        q.sp = [BACK, P.spot((1.6, -1.6, 2.9), (-.14, 1.1, 1.5), 34, 8, (9, 9.6, 11))]
        weather(q, t, 1500, k=.8)
        return out(q, t)
    return f


BP = np.array([.05, .06, .98])                                      # где встретятся кулаки
cue(WH, "глаза открылись", .7), cue(DR + .5, "глухой удар", .7), cue(DR + .5, "капля", .8), cue(51.85, "стукнулись кулаками", 1.2)


def o_bump():
    """Кулак в кулак. «Декс… долго не удержу.»"""
    a, b = 50.9, 55.5
    A = dex([(a, dict(SITD, x=0., y=-.55, yaw=180, cp=-2, hp=-10, R=tuple(BP + (0, -.20, -.02)), alp=-30, alo=44, alb=10)), (51.6, dict()), (51.85, dict(cp=4, R=tuple(BP + (0, -.118, 0))), "in"), (52.6, dict()), (53.4, dict(hp=-4, R=tuple(BP + (.0, -.118, -.02)))), (b, dict())], a, b, breath=(.8, 1.4))
    J = jony([(a, dict(KNEE, x=-.02, y=.68, yaw=0, cp=6, hp=2, R=tuple(BP + (0, .20, .06)), alp=10, alo=20, alb=30)), (51.6, dict()), (51.85, dict(cp=10, R=tuple(BP + (0, .118, 0))), "in"), (52.4, dict(hp=6, hr=-8)), (53.4, dict(hp=0, hr=6, R=tuple(BP + (0, .118, -.02)))), (54.6, dict(hp=12, hr=-10)), (b, dict())], a, b, skin="jony_half", w=None, k=.45, eyes=lambda t: 2.2 * blinkw(t) if t > 53.6 else 2.2, shiver=1.8, talk=[(52.1, T43)])
    SPn = SP.lay("jonypistol", (.55, .55, .035), (1, .5, 0), (0, 0, 1.), 1.)
    c = Cam((51.2, dict(eye=(2.05, .02, 1.02), tgt=(.0, .06, 1.02), fov=46, ap=8, f=tuple(BP))), (52.0, dict(eye=(1.90, .0, 1.03), tgt=(.0, .10, 1.06), fov=44)), (54.8, dict(eye=(1.35, -.34, 1.10), tgt=(-.02, .40, 1.18), fov=42, f=(0, .7, 1.3))), hand=.7, seed=15, shake=[(51.85, .25, 8)])

    def f(t):
        q = Frame(t, storm(t), c.at(t)).add(A, J)
        q.W.append(("jonypistol", SPn))
        q.gl.append(fx.sparks(t, 51.85, BP, n=34, d=(0, 0, .3), spread=1.3, speed=(.6, 2.4), kind="fire", life=.35, seed=4, w=.004) * np.array([1, 1, 1, 1, 1, 1, 1, 1, .20, .32, .9, 1.]))
        q.L += [((1.0, .55, 1.45), 2.4, (1.15, 1.15, 1.25), .5), ((-.8, .2, 1.4), 2.4, (.55, .46, .86), .4)]
        q.sp = [BACK, P.spot((2.4, -1.6, 3.0), (0, .1, 1.0), 44, 9, (13, 13.5, 15))]
        weather(q, t, 1600, k=.85)
        return out(q, t)
    return f


# ------------------------------------------------------------ «Нет. Он мой!»
TD = 56.70                                                          # разжал лапу
HX = (1.3, 2.05)
TE = 59.45                                                          # последний патрон
cue(55.1, "Хозяин рядом", .8), cue(TD + .4, "доспех", 1.), cue(56.95, "Хозяин кричит", 1.1), cue(57.2, "бег демона", 1., d=1.5), cue(58.75, "зарядить патроны", .8), cue(59.05, "рычаг дробовика", 1.), cue(TE, "дробовик Магистра", 1.3), cue(TE + .05, "Хозяин кричит", 1.), cue(60.0, "глухой удар", 1.)


def fallen(t0, t1, px, py, yw, keys):
    return Act("master", keys, t0, t1, w="sg_master", seed=2)


def p_mine():
    """Хозяин видит кулаки, роняет Магистра и бросается к ним."""
    a, b = 54.8, 59.
    roar = dict(chest=(-6, 0, 0), head=(-26, 0, 6), armR=(-60, 50, 0), foreR=(-30, 0, 0))
    D, C_, M = captive(a, b, more=[(55.2, dict(head=(-6, 0, 6))), (56.4, dict(head=(-2, 6, -6), chest=(20, 0, 0))), (TD, dict(head=(-10, 0, 0))), (TD + .16, dict(roar, armL=(-60, -56, 0), foreL=(-30, 0, 0), **F.claws(0., "L")), "out"), (57.15, dict()), (57.45, dict(x=1.1, y=4.7, **RUN), "in"), (58.7, dict(x=.55, y=-.9), "lin"), (b, dict(y=-2.), "lin")], talk=[(55.2, T44)], eyes=lambda t: 6. + 4 * float(ss(t, 56.5, 56.9)))
    m = M.pose(TD)
    px, py, yw = (float(m[k][0]) for k in ("x", "y", "yaw"))
    MA = Act("master", [(TD, dict(x=px, y=py, yaw=yw, z=.66, foot=0., alp=70, alo=16, alb=92, lrp=6, lrb=30, llp=-8, llb=34, hold=((.38, .04, .76), (.10, .35, -.93), (0, -.9, -.35), dict(ew=1.)))), (TD + .37, dict(z=0., alp=30, lrp=20, llp=-10), "in"), (TD + .62, dict(KNEE, cp=30, hp=20, Ll=(-.28, .40, .55), hold=((.36, .30, .72), (.10, .9, -.35), (0, -.35, -.9), dict(ew=1.)))), (b, dict(cp=22, hp=-4))], TD, b, w="sg_master", seed=2)
    c = Cam((55.1, dict(eye=(.25, 1.75, .95), tgt=(1.40, 5.1, 2.05), fov=50, ap=5, f=(1.2, 5., 2.4))), (56.5, dict(eye=(.30, 1.95, .95), tgt=(1.32, 5.0, 2.15), fov=46)), (57.3, dict(eye=(.0, 1.2, .90), tgt=(1.3, 4.8, 1.75), fov=54)), (58.5, dict(eye=(-.35, .5, .85), tgt=(1.0, 3.8, 1.85), fov=58)), hand=1., seed=16, shake=[(TD + .37, .5, 6), (56.95, .8, 3), (57.6, .5, 5), (57.95, .8, 5), (58.3, 1.2, 5)])

    def f(t):
        q = Frame(t, storm(t), c.at(t)).add(D, C_ if t < TD else MA)
        q.sp = [BACK, P.spot((-1.6, .6, 3.4), (1.3, 4.6, 1.7), 60, 13, (30, 33, 42))]
        q.L += [((.5, 3.2, 1.7), 3.2, (.55, .60, .78), .5)]
        q.sm.append(fog(30, (-4, 5, .05), (5, 10, .4), (.8, 1.7), (.05, .06, .08), .2, 6))
        weather(q, t, 1800)
        return out(q, t)
    return f


def q_last():
    """Последний патрон, прямо в глаз. Это даёт одну секунду."""
    a, b = 58.2, 61.
    px, py = 2.12, 3.80
    A = Act("master", [(a, dict(KNEE, x=px, y=py, yaw=-20, cp=14, hp=2, tw=0., hold=((.30, .30, .98), (-.3, .9, .3), (0, .3, -.9), dict(ew=1.6)), Ll=(.02, .40, 1.02))), (58.95, dict(Ll=(.04, .42, 1.0))), (59.12, gun("master", "AIM", tilt=.42, hp=-14, cp=2, **KNEE)), (TE, dict()), (b, dict(cp=10))], a, b, w="sg_master", seed=2, kick=[TE], kickk=1.8)
    hit = dict(chest=(-22, 14, 0), head=(-46, -30, 20), armR=(-90, 60, 0), foreR=(-60, 0, 0), armL=(-110, -20, 0), foreL=(-110, 0, 0))
    D = Dem(0, [(a, dict(x=1.15, y=4.3, yaw=-2, **RUN)), (59.05, dict(x=HX[0], y=HX[1], yaw=-14), "lin"), (59.3, dict(chest=(-6, 10, 0), head=(-14, 40, 6), armR=(-150, 20, 0), foreR=(-20, 0, 0), armL=(-30, -30, 0), gripR=0.)), (TE, dict()), (TE + .12, dict(hit, x=HX[0] - .15, y=HX[1] - .2), "out"), (59.95, dict(chest=(4, 0, 0), head=(16, -10, 10))), (60.3, dict(z=-.95, pelvis=(10, 0, 0), chest=(30, 0, 0), head=(24, 0, 0), thighR=(-80, 0, 0), shinR=(110, 0, 0), thighL=(-10, 0, 0), shinL=(96, 0, 0)), "in"), (b, dict())], eyes=lambda t: 6. if t < TE else 6. * (.15 + .5 * float(np.sin(t * 44) > .3)), seed=1)
    c = Cam((58.6, dict(eye=(4.9, 1.5, 1.15), tgt=(1.70, 2.9, 1.75), fov=54, ap=5, f=(px, py, 1.1))), (59.2, dict(eye=(4.8, 1.3, 1.12), tgt=(1.60, 2.7, 1.85), fov=54)), (59.6, dict(eye=(4.7, 1.15, 1.12), tgt=(1.55, 2.6, 1.85), fov=54, f=(1.4, 2.1, 1.8))), (60.5, dict(eye=(4.6, 1.1, 1.10), tgt=(1.60, 2.5, 1.50), fov=52)), hand=1., seed=17, shake=[(TE, 1.1, 5), (60.3, .8, 5)])

    def f(t):
        q = Frame(t, storm(t), c.at(t)).add(A, D)
        if t < 59.0:                                                # патрон идёт в ствол
            l = P.fistm(A.sol(t)[0], "L")[:3, 3]
            q.W.append(("shell", SP.lay("shell", l + (0, 0, .13), (-.3, -.9, .2), (0, 0, 1.), 1.3)))
        q.fire(A, [TE], k=2., L=4)
        if t >= TE:
            h = D.bone(TE, "head", (2., -4.6, 38.))
            q.db += blood.spray(h, (-1.2, -2.0, 2.8), 480, spread=.6, t=t - TE + .01, dt=.10, seed=2, tone="dark")
            h2 = D.bone(t, "head", (2., -4.6, 38.))
            q.db += blood.spray(h2, (.3, -.6, .8), 200, spread=.5, t=min(t - TE, .5) + .02, dt=min(t - TE + .02, .5), seed=3, tone="dark")
            q.gl.append(fx.sparks(t, TE, h, n=70, d=(-.6, -1, .5), spread=.9, speed=(1, 6), kind="fire", life=.5, seed=4))
        q.sp = [BACK, P.spot((4.6, .2, 4.0), (1.6, 2.7, 1.5), 60, 12, (34, 37, 47))]
        q.L += [((3.1, 2.2, 1.9), 2.8, (.66, .68, .78), .5)]
        weather(q, t, 1800)
        return out(q, t)
    return f


# --------------------------------------------------------------- «Всё поровну»
FL = 68.20                                                          # вспышка
DY, JY = -.41, .41
CD, CJ = np.array([.03, DY + .19, .97]), np.array([.02, JY - .17, .95])      # крестик у 1DEX1, крестик у Джони
cue(61.5, "крестик звяк", .8), cue(62.9, "крестик звяк", .6), cue(63.0, "сердце", .8, d=5.2), cue(65.8, "шаги Хозяина", .9), cue(66.8, "крест гудит", .8, d=1.6), cue(67.45, "Хозяин кричит", 1.1), cue(FL, "вспышка", 1.3)


def two(a, b, **k):
    """Двое на коленях лицом друг к другу; крестик переходит от 1DEX1 к Джони."""
    A = dex([(a, dict(KNEE, x=0., y=DY, yaw=180, cp=4, hp=6, arp=10, aro=8, arb=30, alp=20, alo=16, alb=40)), (61.3, dict(hp=12)), (62.0, dict(hp=4, hy=20)), (62.5, dict(R=(.18, -.05, .84))), (63.05, dict(R=tuple(CJ + (.04, -.13, -.11)), hp=2)), (64.2, dict(hp=0, hr=6, hy=0)), (66.4, dict(hp=6, hr=0)), (67.0, dict(hp=8)), (67.7, dict(hy=-55, hp=-6) if b > 67.5 else dict()), (max(b, 67.8), dict())], a, b, left=lambda t, so: [neck(so, t)] if t < 61.75 else [], talk=[(61.4, T45)], breath=(.7, 1.2), **k)
    J = jony([(a, dict(KNEE, x=0., y=JY, yaw=0, cp=2, hp=8, arp=16, aro=6, arb=40, alp=14, alo=14, alb=36)), (61.2, dict(R=(-.12, .0, .92))), (61.7, dict(R=tuple(CD + (-.10, .10, -.02)))), (62.0, dict()), (62.55, dict(R=(-.10, .12, 1.02))), (63.0, dict(R=tuple(CJ + (-.21, -.06, -.02)), L=(.38, .06, .92))), (63.3, dict(L=tuple(CJ + (.285, -.12, -.08)), hp=4)), (64.2, dict(hp=0, hr=-6, hy=24)), (66., dict(hr=4)), (66.9, dict(hp=-6, hr=0, hy=10)), (max(b, 67.7), dict())], a, b, skin="jony_half", w=None, k=.3, eyes=lambda t: 2.2 * (.5 + .5 * blinkw(t)), shiver=1.2, talk=[(64.4, T46)])
    return A, J


def cross_at(t, J):
    """Крестик: сперва в пальцах Джони, потом прижат к его груди."""
    k = float(ss(t, 61.75, 62.95))
    p = CD * (1 - k) + (CJ + (0, -.03, .10)) * k + np.array([0, 0, .16]) * np.sin(np.pi * k)
    n = np.array([.25 * (1 - k) + .35 * k, 1 - 2 * k, 0.])
    n /= np.linalg.norm(n)
    n = np.array([1., 0, 0]) * np.sin(np.pi * k) + n * (1 - np.sin(np.pi * k) * .6)
    return ("cross", SP.lay("cross", p, (0, 0, -1.), -n / np.linalg.norm(n), .62))


def r_cross():
    """Джони берёт крестик 1DEX1 и прижимает его рукой друга к своей груди."""
    A, J = two(60.2, 67.6)
    K = [Cam((60.6, dict(eye=(-1.85, -.05, 1.24), tgt=(.0, .0, 1.12), fov=44, ap=8, f=(0, 0, 1.05))), (62.0, dict(eye=(-1.60, -.05, 1.22), tgt=(.0, -.04, 1.10), fov=42)), hand=.5, seed=18),
         Cam((62.0, dict(eye=(-1.20, 1.12, 1.44), tgt=(.02, -.38, 1.24), fov=42, ap=9, f=(0, -.3, 1.3))), (64.1, dict(eye=(-1.08, 1.0, 1.44), tgt=(.02, -.38, 1.25), fov=40)), hand=.5, seed=28),
         Cam((64.1, dict(eye=(1.42, -.86, 1.42), tgt=(-.02, .30, 1.18), fov=42, ap=9, f=(0, .25, 1.2))), (67.2, dict(eye=(1.26, -.76, 1.40), tgt=(-.02, .32, 1.19), fov=39)), hand=.5, seed=38)]

    def f(t):
        n = 0 if t < 62.0 else 1 if t < 64.1 else 2
        q = Frame(t, storm(t), K[n].at(t)).add(A, J)
        if t >= 61.75:
            q.W.append(cross_at(t, J))
        k = float(ss(t, 65.6, 67.3))
        p = CJ + (.0, -.06, .06)
        q.gl.append(np.array([[*p, .06, 0, 0, 0, 0, *(np.array([1.5, 1.15, .6]) * k), 0], [*p, .26, 0, 0, 0, 0, *(np.array([.22, .16, .08]) * k), 0]]))
        q.L += [(((-.95, -.1, 1.55), (-.55, .55, 1.65), (.60, -.45, 1.70))[n], 2.3, (1.0, 1.0, 1.06), .5), (((.8, .2, 1.5), (.9, -.2, 1.4), (-.8, .2, 1.4))[n], 2.2, (.46, .50, .72), .4), (tuple(p + (.12, -.05, 0)), 1.7, tuple(np.array([2.0, 1.5, .8]) * k), .3)]
        q.sp = [BACK, P.spot(((-2.6, -1.4, 3.1), (-1.6, 2.6, 3.1), (1.6, -2.6, 3.1))[n], (0, .0, 1.1), 40, 9, (13, 13.6, 15))]
        weather(q, t, 1500, k=.8)
        return out(q, t)
    return f


FACE = np.array([.27, -.40, 1.30])                                  # куда не дотянулась лапа


def lunge(a, b, **k):
    d = np.array([-.89, -.42, -.18])
    d /= np.linalg.norm(d)
    r = dict(S="R", p=tuple(FACE - d * .60), tip=tuple(d), wide=(0, 0, 1.))
    return Dem(0, [(a, dict(x=2.9, y=1.95, yaw=-50, **RUN)), (67.75, dict(x=2.35, y=1.25, armR=(-140, 30, 0)), "lin"), (FL - .02, dict(x=1.72, y=.62, yaw=-62, chest=(24, 10, 0), head=(-22, 0, 0), reach=r, gripR=.12, armL=(20, -40, 0)), "lin"), (max(b, FL + .1), dict())], seed=1, idle=0., **k)


def beam(q, t, k):
    """Белый свет из-под ладоней."""
    p = CJ + (.0, -.06, .06)
    c = np.array([1., .95, .82])
    q.gl.append(np.array([[*p, s, 0, 0, 0, 0, *(c * g * k), 0] for s, g in ((.08, 6.), (.35, 1.5), (1.1, .35))]))
    q.L = [(tuple(p + (.1, -.06, .1)), 14., tuple(c * 9 * k), .2)] + q.L


def s_flash():
    """Хозяин прыгает. Крестик вспыхивает белым. Лапа замирает у самого лица."""
    a, b = 67.0, 69.6
    A, J = two(a, b)
    D = lunge(a, b, eyes=lambda t: 7. if t < FL else 7. * float(1 - ss(t, FL, FL + .9)))
    c = Cam((67.2, dict(eye=(-1.30, -2.35, 1.42), tgt=(.55, .15, 1.42), fov=52, ap=5, f=(0, 0, 1.1))), (FL, dict(eye=(-1.05, -2.25, 1.42), tgt=(.50, .0, 1.42), fov=50)), (69.4, dict(eye=(-.55, -2.05, 1.44), tgt=(.40, -.1, 1.36), fov=46, f=(.3, -.3, 1.3))), hand=.6, seed=19, shake=[(67.5, .4, 4), (FL, 2., 3)])

    def f(t):
        u = min(t, FL + .3)
        q = Frame(t, storm(t), c.at(t)).add(A, J, D)
        q.W.append(cross_at(t, J))
        k = float(.25 + .2 * ss(t, 67.2, FL)) if t < FL else 3.6 * float(np.exp(-(t - FL) * 6.5)) + .42
        beam(q, t, k)
        if t > FL:
            q.gl.append(fx.ring(t, FL, (0, .1, .06), r=9., life=1.1, col=(1.4, 1.35, 1.2), w=.10))
        q.L += [((-.7, -.7, 1.7), 2.6, (.60, .62, .72), .5)]
        q.sp = [BACK, P.spot((-.6, -3.4, 3.2), (.4, 0, 1.3), 50, 10, (17, 18, 21))]
        weather(q, u, 1700, k=.85)                                  # капли застыли в воздухе
        return out(q, t, white=float(ss(t, FL - .04, FL + .05) * (1 - ss(t, FL + .20, FL + .70))))
    return f


cue(69.7, "пепел собирается", .9, d=1.6), cue(70.2, "демон стал пеплом", 1.1), cue(71.6, "демон стал пеплом", .9, pan=-.5), cue(71.9, "демон стал пеплом", .9, pan=.5), cue(72.1, "демон стал пеплом", .8)


def motes_up(t, t0, pts, k=1., seed=0, n=160, life=2.4):
    """Светлый пепел поднимается вверх."""
    g = np.random.default_rng(seed)
    x = t - t0 - g.uniform(0, .9, n)
    m = (x > 0) & (x < life)
    p0 = pts[g.integers(0, len(pts), n)] + g.normal(0, .12, (n, 3))
    v = np.stack([g.normal(0, .25, n), g.normal(0, .25, n), g.uniform(.3, 1.5, n)], 1)
    p = p0 + v * x[:, None] + np.stack([.12 * np.sin(3 * x + np.arange(n)), .12 * np.cos(2.6 * x + np.arange(n)), 0 * x], 1)
    a = np.clip(x / .2, 0, 1) * np.clip((life - x) / .9, 0, 1)
    n = int(m.sum())
    return (np.hstack([p[m], g.uniform(.03, .09, (n, 1)), np.tile([.05, .05, .055], (n, 1)), (.6 * a[m] * k)[:, None], g.uniform(0, 9, (n, 1)), (x[m] * 2)[:, None], np.zeros((n, 1)), np.full((n, 1), 1.2)]),
            np.hstack([p[m][::2], np.full(((n + 1) // 2, 1), .007), v[m][::2] * .03, np.zeros(((n + 1) // 2, 1)), np.tile([1.5, 1.3, .9], ((n + 1) // 2, 1)) * a[m][::2, None] * k, np.zeros(((n + 1) // 2, 1))]))


def t_ash():
    """Лапа рассыпается пеплом, за ней весь Хозяин."""
    a, b = 69., 71.7
    A, J = two(a, b)
    D = lunge(67., 72., eyes=lambda t: 0., diss=lambda t: float(ss(t, 69.7, 71.1)))
    pts = np.array([D.bone(FL + .3, n, tuple(np.array(models.BOSS[F.BI[n]][2]))) for n in ("handR", "fR0a", "fR1a", "fR2a", "foreR", "foreR", "armR", "chest", "chest", "head", "pelvis", "belly", "thighR", "thighL", "shinR", "shinL", "armL", "foreL")])
    c = Cam((69.4, dict(eye=(-.42, -1.95, 1.44), tgt=(.42, -.2, 1.36), fov=42, ap=7, f=tuple(FACE))), (71.4, dict(eye=(-.60, -2.25, 1.38), tgt=(.55, -.05, 1.44), fov=50, f=(.5, 0, 1.4))), hand=.4, seed=20)

    def f(t):
        q = Frame(t, storm(t), c.at(t)).add(A, J)
        q.C += D.at(max(t, 69.))
        q.W.append(cross_at(t, J))
        beam(q, t, .42 * float(1 - ss(t, 70.6, 71.6)) + .08)
        s, g = motes_up(t, 69.5, pts, seed=3, n=420)
        q.sm.append(s), q.gl.append(g)
        q.L += [((-.6, -.8, 1.7), 2.6, (.66, .67, .75), .5)]
        q.sp = [BACK, P.spot((-.4, -3.4, 3.2), (.4, 0, 1.3), 50, 10, (17, 18, 21))]
        weather(q, t, 1500, k=.75)
        return out(q, t)
    return f


def u_all():
    """Бык, Шип и Обломок рассыпаются насовсем. Крестоносцы опускают оружие."""
    a, b = 71.2, 73.6
    R = [(1, -3.6, 3.2, 14, 71.55), (2, 4.2, 3.4, -18, 71.85), (3, .5, 5.2, 0, 72.05)]
    D = [Dem(k, [(a, dict(x=x, y=y, yaw=yw, chest=(-10, 0, 0), head=(-30, 0, 0), armR=(-70, 60, 0), armL=(-70, -60, 0))), (b, dict(chest=(-16, 0, 0), head=(-40, 0, 0)))], walk=False, diss=lambda t, t0=t0: float(ss(t, t0, t0 + .8)), eyes=lambda t, t0=t0: 6. * float(1 - ss(t, t0 - .1, t0 + .3))) for k, x, y, yw, t0 in R]
    H = [Act(m, [(a, gun(m, "AIM", x=x, y=y, yaw=yw, sf=.4)), (72.2, dict()), (72.9, gun(m, "CARRY")), (b, dict())], a, b, w="sg_" + m, seed=i) for i, (m, x, y, yw) in enumerate((("cook", -3.2, -1.2, 176), ("teach", 3.3, -1.0, 190)))]
    H.append(Act("mute", [(a, dict(x=1.2, y=-1.7, yaw=180, sf=.4, hold=((.36, .20, 1.10), (.2, .8, .3), (.8, -.4, 0), dict(ew=1.)), Ll=(-.16, .36, 1.26))), (72.3, dict()), (73., dict(hold=((.36, .24, 1.04), (.3, .92, -.16), (.8, -.4, 0), dict(ew=1.)), Ll=(-.26, .28, 1.0))), (b, dict())], a, b, w="godsword", shield=True, eyes=2.2, seed=5))
    P_ = [(t0, np.stack([x + np.zeros(9), y + np.zeros(9), np.linspace(.3, 2.9, 9)], 1) + np.random.default_rng(i).normal(0, .3, (9, 3)) * (1, 1, .2)) for i, (_, x, y, _, t0) in enumerate(R)]
    c = Cam((71.4, dict(eye=(-.8, -6.4, 1.45), tgt=(.2, 3.0, 1.65), fov=52, ap=4, f=(.2, 3.4, 1.7))), (73.2, dict(eye=(-.7, -5.7, 1.45), tgt=(.2, 3.0, 1.95), fov=52)), hand=.6, seed=21)

    def f(t):
        q = Frame(t, storm(t), c.at(t)).add(*D, *H)
        for i, (t0, p) in enumerate(P_):
            s, g = motes_up(t, t0, p, seed=10 + i, n=260)
            q.sm.append(s), q.gl.append(g)
        gl, li = guns.aura(H[2].sol(t)[0]["W"][0], t, .5)
        q.gl.append(gl)
        q.L += li + [((0, -2.8, 2.2), 4.4, (.62, .70, .95), .5)]
        q.sp = [BACK, P.spot((-3.0, -6.4, 5.0), (0, 1.5, 1.4), 76, 17, (58, 64, 82))]
        weather(q, t, 1500, k=.6)
        return out(q, t)
    return f


# ----------------------------------------------------------------- город ожил
cue(73.3, "свет загорелся", 1.1), cue(73.9, "свет загорелся", .9), cue(74.6, "свет загорелся", .7), cue(77.4, "искажённые идут", .3), cue(77.9, "упал на пол", .6), cue(78.3, "упал на пол", .5)


def v_wave():
    """Город сверху: окна загораются волной от крыши ФБР."""
    SS.E.need("city")
    from scenes_still import CITY, MOON
    c = Cam((73.2, dict(eye=(-46., -108., 74.), tgt=(2., 22., 10.), fov=42)), (76.4, dict(eye=(-58., -132., 86.), tgt=(2., 24., 8.), fov=45)), hand=.12, seed=22)

    def f(t):
        R = 14 + 330 * float(np.clip((t - 73.45) / 2.3, 0, 1)) ** 1.35
        off = (0., 24., R, -2)
        k = float(ss(t, 73.4, 76.2))
        q = Frame(t, dict(CITY, **{**MOON, "off": off, "blk": 11., "emk": 1.35, "skyc": tuple(np.array([.066, .082, .130]) * (1 + .8 * k)), "fogc": (.046, .048, .066), "fog": .0016}), c.at(t))
        q.sp = [dict(p=(-34., -6., 26.), d=(.74, .66, -.10), a=80, r=90, c=tuple(np.array([1300, 1080, 780.]) * k), soft=.9), dict(p=(20., -8., 30.), d=(-.42, .90, -.04), a=90, r=90, c=tuple(np.array([1300, 1080, 780.]) * k), soft=.9)]
        q.gl.append(SS.halos(off, .55, .8, 400.))
        return q.out(dict(expo=1.5, con=.16, shad=(0, .001, .004), white=.35 * float(1 - ss(t, 73.2, 73.6))), L=(-.5, -.35, .8))
    return f


def w_people():
    """На проспекте загорается свет. Искажённые падают на колени и приходят в себя."""
    SS.E.need("city")
    from scenes_still import CITY
    a, b = 76.0, 80.2
    N = []
    for i, (x, y, k, yw) in enumerate(((-1.5, -21.4, "man1", -8), (.75, -22.6, "man4", 6), (-3.3, -18.6, "man2", 14), (2.7, -19.4, "man7", -12), (-.5, -17.6, "agent3", 2), (4.2, -16.6, "man3", 8), (-4.9, -15.6, "man5", 16), (1.3, -14.6, "cop4", -4), (-2.2, -13.6, "man8", 4))):
        t0 = 76.9 + .13 * i
        y += 9.6
        v = dict(x=x, y=y, yaw=yw, hr=(24, -28, 18, 30, -22, 26, -30, 20, -24)[i], hp=8, cp=10, alp=(4, 22, -6, 12, 30, 2, 10, 24, 0)[i], arp=(16, 2, 26, -4, 8, 20, 4, 0, 22)[i], alb=20, arb=14, foot=0.)
        dn = dict(KNEE, hr=0, cp=26, hp=22, arp=30, alp=30, arb=30, alb=30)
        up = [dict(Rl=(.12, .20, 1.56), Ll=(-.12, .20, 1.56), hp=14, cp=14), dict(hp=-6, hy=30, cp=4, arp=10, alp=10), dict(hp=10, hy=-24, cp=8, Rl=(.10, .20, 1.50))][i % 3]
        K = [(a, v), (t0, dict(hr=v["hr"] * .5, hp=-18, cp=-8)), (t0 + .45, dn, "in"), (t0 + 1.2, dict(cp=20)), (t0 + 2.0, up), (b + .6, dict())]
        N.append((t0, Act("std", K, a, b + .6, skin=lambda t, k=k, t0=t0: k + "_evil" if t < t0 + .08 else k, eyes=lambda t, t0=t0: 3.2 * float(1 - ss(t, t0 - .12, t0 + .06)) + (1. if t > t0 + .06 else 0.), seed=30 + i, name=k)))
    c = Cam((76.4, dict(eye=(1.5, -16.9, 1.42), tgt=(-.5, -9.5, 1.20), fov=46, ap=6, f=(-.6, -12., 1.2))), (79.8, dict(eye=(1.1, -16.2, 1.20), tgt=(-.6, -9.5, 1.10), fov=43)), hand=.6, seed=23)

    def f(t):
        R = 190. * float(ss(t, 76.4, 77.1))
        S = dict(CITY, off=(0., 24., 40 + R, -1), blk=3.4)
        q = Frame(t, S, c.at(t)).add(*[n for _, n in N])
        for i, (t0, n) in enumerate(N):                             # чёрное уходит вверх
            if t0 < t < t0 + 1.8:
                h = (n.sol(t0)[0]["M"][0][A_.HEAD] @ np.array([0, -4.4, 28., 1.]))[:3]
                q.sm.append(fx.puffs(t, t0, h, n=16, r=.10, speed=.5, up=1.3, life=1.7, size=(.05, .30), col=(.010, .010, .012), al=.65, seed=i))
        k = float(ss(t, 76.5, 77.0))
        q.sp = [dict(p=(-4.0, -18.4, 5.2), d=(.35, .80, -.50), a=80, r=26, c=tuple(np.array([105, 92, 74.]) * (.15 + .85 * k)), soft=.8), dict(p=(0., 11., 8.), d=(0, -1, -.34), a=96, r=34, c=(120, 135, 180), soft=.9)]
        q.gl += [P.rainy(t, q.c["eye"], 1500, k=.7 * float(1 - ss(t, 76.6, 79.6))), SS.halos(S["off"], .10, .9, 90., q.c["eye"])]
        return q.out(dict(expo=1.3, con=.2, shad=(0, .001, .004)), L=(-.5, -.35, .8))
    return f


# -------------------------------------------------------------------- рассвет
DAWN = dict(RF_ := dict(SS.ROOM, name="roof"), sky="dawn", emk=.7, blk=.7, off=(0, 0, .1, 1), sun=(3.9, 2.6, 1.5), skyc=(.36, .38, .48), gnd=(.12, .11, .10), fogc=(.52, .42, .39), haze=.004, fog=.0032, svol=1., ssr=1.0, skyg=1.05)
LD = (.86, .34, .36)
HLM = dict(master=81.7, cook=82.3, teach=82.8)
cue(80.0, "ветер", .5, d=10.), cue(80.6, "капля", .5), cue(82.0, "капля", .4)
for _t in HLM.values():
    cue(_t, "доспех", .5)
cue(87.0, "доспех", .7)


def helm_off(m, base, t0, a, b, low=True, **k):
    """Крестоносец снимает шлем: руки к шлему, вверх, вперёд, вниз. → функция t → (записи, предметы)."""
    up = dict(free=True, freeL=True)
    K = [(a, dict(base, **up, arp=6, alp=6, aro=6, alo=6, arb=12, alb=12)), (t0 - .55, dict()), (t0, dict(Rl=(.30, .06, 1.60), Ll=(-.30, .06, 1.60))), (t0 + .42, dict(Rl=(.30, .16, 1.88), Ll=(-.30, .16, 1.88), hp=8), "in"), (t0 + .80, dict(Rl=(.29, .48, 1.64), Ll=(-.29, .48, 1.64), hp=4), "lin"), (t0 + 1.35, dict(Rl=(.29, .36, 1.00), Ll=(-.29, .36, 1.00), hp=12)), (b, dict(hp=16 if low else 4))]
    H, N = Act(m, K, a, b, **k), Act(m + "_face", K, a, b, **k)

    def mid(t):
        so = N.sol(t)[0]
        r, l = P.fistm(so, "R")[:3, 3], P.fistm(so, "L")[:3, 3]
        return (r + l) / 2
    h0 = np.array(H.sol(t0)[0]["M"][0][A_.HEAD], float)
    m0 = mid(t0)

    def at(t):
        if t < t0:
            return H.at(t)
        C, W = N.at(t)
        B, _ = H.at(t, clash=False)
        M = np.zeros_like(np.array(B[0]["M"], float))
        an = np.radians(34 * float(ss(t, t0 + .2, t0 + .8)) - 20 * float(ss(t, t0 + .9, t0 + 1.35)))
        f = np.array([np.sin(np.radians(base["yaw"])), -np.cos(np.radians(base["yaw"])), 0])
        w = np.cross((0, 0, 1.), f)
        X = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
        T = np.eye(4)
        T[:3, :3] = np.eye(3) + np.sin(an) * X + (1 - np.cos(an)) * X @ X
        T[:3, 3] = mid(t) - T[:3, :3] @ m0
        M[A_.HEAD] = T @ h0
        return C + [dict(B[0], M=M, ew=0.) if "ew" in B[0] else dict(B[0], M=M)], W
    return at, N


def drip(t, n=60, seed=4):
    """Последние капли падают с антенны и труб."""
    g = np.random.default_rng(seed)
    x, y = g.uniform(-6, 6, n), g.uniform(-4, 8, n)
    u = (t * g.uniform(.5, .9, n) + g.random(n)) % 1.
    z = 3.2 - 4.9 * (u * 1.1) ** 2
    m = z > 0
    k = int(m.sum())
    return np.hstack([np.stack([x[m], y[m], z[m]], 1), np.full((k, 1), .005), np.zeros((k, 2)), np.full((k, 1), .03), np.zeros((k, 1)), np.tile([.6, .52, .44], (k, 1)), np.zeros((k, 1))])


def lap(a, b):
    """1DEX1 на коленях держит Джони."""
    J = Act("std", [(a, dict(SITD, x=.33, y=-.48, yaw=0, cp=-10, hp=20, hr=24, hy=8, lrp=80, llp=78, lrb=6, llb=10, arp=8, aro=14, arb=16, alp=4, alo=20, alb=12)), (b, dict())], a, b, skin="jony_blink", vest=True, blink=False, eyes=0., idle=0., seed=2, name="jony", left=lambda t, so: [neck(so, 0.)])
    A = Act("std", [(a, dict(KNEE, x=-.17, y=.0, yaw=0, cp=14, hp=12, hr=-6, hy=-6, R=(-.29, -.50, .70), L=(.38, -.14, .84))), (84., dict(hp=16)), (b, dict(hp=8))], a, b, skin="dex", vest=True, seed=1, breath=(.35, 1.4), idle=.6)
    return A, J


def x_dawn():
    """Дождь кончился, рассвет. 1DEX1 держит Джони. Крестоносцы снимают шлемы."""
    SS.E.need("air")
    a, b = 79.4, 86.6
    A, J = lap(a, b)
    G = [helm_off(m, dict(x=x, y=y, yaw=yw, hp=12), HLM[m], a, b, seed=i)[0] for i, (m, x, y, yw) in enumerate((("master", -1.75, 1.35, 52), ("cook", 1.85, 1.65, -48), ("teach", 2.75, .75, -66)))]
    Mu = Act("mute", [(a, dict(x=-2.75, y=.55, yaw=70, hp=14, arp=6, alp=6, aro=6, alo=6, arb=12, alb=12)), (b, dict())], a, b, eyes=2., seed=5)
    c = Cam((80.2, dict(eye=(.45, -4.6, 1.30), tgt=(.05, .3, 1.02), fov=44, ap=4, f=(.05, -.1, 1.))), (85.8, dict(eye=(.28, -3.3, 1.16), tgt=(.05, .3, 1.02), fov=42)), hand=.35, seed=24)

    def f(t):
        q = Frame(t, DAWN, c.at(t)).add(A, J, Mu)
        for g in G:
            C, W = g(t)
            q.C += C
            q.W += W
        q.gl += [drip(t), fx.motes(t, q.c["eye"], (0, 1, 0), col=(1., .8, .5), k=.6)]
        q.L += [((.2, -1.8, 1.7), 3.6, (1.3, 1.15, 1.0), .5)]
        q.sp = [P.spot((-2.6, -4.6, 3.4), (0, .4, 1.0), 64, 13, (26, 22, 18.5))]
        return q.out(dict(expo=1.15, con=.12, shad=(.001, .001, .002), black=float(1 - ss(t, 80.2, 80.7))), L=LD)
    return f


def y_face():
    """Молчун снимает шлем последним. Мы впервые видим его лицо."""
    a, b = 86., 90.6
    g, N = helm_off("mute", dict(x=-2.75, y=.55, yaw=70, hp=6), 87.15, a, b, low=False, seed=5)
    h = np.array([-2.75, .55, 1.62])
    f_ = np.array([np.sin(np.radians(70)), -np.cos(np.radians(70)), 0.])
    s = np.array([-f_[1], f_[0], 0.])
    c = Cam((86.2, dict(eye=tuple(h + f_ * 1.55 - s * .42 + (0, 0, -.12)), tgt=tuple(h + (0, 0, -.02)), fov=38, ap=8, f=tuple(h + f_ * .2))), (89.8, dict(eye=tuple(h + f_ * 1.25 - s * .34 + (0, 0, -.06)), tgt=tuple(h + (0, 0, -.03)), fov=36)), hand=.35, seed=25)

    def f(t):
        q = Frame(t, DAWN, c.at(t))
        C, W = g(t)
        q.C += C
        q.W += W
        q.gl += [drip(t, seed=6), fx.motes(t, q.c["eye"], -f_, col=(1., .8, .5), k=.6)]
        q.L += [(tuple(h + f_ * 1.0 + s * .5 + (0, 0, .2)), 2.2, (.85, .74, .62), .5)]
        q.sp = [P.spot(tuple(h + f_ * 2.4 - s * 1.6 + (0, 0, 1.4)), tuple(h), 40, 8, (7.5, 6.4, 5.4))]
        return q.out(dict(expo=1.0, con=.12, shad=(.001, .001, .002), black=float(ss(t, 89.3, 89.95))), L=LD)
    return f


SHOTS = [("s8_10", 34.2, 40.0, j_duel), ("s8_11", 40.0, 42.8, k_call), ("s8_12", 42.8, 43.9, l_edge), ("s8_13", 43.9, 48.8, m_pov), ("s8_14", 48.8, 51.2, n_eye), ("s8_15", 51.2, 55.1, o_bump), ("s8_16", 55.1, 58.5, p_mine), ("s8_17", 58.5, 60.6, q_last), ("s8_18", 60.6, 67.2, r_cross),
         ("s8_19", 67.2, 69.4, s_flash), ("s8_20", 69.4, 71.4, t_ash), ("s8_21", 71.4, 73.2, u_all), ("s8_22", 73.2, 76.4, v_wave), ("s8_23", 76.4, 80.2, w_people), ("s8_24", 80.2, 86.2, x_dawn), ("s8_25", 86.2, 90.0, y_face)]
