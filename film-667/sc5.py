"""Сцена 5 «Сбор»: Магистр звонит троим, доспех в витрине, крестоносцы в сборе."""
import numpy as np
import blood
import fx
import guns
import models
import places as PL
import play as P
import scenes_places as SP
import scenes_still as SS
from play import Act, Cam, Frame, bx, cue, ear, flick, fog, gun, infist, kf, say, spot, ss, steps, wob
from scenes_places import FADE, GYM, HOME, SIT, lay, tip, wire

P.scene("5")
T22 = say(22, 6.9)
T23 = say(23, 8.75)
T24 = say(24, 13.6)
T25 = say(25, 20.5)
T26 = say(26, 34.0)
T27 = say(27, 35.3)
cue(0., "телевизор", .5, d=3.4), cue(.9, "глаза открылись", .35), cue(2.2, "гудки", .4), cue(3.4, "кухня гул", .5, d=2.6), cue(4.3, "звонит телефон", .5, pan=-.4), cue(3.98, "нож по доске", .9), cue(4.88, "нож по доске", .9), cue(6.4, "сняли трубку", .6)
cue(8.2, "кухня гул", .5, d=4.4), cue(11.0, "коробка", .7), cue(11.7, "сердце", .3), cue(12.6, "зал гул", .35, d=6.2), cue(13.15, "сняли трубку", .8, pan=-.4), cue(16.4, "бег", .5, d=2.4), cue(16.6, "дети бегут", .6)
cue(18.8, "гудки", .4), cue(19.6, "дыхание в шлеме", .7), cue(21.4, "дыхание в шлеме", .6), cue(22.45, "стук в дверь", .9), cue(24.2, "шаги в доспехе", .8), cue(24.9, "шаги в доспехе", .8), cue(26.2, "трубка вниз", .5)
cue(28.0, "панель сдвинута", .9), cue(28.8, "свет загорелся", .7), cue(31.9, "патрон в руке", .6), cue(32.8, "зарядить патроны", .9), cue(37.4, "зарядить патроны", .7), steps(38.4, 39.7, 4, "шаги в доспехе", .9)

NEWS = [(7, 9, 5, .5), (24, 17, 4, .8), (68, 8, 5, 1.05), (84, 15, 4, 1.3)]


def tv_eyes(t, k=1.):
    """На экране загораются четыре пары глаз."""
    o, px = [], 2.16 / 96
    for x, y, d, t0 in NEWS:
        a = float(ss(t, t0, t0 + .08)) * k
        for i in (x + 1.5, x + d + 1.5):
            o.append([3.90, -.9 + 48 * px - i * px, 1.55 + 27 * px - (y + 1) * px, .06, 0, 0, 0, 0, 1.3 * a, 1.4 * a, 1.5 * a, 0])
    return o


def a_news():
    """Из-за плеча Магистра: новости, студия гаснет, глаза. Он берёт телефон."""
    SS.E.need("room")
    b = dict(SIT, x=-.60, y=-.90, yaw=90, cp=2, hp=4, arp=30, aro=13, arb=42, alp=34, alo=13, alb=44)
    e = dict(b, cp=4, hp=6, hy=4)
    A = Act("std", [(-.5, dict(b, hold=((.13, .40, .84), (0, .55, .84), (0, 1, -.6)))), (1.4, dict(hp=2)), (2.1, dict(hp=20, hold=((.10, .42, .94), (0, .35, .94), (0, 1, -.4)))), (2.7, dict(hp=18)), (3.6, dict(e, hold=ear(e)))], -.5, 3.6, w="phone_on", skin="master_home", seed=4)
    c = Cam((0., dict(eye=(-2.55, .10, 1.66), tgt=(3.6, -1.15, 1.30), fov=48, ap=8, f=(3.9, -.9, 1.5))), (3.6, dict(eye=(-2.05, .02, 1.58), tgt=(3.6, -1.10, 1.30), fov=45)), hand=.5, seed=2)

    def f(t):
        q = Frame(t, HOME, c.at(t)).add(A)
        k = 1 + .12 * wob(t, 3, 8.)
        q.sp = [dict(p=(3.7, -.9, 1.55), d=(-1, 0, -.10), a=120, r=9, c=tuple(np.array([4.2, 5.4, 8.6]) * k), soft=.7)]
        q.L = [((1.2, 1.8, 2.6), 5., (.8, .66, .48), .5), ((-1.9, .4, 2.0), 3., (.5, .46, .42), .5)]
        q.gl.append(tv_eyes(t))
        return q.out(dict(FADE, expo=1.2, black=float(1 - ss(t, 0., .35))))
    return f


