"""Сцена 2 «Двое»: машина под дождём, квартира, ванная, Хозяин забирает Джони."""
import numpy as np
import blood
import figure as F
import fx
import play as P
import scenes_places as SP
import scenes_still as SS
import sc1
from play import Act, Cam, Dem, Frame, Held, cue, fistm, flick, fog, infist, kf, mat4, mouth, say, spot, ss, steps, torch, wob
from scenes_still import CITY, NIGHT, TWO

P.scene("2")
T7 = say(7, 4.55)
T8 = say(8, 6.75)
T9 = say(9, 18.0)
T10 = say(10, 20.6)
T11 = say(11, 22.5)
T12 = say(12, 47.1, "whisper")
T13 = say(13, 53.6, "demon")
T14 = say(14, 72.3, "demon")
SHOTS_T = [56.0 + .20 * i for i in range(12)]
cue(0., "дождь", .55, d=13.4), cue(4.2, "сломал печенье", .9), cue(12.42, "стукнулись кулаками", 1.), cue(1.2, "гром далеко", .5)
cue(13.4, "квартира гул", .4, d=62), steps(13.6, 17.2, 8, "шаг", .35)
for _i in range(9):
    cue(14.3 + 1.25 * _i, "игла щёлк", .5, pan=-.4)
steps(23.0, 24.0, 3, "шаг", .3), steps(25.6, 28.4, 6, "шаг", .35), cue(31.9, "сердце", .3), steps(37.4, 39.6, 5, "шаг", .3), cue(39.3, "капля", .6), cue(40.6, "капля", .5), cue(42.4, "капля", .5)
cue(44.9, "глаза открылись", .8), cue(47.5, "Хозяин хватает", .9), steps(47.8, 50.1, 9, "бег", .6), cue(48.3, "сердце", .5), cue(51.2, "Джони белеет", .7)
for _t in SHOTS_T:
    cue(_t, "пистолет", .8, pan=.1)
cue(56.5, "кафель сыплется", .7), cue(57.6, "кафель сыплется", .7), cue(58.55, "нет патронов", .8)
for _t in (59.9, 60.4, 60.9):
    cue(_t, "глаза открылись", .7)
steps(61.6, 63.4, 6, "шаг", .45), cue(61.8, "шаги Хозяина", .8), cue(63.75, "упал на пол", .7), cue(67.65, "крестик жжёт", 1.), cue(67.75, "Хозяин кричит", .8), cue(68.4, "шаги Хозяина", .6)
cue(71.9, "свет погас", .7), cue(76.2, "свет загорелся", .8), cue(79.6, "поднял печенье", .6), cue(81.0, "кулак сжал", .6)

DARK = dict(NIGHT, emk=0., blk=0., haze=.022, svol=1.2, skyc=(.085, .098, .140), gnd=(.040, .040, .046))
MOON2 = spot((2.2, -12., 5.), (.4, -1.2, 1.64), 40, 24, (60, 80, 126), .5)
CUT = dict(expo=1.45, con=.2, shad=(0, .001, .003))

# ---------------------------------------------------------------- машина
cx, cy = -4.55, -13.5


def w(x, y, z):
    return np.array([cx - x, cy - y, z])


ST = dict(yaw=180, dip=0., z=-.12, foot=0., lrp=84, lrb=22, llp=84, llb=22, lro=-3, llo=-3)
HIT = w(0., -.36, 1.12)
INCAR = lambda p: (np.abs(cx - p[:, 0]) < 1.08) & (np.abs(cy - p[:, 1]) < 2.45) & (p[:, 2] < 1.98)      # noqa: E731


def driver():
    """1DEX1 за рулём: берёт половинку, ест, стукает кулаком."""
    s0 = dict(ST, x=w(.42, 0, 0)[0], y=w(0, .02, 0)[1])
    k = [(-.5, dict(s0, cy=-8, hy=-14, hp=-4, R=w(.34, -.40, .84), L=w(.62, -.42, 1.02))),
         (3.6, dict(cy=-10, hy=-26, hp=-2)), (4.5, dict(cy=-10, hy=-34, hp=-4)), (5.6, dict(cy=-14, hy=-32, hp=-2)),
         (6.15, dict(R=w(.12, -.40, 1.02), cy=-22, hy=-22, hp=2), "out"), (6.4, dict(R=w(.12, -.40, 1.02))),
         (7.3, dict(R=w(.33, -.36, .98), cy=-12, hy=-30, hp=-2)), (8.6, dict(R=w(.33, -.34, 1.02), hp=4, hy=-14)),
         (9.05, dict(R=w(.36, -.30, 1.22), hp=-2, hy=-20)), (9.5, dict(R=w(.30, -.36, .84), hp=-6, hy=-30)),
         (11.5, dict(L=w(.62, -.42, 1.0), cy=-14, hy=-28)), (12.1, dict(L=HIT + (-.20, 0, 0), cy=-50, hy=16, cp=2, R=w(.40, -.20, .80), hp=-4), "io"), (12.42, dict(L=HIT + (-.075, 0, 0), cy=-56, hy=24), "in"),
         (12.62, dict(L=HIT + (-.12, .02, .01), cy=-54), "out"), (13.6, dict(L=HIT + (-.30, .10, -.16), cy=-34, hy=0))]

    def left(t, so):
        if t < 6.15:
            return []
        if t < 9.05:
            return [infist(so, "R", "halfcookie", (0, .02, .05), (.2, 1, .3), (1, 0, 0))]
        return [mouth(so)] if t < 13.6 else []
    return Act("std", k, 0., 13.6, skin="dex", vest=True, seed=1, talk=[(4.55, T7)], left=left, idle=.6)


def passenger():
    """Джони ломает печенье и протягивает половину."""
    s0 = dict(ST, x=w(-.42, 0, 0)[0], y=w(0, .02, 0)[1])
    k = [(-.5, dict(s0, cy=6, hy=4, hp=8, R=w(-.51, -.40, .98), L=w(-.33, -.40, .98))), (3.7, dict(hp=9)), (4.12, dict(R=w(-.50, -.40, 1.0), L=w(-.34, -.40, 1.0), hp=9)),
         (4.24, dict(R=w(-.62, -.40, .98), L=w(-.22, -.40, .98), hp=4), "in"), (4.6, dict(hy=20, hp=-3)),
         (5.4, dict(L=w(.02, -.40, 1.02), cy=20, hy=26, hp=-4), "out"), (6.2, dict(L=w(.02, -.40, 1.02), cy=20)), (6.7, dict(L=w(-.32, -.38, .88), cy=16, hy=26)),
         (7.6, dict(R=w(-.50, -.44, 1.10), hy=24, hp=-2)), (8.2, dict(R=w(-.56, -.40, .98), hy=28, hp=-2)), (9.2, dict(R=w(-.48, -.46, 1.14), hy=8, hp=-8)), (10.2, dict(R=w(-.56, -.40, .98), hy=26, hp=2)),
         (11.3, dict(R=w(-.52, -.40, 1.02), cy=16, hy=22)), (11.62, dict(R=w(-.40, -.30, 1.22), hp=-2)), (12.12, dict(R=HIT + (.22, 0, 0), cy=48, hy=-16, cp=2, hp=-4, L=w(-.42, -.20, .82))), (12.42, dict(R=HIT + (.075, 0, 0), cy=56, hy=-24), "in"),
         (12.62, dict(R=HIT + (.12, .02, .01), cy=54), "out"), (13.6, dict(R=HIT + (.30, .10, -.16), cy=34, hy=0))]

    def left(t, so):
        o = []
        if t < 4.2:
            a, b = fistm(so, "R")[:3, 3], fistm(so, "L")[:3, 3]
            o.append(("cookie", SP.lay("cookie", (a + b) / 2 + (0, .05, .05), (0, .15, 1), (0, 1, -.15))))
        else:
            if t < 6.2:
                o.append(infist(so, "L", "halfcookie", (0, .02, .05), (.2, 1, .3), (1, 0, 0)))
            o.append(infist(so, "R", "halfcookie", (0, .02, .05), (-.2, 1, .3), (1, 0, 0)) if t < 11.62 else mouth(so, side=-1.))
        return o
    return Act("std", k, 0., 13.6, skin="jony", vest=True, seed=4, talk=[(6.75, T8)], left=left, idle=.6)


