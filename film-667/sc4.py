"""Сцена 4 «Папка»: ФБР на своём свете, кабинет Директора, лифт вниз, архив, папка 667."""
import numpy as np
import blood
import fx
import play as P
import scenes_places as SP
import scenes_still as SS
from play import Act, Cam, Dem, Frame, cue, digits, flick, fog, infist, kf, neck, cord, say, spot, ss, steps, wob
from scenes_still import CITY, TWO

P.scene("4")
T18 = say(18, 9.6)
T19 = say(19, 24.0)
T20 = say(20, 29.9)
T21 = say(21, 33.4)
cue(0., "дождь", .5, d=3.4), steps(.2, 3.2, 6, "шаг", .3), cue(3.4, "офис гул", .6, d=11.4), cue(3.6, "звонит телефон", .4, pan=-.5), cue(5.4, "звонит телефон", .35, pan=.6), steps(3.5, 6.2, 6, "шаг", .4), cue(7.4, "сердце", .3)
cue(13.7, "крестик на стол", .8), cue(15.2, "лифт едет", .7, d=3.4), cue(18.3, "лифт приехал", .7), steps(18.8, 22.4, 7, "шаг эхо", .5), cue(22.6, "цепи", .7), cue(23.4, "папка", .9), cue(29.6, "бумага", .5), cue(35.0, "крестик звяк", .6)
cue(38.0, "глухой удар", 1.), cue(38.05, "свет трещит", .6), cue(38.3, "пыль сыплется", .6), cue(39.2, "глухой удар", .7)

# --------------------------------------------------------------- снаружи и офис
WALK = dict(foot=1., arp=8, aro=6, arb=18, alp=8, alo=6, alb=18)


def a_fbi():
    """Город тёмный, светится одно здание ФБР. 1DEX1 идёт к входу один."""
    SS.E.need("city")
    A = Act("std", [(-.5, dict(WALK, x=-44.6, y=-1.6, yaw=140, hp=10, cp=6)), (3.6, dict(x=-41.0, y=2.7, hp=6))], -.5, 3.6, skin="dex", vest=True, seed=1)
    B = [Act("std", [(-.5, dict(WALK, x=x, y=y, yaw=w, run=r)), (3.6, dict(x=x + dx, y=y + dy))], -.5, 3.6, skin=k, seed=i) for i, (k, x, y, w, dx, dy, r) in enumerate((("cop3", -36.6, 6.4, 100, 5.6, 1.0, .0), ("cop8", -30.5, 2.6, 250, -7.5, 2.6, 1.), ("agent2", -33.0, 9.4, 205, -3., -5.0, 0.)))]
    c = Cam((0., dict(eye=(-46.8, -3.7, 1.40), tgt=(-10., 24., 12.5), fov=67)), (3.4, dict(eye=(-46.0, -2.9, 1.75), tgt=(-9., 24., 11.0), fov=64)), hand=.5, seed=3)

    def f(t):
        S = dict(CITY, off=(0., 32., 58., -1), skyc=(.055, .066, .100))
        q = Frame(t, S, c.at(t)).add(A, *B)
        q.sp = [dict(p=(-47., -3., 10.), d=(.60, .74, .10), a=84, r=70, c=(520, 430, 310), soft=.9), dict(p=(-14., 1.5, 9.), d=(.52, .82, .16), a=96, r=60, c=(330, 270, 190), soft=.9)]
        q.L = [((-44.6, -2.2, 3.0), 7., (5.5, 4.9, 4.0), .4), ((-39., 2.6, 2.4), 5., (1.6, 2.2, 4.2), .4)]
        q.gl += [P.rainy(t, q.c["eye"], 1800, k=.6), SS.halos(S["off"], .10, .9, 90., q.c["eye"])]
        return q.out(dict(expo=1.5, con=.16, shad=(0, .001, .004), black=float(1 - ss(t, 0., .3))), L=(-.5, -.35, .8))
    return f


