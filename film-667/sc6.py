"""Сцена 6 «Штурм»: вход в ФБР, темнота по этажам, Директор и рука из вентиляции. Дальше — sc6b (бой в темноте, лифт), sc6c (крестоносцы, архив)."""
import numpy as np
import blood
import figure as F
import fx
import guns
import models
import places as PL
import play as P
import scenes_places as SP
import scenes_still as SS
import sc4
from play import Act, Cam, Dem, Frame, Held, Rigid, T4, ash, bx, cue, digits, flick, fling, fog, gun, hang, horns, infist, kf, neck, cord, say, shade, spot, ss, steps, torch, walkto, wob
from scenes_still import TWO

P.scene("6")
T28 = say(28, 1.1)
T29, T30 = say(29, 6.1, "demon"), say(30, 6.1)
T31 = say(31, 21.2, "demon")
cue(0., "дождь", .4, d=12.2), steps(.0, 3.4, 7, "шаг", .5), cue(3.0, "турникет", .6), cue(5.2, "глаза открылись", .8), cue(6.9, "двери открылись", .8), cue(7.2, "искажённые идут", .7), cue(8.2, "Хозяин рядом", .7), cue(9.6, "Бык ревёт", .9)
cue(10.3, "стену проломили", 1.), cue(11.05, "Бык ревёт", .8), cue(12.2, "офис гул", .6, d=4.6), steps(12.3, 13.2, 3, "шаг", .4), cue(13.7, "пистолет взял", .7), cue(14.35, "коробка", .6), cue(15.45, "печенье хрустнуло", .9)
for _i in range(6):
    cue(16.8 + .32 * _i, "свет погас", .8 - .05 * _i)
cue(19.0, "дверь заперта", .8), cue(19.6, "решётка вентиляции упала", .9), cue(20.2, "шаги Хозяина", .5), cue(20.9, "Хозяин рядом", .7), cue(24.3, "Хозяин хватает", .9), cue(24.5, "крик мужской", .7)


# ------------------------------------------------------------------ вход в ФБР
GATE = dict(SS.ROOM, name="gate", sky="city", emk=1., blk=1.1, haze=.020, svol=1., skyc=(.030, .034, .044), gnd=(.02, .02, .022), fogc=(.010, .011, .016), fog=.02)
GSP = [dict(p=(.4, 7.6, 4.6), d=(-.06, -.95, -.90), a=70, r=12, c=(44, 40, 34), soft=.8), dict(p=(-1.4, 9.4, 4.4), d=(-.40, -.50, -.60), a=70, r=12, c=(16, 14.6, 12.4), soft=.8)]
GL = [((.6, 6.3, 1.5), 3.0, (2.4, 2.2, 2.0), .4), ((-2.6, 7.6, 1.8), 3., (.8, .74, .64), .5)]


def crowd(t, t0=6.9):
    """Белые глаза на тёмной площади: загораются от дверей вдаль."""
    if not hasattr(crowd, "E"):
        g, E_ = np.random.default_rng(3), []
        for i in range(420):
            y = -7.0 - 19 * g.random()
            x = g.uniform(-1, 1) * (6 + abs(y) * .75)
            h = g.uniform(0, 8.5) * (g.random() < .72) * np.clip(-(y + 9) / 8, 0, 1)
            z, a, on = g.uniform(1.30, 2.10) + h, g.normal(0, .25), .055 * (-y - 5) + g.uniform(0, .35)
            for k in (-1, 1):
                E_.append((x + k * .118 * np.cos(a), y + k * .118 * np.sin(a), z, .034 + .0016 * abs(y), on, i))
        crowd.E = np.array(E_)
    e = crowd.E
    k = np.clip((t - t0 - e[:, 4]) / .08, 0, 1) * (np.sin(t * .9 + e[:, 5] * 2.3) > -.985)
    z = np.zeros((len(e), 1))
    q = lambda r, c: np.hstack([e[:, :3], np.broadcast_to(r, (len(e),))[:, None], z, z, z, z, np.array(c) * k[:, None], z])      # noqa: E731
    return np.vstack([q(e[:, 3], (3.2, 3.4, 3.8)), q(.13, (.10, .11, .13))])