# ---------------------------------------------------------------------- Повар
KIT = dict(SS.ROOM, name="kitchen", haze=.012, svol=1., emk=1., blk=.8, skyc=(.05, .046, .042), gnd=(.03, .026, .022))
KL = [((-2., 3.5, 1.6), 5., (4.5, 1.8, .4), .3), ((.5, -.7, 1.9), 3.6, (1.5, 1.3, 1.1), .5), ((-1.7, -.6, 2.0), 3.6, (1.5, 1.35, 1.2), .5), ((3.6, .4, 2.8), 4., (.9, .66, .4), .4)]
KS = [dict(p=(.3, .1, 3.1), d=(.02, .08, -1), a=110, r=6, c=(8.4, 6.6, 4.6), soft=.7), dict(p=(-2., 4.2, 1.5), d=(.25, -1, -.05), a=120, r=9, c=(20, 9, 2.6), soft=.6)]
ZT = np.eye(4)
ZT[:3, :3] = models.rot("z", 45)
ZT[:3, 3] = PL.PIE - ZT[:3, :3] @ PL.PIE
PIES = {}


def pie(k):
    """Пицца, разрезанная под 45°: k 0 целая … 1 кусок отодвинут."""
    k = round(float(k), 2)
    if k not in PIES:
        W, B, _ = SP.pie(.004 + .085 * k, 3, -4. * k)
        PIES[k] = [(n, ZT @ m) for n, m in W], P.xf(B, ZT) if k > .06 else []
    return PIES[k]


def oven(t):
    """Огонь в печи."""
    g = np.random.default_rng(1)
    n = 40
    v = (g.random(n) + t * g.uniform(.7, 1.6, n)) % 1.
    f = np.hstack([np.stack([-2.35 + g.uniform(-.45, .5, n) + .05 * np.sin(7 * t + v * 9), 4.8 + g.uniform(-.3, .3, n), 1.12 + v * .55], 1), (.10 * (1 - v) + .02)[:, None], np.zeros((n, 4)), np.array([3.4, 1.3, .25]) * ((1 - v) ** 1.2)[:, None], np.zeros((n, 1))])
    W = []
    for i, x in enumerate((-2.62, -2.30, -1.98)):
        m = np.eye(4)
        m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = (0, 1.1, 0), (0, 0, 1.15), (-1.1, 0, 0), (x + .1, 4.75 + .12 * i, 1.08)
        W.append((f"flame{(i * 3 + int(t * 14)) % guns.FN}", m))
    return f, W


def steam(t, k=.10):
    c = PL.PIE
    r = np.random.default_rng(5)
    n = 26
    u = (r.random(n) + t * r.uniform(.25, .45, n)) % 1.
    p = np.stack([c[0] + r.uniform(-.26, .26, n) + .05 * np.sin(3 * t + 7 * u), c[1] + r.uniform(-.24, .24, n), c[2] + .05 + .62 * u], 1)
    return np.hstack([p, (.04 + .12 * u)[:, None], np.tile((.30, .27, .23), (n, 1)), (k * np.sin(np.pi * u))[:, None], r.uniform(0, 9, (n, 1)), r.uniform(0, 6, (n, 1)), np.zeros((n, 1)), np.full((n, 1), 1.2)])


def kitchen(q, t, boxlid=0.):
    f, W = oven(t)
    lw, lb = SP.lid(boxlid)
    q.W += W + SP.table() + lw
    q.db += lb
    q.gl += [f, fx.motes(t, q.c["eye"], np.array(q.c["tgt"]) - q.c["eye"], col=(1., .85, .65), k=.6)]
    q.sp, q.L = list(KS), list(KL)
    q.sm.append(steam(t))