OFF = dict(SS.ROOM, name="lobby", haze=.006, svol=.6, emk=1.1, blk=2.1, skyc=(.20, .205, .215), gnd=(.10, .10, .10))
DK = np.array([6., -2.5, 0])                                        # стол Джони


def jonydesk(t=0., pistol=True, box=True, fall=None):
    """Стол Джони: рамка с фиолетовым пистолетом, коробка печенья, кружка. → (предметы, коробочки)"""
    B = SS.E.B
    W, D = [], []

    def b(p, h, lay, R=np.eye(3), wet=.1):
        M = np.eye(4)
        M[:3, :3] = R * (np.array(h) * 2)[None]
        M[:3, 3] = DK + p
        D.append(blood.box(M, lay, wet, .5))
    y = .455
    b((.42, y + .005, 1.36), (.34, .012, .24), B("dark_oak_planks#c0a080"))      # рамка
    b((.42, y - .010, 1.36), (.30, .008, .20), B("gray_wool#5a4c74"))
    for a, h in (((.42, y - .02, 1.59), (.34, .016, .018)), ((.42, y - .02, 1.13), (.34, .016, .018)), ((.09, y - .02, 1.36), (.018, .016, .24)), ((.75, y - .02, 1.36), (.018, .016, .24))):
        b(a, h, B("gold_block"), wet=.4)
    if pistol:
        W.append(("jonypistol", SP.lay("jonypistol", DK + (.42, y - .055, 1.36), (1, 0, .0), (0, -1, 0), .82)))
    if box:
        T = np.eye(4) if fall is None else fall
        c0 = DK + (-.56, -.08, .775)
        for p, h, l in (((0, 0, .012), (.17, .13, .012), "red_concrete"), ((0, .125, .06), (.17, .008, .06), "red_concrete"), ((0, -.125, .06), (.17, .008, .06), "red_concrete"), ((.165, 0, .06), (.008, .13, .06), "red_concrete"), ((-.165, 0, .06), (.008, .13, .06), "red_concrete"),
                        ((0, -.134, .06), (.10, .003, .03), "white_concrete")):
            M = np.eye(4)
            M[:3, :3] = np.diag(np.array(h) * 2)
            M[:3, 3] = p
            D.append(blood.box(T4(c0) @ T @ M, B(l), .1, .5))
        for i, (x, y_, z, a) in enumerate(((-.08, .04, .07, 20), (.06, -.03, .075, -30), (-.03, -.05, .10, 60), (.09, .06, .10, 100))):
            m = SP.lay("cookie", (x, y_, z), (np.cos(np.radians(a)), np.sin(np.radians(a)), .15), (0, .2, 1.), .62)
            W.append(("cookie", T4(c0) @ T @ m))
    for a, h in (((-.14, -.22, .84), (.045, .045, .060)),):         # кружка
        b(a, h, B("purple_concrete"))
        b(a + np.array([.058, 0, 0]), (.014, .010, .034), B("purple_concrete"))
        b(a + np.array([0, 0, .058]), (.036, .036, .004), B("brown_concrete"))
    return W, D


T4 = P.T4