def carlight(t):
    L = [(tuple(w(-.45, -1.05, 1.02)), 1.3, (.85, .80, .74), .3), (tuple(w(0, -.20, 1.74)), 1.8, (.9, .72, .50), .3), (tuple(w(0, -1.5, 1.30)), 2.8, (.95, .88, .80), .4)]
    b = .5 + .5 * np.sin(2 * np.pi * 1.1 * t)
    return L + [(tuple(w(2.2, .2, 1.8)), 3., tuple(np.array([.3, .6, 2.2]) * (.35 + b)), .3), (tuple(w(-2.2, .2, 1.8)), 3., tuple(np.array([2.0, .25, .2]) * (1.35 - b)), .3)]


def a_car():
    """Снаружи: дождь, служебная машина у здания."""
    SS.E.need("city")
    A, B = driver(), passenger()
    c = Cam((0., dict(eye=(-8.6, -7.2, 1.15), tgt=(-4.7, -13.2, 1.25), fov=42, ap=4)), (3.2, dict(eye=(-7.4, -7.9, 1.10), tgt=(-4.62, -13.2, 1.28), fov=38)), hand=.5, seed=3)
    H = SS.halos(None, .10, .9, 90., (-8, -7, 1))

    def f(t):
        q = Frame(t, dict(CITY, blk=2.4, haze=.006), c.at(t)).add(A, B)
        q.L = carlight(t) + [((-6.4, -9.2, 2.6), 5., (1.0, .95, .85), .5), ((-4.55, -10.2, .8), 4., (2.6, 2.4, 2.0), .4)]
        q.gl += [P.rainy(t, q.c["eye"], 2600, cut=INCAR), H]
        q.sp = [spot((-2., -7., 6.), (-4.6, -13.5, .8), 60, 16, (34, 32, 30), .9)]
        return q.out(dict(expo=1.35, black=float(1 - ss(t, 0., .5))), L=(-.5, -.35, .8))
    return f


def b_cookie(close=False):
    """Через лобовое стекло: печенье пополам, кулак о кулак."""
    def mk():
        SS.E.need("city")
        A, B = driver(), passenger()
        if close:
            c = Cam((11.9, dict(eye=w(.06, -2.6, 1.62), tgt=w(0, -.1, 1.24), fov=25, ap=9, f=HIT)), (13.5, dict(eye=w(.03, -2.45, 1.60), tgt=w(0, -.1, 1.24), fov=23.5)), hand=.5, seed=7, shake=[(12.42, .12, 9)])
        else:
            c = Cam((3.2, dict(eye=w(.0, -2.75, 1.78), tgt=w(0, .2, 1.30), fov=33, ap=8)), (11.9, dict(eye=w(.0, -2.45, 1.72), tgt=w(0, .2, 1.32), fov=31)), hand=.5, seed=5)
        H = SS.halos(None, .10, .9, 90., w(0, -2.65, 1.78))

        def f(t):
            q = Frame(t, dict(CITY, blk=2.4, haze=.006), c.at(t)).add(A, B)
            q.L = carlight(t)
            q.sp = [dict(p=tuple(w(.3, -3.4, 2.7)), d=(.05, -1, -.42), a=44, r=9, c=(1.5, 1.42, 1.32), soft=.8)]
            q.gl += [P.rainy(t, q.c["eye"], 1600, cut=INCAR), H]
            if 0 <= t - 4.2 < .8:                                   # крошки
                r = np.random.default_rng(3)
                a = t - 4.2
                p = w(-.42, -.46, 1.02) + r.normal(size=(14, 3)) * .03 + r.normal(size=(14, 3)) * .25 * a - np.array([0, 0, 4.9 * a * a])
                q.db += [blood.box(np.array([[.012, 0, 0, x[0]], [0, .012, 0, x[1]], [0, 0, .012, x[2]], [0, 0, 0, 1.]]), SS.E.B("brown_terracotta#d8a868"), 0., .3) for x in p if x[2] > .55]
            return q.out(dict(expo=1.3), L=(-.5, -.35, .8))
        return f
    return mk


# ---------------------------------------------------------------- квартира
CR0 = np.array([2.3, 2.965, 1.55])                                  # крестик на стене


def wall(t, cross=True):
    """Стена вокруг крестика исцарапана, вокруг самого крестика — целая. → (предметы, коробки)"""
    if not hasattr(wall, "B"):
        g = np.random.default_rng(12)
        B, dk = [], SS.E.B("polished_deepslate#4a4038")
        n = 0
        while n < 34:
            c = np.array([g.uniform(1.25, 4.5), g.uniform(.65, 2.85)])
            a, L = g.uniform(-60, 60) + 90, g.uniform(.35, .85)
            d, m = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]), None
            u = np.array([-d[1], d[0]])
            P_ = [c + u * o + d * q for o in (-.12, 0, .12) for q in np.linspace(-L / 2, L / 2, 7)]
            if min(np.hypot(*(p - CR0[[0, 2]])) for p in P_) < .50 or min(p[0] for p in P_) < 1.05 or max(p[1] for p in P_) > 2.96 or max(p[0] for p in P_) > 4.95:
                continue
            for o in (-.11, 0, .11):
                l_ = L * g.uniform(.75, 1.05)
                M = np.eye(4)
                M[:3, 0], M[:3, 1], M[:3, 2] = (d[0] * l_, 0, d[1] * l_), (0, .006, 0), (u[0] * .024, 0, u[1] * .024)
                M[:3, 3] = (c[0] + u[0] * o, 2.998, c[1] + u[1] * o)
                B.append(blood.box(M, dk, 0., .3))
            n += 1
        wall.B = B
    return ([("cross", SP.lay("cross", CR0, (0, 0, 1), (0, -1, 0)))] if cross else []), wall.B


def husband(t=0.):
    """Муж в кресле спиной к окну, рука свисает."""
    if not hasattr(husband, "A"):
        husband.A = Act("std", [(0., dict(SP.SIT, x=3.4, y=-.30, z=.245, yaw=180, hp=34, hr=16, cp=6, cr=5, arp=2, aro=34, arb=4, alp=44, alo=6, alb=30))], 0., 90., skin="husband", eyes=0., idle=0., blink=False)
    return husband.A


def partner(keys, t0, t1, who="dex", **k):
    k0 = dict(w="pistol" if who == "dex" else "jonypistol", skin=who, vest=True, seed=1 if who == "dex" else 5)
    k0.update(k)
    return Act("std", keys, t0, t1, **k0)


G1 = (.13, .40, 1.20)                                               # хват двумя руками
A1 = dict(hold=(G1, (0, 1., .0), (0, 0, -1)))


def look(t, amp=1., s=0):
    return amp * wob(t, s, .5)