def b_cut():
    """Повар режет пиццу двумя ударами, крест-накрест: куски расходятся, тянется сыр."""
    SS.E.need("kitchen")
    c0 = PL.PIE
    u1, u2 = np.array([-.7071, -.7071, 0]), np.array([.7071, -.7071, 0])
    dn = (0, 0, -1.)
    h = lambda u, z, d=(0, 0, 0): (tuple(c0 - u * .40 + np.array([0, 0, z]) + d), tuple(u + (0, 0, .0 if z < .1 else .45)), dn, dict(world=True, ew=2.))      # noqa: E731
    b = dict(x=-.60, y=1.42, yaw=0, cp=34, hp=8, sf=.3, alp=30, alb=50, L=tuple(c0 + (.56, .42, .02)))
    A = Act("std", [(3.0, dict(b, hold=h(u1, .50))), (3.78, dict(hold=h(u1, .52))), (3.98, dict(cp=38, hold=h(u1, .035)), "in"), (4.12, dict(hold=h(u1, .035, u1 * .05))), (4.45, dict(cp=34, hold=h(u2, .46))), (4.70, dict(hold=h(u2, .50))), (4.88, dict(cp=38, hold=h(u2, .035)), "in"), (5.05, dict(hold=h(u2, .035, u2 * .05))),
                    (5.35, dict(cp=30, hold=h(u2, .30, (.15, .1, 0)))), (6.2, dict(cp=26, hy=18, hold=h(u2, .26, (.24, .12, 0))))], 3.0, 6.2, w="pizzaknife", skin="cook_work", seed=5, size=(1.13, 1.))
    c = Cam((3.4, dict(eye=(-.10, -1.18, 1.86), tgt=(-.62, .46, 1.05), fov=46, ap=10, f=c0)), (4.9, dict(eye=(-.16, -1.00, 1.74), tgt=(-.60, .40, 1.03), fov=44)), (6.1, dict(eye=(-.24, -.74, 1.56), tgt=(-.60, .24, 1.00), fov=42)), hand=.5, seed=4, shake=[(3.98, .5, 9), (4.88, .6, 9)])

    def f(t):
        q = Frame(t, KIT, c.at(t)).add(A)
        kitchen(q, t)
        W, B = pie(float(ss(t, 4.98, 5.7)))
        q.W += W
        q.db += B
        for t0 in (3.98, 4.88):                                     # мука подпрыгивает
            q.sm.append(fx.puffs(t, t0, c0 + (0, .1, .0), n=10, r=.35, speed=.5, up=.3, life=.7, size=(.03, .16), col=(.40, .37, .33), al=.25, seed=int(t0 * 10)))
        return q.out(dict(FADE, expo=1.15))
    return f


def panel(o):
    """Чёрная панель закрывает витрину; o — насколько сдвинута вправо."""
    cx, cy = PL.CASE
    return [bx((cx + .53, cy + o, 1.32), (.016, 1.06, 1.31), "black_concrete", wet=.35), bx((cx + .575, cy - .72 + o, 1.30), (.03, .016, .22), "iron_block#a8acb2", wet=.4)]


def c_call():
    """Магистр: «Он вернулся.»"""
    SS.E.need("room")
    e = dict(SIT, x=-.60, y=-.90, yaw=90, cp=2, hp=5, hy=8, alp=36, alo=13, alb=46)
    A = Act("std", [(6.0, dict(e, hold=ear(e))), (6.7, dict(e, hp=8, hold=ear(dict(e, hp=8)))), (8.3, dict(e, hp=2, hy=5, hold=ear(dict(e, hp=2, hy=5))))], 6.0, 8.3, w="phone_on", skin="master_home", seed=4, talk=[(6.9, T22)])
    c = Cam((6.1, dict(eye=(1.55, .72, 1.34), tgt=(-1.05, -1.00, 1.14), fov=46, ap=10, f=(-.6, -.9, 1.3))), (8.3, dict(eye=(1.18, .46, 1.34), tgt=(-1.0, -.98, 1.18), fov=43)), hand=.5, seed=5)

    def f(t):
        q = Frame(t, HOME, c.at(t)).add(A)
        q.db += panel(0.)
        q.sp = [dict(p=(3.6, -.9, 1.55), d=(-1, 0, -.06), a=110, r=9, c=tuple(np.array([5.2, 6.6, 10.]) * (1 + .12 * wob(t, 3, 8.))), soft=.7)]
        q.L = [((-2.0, 1.9, 1.3), 5., (1.9, 1.35, .8), .3), ((1.2, 1.2, 2.6), 5., (.9, .78, .60), .5), ((-4.6, -2.98, 1.95), 2.2, (.35, .30, .22), .3)]
        return q.out(dict(FADE, expo=1.2))
    return f