def staff(t0=2., t1=11.):
    """Агенты: бегают с бумагами, говорят по телефонам."""
    A = []
    for i, (k, p, q, a, b, r) in enumerate((("agent1", (4.8, -4.4), (-4.7, -4.6), 2.8, 6.2, 1.), ("agent2", (4.2, 3.6), (-4.6, 3.4), 3.4, 7.4, 1.), ("agent3", (-3.4, 6.6), (-3.0, -7.0), 2.4, 9.0, 0.), ("agent4", (-1.3, -9.0), (-1.7, 5.6), 3., 10.5, 0.), ("cop6", (.0, 7.2), (-.3, 1.5), 4.4, 8., 0.), ("man2", (-4.4, -.6), (.4, -.4), 3.0, 6.4, 0.), ("man7", (4.7, 5.4), (4.6, -.9), 2.6, 7.6, 0.), ("cop9", (-3.7, -9.6), (-3.5, 2.), 2.4, 6.4, 1.))):
        y = np.degrees(np.arctan2(q[0] - p[0], -(q[1] - p[1])))
        A.append(Act("std", [(a, dict(WALK, x=p[0], y=p[1], yaw=y, run=r, foot=1. - r, hp=8 * r)), (b, dict(x=q[0], y=q[1]), "lin")], t0, t1, skin=k, seed=i + 3))
    for i, (k, x, y, w) in enumerate((("agent2", -5.2, -5.7, 30), ("agent1", 7.6, 1.0, 190), ("man3", -8.2, -1.0, 80), ("agent4", 9.6, -7.4, 185), ("man1", -6.1, .7, 175), ("cop5", 5.6, .7, 178), ("man5", -4.4, 2.6, 60), ("agent3", 4.6, 5.6, 250))):
        d = dict(x=x, y=y, yaw=w, hp=4, alp=10, alb=24, sf=.2, foot=1.)
        s_, _ = P.F.human(dict(SS.N0, **d))
        H = s_["M"][0][P.A_.HEAD]
        e = (H @ np.array([-6.6, -2.4, 25.6, 1.]))[:3]
        A.append(Act("std", [(t0, dict(d, R=tuple(e))), (t1, dict(yaw=w + 6))], t0, t1, skin=k, seed=i + 12, talk=[(3.2 + i * .4, 5. + i * .4), (6. + i * .3, 8.6)], left=lambda t, so: [infist(so, "R", "phone_on", (0, 0, .06), (0, .1, 1), (1, 0, 0), .8)]))
    return A


def dexwalk():
    k = [(3., dict(WALK, x=1.3, y=6.2, yaw=6, hp=10, cp=4)), (5.8, dict(x=2.5, y=-1.0, yaw=14)), (6.8, dict(x=4.0, y=-3.9, yaw=60)), (7.4, dict(x=5.25, y=-3.95, yaw=120)), (7.9, dict(x=5.75, y=-3.72, yaw=172, hy=-8, hp=4)), (8.3, dict(hy=-14, hp=2)), (9.4, dict(hy=-10, hp=10)), (10.2, dict(hp=14))]
    return Act("std", k, 3., 10.2, skin="dex", vest=True, seed=1)


def b_office():
    """Опенспейс: все бегают, звонят телефоны, 1DEX1 идёт сквозь них."""
    A, G = dexwalk(), staff()
    c = Cam((3.2, dict(eye=(2.5, -7.4, 1.62), tgt=(1.0, 4.6, 1.35), fov=50, ap=6, f=(1.4, 5, 1.5))), (6.4, dict(eye=(3.3, -9.0, 1.62), tgt=(2.6, -1.6, 1.34), fov=44, f=(3., -2., 1.5))), hand=.9, seed=5)

    def f(t):
        q = Frame(t, OFF, c.at(t)).add(A, *G)
        q.W, q.db = q.W + jonydesk()[0], jonydesk()[1]
        q.sp = [spot((1.5, -6.6, 3.8), (2., .5, 1.1), 74, 13, (24, 22.5, 19.5)), spot((-3.6, 6.6, 3.7), (-.5, -2, 1), 80, 16, (13, 15, 20))]
        q.L = [((2.4, -4.6, 2.6), 6., (1.8, 1.7, 1.55), .5), ((0, 3.4, 2.8), 6., (1.5, 1.45, 1.4), .5)]
        return q.out(dict(expo=1.1, con=.2, shad=(0, .001, .003)))
    return f