def jony_in():
    return Act("std", [(-.4, dict(sc4.WALK, x=0., y=-1.9, yaw=180, hp=34, cp=8, arp=4, alp=4)), (3.9, dict(x=0., y=5.5, foot=1.), "lin"), (4.3, dict(y=5.62)), (4.75, dict()), (5.5, dict(hp=-6, cp=0)), (6.0, dict(hr=6)), (7.0, dict(hr=9, hp=-8)), (8.9, dict(hp=-4, hr=5)), (9.3, dict(yaw=180)), (10.9, dict(x=.95, y=10.4, hr=0, foot=1.), "in"), (11.6, dict(x=1.2, y=11.6), "lin")], -.4, 11.6,
               skin=lambda t: "jony" if t < 5.02 else "jony_evil", vest=True, eyes=lambda t: 1. + 1.8 * float(ss(t, 5.05, 5.3)), blink=False, seed=2, talk=[(6.1, T29)])


def guard():
    return Act("std", [(-.4, dict(x=-1.75, y=6.05, yaw=40, hy=-8, hp=-2, alp=6, alo=8, alb=18, arp=6, arb=18, sf=.3)), (1.0, dict(hp=0)), (1.35, dict(alp=104, alo=46, alb=44)), (1.7, dict(alo=30)), (2.05, dict(alo=50)), (2.4, dict(alo=32)), (2.75, dict(alo=48)), (3.4, dict(alp=10, alo=8, alb=20)), (4.2, dict(yaw=70, hy=-4)), (5.6, dict(hp=4)), (6.4, dict(x=-1.95, y=6.2, foot=1., hp=-8, cp=-4)), (7.4, dict(x=-2.3, y=6.6, hy=-40)), (9.6, dict(x=-1.9, y=6.4, yaw=80, hy=0, alp=40, alb=60, arp=40, arb=60)), (10.4, dict(yaw=100, cp=-10, hp=-10))], -.4, 10.4, skin="guard", seed=5, talk=[(1.1, T28)])


def a_gate():
    """Вход в ФБР: Джони проходит турникет, голова опущена. Охранник рад."""
    SS.E.need("gate")
    J, G = jony_in(), guard()
    c = Cam((0., dict(eye=(2.55, 9.3, 1.36), tgt=(-.62, 1.6, 1.46), fov=50, ap=7, f=(0, 3.0, 1.4))), (4.4, dict(eye=(2.15, 8.7, 1.34), tgt=(-.70, 3.0, 1.46), fov=48, f=(0, 5.6, 1.5))), hand=.5, seed=1)

    def f(t):
        q = Frame(t, GATE, c.at(t)).add(J, G)
        q.sp = GSP + [dict(p=(0, -16, 7), d=(0, 1, -.42), a=80, r=26, c=(9, 11, 17), soft=.9)]
        q.L = list(GL)
        r = SS.rain(t, np.array((0., -5., 1.)), 2600, k=.7)
        q.gl.append(r[r[:, 1] < -1.2])
        q.sm.append(fog(60, (-10, -20, .1), (10, -3, 1.2), (1.0, 2.6), (.05, .055, .07), .30, 6))
        return q.out(dict(SP.FADE, expo=1.2, black=float(1 - ss(t, 0., .25))), L=(.1, -.6, .8))
    return f