def c_enter():
    """Из комнаты: в тёмном коридоре два луча."""
    A = partner([(13., dict(TWO, x=.42, y=11.4, yaw=2, foot=1., **A1)), (15.0, dict(x=.40, y=9.8, hy=-14)), (16.2, dict(x=.38, y=9.0, hy=16)), (17.6, dict(x=.36, y=8.2, hy=4))], 13., 17.8)
    B = partner([(13., dict(x=-.40, y=12.0, yaw=-2, foot=1., alp=10, alo=10, alb=24, hold=((.22, .42, 1.12), (.0, 1., .02), (0, 0, -1)))), (15.2, dict(x=-.42, y=10.6, hy=20)), (16.6, dict(x=-.42, y=9.6, hy=-16)), (17.6, dict(x=-.42, y=9.2, hy=4))], 13., 17.8, "jony")
    c = Cam((13.5, dict(eye=(-.95, .35, 1.05), tgt=(.12, 8., 1.25), fov=42, ap=6, f=(0, 9.5, 1.3))), (17.6, dict(eye=(-.62, 1.15, 1.10), tgt=(.06, 8., 1.25), fov=40)), hand=.7, seed=9)

    def f(t):
        S = dict(DARK, haze=.020)
        q = Frame(t, S, c.at(t)).add(A, B)
        W, D, _ = sc1.jukebox(t, on=-20.)
        q.W += W[:1]
        q.db = D
        q.sp = [torch(A, t, .5), torch(B, t, .42)]
        q.L = [((.0, 7.4, 2.9), 4.4, (1.1, 1.15, 1.3), .4), ((.0, 11.3, 2.9), 3.4, (1.6, 2.0, 2.9), .4), ((-1.6, -1.6, 2.2), 4.4, (.30, .38, .55), .5)]
        q.gl.append(fx.motes(t, (0, 5.5, 1.), (0, 1, 0), n=160, col=(1., .95, .85), k=.8))
        return q.out(dict(CUT, black=float(1 - ss(t, 13.4, 13.7))))
    return f


def d_talk():
    """«Я в комнату, ты в ванную». — «Почему я в ванную?» — «Поровну»."""
    lo = dict(hold=((.26, .34, .96), (-.35, .80, -.30), (0, -.3, -.9)))
    A = partner([(17.3, dict(x=.44, y=7.6, yaw=30, hy=20, foot=1., sf=.2, alp=8, alb=22, alo=8, **lo)), (18.1, dict(hy=62, hp=0)), (18.7, dict(hy=44, Ll=(-.42, .46, 1.16)), "out"), (19.4, dict(hy=10, Ll=(-.40, .48, 1.12))),
                 (19.9, dict(hy=58, freeL=True, alp=10, alb=26, alo=8)), (22.3, dict(hy=60, hp=2)), (22.9, dict(hy=66, hp=-4, hr=5)), (23.3, dict(hy=40, yaw=16)), (24.1, dict(x=.30, y=6.2, yaw=4, hy=0))], 17.3, 24.1, talk=[(18.0, T9), (22.5, T11)])
    B = partner([(17.3, dict(x=-.30, y=8.75, yaw=-30, hy=-12, foot=1., sf=.2, alp=8, alo=8, alb=20, hold=((.24, .36, 1.0), (.2, .84, -.2), (0, -.2, -.9)))), (18.6, dict(hy=-20)), (19.6, dict(hy=62, hp=4)), (20.5, dict(hy=-10, hp=0)),
                 (20.9, dict(hy=-22, Ll=(-.44, .40, 1.10), hp=-4), "out"), (21.7, dict(Ll=(-.46, .38, 1.02), hr=-6)), (22.4, dict(freeL=True, alp=8, alo=8, alb=20, hr=0)), (23.2, dict(hy=-24, hp=6)), (23.9, dict(hy=50, hp=14, yaw=-10))], 17.3, 24.1, "jony", talk=[(20.6, T10)])
    c = Cam((17.6, dict(eye=(-.62, 5.35, 1.40), tgt=(.06, 8.3, 1.30), fov=42, ap=8, f=(.2, 8.0, 1.4))), (23.9, dict(eye=(-.56, 5.62, 1.42), tgt=(.04, 8.3, 1.32), fov=39)), hand=.7, seed=11)

    def f(t):
        S = dict(DARK, haze=.03)
        q = Frame(t, S, c.at(t)).add(A, B)
        q.sp = [torch(A, t, .55), torch(B, t, .5)]
        q.L = [((-.5, 6.3, 1.9), 3.8, (2.3, 2.1, 1.9), .5), ((.5, 9.9, 2.6), 3.2, (1.0, 1.4, 2.2), .4)]
        q.gl.append(fx.motes(t, (0, 5.6, 1.), (0, 1, 0), n=120, col=(1., .95, .85), k=.7))
        return q.out(CUT)
    return f


def e_needle():
    """Пластинка кончилась, игла щёлкает на пустой дорожке."""
    c = Cam((23.8, dict(eye=(-3.45, 1.15, 2.02), tgt=(-4.08, 1.94, 1.63), fov=32, ap=9)), (25.4, dict(eye=(-3.52, 1.20, 2.00), tgt=(-4.08, 1.94, 1.63), fov=30)), hand=.5, seed=13)

    def f(t):
        q = Frame(t, dict(DARK, blk=.02), c.at(t))
        r = np.radians(360 * 1.25 * t)
        q.W.append(("disc", mat4(sc1.JB + (0, 0, .035), (0, 0, 1), (np.cos(r), np.sin(r), 0))))
        x = (t * .8) % 1
        an = np.radians(226 + .9 * np.exp(-14 * x))                 # игла прыгает у пятачка
        pv, d, lay = sc1.JB + (.38, .36, .10), np.array([np.cos(an), np.sin(an), 0]), SS.E.B("iron_block")
        for (L, h, o, y), z in zip(((.07, .14, 0, .07), (.52, .03, .26, .035), (.10, .06, .53, .07)), (-.03, .03, .01)):
            M = np.eye(4)
            M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = d * L, np.array([-d[1], d[0], 0]) * y, (0, 0, h), pv + d * o + (0, 0, z)
            q.db.append(blood.box(M, lay, .3, .3))
        k = .5 + .5 * ss(t, 24.2, 25.)
        q.sp = [spot((-1.8, -.6, 2.6), (-4.1, 1.9, 1.6), 30, 8, np.array([13, 12.5, 11.5]) * k, .8)]
        q.L = [((-3.3, 2.4, 2.5), 2.2, (.25, .32, .5), .4)]
        q.gl.append(fx.motes(t, (-3.4, 1.1, 1.8), (-.7, .7, 0), k=.6, col=(1., .9, .8)))
        return q.out(CUT)
    return f


def dexroom():
    """1DEX1 в комнате: идёт к креслу, потом луч ползёт на стену, к крестику."""
    aim = lambda p, q: tuple(np.array(q, float) - np.array(p, float))      # noqa: E731
    hu, cr = (3.35, -.5, .9), CR0
    k = [(25., dict(TWO, x=-.1, y=3.3, yaw=8, foot=1., sf=.2, hy=6, **A1)), (26.4, dict(x=.35, y=2.0, yaw=34, hy=18)), (28.4, dict(x=1.10, y=.95, yaw=52, hy=8, hold=(G1, (.0, 1., -.12), (0, 0, -1)))),
         (30.6, dict(x=1.12, y=.93, hy=4, hold=(G1, (.0, 1., -.14), (0, 0, -1)))), (31.4, dict(hy=40, yaw=70, hold=(G1, (.25, .95, .0), (0, 0, -1)))), (32.4, dict(yaw=132, hy=14, hold=(G1, (.0, 1., .02), (0, 0, -1)))),
         (33.4, dict(yaw=148, hy=0, hp=-2)), (36.6, dict(yaw=148, hy=3, hp=-3)), (37.6, dict(hy=-6))]
    return partner(k, 25., 37.6)


