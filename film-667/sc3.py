"""Сцена 3 «Город гаснет»: волна темноты, проспект, новости."""
import numpy as np
import blood
import figure as F
import fx
import models
import play as P
import scenes_still as SS
import titles
from play import Act, Cam, Dem, Frame, cue, flick, fog, say, spot, ss, steps, wob
from scenes_still import CITY, MOON, TWO
import assets as A_

P.scene("3")
T15 = say(15, 6.9)
T16 = say(16, 8.75, "radio")
T17 = say(17, 17.0)
cue(0., "дождь", .6, d=16.4), cue(.2, "город гаснет", 1., d=3.2), cue(3.4, "сирена", .5, d=8.4), cue(6.3, "искажённые идут", .8), cue(8.6, "рация", .6), cue(11.7, "свет погас", 1.)
FIRE0 = 10.3
r_ = np.random.default_rng(15)
LINE = [("cop4", -.95, -18.6), ("cop8", .85, -19.0), ("cop2", 2.98, -18.9), ("cop9", -4.3, -19.0), ("cop10", -2.65, -18.9), ("cop12", 4.7, -19.4)]
BACKL = dict(p=(0., 15., 7.5), d=(0, -1, -.30), a=100, r=40, c=(150, 170, 240), soft=.9)      # холодный свет из-за спин идущих
COPS = [("cop4", .55, -23.0, 176), ("cop8", -1.05, -20.6, 184), ("cop11", 3.95, -26.0, 172), ("cop5", -4.9, -24.7, 178), ("cop9", -3.1, -25.0, 188), ("cop10", 4.6, -20.6, 184), ("cop12", 2.6, -22.4, 180)]
BANG = {k: list(np.cumsum(np.r_[FIRE0 + r_.uniform(0, .07), r_.uniform(.17, .30, 11)])) for k, *_ in LINE}
for _k, _x, *_ in LINE:
    for _t in BANG[_k]:
        if _t < 13.2:
            cue(_t, "пистолет", .5, pan=_x / 6)
ROOK = [13.4, 13.72, 14.02, 14.62, 14.9, 15.16]
for _t in ROOK:
    cue(_t, "пистолет", .8, pan=-.2)
cue(13.1, "шаги Хозяина", .9), cue(14.0, "Шип стрекочет", .7, pan=-.4), cue(15.55, "нет патронов", .7), cue(15.9, "Хозяин рядом", .7)
cue(16.6, "заставка новостей", .5), cue(20.0, "свет погас", .9), cue(21.0, "глаза открылись", .8), cue(22.2, "помехи", .7)
HOLD = dict(hold=((.13, .40, 1.22), (0, 1., .0), (0, 0, -1)))


def a_aerial():
    """Город сверху: окна гаснут квартал за кварталом."""
    SS.E.need("city")
    c = Cam((0., dict(eye=(-62., -138., 84.), tgt=(2., 18., 6.), fov=43)), (3.5, dict(eye=(-54., -124., 80.), tgt=(2., 18., 8.), fov=41)), hand=.12, seed=2)

    def f(t):
        x = 130 + 350 * (t / 3.4) ** 1.05
        off = (-210., 330., x, 2)
        q = Frame(t, dict(CITY, **MOON, off=off, blk=11., emk=1.25, skyc=(.066, .082, .130), fogc=(.040, .042, .062), fog=.0016), c.at(t))
        k = float(1 - ss(x, 352, 372))                              # ФБР гаснет последним
        q.sp = [dict(p=(-34., -6., 26.), d=(.74, .66, -.10), a=80, r=90, c=tuple(np.array([1300, 1080, 780.]) * k), soft=.9), dict(p=(20., -8., 30.), d=(-.42, .90, -.04), a=90, r=90, c=tuple(np.array([1300, 1080, 780.]) * k), soft=.9)]
        q.gl.append(SS.halos(off, .55, .8, 400.))
        return q.out(dict(expo=1.5, con=.16, shad=(0, .001, .004), black=float(1 - ss(t, 0., .35))), L=(-.5, -.35, .8))
    return f