def c_desk():
    """Стол Джони: печенье, кружка, пистолет в рамке. 1DEX1 останавливается."""
    A, G = dexwalk(), staff()
    c = Cam((6.4, dict(eye=(4.35, -4.35, 1.98), tgt=(6.35, -2.2, 1.16), fov=48, ap=9, f=(6.3, -2.1, 1.3))), (7.6, dict(eye=(4.42, -4.15, 1.94), tgt=(6.35, -2.25, 1.20), fov=47)), (9.2, dict(eye=(4.62, -3.80, 1.86), tgt=(6.32, -2.3, 1.26), fov=43)), hand=.7, seed=7)

    def f(t):
        q = Frame(t, OFF, c.at(t)).add(A, *G)
        W, D = jonydesk()
        q.W += W
        q.db = D
        q.sp = [spot((5.2, -4.6, 3.8), (6.3, -2.2, 1.0), 54, 8, (8, 7.6, 6.8)), spot((8.6, -5.6, 3.7), (5.7, -3.4, 1.3), 60, 9, (9, 11, 16))]
        q.L = [((6.42, -2.65, 1.62), 1.1, (.22, .20, .26), .2)]
        return q.out(dict(expo=1.12, con=.2, shad=(0, .001, .003)))
    return f


# --------------------------------------------------------------------- кабинет
CR = np.array([-1.88, -.24, .80])


def talkers():
    p = CR + (.02, 0, .15)
    A = Act("std", [(8.8, dict(x=.9, y=-.2, yaw=-96, foot=1., hp=2, arp=30, arb=60, aro=2, alp=6, alb=16, Rl=(.16, .36, 1.12))), (9.9, dict(x=-1.0, y=-.46, yaw=-94, Rl=(.16, .38, 1.12))), (10.2, dict(x=-1.22, y=-.52)), (11.5, dict(hy=6, hp=6, Rl=(.18, .40, 1.16))), (12.6, dict(Rl=(.16, .42, 1.20), hp=2)),
                    (13.3, dict(x=-1.34, y=-.52, cp=20, hp=6, hy=4, R=tuple(p + (0, 0, .12)), sf=.35), "io"), (13.7, dict(R=tuple(p)), "in"), (14.1, dict(R=tuple(p))), (14.6, dict(cp=10, hp=4, R=tuple(p + (.22, .0, .16)))), (15.4, dict(cp=6, hp=2, free=True, arp=16, arb=30))], 8.8, 15.4, skin="dex", vest=True, seed=1, talk=[(9.6, T18)],
            left=lambda t, so: [infist(so, "R", "cross", (0, 0, .07), (0, .15, 1), (1, 0, 0))] if t < 13.72 else [("cross", SP.lay("cross", CR + (0, 0, .025), (-1., .22, 0)))])
    B = Act("std", [(8.8, dict(x=-3.24, y=-.2, z=.17, yaw=90, foot=0., dip=.345, lrp=88, lrb=86, llp=88, llb=90, lro=6, llo=6, cp=10, hp=16, hy=-4, arp=48, arb=46, aro=2, alp=50, alb=50, alo=2)), (9.6, dict(hp=-2)), (12.9, dict(hp=-4, hy=2)), (13.8, dict(hp=22, cp=14)), (15.4, dict(hp=24, cp=15))], 8.8, 15.4, skin="director", seed=8)
    return A, B


def d_director():
    """«Они забрали Джони…» — крестик ложится на стол Директору."""
    SS.E.need("office")
    A, B = talkers()
    c = Cam((8.9, dict(eye=(.35, 2.35, 1.66), tgt=(-2.2, -.5, 1.20), fov=50, ap=8, f=(-1.4, -.4, 1.3))), (13.0, dict(eye=(-.05, 1.95, 1.58), tgt=(-2.35, -.5, 1.14), fov=46)), hand=.6, seed=9)
    c2 = Cam((13.0, dict(eye=(-.95, .75, 1.28), tgt=(-2.45, -.35, 1.00), fov=44, ap=11, f=CR)), (15.2, dict(eye=(-1.10, .62, 1.22), tgt=(-2.55, -.32, 1.05), fov=40)), hand=.6, seed=10)

    def f(t):
        q = Frame(t, dict(SP.HOME, name="office"), (c if t < 13.0 else c2).at(t)).add(A, B)
        q.sp = [dict(p=(-.6, .8, 3.8), d=(-.48, -.30, -1), a=96, r=9, c=(15, 13, 10), soft=.8), dict(p=(1.2, -3.8, 3.0), d=(-.62, .72, -.30), a=60, r=9, c=(4.0, 5.2, 8.0), soft=.8)]
        q.L = [((-2.05, -1.12, 1.06), 2.2, (.55, .45, .25), .2), ((-1.4, 1.6, 1.9), 3.6, (1.0, .9, .74), .5), ((-3.9, -.2, 3.3), 3., (1.1, .92, .66), .4)]
        return q.out(dict(SP.FADE, expo=1.2))
    return f