def b_face():
    """Он поднимает лицо: белые глаза. «Я не один.» За дверями сотни глаз и четверо."""
    SS.E.need("gate")
    J = jony_in()
    D = [Dem(k, [(4., dict(x=x, y=y - 7., yaw=w)), (7.3, dict(x=x, y=y - 6., yaw=w), "lin"), (9.4, dict(x=x * .96, y=y, yaw=w), "lin")], eyes=lambda t, i=i: 7. * float(ss(t, 7.5 + .16 * i, 7.65 + .16 * i))) for i, (k, x, y, w) in enumerate(((0, -.35, -3.6, 180), (1, -3.5, -5.2, 172), (3, 3.3, -4.8, 188), (2, 6.0, -7.0, 200)))]
    c = Cam((4.4, dict(eye=(.42, 7.55, 1.24), tgt=(.02, 5.6, 1.56), fov=36, ap=11, f=(0, 5.45, 1.6))), (6.9, dict(eye=(.34, 7.45, 1.26), tgt=(.02, 5.6, 1.60), fov=35)), (8.1, dict(eye=(.95, 8.1, 1.36), tgt=(-.15, 3.0, 1.66), fov=44, f=(0, -2.5, 1.8))), (9.4, dict(eye=(1.0, 8.25, 1.36), tgt=(-.15, 3.0, 1.68), fov=44)), hand=.5, seed=2)

    def f(t):
        q = Frame(t, GATE, c.at(t)).add(J)
        if t > 7.2:
            q.add(*D)
        k = float(ss(t, 4.7, 5.4))
        q.sp = [dict(GSP[0], c=(22, 20, 17)), GSP[1]] + [dict(p=(0, -16, 7), d=(0, 1, -.42), a=80, r=26, c=(9, 11, 17), soft=.9)]
        q.L = GL + [((.35, 6.7, 1.45), 2.2, tuple(np.array([.55, .55, .6]) * k), .3)]
        r = SS.rain(t, np.array((0., -5., 1.)), 2600, k=.7)
        q.gl += [r[r[:, 1] < -1.2], crowd(t)]
        q.sm.append(fog(60, (-10, -20, .1), (10, -3, 1.2), (1.0, 2.6), (.05, .055, .07), .30, 6))
        q.L += [((x, -7.6, 3.2), 5., tuple(np.array([.9, 1.1, 1.7]) * float(ss(t, 7.4, 8.4))), .4) for x in (-3.4, .6, 4.6)]
        return q.out(dict(SP.FADE, expo=1.2), L=(.1, -.6, .8))
    return f


def c_bull():
    """Бык не ищет дверь: проходит сквозь стену и сносит охранника."""
    SS.E.need("gate")
    th = 10.3
    J, G = jony_in(), guard()
    run = dict(pelvis=(22, 0, 0), chest=(34, 0, 0), head=(-20, 0, 0), armR=(-10, 26, 0), armL=(-10, -26, 0))
    B = Dem(1, [(9.0, dict(x=20., y=6.1, yaw=-90, **run)), (th, dict(x=9.6, y=6.1), "lin"), (11.12, dict(x=1.2, y=6.3, head=(6, 0, 0)), "lin"), (11.35, dict(x=-1.0, y=6.35, head=(-44, 0, 10), chest=(16, 0, 0)), "lin"), (12.4, dict(x=-4.2, y=6.4, head=(-30, 0, 0)), "out")], eyes=6.)
    g = np.random.default_rng(6)
    n = 150
    p = np.stack([np.full(n, 8.9), 6.1 + g.uniform(-1.6, 1.6, n), g.uniform(.1, 3.6, n)], 1)
    v = np.stack([-g.uniform(3., 11., n), (p[:, 1] - 6.1) * g.uniform(.8, 2.4, n), g.uniform(0, 3.4, n)], 1)
    sz = g.choice([.10, .16, .24, .36], n, p=[.4, .3, .2, .1])
    X = fx.Bodies(p, v, sz, g.uniform(-14, 14, n), th, 2.4, seed=4)
    lay = [SS.E.B(k) for k in ("quartz_block_side#c8c0b0", "light_gray_concrete#9aa3aa", "white_concrete#a8a8a4")]
    hole = [(y, z) for y in np.arange(-1.5, 1.6, .5) for z in np.arange(.25, 3.9, .5) if (y / 1.55) ** 2 + ((z - 1.7) / 1.95) ** 2 < 1 + .18 * np.sin(5 * y + 3 * z)]
    c = Cam((9.4, dict(eye=(-4.6, 9.9, 1.05), tgt=(5.4, 6.4, 1.62), fov=56, ap=4, f=(2., 6., 1.5))), (12.2, dict(eye=(-4.8, 10.1, 1.05), tgt=(3.0, 6.2, 1.60), fov=60)), hand=.8, seed=3, shake=[(9.75, .25, 6), (10.0, .4, 6), (th, 2.2, 4), (11.12, .9, 7)])

    def f(t):
        q = Frame(t, GATE, c.at(t)).add(J)
        C, W = G.at(t)
        if t > 11.12:
            C, W, _ = fling(C, W, t, 11.12, (-7.5, .9, 4.2), (.3, 1, .2), -420)
            q.db += P.drops((-2.4, 6.4, 1.4), (-5., 1.2, 2.6), 420, t, 11.12, dt=.22, spread=.6, seed=3)
        q.C += C
        if t > 9.7:
            q.add(B)
        if t >= th:
            q.db += [bx((8.985, 6.1 + y, z), (.012, .27, .27), "black_concrete#101014", wet=0., tex=.1) for y, z in hole]
            q.db += P.rows(X, t, lay)
            q.sm += [fx.puffs(t, th, (8.6, 6.1, 1.6), n=46, r=1.1, speed=4.2, up=.6, life=2.2, size=(.3, 1.5), col=(.20, .19, .18), al=.6, seed=1)]
        q.sp = GSP + [spot((-1.0, 9.4, 4.4), (6.5, 6.0, 1.5), 76, 18, (70, 64, 54))]
        q.L = [((3.4, 8.2, 2.4), 6., (3.0, 2.8, 2.5), .4), ((-2.6, 7.6, 1.8), 3., (.8, .74, .64), .5)]
        q.gl.append(crowd(t))
        return q.out(dict(SP.FADE, expo=1.2, black=float(ss(t, 12.05, 12.2))), L=(.1, -.6, .8))
    return f