def beacon(t, s=0.):
    b = .5 + .5 * np.sin(2 * np.pi * 1.6 * t + s)
    return b ** 2, (1 - b) ** 2


def b_police():
    """Глазами демонов: тринадцать полицейских держат проспект."""
    SS.E.need("city")
    L_ = [("cop4", -.80, -18.6, 178), ("cop8", .62, -19.0, 182), ("cop2", 2.98, -18.9, 190), ("cop12", 4.9, -24.0, 192), ("cop9", -4.3, -19.0, 170), ("cop10", -2.45, -18.9, 174),
          ("cop3", -4.7, -24.6, 174), ("cop6", -3.2, -25.3, 178), ("cop5", -1.35, -24.4, 180), ("cop7", 2.9, -27.2, 184), ("cop11", .10, -25.6, 184), ("cop13", 1.2, -27.0, 182)]
    A = []
    for i, (k, x, y, yaw) in enumerate(L_):
        b = dict(TWO, x=x, y=y, yaw=yaw, sf=(.0, .4, .25)[i % 3], cp=(0, 4, 2)[i % 3], hp=(-6, -3, -8)[i % 3], hr=(0, 5, -4)[i % 3], foot=1.)
        a = r_.uniform(-14, 14, 3)
        up = ((.13, .40, 1.22), (0, 1., .05), (0, 0, -1))
        A.append(Act("std", [(3.2, dict(b, hy=a[0], hold=((.15, .38, 1.10), (0, 1., -.22), (0, -.2, -1)) if i % 2 else up)), (4.2 + .1 * (i % 5), dict(hy=a[1], hold=up)), (5.2, dict(hy=a[2], y=y - (.45 if i in (0, 5, 8) else 0.))), (6.4, dict(hy=0))], 3.2, 6.4, w="pistol", skin=k, seed=i, shiver=.5))
    A.append(Act("std", [(3.2, dict(x=1.98, y=-18.4, yaw=192, hy=14, hp=-6, alp=20, alo=10, alb=30, foot=1., hold=((.36, .40, .92), (-.16, .1, .98), (0, 1, 0)))), (4.4, dict(hy=-10, alp=62)), (5.0, dict(hold=((.34, .40, 1.06), (-.16, -.10, .98), (0, 1, 0)))), (6.4, dict(hy=-14))], 3.2, 6.4, w="radio", skin="cop", seed=20))
    D = Dem(0, [(3.2, dict(x=4.0, y=-12.4, yaw=176, armR=(-10, 26, 0), armL=(-14, -30, 0))), (6.4, dict(x=3.6, y=-15.2, yaw=178, armR=(-30, 26, 0), armL=(-34, -30, 0)))])
    c = Cam((3.3, dict(eye=(.62, -6.9, 2.62), tgt=(.35, -20., 1.45), fov=40, ap=9, f=(.35, -18.8, 1.4))), (6.3, dict(eye=(.40, -8.9, 2.50), tgt=(.35, -20., 1.42), fov=38)), hand=1.4, seed=5)

    def f(t):
        S = dict(CITY, off=(0., 40., 50. + 1.2 * (t - 3.4), 1), blk=3.4)
        q = Frame(t, S, c.at(t)).add(D, *A)
        q.sp = [dict(p=(-2.6, -10.6, 5.2), d=(.26, -.90, -.44), a=74, r=26, c=(330, 318, 296), soft=.8), dict(p=(3., -34., 6.), d=(-.2, .95, -.30), a=80, r=34, c=(170, 140, 108), soft=.8)]
        a, b = beacon(t)
        q.L = [((-3.0, -21.8, 2.6), 7., (4.6 * a, .28 * a, .2 * a), .3), ((2.1, -24.2, 2.6), 7., (.55 * b, .8 * b, 5.4 * b), .3), ((4.3, -30.9, 2.6), 6., (3.6 * b, .28 * b, .2 * b), .3), ((2.0, -12.0, 3.2), 5.5, (5.5, 6.0, 7.6), .5)]
        q.gl += [P.rainy(t, q.c["eye"], 2200, k=.7), SS.halos(S["off"], .10, .9, 90., q.c["eye"])]
        q.sm.append(fog(30, (-8, -18, .1), (8, -11, .8), (1.0, 2.4), (.05, .05, .06), .20, 6))
        return q.out(dict(expo=1.25, con=.2, shad=(0, .001, .004)), L=(-.5, -.35, .8))
    return f