def g_chair():
    """Из-за кресла: свисающая рука, 1DEX1 подходит с фонариком."""
    A, H = dexroom(), husband()
    c = Cam((25.3, dict(eye=(4.35, -3.25, 1.62), tgt=(2.3, 1.0, 1.05), fov=44, ap=8, f=(3.3, -.6, 1.))), (31., dict(eye=(4.05, -2.75, 1.42), tgt=(2.45, 1.0, 1.02), fov=42)), hand=.6, seed=15)
    B = blood.pool(3.98, -.42, .20, seed=3) + blood.pool(3.9, -.7, .10, seed=5) + blood.spray((3.4, -.3, 1.1), (.6, 1.8, .4), 120, spread=.9, t=2., dt=.2, seed=4, size=(.007, .016))

    def f(t):
        q = Frame(t, dict(DARK, haze=.03), c.at(t)).add(A, H)
        W, D = wall(t)
        q.W += W
        dr = []
        a = (t - 25.4) % 1.7                                        # капля с пальцев
        so, _ = H.sol(1.)
        p = fistm(so, "R")[:3, 3] - (0, 0, .06)
        if 4.9 * a * a < p[2]:
            dr = [blood.box(np.array([[.014, 0, 0, p[0]], [0, .014, 0, p[1]], [0, 0, .035, p[2] - 4.9 * a * a], [0, 0, 0, 1.]]), blood.LAY["red", 0], .7, .3)]
        q.db = D + B + dr
        q.sp = [torch(A, t, .7), MOON2]
        q.L = [((3.2, -2.2, 2.3), 4.2, (.85, 1.0, 1.4), .4), ((2.3, 1.6, 2.6), 3.6, (.8, .75, .65), .5)]
        q.gl.append(fx.motes(t, (3.8, -2.4, 1.2), (-.4, .9, 0), col=(1., .95, .85), k=.8))
        return q.out(CUT)
    return f


def h_cross():
    """Луч доходит до крестика: вокруг всё исцарапано, а он цел."""
    A = dexroom()
    c = Cam((31., dict(eye=(1.30, -.35, 1.72), tgt=(2.25, 3., 1.25), fov=44, ap=5, f=CR0)), (35.2, dict(eye=(1.78, .75, 1.62), tgt=(2.30, 3., 1.53), fov=34)), hand=.6, seed=17)

    def f(t):
        q = Frame(t, dict(DARK, haze=.02), c.at(t)).add(A)
        W, D = wall(t)
        q.W += W
        q.db = D
        q.sp = [torch(A, t, .62)]
        g = float(ss(t, 32.6, 34.))
        q.L = [((2.3, 2.45, 1.75), 1.3, tuple(np.array([.9, .72, .36]) * g), .2), ((1.2, .2, 2.3), 3., (.16, .20, .30), .4)]
        q.gl += [fx.motes(t, (1.6, .4, 1.4), (.3, .9, 0), col=(1., .95, .85), k=.8), np.array([[*(CR0 + (0, -.05, .04)), .22, 0, 0, 0, 0, .10 * g, .08 * g, .035 * g, 0]])]
        return q.out(CUT)
    return f


def i_face():
    """Крупно 1DEX1: заметил."""
    A = dexroom()
    c = Cam((35.2, dict(eye=(1.92, 2.52, 1.34), tgt=(1.10, .93, 1.50), fov=33, ap=9)), (37.4, dict(eye=(1.86, 2.34, 1.36), tgt=(1.11, .93, 1.52), fov=31)), hand=.6, seed=19)

    def f(t):
        q = Frame(t, dict(DARK, haze=.02), c.at(t)).add(A)
        q.sp = [spot((2.2, 2.8, 1.15), (1.1, .9, 1.55), 60, 6, (13., 11.8, 9.8), .9)]
        q.L = [((.2, .3, 2.0), 2.4, (.8, 1.1, 1.8), .3)]
        q.gl.append(fx.motes(t, (1.6, 2.2, 1.2), (-.3, -.9, 0), col=(1., .95, .85), k=.6))
        return q.out(CUT)
    return f


def tubarm():
    """Рука на краю ванны: рукав и кисть, больше ничего."""
    if not hasattr(tubarm, "A"):
        tubarm.A = Act("std", [(0., dict(x=5.15, y=7.62, z=-.36, yaw=250, foot=0., pitch=-10, arp=66, aro=24, arb=20, hp=30))], 0., 90., skin="man6", eyes=0., idle=0., blink=False)
    return tubarm.A


def j_bath():
    """Джони входит в ванную: край ванны, тёмная вода, неподвижная рука."""
    B = partner([(37.2, dict(TWO, x=.9, y=9.1, yaw=90, foot=1., sf=.2, hold=(G1, (0, 1., -.05), (0, 0, -1)))), (38.8, dict(x=2.25, y=8.95, yaw=84, hy=-10)), (39.8, dict(x=2.62, y=8.85, yaw=64, hy=-6, hold=(G1, (0, 1., -.24), (0, -.24, -1)))), (41.8, dict(x=2.65, y=8.84, yaw=62, hy=-4, hp=4))], 37.2, 41.9, "jony")
    A = tubarm()
    c = Cam((37.4, dict(eye=(2.45, 11.3, 1.80), tgt=(3.7, 8.0, .95), fov=52, ap=6, f=(4.2, 8.0, .7))), (41.8, dict(eye=(2.9, 10.9, 1.66), tgt=(4.0, 7.8, .80), fov=45)), hand=.9, seed=21)
    bl = blood.spray((4.4, 8.3, .8), (-1.4, .9, 1.0), 220, spread=.8, t=2., dt=.2, seed=9, size=(.007, .018)) + blood.pool(3.75, 8.75, .22, seed=12)

    def f(t):
        q = Frame(t, dict(DARK, haze=.03, ssr=0.), c.at(t)).add(B)
        C, _ = A.at(1., clash=False)
        for x in C:                                                 # видно только руку — остальное под водой
            m = np.zeros_like(x["M"])
            m[3] = x["M"][3]
            x["M"] = m
        q.C += C
        q.db = bl
        q.sp = [torch(B, t, .8)]
        q.L = [((3.4, 11.0, 2.8), 4.2, (.9, 1.1, 1.4), .4), ((5.2, 9.4, 2.8), 3.4, (.5, .65, .9), .4)]
        q.gl.append(fx.motes(t, (2.2, 9.6, 1.2), (.8, -.5, 0), col=(.9, .95, 1.), k=.7))
        return q.out(dict(CUT, expo=1.3))
    return f


def k_mirror():
    """Глазами зеркала: за спиной Джони под потолком открываются два глаза, потом видно рога."""
    B = partner([(41.6, dict(x=2.95, y=10.2, yaw=150, foot=1., sf=.2, alp=8, alo=8, alb=20, hy=30, hold=((.26, .34, .94), (-.1, .84, -.4), (0, -.4, -.9)))), (42.8, dict(x=2.80, y=10.45, yaw=182, hy=0)), (44.8, dict(hp=3, hy=4)), (45.8, dict(hp=-2, hy=0)), (46.9, dict(hp=-4, hy=6)), (48., dict(hp=-6, hy=8))],
                41.6, 48., "jony", talk=[(47.1, T12)], shiver=lambda t: 1.3 * ss(t, 45.6, 46.4))
    D = Dem(0, [(41., dict(x=4.75, y=8.55, yaw=214, chest=(18, 0, 0), head=(-10, 0, 14))), (45.6, dict(x=4.72, y=8.62, head=(-8, 0, 14))), (47.8, dict(x=4.35, y=9.0, head=(-20, 0, 6), chest=(24, 0, 0), armR=(-70, 14, 0), foreR=(-30, 0, 0)))], walk=False, lid=lambda t: 2 if t < 44.9 else 1 if t < 45.1 else 0, eyes=lambda t: 5. * ss(t, 44.9, 45.3), idle=.5)
    c = Cam((41.7, dict(eye=(2.70, 11.80, 1.92), tgt=(3.25, 9.2, 1.92), fov=58, ap=4, f=(2.8, 10.4, 1.6))), (47.7, dict(eye=(2.70, 11.76, 1.92), tgt=(3.30, 9.2, 2.12), fov=56)), hand=.25, seed=23)

    def f(t):
        q = Frame(t, dict(DARK, haze=.03), c.at(t)).add(B, D)
        k = float(ss(t, 44.9, 45.3))
        q.sp = [torch(B, t, .5), spot((2.3, 11.7, 1.5), (2.8, 10.4, 1.6), 70, 5, (8.0, 8.2, 8.6), .9)]
        q.L = [(tuple(D.face(t) + np.array([-.25, .32, 0])), 1.7, tuple(np.array([.5, .56, .66]) * k), .2), ((4.4, 9.9, 3.7), 3.2, tuple(np.array([1.0, 1.3, 1.9]) * (.12 + .88 * ss(t, 45.4, 46.6))), .3), ((3.4, 7.6, 2.4), 3., (.35, .45, .62), .3)]
        for x, z, hx, hz in ((2.13, 1.95, .05, .8), (3.30, 1.95, .05, .8), (2.7, 1.42, .7, .04), (2.7, 2.42, .7, .04)):      # рама зеркала по краям кадра
            q.db.append(blood.box(np.array([[hx * 2, 0, 0, x], [0, .03, 0, 11.40], [0, 0, hz * 2, z], [0, 0, 0, 1.]]), SS.E.B("iron_block#8d9298"), .2, .3))
        return q.out(dict(CUT, expo=1.35, sat=.9), L=(.2, .8, .5))
    return f