# ------------------------------------------------------------------ опенспейс
BOXC = sc4.DK + (-.56, -.08, .775)


def d_pistol():
    """Джони вынимает из рамки фиолетовый пистолет, наступает на коробку печенья и не замечает."""
    t0, tf = 13.75, 14.25
    pp = sc4.DK + (.42, .455 - .10, 1.30)
    H = ((.30, .30, .92), (.10, .55, -.83), (0, -.83, -.55))
    J = Act("std", [(12.0, dict(sc4.WALK, x=5.1, y=-5.4, yaw=140, hp=20)), (12.9, dict(x=6.16, y=-3.12, yaw=180, hp=14, foot=1.)), (13.45, dict(cp=46, hp=-14, R=tuple(pp + (-.10, -.20, -.02)), alp=10, alb=20)), (t0, dict(cp=50, hp=-18, R=tuple(pp + (-.08, -.14, -.06)))), (14.05, dict(cp=22, hp=0, R=tuple(pp + (-.10, -.55, .02)), alp=30, alo=30, alb=40)), (tf, dict(alp=36, alo=46, alb=30, cy=14)), (14.6, dict(cp=4, cy=0, hold=H, alp=8, alo=8, alb=16, yaw=200)), (15.0, dict(yaw=268, x=6.05, y=-3.42)), (15.42, dict(x=5.30, y=-3.58)), (16.6, dict(x=3.2, y=-3.7, yaw=262), "lin")], 12., 16.6,
            w=[(0, None), (14.45, "jonypistol")], skin="jony_evil", vest=True, eyes=2.8, blink=False, seed=2, stride=1.55,
            left=lambda t, so: [infist(so, "R", "jonypistol", (0, 0, .10), (0, .2, 1), (1, 0, 0), .9)] if t0 <= t < 14.45 else [])
    Bx = Rigid((.17, .13, .06), T4(BOXC), (-.25, -1.75, .9), (5.5, -1.2, .8), tf, 1.6, c=(0, 0, .06), e=.18, boxes=[((5.15, -2.92, 0), (6.85, -2.08, .775))])
    g = np.random.default_rng(2)
    C_ = [Rigid((.10, .10, .014), T4(BOXC + (x, y, .10), models.rot("x", 20 * i)), (-.3 + .35 * g.normal(), -1.9 + .4 * g.normal(), 1.2 + .3 * i), g.normal(size=3) * 8, tf + .05, 2., e=.2, boxes=[((5.15, -2.92, 0), (6.85, -2.08, .775))], hz=240) for i, (x, y) in enumerate(((-.08, .04), (.06, -.03), (-.03, -.05), (.09, .06)))]
    foot = np.array([5.62, -3.60, 0])
    land = Bx.at(16.)[:3, 3]
    n = 70
    p = np.tile(land + (0, 0, .05), (n, 1)) + g.normal(size=(n, 3)) * (.09, .09, .02)
    X = fx.Bodies(p, g.normal(size=(n, 3)) * (.9, .9, .5) + (0, 0, .9), g.uniform(.010, .026, n), g.uniform(-20, 20, n), 15.42, 1.2, seed=3)
    crumbs = [SS.E.B("brown_terracotta#c08850"), SS.E.B("red_concrete"), SS.E.B("orange_terracotta#d09a60")]
    ag = sc4.staff(11., 19.)
    c = Cam((12.2, dict(eye=(7.62, -4.55, 1.72), tgt=(6.0, -2.3, 1.24), fov=50, ap=8, f=(6.3, -2.4, 1.3))), (14.1, dict(eye=(7.50, -4.30, 1.70), tgt=(6.0, -2.35, 1.18), fov=48)), (14.9, dict(eye=(4.05, -4.85, .40), tgt=(5.6, -3.2, .42), fov=46, f=(5.3, -3.6, .2))), (16.6, dict(eye=(4.0, -4.9, .34), tgt=(5.4, -3.4, .34), fov=46)), hand=.6, seed=4)

    def f(t):
        q = Frame(t, sc4.OFF, c.at(t)).add(J, *ag[:4])
        M = np.linalg.inv(T4(BOXC)) @ Bx.at(t) if t > tf else None
        cr = float(ss(t, 15.36, 15.46))
        if cr > 0:
            K = Bx.at(16.)
            w = np.diag([1., 1, 1, 1.])
            w[2, 2] = 1 - .78 * cr
            w[2, 3] = .004
            M = np.linalg.inv(T4(BOXC)) @ w @ K
        W, D = sc4.jonydesk(pistol=t < t0, fall=M)
        if t > tf + .05:                                            # печенье высыпалось
            W = [x for x in W if x[0] != "cookie"] + [("cookie", r.at(t) @ SP.lay("cookie", (0, 0, 0), (1, 0, 0), (0, 0, 1.), .62)) for r in C_]
        q.W += W
        q.db += D
        if t > 15.42:
            q.db += P.rows(X, t, crumbs)
        q.sp = [spot((5.0, -5.2, 3.8), (6.1, -2.6, .9), 60, 9, (12, 11.4, 10.)), spot((8.6, -5.6, 3.7), (5.7, -3.4, 1.3), 60, 9, (9, 11, 16))]
        q.L = [((6.42, -2.65, 1.62), 1.1, (.22, .20, .26), .2), ((4.6, -4.4, .9), 2.4, (.5, .48, .44), .4)]
        return q.out(dict(expo=1.12, con=.2, shad=(0, .001, .003)))
    return f