def c_street():
    """«Центр, ответьте!» — «Выключите свет». Залп, и фонари гаснут."""
    SS.E.need("city")
    O = Act("std", [(6.0, dict(x=-1.05, y=-28.6, yaw=2, hy=-10, hp=-4, hr=-4, cp=4, alp=14, alo=16, alb=34, foot=1., hold=((.36, .42, 1.00), (-.16, -.10, .98), (0, 1, 0)))), (6.8, dict(hy=-22)), (8.4, dict(hy=-18, hp=2)), (8.8, dict(hp=10, hy=-6, hr=6)), (9.9, dict(hp=8)),
                    (10.4, dict(hp=-6, hy=-24, yaw=-4, x=-1.10, y=-28.4)), (12.2, dict(hy=-30, hp=-8))], 6., 12.2, w="radio", skin="cop", seed=3, talk=[(6.9, T15)])
    A = [O]
    for i, (k, x, y, yaw) in enumerate(COPS):
        n = r_.uniform(-12, 12, 2)
        A.append(Act("std", [(6., dict(TWO, x=x, y=y, yaw=yaw, sf=.4, foot=1., hy=n[0], **HOLD)), (7.6, dict(hy=n[1])), (9.6, dict(hy=0, hp=-4)), (10.2, dict(cp=5)), (12.2, dict(y=y - (.5 if i % 2 else .0)))], 6., 12.2, w="pistol", skin=k, seed=i, shiver=.4))
    for i, (x, y, k) in enumerate(((-1.9, -3.4, "man1"), (.6, -4.6, "man4"), (-3.4, 1.2, "man2"), (3.0, -1.0, "man7"), (-.7, 1.8, "agent3"), (-5.2, 3.6, "man5"), (1.6, 4.4, "man3"), (4.9, 1.6, "agent2"), (-4.6, -1.6, "man8"))):
        yw = (-9, 6, 14, -12, 2, 20, -6, 4, -8)[i]
        b = dict(x=x, y=y, yaw=yw, hr=(24, -28, 18, 30, -22, 26, -30, 20, -24)[i], hp=8, cp=10, alp=(4, 22, -6, 12, 30, 2, 10, 24, 0)[i], arp=(16, 2, 26, -4, 8, 20, 4, 0, 22)[i], alb=20, arb=14, foot=1.)
        v = .95 + .25 * (i % 3)
        A.append(Act("std", [(6., b), (8., dict(y=y - 2 * v, hr=b["hr"] * .4)), (10., dict(y=y - 4 * v, hr=b["hr"])), (12.2, dict(y=y - 6.6 * v))], 6., 12.2, skin=k + "_evil", eyes=3., blink=False, seed=30 + i, name="искажённый", shiver=.6))
    D = [Dem(k, [(6., dict(x=x, y=y, yaw=yaw)), (12.2, dict(x=x * .85, y=y - 5.2))], eyes=7.) for k, x, y, yaw in ((1, -4.6, 8.6, 6), (0, -2.0, 7.6, 3), (3, .9, 8.8, 0), (2, 3.6, 7.4, -6))]
    c = Cam((6.1, dict(eye=(-3.1, -34.6, 2.15), tgt=(.9, -22., 1.75), fov=44, ap=10, f=(-1, -28.6, 1.6))), (9.0, dict(eye=(-2.6, -32.6, 2.0), tgt=(.3, -22., 1.75), fov=40)), hand=1.3, seed=7)

    def f(t):
        R = 66 + 1.5 * (t - 6.2)
        S = dict(CITY, off=(0., 60., R, 1))
        q = Frame(t, S, c.at(t)).add(*A, *D)
        a, b = beacon(t)
        k = 1.
        q.L = [((1.2, -25.2, 2.5), 7., (.5 * b, .7 * b, 4.6 * b), .3), ((2.9, -24.0, 2.5), 6., (3.2 * a, .22 * a, .18 * a), .3), ((-1.6, -30.6, 2.9), 8., (1.5 * k, 1.35 * k, 1.1 * k), .5)]
        q.sp = [dict(p=(-4.6, -33.2, 3.6), d=(3.5, 4.6, -2.3), a=30, r=14, c=(34 * k, 28 * k, 20 * k), soft=.9), BACKL]
        q.gl += [P.rainy(t, q.c["eye"], 2200, k=.8), SS.halos(S["off"], .10, .9, 90., q.c["eye"])]
        q.sm.append(fog(30, (-8, -20, .1), (8, 4, .7), (1.0, 2.4), (.03, .035, .05), .20, 6))
        return q.out(dict(expo=1.15, con=.2, shad=(0, .001, .004)), L=(-.5, -.35, .8))
    return f