def d_cook():
    """«Я только тесто поставил.» Открывает коробку: четыре ствола."""
    SS.E.need("kitchen")
    e = dict(x=-.30, y=1.44, yaw=-6, cp=15, hp=10, hy=16, sf=.3)
    e2 = dict(e, cp=30, hp=16, hy=20)
    hand = lambda a, u=.30: tuple(PL.BOX + (-.47, .46, 2 * PL.BOXH) + models.rot("x", a) @ np.array([0, -u, .02]))      # noqa: E731
    A = Act("std", [(8.0, dict(e, alp=8, alb=20, hold=ear(e, "handset"))), (9.6, dict(hp=14, hy=8, hold=ear(dict(e, hp=14, hy=8), "handset"))), (10.6, dict(e2, hold=ear(e2, "handset"), L=hand(0))), (11.0, dict(L=hand(-14))), (11.35, dict(L=hand(-62))), (11.65, dict(L=hand(-100))), (12.1, dict(freeL=True, alp=20, alb=40, cp=18)), (12.8, dict(hp=20))], 8.0, 12.8, w="handset", skin="cook_work", seed=5, size=(1.13, 1.), talk=[(8.75, T23)])
    G = ("sg_cook", lay("sg_cook", PL.BOX + (0, 0, .062), (-.93, .36, 0)))
    W, B = pie(1.)
    c = Cam((8.2, dict(eye=(.62, -1.75, 1.88), tgt=(-.18, 1.2, 1.44), fov=44, ap=9, f=(-.3, 1.3, 1.6))), (10.4, dict(eye=(.80, -1.85, 1.92), tgt=(.02, 1.0, 1.36), fov=44)), (11.7, dict(eye=(.78, -1.30, 1.98), tgt=(.40, .42, 1.04), fov=44, f=PL.BOX)), (12.8, dict(eye=(.72, -1.02, 1.86), tgt=(.52, .34, 1.02), fov=42)), hand=.5, seed=6)

    def f(t):
        q = Frame(t, KIT, c.at(t)).add(A)
        kitchen(q, t, kf(t, [(10.6, 0.), (11.0, -14.), (11.35, -62.), (11.65, -100.), (11.8, -106.), (12.0, -104.)]))
        q.W += W + [G]
        q.db += B + wire([tip(next(m for n, m in q.W if n == "handset"), -.19), (-1.5, 2.2, .9)], sag=.30, n=220, loops=22)
        q.L += [(tuple(PL.BOX + (-.1, -.3, .7)), 1.5, tuple(np.array([1.3, 1.1, .85]) * float(ss(t, 11.1, 11.7))), .3)]
        return q.out(dict(FADE, expo=1.15))
    return f


# -------------------------------------------------------------------- Учитель
G1, G2 = ((.20, .42, 1.08), (-.12, .42, .90), (0, .90, -.42)), ((.24, .40, 1.02), (-.16, .58, .80), (0, .80, -.58))
SH, LO = ((.36, .26, 1.16), (.14, -.46, .88), (0, .88, .46)), ((.36, .24, .88), (-.10, .80, -.40), (0, -.40, -.90))
TH, UP = ((.12, .38, .96), (.30, .46, .84), (0, .90, -.40)), ((.34, .34, .98), (.22, .12, .96), (0, 1., 0))
RUN = ((.38, .20, .92), (.05, .72, .62), (0, .62, -.72))
KIDS = (("kid1", -3.95, 1.2, -44, G1, dict(cp=2, hy=-10), 1), ("kid7", -2.81, 1.0, -42, LO, dict(hy=-14, sf=.3), 3), ("kid2", -1.67, 1.2, -40, TH, dict(tw=1., cp=6, cy=10, hy=-28, sf=.36), 5), ("kid4", -.30, 1.9, -46, UP, dict(hy=-14), 6),
        ("kid3", -5.0, 3.3, -30, G2, dict(sf=.3, hy=-10), 0), ("kid6", -3.2, 3.0, -38, SH, dict(hy=-10), 2), ("kid8", -1.60, 3.2, -42, G1, dict(hy=-10), 4), ("kid5", -.05, 3.5, -46, LO, dict(hy=-12, sf=.3), 7))


def kids():
    A = []
    for k, x, y, yaw, h, d, i in KIDS:
        gx, gy = -7.6, 3.05 + .12 * (i % 3 - 1)
        L = np.hypot(gx - x, gy - y)
        w = np.degrees(np.arctan2(gx - x, -(gy - y)))
        w = yaw + (w - yaw + 180) % 360 - 180
        t1 = 17.05 + .37 * i                                        # выбегают по одному
        t0 = max(15.9, t1 - L / 3.5 - .25)
        h2 = LO if h is not LO else G1
        A.append(Act("std", [(12.0, dict(d, x=x, y=y, yaw=yaw, hold=h, foot=1.)), (14.6 + .06 * i, dict()), (15.2 + .06 * i, dict(tw=0., hold=h2, hp=-6)), (max(t0, 15.95), dict(yaw=yaw, hy=0)), (max(t0, 15.95) + .45, dict(yaw=w, hold=RUN, run=1., foot=0., cp=8, x=x + (gx - x) * .10, y=y + (gy - y) * .10)), (t1, dict(x=gx, y=gy), "lin")], 12.0, 19.0, w="woodsword", skin=k, seed=i, ew=1., size=(.68, 1.22), stride=1.7))
    return A