def e_lift():
    """Лифт едет вниз: табло от 1 до −6, полосы света пробегают."""
    A = Act("std", [(15., dict(x=-.62, y=10.3, yaw=8, foot=1., hp=8, arp=2, arb=10, alp=2, alb=10)), (17., dict(hy=-10, hp=2)), (18.8, dict(hy=0, hp=6))], 15., 18.8, skin="dex", vest=True, seed=1)
    B = Act("std", [(15., dict(x=.66, y=10.45, yaw=-6, foot=1., hp=0, Rl=(-.02, .30, .92), Ll=(.04, .32, .90))), (16.6, dict(hy=16, hp=4)), (18.8, dict(hy=2))], 15., 18.8, skin="director", seed=8)
    c = Cam((15.2, dict(eye=(-.25, 8.95, 1.42), tgt=(.02, 11.4, 1.78), fov=66, ap=5, f=(0, 10.3, 1.5))), (18.6, dict(eye=(.12, 8.90, 1.46), tgt=(.02, 11.4, 1.80), fov=62)), hand=.6, seed=11, shake=[(18.3, .6, 7)])

    def f(t):
        q = Frame(t, dict(OFF, blk=.0, emk=.85, haze=.02, skyc=(.03, .032, .036), gnd=(.02, .02, .02)), c.at(t)).add(A, B)
        for x in (-1.42, 1.42):                                     # створки закрыты
            q.db.append(blood.box(np.diag([2.84, .06, 3.0, 1.]) @ np.eye(4) + np.array([[0, 0, 0, x], [0, 0, 0, 8.62], [0, 0, 0, 1.5], [0, 0, 0, 0]]), SS.E.B("iron_block#a9aeb4"), .3, .6))
        n = int(np.clip((t - 15.2) / 3.0 * 7, 0, 6))
        s = ("1", "-1", "-2", "-3", "-4", "-5", "-6")[n]
        q.gl.append(digits(s, (0, 11.86, 2.86), (1, 0, 0), (0, 0, 1), .042, k=1.2))
        q.db.append(blood.box(np.diag([.62, .03, .44, 1.]) + np.array([[0, 0, 0, 0], [0, 0, 0, 11.91], [0, 0, 0, 2.86], [0, 0, 0, 0]]), SS.E.B("black_concrete"), .3, .3))
        z = 3.2 - 3.6 * (((t - 15.2) / 3.0 * 7) % 1) if t < 18.2 else 9.
        q.L = [((0, 10.0, 3.3), 4.4, (3.0, 2.6, 2.1), .5), ((0, 8.85, z), 2.6, (1.2, 1.4, 1.8), .2), ((0, 11.6, 2.8), 1.6, (.9, .06, .05), .2), ((0, 9.2, 1.3), 2.8, (.8, .76, .7), .4)]
        return q.out(dict(expo=1.12, con=.2, shad=(0, .001, .003)))
    return f


# ----------------------------------------------------------------------- архив
ARCH = dict(SS.ROOM, haze=.026, svol=1.4, emk=1., blk=.62, skyc=(.030, .034, .042), gnd=(.016, .016, .018))
TB = np.array([-1.15, 27.34, .945])                                  # папка на столе


def lamps(t):
    return flick(t, [(38.0, 38.9), (39.2, 39.6)])