def c2_volley():
    """Из-за спин первой линии: искажённые выходят из темноты, за ними четверо. Залп — и темнота."""
    SS.E.need("city")
    A = []
    for i, (k, x, y) in enumerate(LINE):
        A.append(Act("std", [(8.6, dict(TWO, x=x, y=y, yaw=180 - x * 2.4, sf=.4, foot=1., hy=(8, -6, 4)[i % 3], **HOLD)), (9.6, dict(hy=0, hp=-4)), (10.2, dict(cp=5)), (12.2, dict(y=y - (.4 if i % 2 else .0)))], 8.6, 12.2, w="pistol", skin=k, seed=i, kick=BANG[k], shiver=.4))
    n = len(A)
    for i, (x, y, k) in enumerate(((-1.9, -7.4, "man1"), (.5, -8.6, "man4"), (-3.6, -4.2, "man2"), (3.0, -5.0, "man7"), (-.7, -3.2, "agent3"), (-5.2, -2.4, "man5"), (1.7, -1.6, "man3"), (4.9, -3.4, "agent2"), (-2.6, -.6, "man8"), (3.4, .6, "man6"), (.3, 1.2, "agent4"))):
        yw = (-9, 6, 14, -12, 2, 20, -6, 4, -8, 10, 0)[i]
        b = dict(x=x, y=y, yaw=yw, hr=(24, -28, 18, 30, -22, 26, -30, 20, -24, 26, -18)[i], hp=8, cp=10, alp=(4, 22, -6, 12, 30, 2, 10, 24, 0, 14, 8)[i], arp=(16, 2, 26, -4, 8, 20, 4, 0, 22, 10, 26)[i], alb=20, arb=14, foot=1.)
        v = 1.0 + .25 * (i % 3)
        A.append(Act("std", [(8.6, b), (10., dict(y=y - 1.4 * v, hr=b["hr"] * .4)), (11., dict(y=y - 2.6 * v, hr=b["hr"])), (12.2, dict(y=y - 4.4 * v))], 8.6, 12.2, skin=k + "_evil", eyes=4., blink=False, seed=30 + i, name="искажённый", shiver=.6))
    D = [Dem(k, [(8.6, dict(x=x, y=y, yaw=yaw)), (12.2, dict(x=x * .85, y=y - 4.2))], eyes=7.) for k, x, y, yaw in ((1, -4.2, 3.6, 6), (0, -1.5, 2.6, 3), (3, 1.4, 3.8, 0), (2, 4.2, 2.8, -6))]
    hit = [(t, A[n + (i * 5) % 11], i) for i, t in enumerate(sorted(t for v in BANG.values() for t in v)[::2])]
    c = Cam((8.6, dict(eye=(-.15, -21.3, 1.86), tgt=(.1, -6., 1.62), fov=52, ap=9, f=(0, -12., 1.5))), (12.1, dict(eye=(-.10, -20.5, 1.80), tgt=(.1, -6., 1.72), fov=48)), hand=1.3, seed=8, shake=[(FIRE0 + .16 * i, .25, 12) for i in range(12)])

    def f(t):
        S = dict(CITY, off=(0., 60., 69.5 + 1.2 * (t - 8.7) + 50 * float(ss(t, 11.2, 12.0)) ** 1.6, 1))
        q = Frame(t, S, c.at(t)).add(*A, *D)
        a, b = beacon(t)
        k = float(1 - .6 * ss(t, 11.6, 11.95))
        for o, (m, *_) in zip(A[:n], LINE):
            q.fire(o, BANG[m], k=1.8, L=12.)
        q.L = q.L[:10] + [((-2.6, -20.8, 2.6), 7., (4.4 * a, .28 * a, .2 * a), .3), ((2.6, -21.2, 2.6), 7., (.5 * b, .7 * b, 5. * b), .3), ((0, -8., 3.4), 7., (.55 * k, .65 * k, .95 * k), .5)]
        for h, o, i in hit:
            if 0 <= t - h < .9:
                so, _ = o.sol(h)
                q.sm.append(fx.puffs(t, h + .04, (so["M"][0][0] @ np.array([0, -2.4, 19., 1.]))[:3], n=6, r=.05, speed=.9, up=.2, life=.7, size=(.04, .22), col=(.006, .006, .007), al=.6, seed=i))
        q.sp = [dict(BACKL, c=tuple(np.array(BACKL["c"]) * k)), dict(p=(-1.6, -23.6, 3.4), d=(.12, 1., -.20), a=60, r=22, c=(26 * k, 25 * k, 23 * k), soft=.9)]
        q.gl += [P.rainy(t, q.c["eye"], 2200, k=.8), SS.halos(S["off"], .10, .9, 90., q.c["eye"])]
        q.sm.append(fog(40, (-8, -12, .1), (8, 4, 1.1), (1.0, 2.6), (.05, .055, .075), .22, 6))
        return q.out(dict(expo=1.3, con=.2, shad=(0, .001, .004)), L=(-.5, -.35, .8))
    return f