def sensei():
    p = PL.PHONE
    hk = (tuple(p + (.16, -.07, .02)), (0, .05, 1.), (-1, 0, 0), dict(world=True))
    e = dict(x=p[0] + .78, y=p[1] + .30, yaw=34, hy=30, hp=6, cy=-8, alp=8, alo=8, alb=20)
    return Act("std", [(12.0, dict(e, hold=ear(e, "handset"))), (12.7, dict(hold=ear(e, "handset"))), (13.15, dict(hy=52, hp=8, hold=hk)), (13.35, dict(hold=hk)), (13.8, dict(free=True, arp=14, arb=28, yaw=76, hy=6, hp=2, cy=0)), (15.0, dict(hy=-10)), (15.7, dict(hy=0, Rl=(.20, .48, 1.42), yaw=92, foot=1.)), (15.95, dict(Rl=(.10, .56, 1.50), hy=20)), (16.6, dict(Rl=(-.10, .54, 1.48))), (17.4, dict(free=True, arp=10, arb=20, hy=28)), (19., dict(hy=40))],
               12.0, 19.0, w=[(0, "handset"), (13.35, None)], skin="teach_gym", seed=6, talk=[(13.6, T24)])


def gymset(q, t, T_, K):
    q.add(T_, *K)
    for i in range(9):
        q.W.append(("woodsword", lay("woodsword", (-1.92 + i * .38, 9.68, .96), (0, 0, -1.), (0, -1., .10), 1.)))
    p = PL.PHONE
    if t >= 13.35:                                                  # трубка висит
        m = T_.sol(13.3)[0]["W"][0]
        q.W.append(("handset", m))
    h = next(m for n, m in q.W if n == "handset")
    q.db += wire([tip(h, -.19), p + (.02, .02, -.45), p + (.0, .0, -.20)], n=170, loops=24, amp=.016)
    q.sp = [dict(p=(-3.0, -3.6, 5.6), d=(-.10, .84, -.72), a=96, r=17, c=(34, 30, 24), soft=.8), dict(p=(6.6, 7.6, 5.0), d=(-.80, -.52, -.42), a=84, r=19, c=(46, 58, 88), soft=.7)]
    q.L = [((-4.6, -1.4, 2.0), 4.5, (1.2, 1.05, .85), .5)]


def e_teacher():
    """«Дети, урок окончен.» Учитель вешает трубку, дети замерли с мечами."""
    SS.E.need("gym")
    T_, K = sensei(), kids()
    c = Cam((12.6, dict(eye=(-3.95, -3.95, 1.20), tgt=(-3.95, 4.2, 1.78), fov=43, ap=5, f=(-5.4, 1.4, 1.4))), (15.8, dict(eye=(-3.7, -3.55, 1.22), tgt=(-4.25, 4.2, 1.72), fov=41)), hand=.5, seed=7)

    def f(t):
        q = Frame(t, GYM, c.at(t))
        gymset(q, t, T_, K)
        return q.out(dict(FADE, expo=1.35), L=(.3, .8, .5))
    return f


def f_kids():
    """«Домой бегом, свет не выключать.» Дети бегут мимо камеры."""
    SS.E.need("gym")
    T_, K = sensei(), kids()
    c = Cam((15.8, dict(eye=(-6.35, 5.05, .98), tgt=(-3.6, 1.3, 1.02), fov=54, ap=6, f=(-5.0, 2.6, .9))), (18.8, dict(eye=(-6.15, 5.20, 1.05), tgt=(-4.2, 1.2, 1.10), fov=52, f=(-6., 1.6, 1.3))), hand=.8, seed=8)

    def f(t):
        q = Frame(t, GYM, c.at(t))
        gymset(q, t, T_, K)
        q.sp[0] = spot((-6.0, 6.4, 4.6), (-4.4, 1.6, .7), 80, 13, (24, 21, 17))
        q.L = [((-5.6, 3.9, 1.9), 4., (1.0, .9, .72), .5)]
        return q.out(dict(FADE, expo=1.3), L=(.3, .8, .5))
    return f