def e_dark():
    """Свет гаснет по этажам: табло считает вниз, лампы гаснут рядами от лифта к камере."""
    N = 6
    J = Act("std", [(16., dict(sc4.WALK, x=.6, y=-1.2, yaw=6, foot=1., hp=8, hold=((.32, .24, .84), (0, .3, -.95), (0, -.95, -.3)))), (19.2, dict(x=.2, y=-4.9), "lin")], 16., 19.2, w="jonypistol", skin="jony_evil", vest=True, eyes=3., blink=False, seed=2)
    A = [Act("std", [(16., dict(x=x, y=y, yaw=w, hp=4, sf=.2)), (17.0 + .1 * i, dict()), (17.4 + .1 * i, dict(yaw=180 + 14 * (-1) ** i, hp=-12, foot=1., arp=20, arb=50)), (19.2, dict(cp=-6))], 16., 19.2, skin=k, seed=i + 3) for i, (k, x, y, w) in enumerate((("agent1", -4.3, -7.2, 60), ("agent2", 4.4, -6.0, 200), ("agent3", -3.2, -3.2, 120), ("cop6", 3.2, -9.4, 30), ("agent4", -2.4, 1.8, 40)))]
    c = Cam((16.6, dict(eye=(-.4, -12.6, 1.66), tgt=(.1, 8., 2.25), fov=48, ap=4, f=(0, -3, 1.5))), (18.9, dict(eye=(-.3, -12.0, 1.62), tgt=(.1, 8., 2.20), fov=46)), hand=.5, seed=5)

    def f(t):
        i = int(np.clip((t - 16.8) / .32, -1, N - 1))               # сколько рядов уже погасло
        R = 1. if i < 0 else (8., 13., 15., 19., 24., 31.)[i]
        k = 1. if i < 0 else float(np.clip(1.05 - .19 * (i + 1), .02, 1))
        q = Frame(t, dict(sc4.OFF, off=(0., 12., R, 1), offl=1, skyc=tuple(np.array(sc4.OFF["skyc"]) * (.10 + .9 * k)), gnd=tuple(np.array(sc4.OFF["gnd"]) * (.1 + .9 * k))), c.at(t)).add(J, *A)
        q.W += sc4.jonydesk(pistol=False, box=False)[0]
        q.db += [bx((1.05, 7.95, 3.45), (.42, .03, .26), "black_concrete")]
        q.gl.append(digits(str(6 - max(i, 0)), (1.05, 7.89, 3.45), (1, 0, 0), (0, 0, 1), .042, k=1.3))
        q.sp = [spot((1.5, -9.6, 3.8), (.4, -3., 1.1), 74, 13, np.array([20, 19, 16.5]) * k), spot((0., 7.4, 3.7), (0., 0, 1), 90, 16, np.array([13, 15, 20]) * k)]
        q.L = [((.6, -6.2, 2.4), 6., tuple(np.array([1.4, 1.35, 1.25]) * k + np.array([.10, .11, .15])), .5)]
        return q.out(dict(expo=1.1, con=.2, shad=(0, .001, .003), black=float(ss(t, 18.75, 18.9))))
    return f