def d_fallen():
    """Проспект через минуту: лежат, один ещё стреляет, Хозяин идёт на него."""
    SS.E.need("city")
    AR, G, W, B = A_.ARM_R, [], [], []
    a = SS.dead("cop10_blood", 1.75, -18.6, 250, arp=10, aro=30, alp=30, alo=44, alb=30, lrp=8, llp=-6, hy=30)
    z = np.array([.42, .90, .05]) / np.linalg.norm([.42, .90, .05])
    y = np.cross(z, (0, 0, 1.))
    y /= np.linalg.norm(y)
    p, c_ = blood.sever(a, AR, np.array([-.62, -16.95, 2.1 * F.PX]), np.stack([np.cross(y, z), y, z], 1), bend=.35)
    G += [*a, *p]
    B += c_
    for k, x, y_, w, dn, d in (("cop2_blood", -2.15, -18.4, 205, True, dict(arp=150, aro=20, alp=20, alo=40, hy=50)), ("cop7_blood", 3.3, -20.6, -30, False, dict(arp=20, aro=60, alp=120, alo=30, hy=-40)), ("cop5_blood", .75, -21.6, 150, True, dict(arp=60, aro=30, alp=100, alo=30, hy=-60)),
                               ("cop9_blood", -4.2, -20.8, 80, False, dict(arp=70, aro=40, alp=20, alo=50, hy=30)), ("cop12_blood", 4.6, -17.6, 20, True, dict(arp=30, aro=40, alp=130, alo=20, hy=40))):
        G += SS.dead(k, x, y_, w, dn, **d)
    w = np.eye(4)
    w[:3, :3] = models.rot("z", 40) @ np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]]).T
    w[:3, 3] = (.22, -16.9, .045)
    W.append(("pistol", w))
    b = lambda *q, **k: B.extend(blood.pool(*q, **k))               # noqa: E731
    b(1.35, -18.2, .60, seed=1), b(-.40, -16.55, .30, seed=2), b(-2.1, -18.0, .50, seed=3), b(3.2, -20.4, .45, seed=4), b(.8, -21.4, .45, seed=5), b(-4.1, -20.5, .45, seed=8), b(4.5, -17.4, .4, seed=9)
    b(.45, -17.4, .22, seed=6, stretch=(3.0, .5), ang=-43)
    B += blood.spray((1.3, -18.4, .5), (-3.0, 2.6, 1.6), 420, spread=.6, t=2., dt=.2, seed=7, size=(.007, .018))
    B += blood.spray((-2.1, -18.6, .7), (1.5, 1.8, 1.4), 300, spread=.8, t=2., dt=.2, seed=8, size=(.007, .018))
    K = Act("std", [(11.8, dict(TWO, x=-1.0, y=-20.3, yaw=-34, sf=.35, cp=4, hp=-10, hy=10, foot=1., hold=((.13, .40, 1.24), (0, .98, .16), (0, 0, -1)))), (13.3, dict(x=-.95, y=-19.7)), (14.15, dict(hy=0)), (14.5, dict(yaw=20, hy=6, x=-.85, y=-19.4, hp=-14, hold=((.13, .40, 1.26), (0, .96, .26), (0, 0, -1)))),
                    (15.4, dict(y=-18.9, x=-.80)), (15.9, dict(y=-18.4, cp=-2, hp=-20))], 11.8, 15.9, w="pistol", skin="cop3_blood", seed=3, kick=ROOK, shiver=1.)
    D0 = Dem(0, [(11.8, dict(x=.55, y=-27.6, yaw=184, armR=(-20, 30, 0), foreR=(-30, 0, 0), armL=(-16, -34, 0), foreL=(-30, 0, 0))), (14.6, dict(x=.30, y=-23.2, armR=(-40, 30, 0))), (16., dict(x=.05, y=-21.4, armR=(-86, 14, 0), foreR=(-20, 0, 0), chest=(16, 0, 0)))], eyes=7.)
    D2 = Dem(2, [(11.8, dict(x=-2.75, y=-22.4, z=1.92, yaw=196)), (14., dict(yaw=184, head=(-26, 0, 14))), (16., dict(yaw=172, head=(-20, 0, -8)))], walk=False, eyes=7.)
    Z = P.Shells([(t, K.muz(t)[0] - K.muz(t)[1] * .28, P.shell_side(K, t)) for t in ROOK], seed=2)
    c = Cam((12.1, dict(eye=(-.10, -14.2, .62), tgt=(-.05, -20.6, 1.10), fov=48, ap=12, f=(-.4, -17., .3))), (13.6, dict(eye=(-.10, -14.4, .80), tgt=(-.05, -20.6, 1.30), f=(-.9, -19.6, 1.3))), (15.9, dict(eye=(-.05, -14.9, .95), tgt=(-.10, -20.6, 1.45), fov=46)), hand=1.2, seed=9, shake=[(t, .2, 14) for t in ROOK] + [(13.1, .35, 8), (13.95, .4, 8), (14.8, .45, 8), (15.6, .5, 8)])

    def f(t):
        S = dict(CITY, off=(0., 40., 52., 1), blk=3.2)
        q = Frame(t, S, c.at(t))
        q.C += G
        q.W += W
        q.add(K, D0, D2)
        a, b_ = beacon(t)
        q.L = [((-3.0, -21.8, 2.6), 7., (4.4 * a, .28 * a, .2 * a), .3), ((2.1, -24.2, 2.6), 7., (.55 * b_, .8 * b_, 5.2 * b_), .3)]
        q.fire(K, ROOK, k=1.6, L=9.)
        for i, h in enumerate(ROOK):                                # попадания: тёмный пепел, без толку
            T_ = D2 if i < 3 else D0
            q.sm.append(fx.puffs(t, h + .05, T_.bone(h, "chest", (2 - i, -4, 26)), n=9, r=.05, speed=1.1, up=.2, life=.7, size=(.05, .3), col=(.006, .006, .007), al=.6, seed=i))
        q.sp = [dict(p=(-2.0, -13.0, 4.4), d=(.24, -.90, -.62), a=74, r=22, c=(110, 106, 100), soft=.8), dict(p=(2., -36., 6.), d=(-.15, .95, -.28), a=80, r=34, c=(150, 126, 98), soft=.8)]
        q.db = B + Z.at(t)[1]
        q.gl += [P.rainy(t, q.c["eye"], 2200, k=.7), SS.halos(S["off"], .10, .9, 90., q.c["eye"])]
        q.sm.append(fog(30, (-8, -28, .1), (8, -20, .8), (1.0, 2.4), (.05, .05, .06), .22, 6))
        return q.out(dict(expo=1.25, con=.2, shad=(0, .001, .004), black=float(1 - ss(t, 12.0, 12.12))), L=(-.5, -.35, .8))
    return f