# --------------------------------------------------------------------- Молчун
def g_third():
    """«Это я. Собирайся.» Дыхание в трубке. За окном гаснет город. Стук в дверь."""
    SS.E.need("room")
    e = dict(x=-1.05, y=-4.15, yaw=-8, cp=0, hp=4, hy=6, alp=-6, alo=10, alb=34, foot=1.)
    A = Act("std", [(18.6, dict(e, hold=ear(e))), (20.4, dict(hp=0, hold=ear(dict(e, hp=0)))), (22.0, dict(hp=6, hold=ear(dict(e, hp=6)))), (22.55, dict()), (22.8, dict(hy=-30, hold=ear(dict(e, hp=4, hy=-30)), hp=4)), (23.3, dict(yaw=-178, hy=0, hold=((.20, .36, 1.12), (0, .3, .95), (0, 1, -.3)))), (24., dict(hp=2))], 18.6, 24., w="phone_on", skin="master_home", seed=4, talk=[(20.5, T25)])
    c = Cam((18.8, dict(eye=(.25, -1.75, 1.52), tgt=(-1.25, -5.0, 1.36), fov=46, ap=7, f=(-1.05, -4.1, 1.5))), (22.4, dict(eye=(-.05, -2.05, 1.52), tgt=(-1.20, -5.0, 1.38), fov=44)), (23.4, dict(eye=(-.10, -2.0, 1.52), tgt=(-1.10, -4.6, 1.42), fov=42)), hand=.5, seed=9)

    def f(t):
        R = kf(t, [(18.8, 150., "lin"), (23.4, 34.)])
        q = Frame(t, dict(HOME, off=(0., 0., R, -1), blk=1.8), c.at(t)).add(A)
        q.sp = [spot((1.6, -.4, 2.7), (-1.05, -4.1, 1.3), 60, 9, (5.4, 4.6, 3.6)), spot((3.4, -2.2, 1.8), (-1.0, -4.1, 1.4), 60, 9, (2.4, 3.2, 5.2))]
        q.L = [((-.5, -2.9, 1.9), 3.4, (.75, .62, .46), .5)]
        q.gl.append(fx.motes(t, q.c["eye"], np.array(q.c["tgt"]) - q.c["eye"], col=(1., .85, .65), k=.3))
        return q.out(dict(FADE, expo=1.2))
    return f


def mute_sword(so, item="godsword"):
    """Меч Молчуна за спиной."""
    M = so["M"][0][P.A_.CHEST]
    u = lambda v: M[:3, :3] @ np.array(v, float)                     # noqa: E731
    Y = u((.20, .02, .97))
    Y /= np.linalg.norm(Y)
    X = u((0, 1., 0))
    X -= Y * (X @ Y)
    X /= np.linalg.norm(X)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = X, Y, np.cross(X, Y), (M @ np.array([-3., 7.4, 4.6, 1.]))[:3]
    return item, m


def h_door():
    """Молчун уже на пороге: трубка в руке, провод тянется к лифту. Меч длиннее двери, входит боком."""
    SS.E.need("room")
    x, y = PL.DOOR
    e = dict(x=x + .10, y=y + 1.62, yaw=-16, cp=52, hp=-36, hy=8, alp=20, alo=2, alb=24, sf=.15, foot=1.)
    e2 = dict(e, y=y + .95)
    e3 = dict(e, x=x + .02, y=y + .02, yaw=-20)
    up = ((.10, .46, 1.02), (.30, .30, .85), (0, 0, -1), dict(ew=.6))
    dn = ((.36, .40, 1.10), (.80, .10, .60), (0, 0, -1), dict(ew=.6))
    A = Act("mute", [(23.4, dict(e, hold=up)), (23.7, dict()), (24.7, dict(e2)), (25.6, dict(e3)), (26.25, dict(x=x - .14, y=y - .52, yaw=-20, hy=-14, hp=6, cp=4, hold=dn)), (26.6, dict(hp=16)), (26.9, dict(hp=4)), (27.4, dict())], 23.4, 27.4, w="handset", skin=None, eyes=1.6, seed=7)
    B = Act("std", [(23.4, dict(x=.05, y=-.35, yaw=160, foot=1., alp=6, arp=6, arb=14, alb=14)), (24.6, dict(x=.30, y=1.0, yaw=146)), (26.7, dict(hp=-4, yaw=138)), (27.0, dict(hp=10)), (27.4, dict(hp=-2))], 23.4, 27.4, skin="master_home", seed=4)
    c = Cam((23.6, dict(eye=(1.12, -1.75, 1.35), tgt=(1.55, 3.1, 1.34), fov=44, ap=6, f=(2.1, 3.4, 1.4))), (27.4, dict(eye=(1.06, -1.45, 1.35), tgt=(1.48, 3.1, 1.28), fov=45)), hand=.6, seed=10, shake=[(24.25, .15, 10), (24.95, .2, 10), (25.6, .2, 10)])

    def f(t):
        q = Frame(t, HOME, c.at(t)).add(A, B)
        so = A.sol(t)[0]
        q.W.append(mute_sword(so))
        g, l = guns.aura(q.W[-1][1], t, .20)
        q.gl.append(g)
        h = next(m for n, m in q.W if n == "handset")
        T_ = tip(h, -.19)
        px, py = so["root"][0][:2, 3]
        yy = max(py + 1.1, 3.9)
        q.db += wire([T_, (px - .42, py + .10, .55), (px - .40, py + .45, .05), (x - .32, yy, .035), (x - .15, 5.9, .035)], n=330, loops=44)
        q.sp = [dict(p=(x - .4, 6.2, 2.9), d=(.10, -.8, -.62), a=100, r=8, c=(12, 13, 15), soft=.7), dict(p=(-1.0, -1., 2.7), d=(.6, .75, -.34), a=80, r=9, c=(5.2, 4.4, 3.4), soft=.8)]
        q.L = [((1.2, 1.4, 2.4), 4., (1.0, .84, .62), .5), ((3.4, -.9, 1.5), 4., (.35, .5, .9), .4), ((x, 4.6, 2.3), 3., (.8, .85, 1.), .4)] + l[:1]
        return q.out(dict(FADE, expo=1.2))
    return f