# ------------------------------------------------------------- Хозяин и Джони
def grip(t0=44., t1=62.):
    """Хозяин держит Джони за голову, тот висит и дёргает ногами."""
    k = dict(foot=0., hp=-6, z=.66, x=3.80, y=9.08, yaw=280)
    keys = []
    for i in range(int((t1 - t0) / .55)):
        s = 1 if i % 2 else -1
        a = 1. if t0 + i * .55 < 52.6 else .3
        keys.append((t0 + i * .55, dict(k, arp=10 + 6 * s * a, aro=16, arb=26 + 14 * a, alp=-8 - 6 * s * a, alo=22, alb=34 + 10 * a, lrp=6 + 16 * s * a, lrb=22 + 10 * a, llp=-8 - 14 * s * a, llb=34 - 8 * s * a, art=20)))
    J = Act("std", keys, t0, t1, skin=lambda t: "jony" if t < 51.4 else "jony_half" if t < 52.6 else "jony_evil", vest=True, eyes=lambda t: 1. + 1.2 * ss(t, 51.4, 53.), blink=False, idle=.4)
    hd = np.array([3.80, 9.08, .66]) + (0, 0, 32.8 * P.PX)
    so, _ = J.sol(t0)
    hd = (so["M"][0, 2] @ np.array([0, 0, 32.8, 1.]))[:3]
    ang = dict(pelvis=(10, 0, 0), belly=(6, 0, 0), chest=(16, 0, 0), head=(-20, 0, -8), **F.claws(.2, "R"), **F.grab(1., "L"))
    ang["armR"], ang["foreR"] = (-20, 24, 0), (-34, 0, 0)
    kw = dict(x=5.0, y=10.75, yaw=288, ang=ang)
    ang.update(F.reach(kw, "L", hd, tip=(-.30, -.05, -.95), wide=(-1, .1, 0), palm=(7.6, 0, 9.0), w=1.6))
    a2 = dict(ang, head=(-14, 0, 8), armR=(-34, 30, 0))
    D = Dem(0, [(t0, dict(x=5.0, y=10.75, yaw=288, **ang)), (52., dict(ang)), (54., dict(a2)), (57., dict(ang, head=(-22, 0, -4))), (t1, dict(ang))], walk=False, idle=.5, talk=[(53.6, T13)])
    return D, Held(J, D, "L", t0, swing=(3.5, .6)), J


BACK = spot((5.7, 11.6, 3.9), (3.0, 8.9, 1.9), 90, 10, (12, 17, 26), .8)


def l_run():
    """От лица 1DEX1: бежит по коридору, вбегает в ванную."""
    D, H, _ = grip()
    k = [(47.4, dict(TWO, x=.0, y=3.6, yaw=180, run=1., foot=0., rl=8, **{"hold": ((.14, .42, 1.30), (-.02, 1., .06), (0, 0, -1))})), (49.4, dict(x=-.25, y=7.9, yaw=172)), (49.9, dict(x=.15, y=8.75, yaw=126)), (50.35, dict(x=.92, y=8.82, yaw=104, run=.4, rl=2), "out"), (50.8, dict(x=1.05, y=8.82, yaw=102, run=0.))]
    A = Act("std", k, 47.4, 50.8, w="pistol", skin="dex", vest=True, seed=2, head=False)

    def f(t):
        e = A.eye(t, (0, 3.0, 29.6))
        y = np.radians(kf(t, [(47.4, 180.), (49.2, 178.), (49.95, 118.), (50.4, 103.)]))
        d = np.array([np.sin(y), -np.cos(y), -.02 + .10 * ss(t, 49.6, 50.3)])
        c = P.cam(e, e + d, 66 - 6 * ss(t, 50., 50.6), 2.4 * np.sin(2 * np.pi * A.tr.phase[int(np.clip((t - A.tr.t0) * 240, 0, len(A.tr.phase) - 1))]) * (1 - ss(t, 50.1, 50.5)), 3, 4.)
        q = Frame(t, dict(DARK, haze=.034), c).add(A, D, H)
        q.sp = [torch(A, t, 1.), BACK]
        q.L = [((2.6, 11.0, 2.6), 3.6, (.5, .7, .95), .4), (tuple(e + np.array([-.3, -.3, .3])), 1.6, (.7, .78, .95), .4)]
        q.db = sc1.drag() if not hasattr(l_run, "B") else l_run.B
        l_run.B = q.db
        q.gl.append(fx.motes(t, tuple(e), tuple(d), col=(.8, .9, 1.), k=.7))
        return q.out(dict(expo=1.5, con=.18, shad=(0, .001, .003)))
    return f


def m_grab():
    """Джони висит в руке Хозяина, глаза белеют. «Этот теперь мой»."""
    D, H, J = grip()
    c = Cam((50.6, dict(eye=(2.15, 8.45, 1.10), tgt=(4.15, 9.62, 1.92), fov=54, ap=6, f=(3.9, 9.2, 1.9))), (53.2, dict(eye=(2.25, 8.45, 1.62), tgt=(4.05, 9.5, 2.26), fov=42)), (55.6, dict(eye=(2.25, 8.45, 1.56), tgt=(4.25, 9.75, 2.38), fov=46)), hand=1., seed=25, shake=[(50.6, .3, 4)])

    def f(t):
        q = Frame(t, dict(DARK, haze=.03), c.at(t)).add(D, H)
        q.sp = [dict(p=(1.3, 8.25, 1.5), d=(2.6, 1.15, .28 + .02 * wob(t, 3, 2.)), a=50, r=16, c=(9.5, 9.2, 8.5), soft=.7), BACK]
        k = float(ss(t, 51.4, 52.8))
        h = H.T(t) @ np.append(H.p, 1)
        q.L = [((2.6, 11.0, 2.6), 3.6, (.5, .7, .95), .4), (tuple(h[:3] + (-.5, -.2, .0)), 1.2, tuple(np.array([.5, .55, .62]) * k), .2)]
        q.gl.append(fx.motes(t, (2.2, 8.5, 1.3), (.8, .5, 0), col=(.8, .9, 1.), k=.6))
        return q.out(dict(expo=1.15, con=.2, shad=(0, .001, .003)))
    return f