def e_news():
    """Телевизор: «Оставайтесь дома и не выключайте св…»"""
    SS.E.need("air")
    off = 20.0
    N = Act("std", [(16., dict(x=0., y=-.28, yaw=0, dip=.18, z=.30, foot=0., lrp=30, llp=30, lrb=50, llb=50, hp=0, R=(-.24, -.74, 1.16), L=(.24, -.74, 1.16))), (17.6, dict(R=(-.30, -.78, 1.26), hy=4)), (18.4, dict(R=(-.24, -.74, 1.16), hy=-3)), (19.3, dict(L=(.32, -.76, 1.24))), (20.0, dict(L=(.24, -.74, 1.16), hy=0)), (20.5, dict(hy=-26, hp=-6), "out"), (21.2, dict(hy=24, hp=-10)), (22.6, dict(hy=40, hp=-16))], 16., 22.6, skin="anchor", seed=6, talk=[(17., T17 - .1)])
    D = [Dem(k, [(20., dict(x=x, y=y, yaw=w, **a)), (22.6, dict(x=x * .92, y=y - .35, **a))], walk=False, lid=lambda t, o=o: 2 if t < o else 1 if t < o + .08 else 0, eyes=lambda t, o=o: 7. * float(ss(t, o, o + .1))) for k, x, y, w, o, a in
         ((0, -1.35, 1.5, 14, 20.75, {}), (1, 1.55, 1.6, -14, 21.0, {}), (2, -3.0, 1.9, 24, 21.2, {}), (3, 3.1, 1.9, -24, 21.4, {}))]
    c = Cam((16., dict(eye=(0, -4.6, 1.95), tgt=(0, 0, 1.98), fov=44, ap=3)), (22.6, dict(eye=(0, -4.3, 1.95), tgt=(0, 0, 2.02), fov=44)), hand=0., seed=1)

    def f(t):
        k = 1. if t < off else float(flick(t, [(off, off + .35)], 0.))
        q = Frame(t, dict(SS.ROOM, name="air", emk=k, blk=k, haze=.0, ssr=.6, skyc=tuple(np.array([.05, .055, .07]) * (.25 + .75 * k)), gnd=tuple(np.array([.03, .03, .035]) * (.25 + .75 * k))), c.at(t)).add(N)
        if t > off + .4:
            q.add(*D)
        q.sp = [spot((-2.2, -4.2, 4.2), (0, -.2, 1.4), 46, 9, np.array([22, 21, 20]) * k), spot((2.6, 1.8, 4.6), (0, 0, 1.4), 60, 8, np.array([9, 13, 26]) * k)]
        q.L = [((0, -2.6, 1.6), 3.6, tuple(np.array([.9, .85, .85]) * k + np.array([.10, .12, .18])), .5)]
        return q.out(dict(expo=1.15, con=.18, sat=1.1))
    f.over = lambda t, im: titles.onair(im, t, 16., 22.15)
    return f


SHOTS = [("s3_01", 0., 3.4, a_aerial), ("s3_02", 3.4, 6.2, b_police), ("s3_03", 6.2, 8.7, c_street), ("s3_03b", 8.7, 12.0, c2_volley), ("s3_04", 12.0, 16.4, d_fallen), ("s3_05", 16.4, 22.4, e_news)]
END = 22.4