def pair():
    """1DEX1 и Директор: идут по архиву, стоят у стола с папкой."""
    A = Act("std", [(18.4, dict(WALK, x=-.72, y=19.2, yaw=180, hp=2)), (22.4, dict(x=-.80, y=25.6, hy=-10), "lin"), (22.8, dict(x=-1.2, y=26.2)), (23.6, dict(x=-1.56, y=26.80, yaw=176, hp=22, cp=8, arp=6, arb=14)), (28.6, dict(hy=-10, hp=22)), (29.4, dict(R=tuple(TB + (.05, -.13, .11)), cp=16, hp=24, yaw=172)), (30.4, dict(hy=-44, hp=0, R=tuple(TB + (.05, -.14, .14)))), (32.9, dict(hy=-48, hp=-2)),
                    (33.6, dict(free=True, arp=10, arb=20, cp=4)), (34.8, dict(hp=16, hy=-34)), (35.4, dict(Rl=(.10, .44, 1.10), hp=18)), (35.9, dict(Rl=(.06, .44, 1.14))), (36.6, dict(Rl=(.10, .22, 1.50), Ll=(-.10, .22, 1.50), hp=14, hy=-10)), (37.2, dict(Rl=(.08, .26, 1.28), Ll=(-.08, .26, 1.28), hp=20)),
                    (37.8, dict(free=True, freeL=True, arp=8, arb=16, alp=8, alb=16, hp=12)), (38.3, dict(hp=-30, hy=10), "out"), (40., dict(hp=-26, hy=-14))], 18.4, 40., skin="dex", vest=True, seed=1, talk=[(29.9, T20)],
            left=lambda t, so: ([infist(so, "R", "cross", (0, 0, -.06), (0, .1, 1), (1, 0, 0), .8)] if 35.75 < t < 37.2 else [neck(so, t)] if t >= 37.2 else []))
    B = Act("std", [(18.4, dict(WALK, x=.52, y=19.6, yaw=180)), (22.4, dict(x=.30, y=26.0), "lin"), (22.9, dict(x=-.35, y=26.6)), (23.8, dict(x=-.62, y=26.82, yaw=186, hp=18, cp=8)), (24.6, dict(L=tuple(TB + (-.12, -.06, .13)), cp=18, hy=4)), (25.8, dict(L=tuple(TB + (-.20, .0, .13)), hp=20)), (27.4, dict(L=tuple(TB + (.12, .0, .13)), cp=18)), (28.6, dict(L=tuple(TB + (.24, .02, .13)))), (29.4, dict(freeL=True, alp=8, alb=20, cp=4)),
                    (30.4, dict(hy=40, hp=8)), (32.6, dict(yaw=196, hy=34, hp=0)), (33.3, dict(hp=4, Ll=(-.14, .26, .90))), (34.6, dict(Ll=(-.16, .40, 1.10), hp=2)), (35.4, dict(Ll=(-.24, .54, 1.12), hy=38)), (35.9, dict(Ll=(-.22, .50, 1.08))), (36.5, dict(freeL=True, alp=6, alb=16)), (38.3, dict(hp=-28, hy=0), "out"), (40., dict(hp=-24, hy=18))], 18.4, 40., skin="director", seed=8, talk=[(24.0, T19), (33.4, T21)],
            left=lambda t, so: [infist(so, "L", "cross", (0, 0, -.06), (0, .1, 1), (1, 0, 0), .8)] if 33.4 < t <= 35.75 else [])
    return A, B


def fold():
    return ("folderopen", SP.lay("folderopen", TB, (.04, 1., 0), (0, 0, -1)))


def common(q, t, k):
    q.sp = [spot((-.4, 24.6, 4.4), (-1.1, 27.2, 1.0), 70, 10, np.array([16, 15.4, 13.6]) * k), spot((1.8, 22.2, 3.4), (-1., 27.2, 1.4), 50, 10, np.array([9, 11.5, 17]) * k)]
    q.L = [((0, 28.4, 3.6), 5., (2.2, .16, .12), .3), ((-1.2, 27.0, 1.9), 2.6, tuple(np.array([.55, .52, .46]) * k), .4)]
    q.gl.append(fx.motes(t, q.c["eye"], np.array(q.c["tgt"]) - q.c["eye"], col=(.9, .9, .95), k=.4))