# ----------------------------------------------------------------------- архив
def f_archive():
    """«Тридцать лет ты её прятал. Отдай.» Из вентиляции над Директором спускается чёрная рука."""
    lift = lambda t: float(ss(t, 24.45, 25.2)) * 2.6                 # noqa: E731
    h = lambda t: kf(t, [(19.6, 10.0), (20.3, 9.6), (22.4, 7.2), (24.1, 6.62, "io")]) + lift(t)      # noqa: E731
    A = Act("std", [(18.5, dict(x=.05, y=27.2, yaw=176, foot=1., Rl=(.02, .30, 1.12), Ll=(-.14, .28, 1.00))), (19.3, dict(yaw=60)), (19.7, dict(yaw=6, hy=0, hp=-8, y=27.9)), (20.4, dict(hp=-26, hy=10, y=28.3, cp=-4)), (21.2, dict(hp=-38, hy=-6, y=28.5)), (23.4, dict(hp=-46, hy=0, cp=-8, y=28.55)), (24.2, dict(hp=-30)), (24.4, dict(foot=0., alo=30, alb=50)), (24.8, dict(lrp=20, llp=-20, lrb=40, llb=20)), (25.4, dict(lrp=-20, llp=20))], 18.5, 25.4, skin="director", seed=8, shiver=lambda t: 2.5 * float(ss(t, 20., 23.)))
    so, _ = A.sol(24.2)
    hd = (so["M"][0][P.A_.HEAD] @ np.array([0, 0, 29., 1.]))[:3]
    dx = .10
    inv = lambda p: (2 * dx - p[0], p[1], h(24.2) - p[2])            # noqa: E731
    base = dict(pelvis=(4, 0, 0), chest=(8, 0, 0), head=(-30, 0, 0))
    D = Dem(0, [(18.5, dict(base, x=dx, y=27.45, yaw=180, armR=(-120, 20, 0), foreR=(-30, 0, 0), armL=(-60, -30, 0), foreL=(-70, 0, 0), gripR=.0)), (21.0, dict(armR=(-150, 14, 0), foreR=(-20, 0, 0))), (23.3, dict(armR=(-165, 10, 0), foreR=(-24, 0, 0), handR=(-10, 0, 0))), (24.15, dict(reach=dict(S="R", p=inv(hd), tip=(0, .25, 1), palm=(-7.6, 0, 9.0)), gripR=.1)), (24.4, dict(gripR=1.)), (25.4, dict())], walk=False, eyes=7., post=hang(h), talk=[(21.2, T31)])
    H = Held(A, D, "R", 24.4, swing=(6., 1.2))
    G = Rigid((.03, .5, 1.0), SP.lay("grille", (.1, 27.45, 4.93), (0, 1., 0), (0, 0, 1.), 1.), (.3, -.6, -.5), (1.6, .8, .3), 19.6, 3., e=.25)
    G0 = SP.lay("grille", (0, 0, 0), (0, 1., 0), (1., 0, 0), 1.)
    c = Cam((18.9, dict(eye=(-.95, 23.9, 1.35), tgt=(.05, 28.6, 1.75), fov=54, ap=5, f=(0, 28.3, 1.5))), (20.2, dict(eye=(-.85, 24.1, 1.10), tgt=(.05, 28.6, 2.35), fov=60)), (24.2, dict(eye=(-.70, 24.7, .95), tgt=(.05, 28.6, 2.50), fov=60)), (25.2, dict(eye=(-.66, 24.8, .92), tgt=(.05, 28.6, 2.75), fov=60)), hand=.6, seed=6, shake=[(20.15, .5, 6), (24.4, 1., 5)])

    def f(t):
        k = float(flick(t, [(18.9, 19.4), (20.0, 20.6), (22.6, 22.9), (24.3, 25.2)], .55))
        q = Frame(t, dict(sc4.ARCH, emk=k, blk=.42 * k), c.at(t))
        q.add(H if t >= 24.4 else A)
        if t > 19.62:
            q.add(D)
        T = H.T(t) if t >= 24.4 else np.eye(4)
        s, _ = A.sol(t)
        CH = s["M"][0][P.A_.CHEST]
        R_ = CH[:3, :3] / np.linalg.norm(CH[:3, 0])
        q.W.append(("folder", T @ SP.lay("folder", (CH @ np.array([0, -4.4, 16.5, 1.]))[:3], R_ @ np.array([.1, 0, 1.]), R_ @ np.array([0, -1., .1]))))
        q.W.append(("grille", SP.lay("grille", (.1, 27.45, 4.97), (0, 1., 0), (0, 0, 1.), 1.) if t < 19.6 else G.at(t)))
        q.db.append(bx((.1, 27.45, 4.995), (1.0, .52, .006), "black_concrete#101014", wet=0., tex=.1))
        for t0 in (19.6, 20.2, 22.4):
            q.sm.append(fx.puffs(t, t0, (.1, 27.45, 4.5), n=14, r=.6, speed=.5, up=-.9, life=1.8, size=(.10, .5), col=(.13, .13, .14), al=.35, seed=int(t0 * 7)))
        q.sp = [spot((-1.5, 23.6, 2.7), (.05, 28.4, 2.0), 62, 10, np.array([13, 14, 17]) * (.45 + .55 * k)), spot((2.0, 24.2, 4.4), (.0, 28.4, 1.2), 50, 10, np.array([16, 14, 12]) * k)]
        q.L = [((0, 31.0, 3.6), 6., (3.4, .22, .16), .3), ((-.7, 26.6, 1.5), 3., (.42, .44, .55), .4)]
        q.sm.append(fog(40, (-2.2, 24, .05), (2.2, 31, .4), (.5, 1.2), (.030, .034, .042), .26, 2))
        return q.out(dict(expo=1.3, con=.18, shad=(0, .001, .004), black=float(max(1 - ss(t, 18.9, 19.1), ss(t, 25.0, 25.2)))))
    return f


import sc6b                                                         # noqa: E402
import sc6c                                                         # noqa: E402
import sc6d                                                         # noqa: E402

SHOTS = [("s6_01", 0., 4.4, a_gate), ("s6_02", 4.4, 9.4, b_face), ("s6_03", 9.4, 12.2, c_bull), ("s6_04", 12.2, 16.6, d_pistol), ("s6_05", 16.6, 18.9, e_dark), ("s6_06", 18.9, 25.2, f_archive)] + sc6b.SHOTS + sc6c.SHOTS + sc6d.SHOTS
END = SHOTS[-1][2]