def shooter():
    return partner([(55.2, dict(TWO, x=1.25, y=8.82, yaw=104, foot=1., sf=.35, cp=4, hp=-4, hold=(G1, (.0, 1., .16), (0, 0, -1)))), (58.4, dict(cp=4)), (58.8, dict(hp=6, hold=((.16, .40, 1.10), (-.1, 1., .0), (0, 0, -1)))), (59.6, dict(hp=2))], 55.2, 59.6, kick=SHOTS_T, shiver=.4)


def shells(A):
    return P.Shells([(t, A.muz(t)[0] - A.muz(t)[1] * .28 + (0, 0, .05), P.shell_side(A, t) + (0, 0, .4)) for t in SHOTS_T], seed=4)


def n_fire():
    """1DEX1 выпускает всю обойму."""
    A = shooter()
    Z = shells(A)
    c = Cam((55.6, dict(eye=(3.05, 8.05, 1.32), tgt=(1.35, 8.82, 1.42), fov=42, ap=7)), (57.2, dict(eye=(2.85, 8.12, 1.34), tgt=(1.32, 8.82, 1.44), fov=38)), hand=1.2, seed=27, shake=[(t, .35, 16) for t in SHOTS_T])

    def f(t):
        q = Frame(t, dict(DARK, haze=.035), c.at(t)).add(A)
        q.fire(A, SHOTS_T, k=.9, L=5.)
        q.L = [(p, r_ * .8, tuple(np.array(c_) * .28), s_) for p, r_, c_, s_ in q.L]
        W, d = Z.at(t)
        q.db = d
        q.sp = [spot((3.6, 9.6, 2.4), (1.2, 8.8, 1.3), 60, 6, (9., 10.5, 14.0), .9)]
        q.L += [((.2, 8.0, 2.4), 2.6, (.8, 1.0, 1.5), .4)]
        return q.out(dict(expo=1.15, con=.2, shad=(0, .001, .003)))
    return f