def f_walk():
    """Архив: бесконечные шкафы, в конце шкаф 667 в цепях под красной лампой."""
    A, B = pair()
    c = Cam((18.6, dict(eye=(.25, 16.4, 2.5), tgt=(-.05, 29.6, 1.20), fov=42, ap=4, f=(0, 21, 1.4))), (22.8, dict(eye=(.10, 22.6, 2.35), tgt=(-.05, 29.6, 1.35), fov=42, f=(0, 29, 1.4))), hand=.6, seed=13)

    def f(t):
        k = .86 + .14 * lamps(t)
        q = Frame(t, dict(ARCH, haze=.032), c.at(t)).add(A, B)
        common(q, t, k)
        q.W.append(("folder", SP.lay("folder", TB, (.04, 1., 0), (0, 0, -1))))
        q.L += [((0, 21., 3.8), 5., (1.3, 1.35, 1.5), .4)]
        q.sm.append(fog(40, (-2.2, 20, .05), (2.2, 30, .4), (.5, 1.2), (.030, .034, .042), .26, 2))
        return q.out(dict(expo=1.2, con=.18, shad=(0, .001, .004)))
    return f


def g_folder():
    """От лица 1DEX1: рисунки четырёх рогатых, фото пятерых, лицо пятого зачёркнуто."""
    l_, r_ = TB + (-.20, .02, .0), TB + (.20, .06, .0)
    c = Cam((22.8, dict(eye=(-1.42, 26.80, 1.76), tgt=TB + (-.02, .0, 0), fov=52, ap=6)), (24.4, dict(eye=(-1.42, 26.88, 1.60), tgt=l_, fov=42)), (26.2, dict(eye=(-1.40, 26.92, 1.50), tgt=l_ + (.03, 0, 0), fov=38)), (27.3, dict(eye=(-1.18, 26.94, 1.44), tgt=r_, fov=38)), (29.6, dict(eye=(-1.08, 26.98, 1.38), tgt=r_ + (.05, .06, 0), fov=32)), hand=.7, seed=15)

    def f(t):
        q = Frame(t, ARCH, c.at(t))
        common(q, t, 1.)
        k = float(ss(t, 23.2, 23.7))                                # папка раскрывается
        q.W.append(fold() if k > .02 else ("folder", SP.lay("folder", TB, (.04, 1., 0), (0, 0, -1))))
        if .02 < k < 1:
            a = np.pi * k
            R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
            M = np.eye(4)
            M[:3, :3] = R * (np.array([.40, .45, .006]))[None]
            M[:3, 3] = TB + (0, 0, .012) + R @ np.array([.20, 0, 0])
            q.db.append(blood.box(M, SS.E.B("oak_planks#d0a468"), .1, .3))
        q.L += [(tuple(TB + (.0, -.25, .75)), 1.6, (.7, .64, .54), .3)]
        return q.out(dict(expo=1.15, con=.16, shad=(0, .001, .003)))
    return f


def h_torn():
    """«А почему последняя страница вырвана?»"""
    A, B = pair()
    c = Cam((29.6, dict(eye=(-1.42, 28.90, 1.62), tgt=(-1.05, 26.85, 1.24), fov=50, ap=9, f=(-1.2, 26.8, 1.5))), (33.2, dict(eye=(-1.36, 28.72, 1.58), tgt=(-1.05, 26.85, 1.28), fov=48)), hand=.6, seed=17)

    def f(t):
        q = Frame(t, ARCH, c.at(t)).add(A, B)
        common(q, t, 1.)
        q.W.append(fold())
        q.L += [((-1.1, 28.5, 1.9), 3., (.85, .8, .72), .4)]
        q.db += cord(A.sol(t)[0]) if t > 37.2 else []
        return q.out(dict(expo=1.2, con=.18, shad=(0, .001, .003)))
    return f