# --------------------------------------------------------------------- доспех
def showcase(q, t, k=1., K=None):
    C, W, sk = K
    q.C += C
    q.W += W
    q.sp += [dict(sk[0], c=tuple(np.array(sk[0]["c"]) * k))]


def i_armour():
    """Чёрная панель в стене уезжает, витрина загорается: доспех с красным крестом."""
    SS.E.need("room")
    K = SP.armour()
    cx, cy = PL.CASE
    s = lambda t: kf(t, [(27.95, 0., "in"), (28.5, .85, "lin"), (29.5, 2.08, "out")])      # noqa: E731
    hd = lambda t: (cx + .66, cy - .72 + s(t), 1.30)                 # noqa: E731
    A = Act("std", [(27.0, dict(x=-2.95, y=-.40, yaw=-90, foot=1., alp=8, arp=8, arb=14, alb=20)), (27.7, dict(x=-3.46, y=-.62, R=hd(27.7), hp=4)), (27.95, dict(R=hd(27.95))), (28.25, dict(R=hd(28.25), x=-3.44, y=-.42, cr=4), "lin"), (28.5, dict(R=hd(28.5), x=-3.42, y=.05, cr=6), "lin"), (28.8, dict(free=True, arp=20, arb=30, x=-3.30, y=.62, cr=0)), (29.7, dict(x=-3.05, y=1.38, yaw=-58, hp=2, arp=8, arb=14)), (31.2, dict(hp=8, hy=8))], 27., 31.2, skin="master_home", seed=4)
    c = Cam((27.4, dict(eye=(-.95, -1.55, 1.42), tgt=(-4.4, .10, 1.30), fov=48, ap=6, f=(-3.2, -.4, 1.4))), (29.2, dict(eye=(-1.25, -1.05, 1.42), tgt=(-4.4, .30, 1.32), fov=46, f=(-4.5, 0, 1.3))), (31.2, dict(eye=(-1.75, -.62, 1.42), tgt=(-4.5, .34, 1.34), fov=45)), hand=.5, seed=11)

    def f(t):
        k = float(np.clip(s(t) / 1.4, 0, 1) * flick(t, [(28.7, 28.95)]))
        q = Frame(t, HOME, c.at(t)).add(A)
        showcase(q, t, k, K)
        q.db += panel(s(t))
        q.sp += [spot((-1.2, -2.2, 2.7), (-3.6, .2, 1.2), 70, 8, (4.6, 4.0, 3.2))]
        q.L = [((-3.6, cy, 1.5), 3.4, tuple(np.array([1.5, 1.35, 1.1]) * k), .4), ((-1.6, 1.6, 2.0), 4., (.9, .74, .54), .5), ((-4.6, -2.98, 1.95), 2.2, (.35, .30, .22), .3)]
        return q.out(dict(FADE, expo=1.2))
    return f


def j_shells():
    """Крупно: шесть патронов, на каждом крест. Рука берёт первый."""
    SS.E.need("room")
    K = SP.armour()
    x, y = PL.CASE
    S0 = np.array([x + .16, y + .62, .72])
    W0 = [w for w in K[1] if w[0] == "shell"]
    rest = [w for w in K[1] if w[0] != "shell"]
    A = Act("std", [(31.0, dict(x=-3.80, y=.02, yaw=-116, cp=18, hp=16, Rl=(.12, .40, 1.00), alp=10, alb=20)), (31.75, dict(R=tuple(S0 + (.04, 0, .16)))), (32.0, dict(R=tuple(S0 + (.04, 0, .14)))), (32.7, dict(R=tuple(S0 + (.26, -.02, .44)), cp=12)), (33.6, dict(R=tuple(S0 + (.30, -.02, .52)), hp=20))], 31., 33.6, skin="master_home", seed=4,
            left=lambda t, so: [infist(so, "R", "shell", (0, 0, .085), (0, .2, 1), (1, 0, 0), 1.)] if t > 31.95 else [])
    c = Cam((31.2, dict(eye=(x + 1.12, y + .86, 1.22), tgt=S0 + (0, .06, .06), fov=36, ap=20, f=S0 + (0, .1, 0))), (32.1, dict(eye=(x + 1.10, y + .86, 1.20), tgt=S0 + (.02, .04, .10), fov=36, f=S0 + (.02, .05, .05))), (33.6, dict(eye=(x + 1.30, y + .95, 1.30), tgt=S0 + (.16, .0, .42), fov=40, f=S0 + (.26, .0, .5))), hand=.5, seed=12)

    def f(t):
        q = Frame(t, HOME, c.at(t)).add(A)
        q.C += K[0]
        W = list(W0)
        if t > 31.95:
            del W[3]
        q.W += rest + W
        q.sp = [dict(p=(x + .30, y + .5, 2.5), d=(-.10, .06, -1), a=90, r=4.5, c=(11., 10., 8.6), soft=.8)]
        q.L = [((x + .8, y + 1.0, 1.5), 1.8, (.9, .8, .64), .3)]
        return q.out(dict(FADE, expo=1.2))
    return f