def n2_tiles():
    """Пули проходят насквозь, за демоном осыпается кафель."""
    D, H, J = grip()
    A = shooter()
    Z = shells(A)
    hits = [t for t in SHOTS_T if t > 57.0]
    r = np.random.default_rng(8)
    B, X, Y = [], [], SS.E.B("white_concrete#c4ccd0")
    for i, t in enumerate(SHOTS_T):
        p = np.array([5.97, 10.0 + r.uniform(-.7, 1.3), 1.9 + r.uniform(-.5, .9)])
        n = 16
        B.append(fx.Bodies(p + r.normal(size=(n, 3)) * (.01, .07, .07), np.stack([-r.uniform(.5, 2.6, n), r.normal(size=n) * .8, r.normal(size=n) * .9 + .6], 1), r.uniform(.02, .085, n), r.normal(size=n) * 14, t, 2.4, seed=i, low=.2))
        X.append((t, p))
    c = Cam((57.2, dict(eye=(.62, 9.46, 1.72), tgt=(4.6, 9.7, 1.85), fov=52, ap=4, f=(4.4, 9.8, 2.))), (59.4, dict(eye=(.80, 9.42, 1.70), tgt=(4.6, 9.7, 1.92), fov=48)), hand=1.2, seed=29, shake=[(t, .25, 16) for t in SHOTS_T])

    def f(t):
        q = Frame(t, dict(DARK, haze=.035), c.at(t)).add(A, D, H)
        q.fire(A, SHOTS_T, k=.9, L=5.)
        q.L = [(p, r_, tuple(np.array(c_) * .4), s_) for p, r_, c_, s_ in q.L]
        q.db = Z.at(t)[1]
        for (t0, p), b in zip(X, B):
            if t < t0:
                continue
            pp, R = b.at(t)
            for i in range(len(pp)):
                M = np.eye(4)
                M[:3, :3], M[:3, 3] = R[i] * (b.size[i] * np.array([1, 1, .3])), pp[i]
                q.db.append(blood.box(M, Y, .3, .5))
            for a in range(4):                                      # дырка в плитке
                M = np.diag([.012, .05 + .03 * (a % 2), .05 + .03 * (a // 2), 1.])
                M[:3, 3] = p + (.022, .02 * a - .03, .015 * a)
                q.db.append(blood.box(M, SS.E.B("polished_deepslate#5a5a5e"), 0., .3))
            q.sm.append(fx.puffs(t, t0, p, n=8, r=.08, speed=.9, up=.1, life=1.1, size=(.05, .32), col=(.10, .105, .11), al=.35, seed=int(t0 * 10)))
            q.gl.append(fx.sparks(t, t0, p, n=16, d=(-1, 0, .2), speed=(1, 5), life=.25))
            a = t - t0                                              # след пули сквозь тело: вихрь тени
            if 0 <= a < .35:
                g = D.bone(t0, "chest", (0, 0, 28)) + np.array([0, (p[1] - 10.4) * .5, (p[2] - 2.) * .6])
                q.sm.append(fx.puffs(t, t0, g, n=10, r=.05, speed=1.4, up=.1, life=.5, size=(.05, .26), col=(.004, .004, .006), al=.6, seed=int(t0 * 13)))
        q.sp = [torch(A, t, .7), BACK]
        q.L += [((2.6, 11.0, 2.6), 3.8, (1.0, 1.4, 1.9), .4), ((1.2, 8.3, 2.4), 2.4, (.8, .8, .8), .4)]
        return q.out(dict(expo=1.2, con=.2, shad=(0, .001, .003)))
    return f


TRI = ((1, .35, 11.2, -4, 60.4), (2, -.25, 10.2, 6, 59.9), (3, -.15, 11.5, 0, 60.9))


def three(t1=62.4, back=None):
    lo = dict(pelvis=(26, 0, 0), chest=(26, 0, 0), head=(-46, 0, 0), thighR=(-60, 8, 0), shinR=(70, 0, 0), thighL=(-50, -8, 0), shinL=(70, 0, 0))
    D = []
    for k, x, y, yaw, on in TRI:
        z = {1: dict(pelvis=(12, 0, 0)), 2: lo, 3: {}}[k]
        ks = [(59., dict(x=x, y=y, yaw=yaw, **z)), (61.2, dict(x=x, y=y, yaw=yaw))]
        ks += [(63.2, dict(x=x * .8, y=y - 3.2)), (67.6, dict(x=x * .8, y=y - 4.0)), (69.6, dict(x=x * .8, y=y - 2.2), "out")]
        D.append(Dem(k, ks, eyes=lambda t, on=on: 6. * float(ss(t, on, on + .12)), lid=lambda t, on=on: 2 if t < on else 1 if t < on + .09 else 0))
    return D


def o_three():
    """За спиной 1DEX1 в коридоре загораются ещё три пары глаз."""
    A = partner([(59.3, dict(x=.70, y=8.5, yaw=104, foot=1., sf=.3, cp=3, tw=0., alp=10, alo=10, alb=30, hold=((.2, .40, 1.08), (0, 1., .05), (0, 0, -1)))), (60.3, dict(yaw=96, hy=-20)), (60.7, dict(yaw=120, hy=-52, hp=-4), "out"), (61.2, dict(x=.55, y=8.2, yaw=150, hy=20, hp=-8)), (61.9, dict(x=.35, y=7.3, yaw=176, hy=0))], 59.3, 62., "dex", shiver=.8)
    D = three()
    c = Cam((59.4, dict(eye=(-.55, 5.55, 1.42), tgt=(.16, 9.6, 1.75), fov=46, ap=6, f=(.6, 8.4, 1.5))), (61.6, dict(eye=(-.50, 5.25, 1.40), tgt=(.12, 9.6, 1.85), fov=44)), hand=1.2, seed=31)

    def f(t):
        q = Frame(t, dict(DARK, haze=.035), c.at(t)).add(A, *D)
        q.sp = [torch(A, t, .7), spot((-.6, 4.6, 2.9), (.4, 8.6, 1.3), 40, 8, (7., 7.6, 9.0), .9)]
        q.L = [(tuple(d.face(t) + (0, -.4, 0)), 1.5, tuple(np.array([.5, .55, .62]) * float(ss(t, k[4], k[4] + .12))), .2) for d, k in zip(D, TRI)] + [((1.6, 9., 2.4), 2.4, (.4, .55, .8), .4)]
        q.sm.append(fog(34, (-.9, 9.4, .1), (.9, 11.8, 2.8), (.4, .9), (.006, .006, .007), .30, 9))
        return q.out(CUT)
    return f


# ------------------------------------------------------------ у стены с крестиком
WX, WY = 2.12, 2.70


def cornered():
    """1DEX1 пятится, спотыкается, хватает крестик, сидит у стены."""
    k = [(61.4, dict(x=.15, y=5.2, yaw=180, foot=1., sf=.3, cp=2, hp=-8, alp=30, alo=20, alb=50, hold=((.20, .42, 1.14), (0, 1., .20), (0, 0, -1)))), (62.4, dict(x=.35, y=3.0, yaw=176)), (62.9, dict(x=1.10, y=1.9, yaw=214)), (63.3, dict(x=1.75, y=2.35, yaw=262, cp=-6), "lin"),
         (63.6, dict(x=WX, y=WY, yaw=320, cp=-8, hp=-10, L=CR0 + (.02, -.10, .02), alb=20), "in"), (63.75, dict(L=CR0 + (.02, -.10, .02))),
         (64.3, dict(foot=0., sf=0., dip=.62, lrp=70, lrb=60, llp=84, llb=86, lro=8, llo=8, cp=-6, hp=-12, free=True, arp=10, aro=26, arb=12, L=(WX + .28, WY - .16, .95)), "in"),
         (65.4, dict(L=(WX + .10, WY - .42, .98), hp=-14)), (66.4, dict(Ll=(-.10, .55, .98), hp=-16, cp=-4), "out"), (70.2, dict(Ll=(-.10, .55, .98), hp=-14)), (72., dict(Ll=(-.10, .50, .92)))]

    def left(t, so):
        if t < 63.7:
            return []
        F_ = fistm(so, "L")
        up = np.array([0, 0, 1.]) * .9 + F_[:3, 1] * .25
        return [("cross", SP.lay("cross", F_[:3, 3] + up / np.linalg.norm(up) * .11, up, -np.array([np.cos(np.radians(320 + 90)), np.sin(np.radians(320 + 90)), 0]) * 0 + F_[:3, 1] - up * (F_[:3, 1] @ up)))]
    return Act("std", k, 61.4, 72., w="pistol", skin="dex", vest=True, seed=2, left=left, shiver=lambda t: 1.2 * ss(t, 64, 66), breath=lambda t: (1.1, 1.6 if t > 64 else 0.))


def chase(A):
    """Хозяин выходит из коридора и тянется к 1DEX1; касается крестика и отдёргивает руку."""
    so, _ = A.sol(67.4)
    c = fistm(so, "L")[:3, 3] + np.array([-.10, -.12, .16])
    st = dict(pelvis=(24, 0, 0), belly=(14, 0, 0), chest=(24, 0, 0), head=(-44, 0, 0), thighR=(-50, 6, 0), shinR=(56, 0, 0), footR=(-14, -5, 0), thighL=(-20, -6, 0), shinL=(50, 0, 0), footL=(-30, 6, 0), armR=(-10, 16, 0), foreR=(-30, 0, 0))
    u = np.array([.62, .30, -.30])
    to = lambda p, **k: dict(S="L", p=p, tip=u, **k)                 # noqa: E731
    return Dem(0, [(61., dict(x=.0, y=9.2, yaw=0)), (62.6, dict(x=.0, y=6.4, yaw=0, head=(-22, 0, 0), reach=to((.45, 4.6, 1.9)), gripL=-.1)), (64.4, dict(x=-.35, y=2.6, yaw=20, reach=to((.95, 1.7, 1.7)))),
                   (66.2, dict(x=-.50, y=1.55, yaw=62, gripL=-.15, **st, reach=to(c + (-.55, -.30, .45)))), (67.6, dict(reach=to(c)), "io"), (67.72, dict(reach=to(c + (-.03, -.02, .03)))), (67.95, dict(gripL=.75, head=(-10, 0, 22), chest=(6, 0, 0), reach=dict(S="L", p=c + (-1.05, -.6, .95))), "out"),
                   (68.6, dict(x=-.75, y=1.5, armL=(-70, -40, 0), foreL=(-95, 0, 0), handL=(0, 0, 0))), (70.2, dict(x=-1.45, y=1.30, yaw=70, head=(-24, 0, 6))), (72., dict(x=-1.55, y=1.30))], eyes=5., talk=())


def p_back():
    """1DEX1 пятится из коридора, рука тянется за ним, он падает у стены."""
    A = cornered()
    D = chase(A)
    c = Cam((61.8, dict(eye=(2.05, -1.9, 1.42), tgt=(.75, 3.2, 1.40), fov=48, ap=5, f=(.6, 3, 1.4))), (63.4, dict(eye=(2.0, -1.6, 1.38), tgt=(1.0, 3.0, 1.38), fov=50)), (66.4, dict(eye=(2.10, -1.15, 1.24), tgt=(.95, 2.6, 1.42), fov=54)), hand=1.2, seed=33, shake=[(63.6, .4, 6), (64.25, .5, 6)])

    def f(t):
        q = Frame(t, dict(DARK, haze=.03), c.at(t)).add(A, D)
        W, d = wall(t, t < 63.7)
        q.W += W
        q.db = d
        q.sp = [torch(A, t, .8), MOON2]
        q.L = [((1.9, -.2, 2.6), 4.6, (.9, 1.0, 1.25), .5), (tuple(D.face(t) + (.1, -.5, 0)), 1.7, (.4, .45, .52), .2), ((.2, 5.5, 3.2), 3., (.25, .32, .45), .3)]
        return q.out(dict(CUT, expo=1.3))
    return f


def q_burn():
    """Крупно: коготь касается крестика и дымится. Хозяин впервые делает шаг назад."""
    A = cornered()
    D = chase(A)
    T = three()
    so, _ = A.sol(67.4)
    K = [m for k, m in A.left(67.4, so) if k == "cross"][0]
    x0 = (K @ np.array([0, 0, 0, 1.]))[:3]
    c = Cam((66.4, dict(eye=(3.05, 1.62, 1.16), tgt=(1.10, 1.98, 1.32), fov=42, ap=8, f=x0)), (67.6, dict(eye=(2.86, 1.72, 1.12), tgt=(1.20, 1.98, 1.26), fov=36)), (68.3, dict(eye=(2.90, 1.66, 1.02), tgt=(.70, 1.80, 1.80), fov=54), "out"), (71.9, dict(eye=(3.10, 1.62, 1.0), tgt=(.30, 1.70, 1.95), fov=56)), hand=1., seed=35, shake=[(67.62, .9, 4)])

    def f(t):
        q = Frame(t, dict(DARK, haze=.03), c.at(t)).add(A, D, *T)
        _, d = wall(t, False)
        q.db = d
        k = float(ss(t, 66.6, 67.6) * (1 - .65 * ss(t, 68., 69.5)))
        f0 = float(np.exp(-max(t - 67.6, 0) * 6)) if t > 67.6 else 0.
        so, _ = A.sol(t)
        x = [m for n, m in A.left(t, so) if n == "cross"][0][:3, 3]
        q.sp = [MOON2, spot((3.6, .4, 2.6), (.3, 1.7, 1.7), 60, 7, (7.5, 8.5, 10.5), .9)]
        q.L = [(tuple(x + (-.12, -.12, .1)), 2.2 + 1.6 * f0, tuple(np.array([1.5, 1.1, .5]) * k + np.array([9., 6.5, 3.]) * f0), .15), (tuple(D.face(t) + (.3, -.1, 0)), 1.7, (.4, .45, .52), .2)]
        q.gl += [np.array([[*x, .30, 0, 0, 0, 0, *(np.array([.16, .12, .05]) * k + np.array([1.4, 1., .4]) * f0), 0]]), fx.sparks(t, 67.6, x + (-.08, -.08, .06), n=90, d=(-.7, -.3, .6), speed=(1, 6), life=.7)]
        if t > 67.6:                                                # дым с пальцев
            h = D.bone(t, "fL1b", (8.5, 0, 4.4))
            for j in range(14):
                t0 = 67.6 + .16 * j
                if t > t0:
                    q.sm.append(fx.puffs(t, t0, D.bone(min(t0, t), "fL1b", (8.5, 0, 4.4)), n=5, r=.05, speed=.25, up=.7, life=1.3, size=(.05, .30), col=(.10, .10, .11), al=.45, seed=j))
            q.gl.append(np.array([[*h, .07, 0, 0, 0, 0, *(np.array([5., 1.6, .3]) * np.exp(-(t - 67.6) * 1.6)), 0]]))
        return q.out(dict(CUT, expo=1.3, black=float(ss(t, 71.6, 71.9))))
    return f


def r_dark():
    """Темнота, только голос: чуть видны глаза, и они закрываются."""
    D = Dem(0, [(71., dict(x=1.6, y=.5, yaw=20, head=(-20, 0, 6))), (76.2, dict(x=1.6, y=.5, yaw=20, head=(-24, 0, 0)))], walk=False, eyes=lambda t: 4. * ss(t, 72.1, 72.3) * (1 - ss(t, 75.75, 75.85)), lid=lambda t: 2 if t < 72.1 else 0 if t < 75.7 else 1 if t < 75.8 else 2, talk=[(72.3, T14)])
    e = D.face(74.)
    c = Cam((71.9, dict(eye=tuple(e + (1.2, -3.0, -.7)), tgt=tuple(e + (.0, 0, -.05)), fov=34, ap=5)), (76.2, dict(eye=tuple(e + (.95, -2.3, -.5)), tgt=tuple(e + (0, 0, -.05)), fov=32)), hand=.4, seed=37)

    def f(t):
        q = Frame(t, dict(DARK, haze=.0, skyc=(.002, .002, .003), gnd=(0, 0, 0)), c.at(t)).add(D)
        k = float(ss(t, 72.1, 72.3) * (1 - ss(t, 75.7, 75.85)))
        q.L = [(tuple(D.face(t) + (.1, -.45, .0)), 1.5, tuple(np.array([.20, .22, .26]) * k), .2)]
        return q.out(dict(expo=1.1, black=float(1 - ss(t, 71.95, 72.1) + ss(t, 75.9, 76.0))))
    return f


CK = np.array([1.05, 1.35, .02])                                    # половинка печенья на полу


def s_light():
    """Свет: никого. 1DEX1 поднимает половинку печенья и сжимает в кулаке."""
    k = [(75.6, dict(x=WX, y=WY, yaw=320, foot=0., dip=.62, lrp=70, lrb=60, llp=84, llb=86, lro=8, llo=8, cp=-6, hp=-12, arp=10, aro=26, arb=12, Ll=(-.10, .50, .92))), (76.8, dict(hp=-10, hy=20)), (77.4, dict(hy=-18, hp=0)),
         (78.6, dict(x=1.44, y=1.74, yaw=322, dip=.36, lrp=86, lrb=86, llp=-8, llb=80, lro=4, llo=4, cp=16, hp=14, hy=0, freeL=True, alp=20, alb=40, alo=8)), (79.5, dict(cp=62, hp=-12, R=CK + (.03, .04, .13)), "io"), (79.75, dict(R=CK + (.03, .04, .13))),
         (80.8, dict(cp=8, hp=10, Rl=(.08, .40, .84)), "io"), (82.6, dict(Rl=(.07, .38, .86), hp=13)), (83.6, dict(Rl=(.07, .36, .86), hp=15))]

    def left(t, so):
        F_ = fistm(so, "L")
        o = [("cross", SP.lay("cross", F_[:3, 3] + (0, 0, .10), (0, .1, 1), F_[:3, 1] * (1, 1, 0) + (0, 0, .01)))]
        o.append(infist(so, "R", "halfcookie", (0, .03, .05), (.2, 1, .3), (1, 0, 0), .9) if t > 79.62 else ("halfcookie", SP.lay("halfcookie", CK, (1, .3, 0), (0, 0, 1), .9)))
        return o
    A = Act("std", k, 75.6, 83.6, skin=lambda t: "dex", vest=True, seed=2, left=left, breath=lambda t: (.8, 1.8 * (1 - ss(t, 78, 81))), talk=())
    c = Cam((76.2, dict(eye=(-1.6, -2.9, 2.35), tgt=(1.1, 2.2, .85), fov=50, ap=3)), (78.8, dict(eye=(-.75, -1.7, 1.70), tgt=(1.35, 1.9, .70), fov=46)), hand=.7, seed=39)
    c2 = Cam((78.8, dict(eye=(.15, .10, .42), tgt=(1.32, 1.62, .52), fov=40, ap=9, f=CK)), (79.8, dict(eye=(.18, .14, .50), tgt=(1.32, 1.62, .62), fov=40, f=CK)), (80.9, dict(eye=(.30, .62, .68), tgt=(1.36, 1.66, .98), fov=36, f=(1.35, 1.6, 1.0))), (83.4, dict(eye=(.42, .74, .70), tgt=(1.36, 1.66, 1.02), fov=33)), hand=.7, seed=41)

    def f(t):
        S, sp, L = sc1.flat(t, k=0. if t < 76.2 else flick(t, [(76.2, 76.7)]))
        q = Frame(t, S, (c if t < 78.8 else c2).at(t)).add(A, husband())
        _, d = wall(t, False)
        q.db = d
        q.sp = sp
        q.L = L + [((.3, .5, 1.1), 3., (1.0, .82, .60), .4)]
        q.W.append(("pistol", mat4((2.75, 2.35, .035), (0, 0, 1), (-.8, -.5, 0))))
        q.gl.append(fx.motes(t, q.c["eye"], (.6, .7, 0), **sc1.CR))
        return q.out(dict(CUT, expo=1.12, black=float(ss(t, 83.1, 83.5) + (t < 76.2))))
    return f


SHOTS = [("s2_01", 0., 3.2, a_car), ("s2_02", 3.2, 11.9, b_cookie()), ("s2_03", 11.9, 13.4, b_cookie(True)), ("s2_04", 13.4, 17.6, c_enter), ("s2_05", 17.6, 23.8, d_talk), ("s2_06", 23.8, 25.3, e_needle), ("s2_07", 25.3, 31., g_chair),
         ("s2_08", 31., 35.2, h_cross), ("s2_09", 35.2, 37.4, i_face), ("s2_10", 37.4, 41.7, j_bath), ("s2_11", 41.7, 47.7, k_mirror), ("s2_12", 47.7, 50.6, l_run), ("s2_13", 50.6, 55.6, m_grab), ("s2_14", 55.6, 57.2, n_fire),
         ("s2_15", 57.2, 59.4, n2_tiles), ("s2_16", 59.4, 61.8, o_three), ("s2_17", 61.8, 66.4, p_back), ("s2_18", 66.4, 71.9, q_burn), ("s2_19", 71.9, 76.1, r_dark), ("s2_20", 76.1, 83.5, s_light)]
END = 83.5