def i_cross():
    """«Её вырвали до меня. Не снимай.» Крестик на шее. Наверху удар, пыль, лампы мигают."""
    A, B = pair()
    c = Cam((33.2, dict(eye=(-1.55, 28.55, 1.58), tgt=(-.82, 26.85, 1.34), fov=42, ap=10, f=(-.7, 26.8, 1.5))), (35.2, dict(eye=(-1.42, 28.45, 1.55), tgt=(-.98, 26.85, 1.30), fov=42, f=(-1.1, 27.1, 1.2))), (36.6, dict(eye=(-1.10, 28.35, 1.48), tgt=(-1.45, 26.80, 1.36), fov=40, f=(-1.5, 26.8, 1.4))), (37.8, dict(eye=(-1.12, 28.30, 1.46), tgt=(-1.47, 26.80, 1.36), fov=39)),
            (38.5, dict(eye=(-1.05, 28.9, 1.10), tgt=(-1.05, 26.80, 1.66), fov=54), "out"), (40., dict(eye=(-1.05, 28.95, 1.06), tgt=(-1.05, 26.80, 1.72), fov=55)), hand=.6, seed=19, shake=[(38.0, 1.6, 4), (39.2, 1.1, 4)])
    g = np.random.default_rng(8)
    pd = [(np.array([g.uniform(-2.4, 1.2), g.uniform(25.4, 28.0), 4.9]), g.uniform(0, .35), i) for i in range(16)]

    def f(t):
        k = float(lamps(t))
        q = Frame(t, dict(ARCH, emk=k, blk=.62 * k), c.at(t)).add(A, B)
        common(q, t, .25 + .75 * k)
        q.W.append(fold())
        q.L += [((-1.1, 28.5, 1.9), 3., tuple(np.array([.95, .9, .8]) * (.4 + .6 * k)), .4)]
        if t > 37.2:
            q.db += cord(A.sol(t)[0])
        for p, d, i in pd:                                          # пыль с потолка
            for t0 in (38.0 + d, 39.2 + d):
                a = t - t0
                if 0 < a < 2.2:
                    n = 7
                    r = np.random.default_rng(i)
                    z = p + r.normal(size=(n, 3)) * (.10, .10, .25) - np.array([0, 0, 1.0 * a + .9 * a * a])
                    m = z[:, 2] > .1
                    q.sm.append(np.hstack([z, np.full((n, 1), .07 + .16 * a), np.full((n, 3), .16), np.full((n, 1), .30 * (1 - a / 2.2)), r.uniform(0, 9, (n, 1)), r.uniform(0, 6, (n, 1)), np.zeros((n, 1)), np.full((n, 1), 1.4)])[m])
                    for j in range(5):                              # крошки бетона
                        h = p[2] - 4.9 * (a - .03 * j) ** 2 if a > .03 * j else 9
                        if .02 < h < 5:
                            M = np.diag([.022, .022, .022, 1.])
                            M[:3, 3] = (p[0] + .12 * r.normal(), p[1] + .12 * r.normal(), h)
                            q.db.append(blood.box(M, SS.E.B("light_gray_concrete#9aa3aa"), .1, .3))
        return q.out(dict(expo=1.2, con=.18, shad=(0, .001, .003), black=float(ss(t, 39.65, 39.95))))
    return f


SHOTS = [("s4_01", 0., 3.4, a_fbi), ("s4_02", 3.4, 6.4, b_office), ("s4_03", 6.4, 9.0, c_desk), ("s4_04", 9.0, 15.2, d_director), ("s4_05", 15.2, 18.6, e_lift), ("s4_06", 18.6, 22.8, f_walk), ("s4_07", 22.8, 29.6, g_folder), ("s4_08", 29.6, 33.2, h_torn), ("s4_09", 33.2, 40.0, i_cross)]
END = 40.0