# ----------------------------------------------------------------------- сбор
def k_four():
    """Четверо в доспехах у тёмного окна. «Куда едем?» — «Туда, где папка.»"""
    SS.E.need("room")
    A = [Act("master", [(33.0, gun("master", x=.45, y=-2.45, yaw=166, hp=2, hy=0, foot=1.)), (34.6, dict(hy=-16)), (35.3, dict(hy=-22)), (37.0, dict(hy=-4)), (38.3, dict(hy=0, hp=0)), (40.1, dict(x=.72, y=-1.15))], 33., 40.1, w="sg_master", seed=1, talk=[(35.3, T27)]),
         Act("cook", [(33.0, gun("cook", x=-.95, y=-3.05, yaw=156, hy=0, foot=1.)), (35.4, dict(hy=18)), (38.4, dict(hy=0)), (40.1, dict(x=-.62, y=-1.95))], 33., 40.1, w="sg_cook", seed=2),
         Act("teach", [(33.0, gun("teach", x=1.95, y=-2.9, yaw=182, hy=4, foot=1.)), (33.9, dict(hy=24, hp=-2)), (38.4, dict(hy=0, hp=2)), (40.1, dict(x=1.98, y=-1.7))], 33., 40.1, w="sg_teach", seed=3, talk=[(34.0, T26)]),
         Act("mute", [(33.0, dict(x=-2.45, y=-3.45, yaw=148, hy=0, alp=44, alo=4, alt=66, alb=78, foot=1., hold=((.38, .38, 1.26), (.20, .87, -.445), (1, 0, 0), dict(ew=1.2)))), (38.4, dict()), (38.8, dict(hold=((.38, .38, 1.42), (.20, .87, -.445), (1, 0, 0), dict(ew=1.2)))), (40.1, dict(x=-2.0, y=-2.3))], 33., 40.1, w="godsword", seed=4, shield=True, eyes=1.6)]
    c = Cam((33.6, dict(eye=(1.85, 1.25, 1.02), tgt=(-.10, -2.75, 1.24), fov=50, ap=7, f=(.45, -2.4, 1.5))), (38.2, dict(eye=(1.70, .90, 1.04), tgt=(-.06, -2.75, 1.26), fov=50)), (40., dict(eye=(1.75, 1.25, .90), tgt=(.10, -2.2, 1.36), fov=51, f=(.7, -1.2, 1.5))), hand=.5, seed=13)

    def f(t):
        q = Frame(t, dict(HOME, off=(0., 0., 34., -1), blk=1.2), c.at(t)).add(*A)
        g, l = guns.aura(A[3].sol(t)[0]["W"][0], t, .42)
        q.gl += [g, fx.motes(t, q.c["eye"], np.array(q.c["tgt"]) - q.c["eye"], col=(1., .85, .6), k=.4)]
        q.sp = [spot((2.9, 1.6, 2.75), (.2, -2.9, 1.2), 76, 9, (11., 9.6, 7.8)), spot((-2.6, 1.0, 2.75), (-.4, -2.9, 1.1), 74, 9, (7., 6.6, 6.2))]
        q.L = [((.9, -.4, 1.5), 4.4, (.8, .7, .58), .5), ((-1., -4.6, 2.6), 4., (1.2, 1.35, 1.8), .4)] + l
        return q.out(dict(FADE, expo=1.2, black=float(ss(t, 39.5, 39.85))))
    return f


SHOTS = [("s5_01", 0., 3.4, a_news), ("s5_02", 3.4, 6.1, b_cut), ("s5_03", 6.1, 8.2, c_call), ("s5_04", 8.2, 12.6, d_cook), ("s5_05", 12.6, 15.8, e_teacher), ("s5_06", 15.8, 18.8, f_kids), ("s5_07", 18.8, 23.6, g_third),
         ("s5_08", 23.6, 27.4, h_door), ("s5_09", 27.4, 31.2, i_armour), ("s5_10", 31.2, 33.6, j_shells), ("s5_11", 33.6, 39.9, k_four)]
END = 39.9
