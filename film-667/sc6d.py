"""Сцена 6 «Штурм», архив: Хозяин в огне с папкой, шесть голубых пробоин, кисть с папкой летит, пепел собирается в тени."""
import numpy as np
import blood
import figure as F
import fx
import guns
import models
import play as P
import scenes_places as SP
import scenes_still as SS
from play import Act, Cam, Dem, Frame, Rigid, T4, ash, bx, cue, fade, fling, fog, gun, infist, kf, neck, say, spot, ss, steps, twoh, wob
from sc6c import T34, T35, T36

A6 = dict(SS.ROOM, haze=.034, svol=1.6, emk=.0, blk=.05, skyc=(.050, .056, .070), gnd=(.026, .024, .024))
COLD = dict(p=(0.2, 15.5, 4.2), d=(-.02, -1, -.24), a=86, r=30, c=(62, 82, 116), soft=.7)
FIRE = [(-1.15, 6.7, 1.3), (1.55, 6.5, 1.5), (-1.75, 5.6, 1.0), (1.95, 5.4, .9), (-.45, 7.7, 1.7), (.95, 7.9, 1.6), (-2.05, 7.3, 1.4), (2.1, 7.2, 1.3), (.2, 8.6, 1.5)]
cue(74.6, "огонь", .8, d=6.), cue(75.2, "Хозяин рядом", .8), cue(74.8, "крест гудит", .3, d=5.6)
SHOTS_ = [81.0, 81.45, 81.9, 82.3, 82.65, 83.0, 83.35]
for _t in SHOTS_:
    cue(_t, "пистолет с крестом", .95)
cue(80.4, "огонь", .7, d=5.), cue(80.6, "шаги Хозяина", .9), cue(83.0, "Хозяин рядом", .8), cue(84.4, "сердце", .8)
HIT = 85.95
cue(HIT, "пистолет с крестом", 1.2), cue(HIT + .05, "меч рубит", .6), cue(HIT + .2, "Хозяин кричит", 1.2), cue(HIT + .45, "лампы лопаются", 1.), cue(HIT + .4, "время замедлилось", .7, d=2.6), cue(89.15, "поймал папку", .8)
for _i in range(5):
    cue(89.85 + .22 * _i, "хлопок по огню", .7)
cue(91.0, "папка", .5), cue(90.9, "демон стал пеплом", 1.), cue(95.2, "пепел собирается", .8), cue(96.4, "тени ползут", .9), cue(98.6, "решётка вентиляции упала", .6)


def blaze(q, t, eye, k=1., pts=FIRE):
    """Огонь на полу: языки развёрнуты к камере, свет дрожит."""
    e = np.array(eye, float)
    for i, (x, y, s) in enumerate(pts):
        n = e - (x, y, 0)
        n[2] = 0
        n /= np.linalg.norm(n)
        r = np.array([-n[1], n[0], 0])
        for j, (dx, h) in enumerate(((-.16, .8), (.14, 1.), (0., .62))):
            m = np.eye(4)
            m[:3, 0], m[:3, 1], m[:3, 2] = n, np.array([.10 * np.sin(t * 5 + i + j), 0, 1.]) * s * h * k * (1 + .12 * np.sin(t * 11 + i * 2 + j)), r * (1 if j % 2 else -1) * (.8 + .3 * s)
            m[:3, 3] = np.array([x, y, .0]) + r * dx * s + n * (.05 * j)
            q.W.append((f"flame{(int(t * 14) + i * 3 + j) % guns.FN}", m))
    g = np.random.default_rng(4)
    n = 90
    v = np.mod(g.random(n) + t * g.uniform(.25, .5, n), 1)
    c = np.array(pts)[g.integers(0, len(pts), n)]
    p = np.stack([c[:, 0] + g.normal(0, .22, n) + .25 * np.sin(t * 2 + g.uniform(0, 6, n)) * v, c[:, 1] + g.normal(0, .2, n), .2 + v * 3.6], 1)
    q.gl.append(np.hstack([p, g.uniform(.005, .011, (n, 1)), np.zeros((n, 4)), np.array([4., 1.6, .35]) * ((1 - v) ** .7 * k)[:, None], np.zeros((n, 1))]))
    f = lambda a: k * (1 + .10 * np.sin(t * 13 + a) + .07 * np.sin(t * 29 + 2 * a))      # noqa: E731
    q.L += [((-1.3, 6.4, .9), 5.5, tuple(np.array([4.2, 1.7, .5]) * f(0)), .3), ((1.6, 6.2, .9), 5.5, tuple(np.array([4.2, 1.7, .5]) * f(2)), .3), ((.2, 8.0, 1.1), 6.5, tuple(np.array([5., 2.1, .6]) * f(4)), .3)]
    q.sm.append(fog(26, (-2., 5.4, 1.6), (2., 9., 4.6), (.6, 1.4), (.035, .024, .018), .22 * k, 9))


def hold_fire(q, D, t, k=1.):
    """Папка горит в левой кисти демона."""
    W, e, L, f = SS.burning(D.at(t), t=t, k=k)
    q.W += W
    q.gl.append(e)
    q.L += L
    return f


ST0 = dict(chest=(6, -6, 0), head=(-10, -6, 6), armL=(-46, -34, 0), foreL=(-60, 0, 0), armR=(-14, 18, 0), foreR=(-26, 0, 0), **F.pinch("L"))


def boss():
    """Хозяин во всём архиве: стоит в огне, идёт на 1DEX1, тянется, теряет кисть."""
    r = dict(ST0, chest=(16, -6, 0), head=(-16, -8, 6), armR=(-62, 46, 0), foreR=(-26, 0, 0))
    return Dem(0, [(74., dict(x=.30, y=7.0, yaw=2, grip=.35, **ST0)), (75.5, dict(head=(-4, -10, 6))), (77.6, dict(head=(-12, 6, 4), chest=(8, 4, 0))), (80.2, dict(ST0)), (80.5, dict()), (83.8, dict(y=5.5, armR=(-40, 30, 0), chest=(12, -6, 0)), "lin"), (84.6, dict(r, y=5.40)), (HIT, dict(chest=(14, -8, 0), armL=(-54, -38, 0))),
                   (HIT + .5, dict(chest=(-16, -14, 0), head=(-46, -10, 8), armL=(-70, -56, 0), foreL=(-40, 0, 0), armR=(-30, 60, 0), foreR=(-80, 0, 0)), "out"), (88.0, dict(head=(-54, 6, 4), y=5.6)), (89.6, dict(chest=(20, 0, 0), head=(4, 0, 0), armR=(-80, -10, 0), foreR=(-60, 0, 0))), (90.6, dict(chest=(34, 0, 0), pelvis=(16, 0, 0), head=(16, 0, 0))), (92., dict(z=-.3))],
               eyes=lambda t: 6. if t < HIT else 9. if t < 89 else 6. * float(1 - ss(t, 90.4, 91.4)), talk=[(75.5, T34)], seed=1, mod=jolt, diss=lambda t: float(ss(t, 90.6, 91.9)))


def jolt(t, a):
    """Рывок от каждого попадания."""
    for j, t0 in enumerate(SHOTS_):
        x = t - t0 - .02
        if x > 0:
            k = float(np.exp(-x * 7) * min(x / .03, 1))
            a["chest"] = np.array(a["chest"], float) + np.array([-13., 10 * (-1) ** j, 0]) * k
            a["head"] = np.array(a["head"], float) + np.array([-8., 0, 0]) * k


WOUND = [(-2.2, 30.4, "chest"), (2.6, 28.6, "chest"), (.6, 24.6, "belly"), (-1.0, 27.2, "chest"), (3.2, 31.2, "chest"), (-3.0, 28.0, "chest"), (.4, 31.6, "chest")]


def wounds(q, D, t):
    """Пробоины светятся голубым, из них хлещет тёмная кровь."""
    M = D.M(t)
    for i, ((x, z, k), t0) in enumerate(zip(WOUND, SHOTS_)):
        if t < t0 + .01 or t > 91.2:
            continue
        p = (M[F.BI[k]] @ np.array([x, -4.4 if k == "chest" else -2.8, z, 1.]))[:3]
        a = 1 + 2.2 * np.exp(-(t - t0) * 9)
        q.gl.append(np.array([[*p, .05, 0, 0, 0, 0, 2., 5., 7., 0], [*p, .22 * a, 0, 0, 0, 0, .10 * a, .30 * a, .46 * a, 0]]))
        if i < 4:
            q.L.append((tuple(p + (0, -.18, 0)), 1.4, (.3, 1., 1.6), .2))
        q.db += P.drops(p, (.4 - .5 * (i % 3), -2.6, .8), 130, t, t0, dt=max(t - t0, .05) if t - t0 < 1.6 else 1.6, spread=.5, seed=10 + i, tone="dark")
    for i in range(int(np.clip((t - 81.2) * 2.2, 0, 7))):
        q.db += blood.pool(.35 + .3 * np.sin(i * 2.4), 5.2 - .28 * i, .10 + .03 * (i % 3), seed=30 + i, tone="dark")


def dex(t0, t1, **k):
    """1DEX1 в архиве: входит, целится, стреляет, ловит папку."""
    G = dict(hold=((.12, .40, 1.26), (-.10, 1., .16), (0, 0, -1), dict(ew=1.6)))
    return Act("std", [(74., dict(twoh(x=-.95, y=-1.6, yaw=176, d=(-.05, 1., -.10), sf=.3), foot=1.)), (76.6, dict(y=1.15, hp=-8, cp=4, hy=-6, **G)), (80.4, dict()), (84.4, dict(hy=0)), (HIT, dict(yaw=170)), (87.4, dict(hp=-14)), (88.4, dict(tw=0., hold=((.34, .20, 1.0), (.1, .8, -.6), (0, -.6, -.8), dict(ew=1.6)), Ll=(-.20, .46, 1.40), hp=-22)), (89.15, dict(Ll=(-.10, .50, 1.52), cp=-4)), (89.6, dict(Ll=(-.06, .42, 1.12), cp=16, hp=16))],
               t0, t1, w="pistol_cross", skin="dex", vest=True, seed=1, kick=SHOTS_ + [HIT], left=lambda t, so: [neck(so, t)], **k)


def master(t0, t1):
    c = gun("master", "CARRY")
    return Act("master", [(74., dict(c, x=.92, y=-2.2, yaw=184, foot=1., hp=2)), (76.9, dict(y=.55, hy=6)), (77.9, dict(hy=4, hp=-6)), (80.4, dict(hp=-8)), (81.5, dict()), (92., dict())], t0, t1, w="sg_master", seed=2, talk=[(78.0, T35)])


def x_enter():
    """Архив: Хозяин стоит в огне, папка горит у него в руке. «Ты постарел, Магистр.»"""
    a, b = 74.2, 78.
    D, A, M = boss(), dex(a, b), master(a, b)
    c = Cam((74.6, dict(eye=(.10, -4.6, 1.52), tgt=(.12, 5., 1.72), fov=50, ap=4, f=(.3, 6.6, 1.8))), (77.8, dict(eye=(.02, -1.9, 1.50), tgt=(.18, 6., 1.86), fov=46)), hand=.6, seed=30)

    def f(t):
        q = Frame(t, A6, c.at(t)).add(D, A, M)
        blaze(q, t, q.c["eye"])
        hold_fire(q, D, t)
        y = float(A.pose(t)["y"][0])
        q.sp = [COLD, spot((-1.9, y - 2.2, 3.4), (.1, y + .6, 1.3), 60, 12, (22, 22, 24))]
        q.L += [((0, y - 1.3, 2.4), 3.4, (.5, .55, .7), .5)]
        q.sm.append(fog(50, (-2.2, 3, .05), (2.2, 15, .5), (.5, 1.2), (.040, .046, .058), .28, 2))
        return q.out(dict(expo=1.15, con=.18, shad=(0, .001, .004), black=float(1 - ss(t, 74.6, 74.85))))
    return f


def y_master():
    """«А ты всё такой же страшный.»"""
    a, b = 77.4, 80.8
    D, A, M = boss(), dex(a, b), master(a, b)
    c = Cam((77.8, dict(eye=(-.18, 3.35, 1.48), tgt=(.42, .70, 1.46), fov=40, ap=8, f=(.9, .7, 1.6))), (80.4, dict(eye=(-.10, 3.05, 1.48), tgt=(.46, .70, 1.48), fov=38)), hand=.5, seed=31)

    def f(t):
        q = Frame(t, A6, c.at(t)).add(A, M)
        k = 1 + .10 * np.sin(t * 13) + .07 * np.sin(t * 29)
        q.L = [((.1, 3.3, 1.2), 5.5, tuple(np.array([3.2, 1.75, .85]) * k), .4), ((-1.6, 2.2, 1.0), 4., tuple(np.array([1.4, .6, .2]) * k), .4), ((.4, -1.0, 2.6), 3.5, (.5, .6, .9), .5)]
        q.sp = [spot((.6, 7.4, 1.4), (.0, .8, 1.4), 60, 14, np.array([30, 14, 5]) * k), spot((1.4, -4.6, 3.6), (0, .8, 1.6), 60, 14, (18, 24, 38))]
        w = A.sol(t)[0]["W"][0]
        p = w[:3, 3] + w[:3, 1] * (5.2 * guns.PT)
        q.gl += [np.array([[*p, .06, 0, 0, 0, 0, .10, .28, .44, 0]]), fx.motes(t, q.c["eye"], (0, -1, .05), col=(1., .55, .25), k=.9)]
        q.sm.append(fog(40, (-2.2, -6, .05), (2.2, 2, .5), (.5, 1.2), (.040, .036, .034), .24, 2))
        return q.out(dict(expo=1.15, con=.18, shad=(0, .001, .004)))
    del D
    return f


def z_pov():
    """От лица 1DEX1: почти вся обойма в Хозяина, он горит голубым, но идёт. Прицел уходит на запястье."""
    a, b = 80.0, 85.8
    D = boss()
    A = Act("std", [(a, dict(SS.TWO, x=-.05, y=1.0, yaw=180, hold=((.14, .42, 1.36), (-.02, 1., .10), (0, 0, -1)))), (83.6, dict(y=.85, hold=((.14, .42, 1.36), (-.10, 1., .14), (0, 0, -1)))), (84.5, dict(hold=((.14, .42, 1.37), (.30, 1., .26), (0, 0, -1)))), (b, dict(hold=((.14, .42, 1.37), (.27, 1., .25), (0, 0, -1))))], a, b, w="pistol_cross", skin="dex", vest=True, seed=1, kick=SHOTS_, kickk=1.5, head=False)
    wr = lambda t: D.bone(t, "handL", (8.6, 0, 11.))                 # noqa: E731
    e = lambda t: A.eye(t, (0, 3.4, 29.6))                           # noqa: E731
    c = Cam((80.4, dict(eye=(0, 0, 0), tgt=(.16, 6., 1.80), fov=62, ap=4, f=(.3, 5.6, 1.9))), (83.7, dict(tgt=(.16, 4.8, 1.92), fov=62)), (84.6, dict(tgt=tuple(wr(84.6) + (-.16, 0, -.06)), fov=50, ap=7, f=tuple(wr(84.6)))), (85.4, dict(tgt=tuple(wr(85.4) + (-.12, 0, -.04)), fov=40)), hand=1., seed=32, shake=[(t0, .5, 9) for t0 in SHOTS_])

    def f(t):
        C = c.at(t)
        C["eye"] = np.array(C["eye"], float) + e(t)
        q = Frame(t, A6, C).add(D, A)
        blaze(q, t, C["eye"], pts=[p for p in FIRE if p[1] > 6.4 or abs(p[0]) > 1.6])
        hold_fire(q, D, t)
        wounds(q, D, t)
        q.fire(A, SHOTS_, k=1.1, L=4, col=(.35, .95, 1.6))
        w = A.sol(t)[0]["W"][0]
        q.sp = [COLD, dict(p=tuple(w[:3, 3] + (0, .2, 0)), d=(.10, 1, .10), a=46, r=14, c=(42, 44, 48), soft=.8)]
        q.L.append((tuple(e(t) + (-.5, -.1, .3)), 2.0, (.5, .58, .75), .5))
        q.sm.append(fog(50, (-2.2, 4, .05), (2.2, 15, .5), (.5, 1.2), (.040, .046, .058), .28, 2))
        return q.out(dict(expo=1.15, con=.18, shad=(0, .001, .004)))
    return f


def slow(t):
    """Время обломков: сразу после выстрела замедление, к концу обычный ход."""
    x = t - HIT
    return x if x < .12 else .12 + (x - .12) * .30 if x < 2.2 else .744 + (x - 2.2) * .9


def hand_at(t, A, wr):
    """Кисть с папкой: крутится в воздухе и падает в ладонь 1DEX1."""
    k = float(np.clip((t - HIT) / (89.15 - HIT), 0, 1))
    end = P.fists(A.sol(max(t, 89.15))[0])[1] + (.04, .10, .34)
    p = wr + (end - wr) * k ** .85 + np.array([.55 * np.sin(np.pi * k), 0, 1.25 * 4 * k * (1 - k) * .55 + .0])
    R0 = models.rot("y", 24) @ models.rot("x", 12) @ np.array([[0, 1., 0], [1, 0, 0], [0, 0, -1]])
    sp = 1 - (1 - k) ** 1.5
    return p, models.rot("y", 360 * sp) @ models.rot("x", 360 * sp) @ R0


def z_wrist():
    """Выстрел отрывает кисть вместе с папкой. Лампы лопаются от крика. 1DEX1 ловит папку."""
    a, b = 85.2, 90.
    D, A = boss(), dex(a, b)                                        # Магистр за камерой
    wr0 = D.bone(HIT, "handL", (8.6, 0, 11.))
    c = Cam((85.4, dict(eye=(.70, -1.5, 1.30), tgt=(.30, 5.4, 1.98), fov=44, ap=5, f=(.4, 5.2, 1.9))), (HIT + .1, dict(fov=42)), (87.8, dict(eye=(.95, -1.1, 1.32), tgt=(.10, 4.6, 2.10), fov=46, f=(.0, 3.6, 2.0))), (89.2, dict(eye=(1.15, -.5, 1.38), tgt=(-.60, 1.9, 1.50), fov=46, f=(-.9, 1.6, 1.5))), (89.6, dict(eye=(1.15, -.5, 1.36), tgt=(-.62, 1.8, 1.42), fov=45)), hand=.6, seed=33, shake=[(HIT, .9, 5), (HIT + .45, 1.2, 3)])
    lamps = [(0, y) for y in (-3, 3, 9, 15)]

    def f(t):
        k = 0. if t > HIT + .42 else 1.
        em = k * (.22 + .5 * float(ss(t, HIT + .15, HIT + .40)))
        q = Frame(t, dict(A6, emk=em, blk=.05 + .4 * em), c.at(t)).add(A)
        d = D.at(t)
        u = slow(t)
        blaze(q, t, q.c["eye"], pts=[p for p in FIRE if p[1] > 6.4 or abs(p[0]) > 1.6])
        wounds(q, D, t)
        if t < HIT:
            hold_fire(q, D, t)
            q.C += d
        else:
            at, R = hand_at(t, A, wr0)
            Pc, B = blood.boss_sever(d, "handL", at, R)
            wr = (d[0]["M"][F.BI["foreL"]] @ np.array([8.6, 0, 11., 1.]))[:3]
            q.C += [*d, Pc[0]] if isinstance(Pc, list) else [*d, Pc]
            q.db += B
            sp_ = lambda *z, **kk: q.db.extend(blood.spray(*z, tone="dark", **kk))      # noqa: E731
            sp_(wr0, (2.0, -1.4, 1.8), 620, spread=.6, t=u, dt=.15, seed=1)
            sp_(wr, (.6, -1.0, 1.0), 380, spread=.6, t=u + .3, dt=min(u + .3, .8), seed=2)
            sp_(at, (.8, -.4, .2), 160, spread=.9, t=.14, dt=.12, seed=3)
            W, e, L, _ = SS.burning(Pc, t=t, up=(.30 * np.cos(t), .1, 1.))
            q.W += W
            q.gl.append(e)
            q.L += L
            for i, (x, y) in enumerate(lamps):                      # лампы лопаются
                q.gl.append(fx.sparks(t, HIT + .42 + .05 * i, (x, y, 4.7), n=90, d=(0, 0, -.4), spread=1.1, speed=(1, 6), kind="fire", life=1.6, seed=i))
                q.L.append(((x, y, 4.4), 6., tuple(np.array([5, 4.4, 3.2]) * float(np.exp(-max(t - HIT - .42 - .05 * i, 0) * 9) * (t > HIT + .42 + .05 * i))), .3))
        q.fire(A, [HIT], k=1.9, L=4.4, col=(.35, .95, 1.6))
        q.sp = [COLD, spot((-1.8, -1.6, 3.2), (-.6, 1.4, 1.4), 60, 14, (30, 29, 28))]
        q.L += [((-.9, -1.2, 2.2), 3.4, (.6, .66, .82), .5)]
        q.gl.append(fx.motes(t, q.c["eye"], (0, 1, .05), col=(1., .7, .4), k=.8))
        q.sm.append(fog(50, (-2.2, 4, .05), (2.2, 15, .5), (.5, 1.2), (.040, .046, .058), .28, 2))
        q.L = q.L[:14]
        return q.out(dict(expo=1.15, con=.18, shad=(0, .001, .004)))
    return f


FP = np.array([-.86, 1.62, 1.10])                                    # папка в руках


def z_fire():
    """1DEX1 сдирает чёрные пальцы и сбивает пламя. Хозяин рассыпается, голос остаётся: «Спроси старика, где последняя страница.»"""
    a, b = 89.4, 95.4
    pat = [89.85 + .22 * i for i in range(5)]
    k = [(a, dict(x=-.95, y=1.15, yaw=168, sf=.3, cp=18, hp=26, Ll=(-.10, .40, 1.10), Rl=(.10, .38, 1.34)))]
    for t0 in pat:
        k += [(t0 - .08, dict(Rl=(.08, .34, 1.40))), (t0, dict(Rl=(.02, .42, 1.22)), "in")]
    k += [(91.2, dict(Rl=(.20, .40, 1.14), cp=8, hp=20)), (91.9, dict(hp=2, hy=8)), (93.0, dict(hp=-10, hy=-8)), (94.6, dict(hy=20, hp=-14)), (b, dict())]
    A = Act("std", k, a, b, skin="dex", vest=True, seed=1, left=lambda t, so: [neck(so, t)])
    D, M = boss(), Act("master", [(a, gun("master", "CARRY", x=.95, y=.5, yaw=184)), (91.8, dict(hy=0)), (92.4, dict(hy=-12, hp=8)), (b, dict(hp=16, hy=-16))], a, b, w="sg_master", seed=2)
    c = Cam((89.6, dict(eye=(.62, 2.95, 1.36), tgt=(-.86, 1.35, 1.20), fov=46, ap=7, f=(-.9, 1.4, 1.2))), (90.9, dict(eye=(.55, 2.85, 1.34), tgt=(-.84, 1.35, 1.20), fov=44)), (91.25, dict(eye=(.02, -1.9, 1.62), tgt=(-.02, 4.6, 1.50), fov=50, f=(.3, 5., 1.6))), (95., dict(eye=(.04, -1.5, 1.58), tgt=(-.02, 4.6, 1.30), fov=48)), hand=.6, seed=34)

    def cam_(t):                                                     # два кадра: крупно, потом общий
        return c.at(t if t < 90.9 else max(t, 91.25))

    def f(t):
        q = Frame(t, A6, cam_(t)).add(A, M)
        d = D.at(t)
        if d:
            Pc, B = blood.boss_sever(d, "handL")
            q.C += d
            if t < 91:
                q.db += B
        wounds(q, D, t)
        fk = float(1 - ss(t, 91.0, 92.4)) * .75 + .25
        blaze(q, t, q.c["eye"], k=fk)
        so = A.sol(t)[0]
        l = P.fists(so)[1]
        y = np.array([.10, .12, 1.])
        y /= np.linalg.norm(y)
        yaw = np.radians(float(A.pose(t)["yaw"][0]))
        n = np.array([np.sin(yaw), -np.cos(yaw), .35])
        fire = float(np.clip(1 - (t - 89.8) / 1.0, 0, 1))
        F_ = SP.lay("folder", l + (0, .02, .20), y, -n / np.linalg.norm(n), 1.)
        q.W.append(("folder_burn" if t < 91 else "folder_burn", F_))
        if fire > 0:
            for i, x in enumerate((-.05, .07, .01)):
                m = np.eye(4)
                m[:3, 0], m[:3, 1], m[:3, 2] = F_[:3, 0], np.array([0, 0, 1.]) * (.3 + .7 * fire) * (1., .7, .5)[i], F_[:3, 2] * (1 if i % 2 else -1) * .8
                m[:3, 3] = F_[:3, 3] + F_[:3, 1] * .16 + F_[:3, 2] * x + F_[:3, 0] * .01 * i
                q.W.append((f"flame{(int(t * 14) + 3 * i) % guns.FN}", m))
            q.L.append((tuple(l + (0, .1, .6)), 3., tuple(np.array([2.6, 1.1, .35]) * fire), .3))
        for t0 in pat:
            q.gl.append(fx.sparks(t, t0, tuple(l + (0, .02, .28)), n=30, d=(0, .3, .8), spread=.8, speed=(.6, 3), kind="fire", life=.6, seed=int(t0 * 9), w=.005))
        if t > 90.8:
            q.sm.append(fx.puffs(t, 90.9, tuple(l + (0, 0, .3)), n=10, r=.08, speed=.4, up=.9, life=2.4, size=(.05, .3), col=(.10, .10, .10), al=.35, seed=3))
        if t > 90.5:                                                # Хозяин осыпается пеплом
            for j, z in enumerate((2.6, 1.9, 1.2, .6)):
                s, g = ash(t, 90.7 + .28 * j, (.45, 5.5, z), seed=j, n=30, k=.6)
                q.sm.append(s), q.gl.append(g)
        q.sp = [COLD, spot((1.4, 4.4, 3.2), (-.8, 1.3, 1.2), 60, 14, (22, 20, 18)) if t < 90.9 else spot((.2, -3.0, 3.6), (0., 1.2, 1.3), 64, 14, (26, 26, 29))]
        q.L += [((.2, 2.4, 1.9), 3., (.6, .6, .7), .5)]
        q.L = q.L[:14]
        q.sm.append(fog(50, (-2.2, 4, .05), (2.2, 15, .5), (.5, 1.2), (.040, .046, .058), .28, 2))
        return q.out(dict(expo=1.15, con=.18, shad=(0, .001, .004)))
    return f


WX = -2.36                                                          # плоскость стены, по которой ползут тени


def z_shadows():
    """Пепел на полу собирается в рогатую тень, к ней сползаются ещё три, все уходят по стене в вентиляцию."""
    a, b = 94.6, 99.2
    # (демон, y, откуда по x, когда появилась)
    N = [(0, 5.5, 1.3, 95.0), (1, 7.5, 3.6, 95.5), (2, 3.6, 3.8, 95.7), (3, 9.3, 4.4, 95.4)]
    go = lambda t, i: kf(t, [(95.4, 0.), (96.4 + .10 * i, .7, "io"), (99.0 + .12 * i, 7.6 + N[i][2] - 1.3, "in")])      # noqa: E731
    e = .010

    def flat(i, wall):
        def post(t, M, p):
            xb = N[i][2] - float(go(t, i))
            y = N[i][1] + (5.4 - N[i][1]) * .55 * float(ss(t, 96.6, 98.8))
            X = np.eye(4)
            if wall:                                                # ступни под полом, пока голова не дошла до стены
                X[:3, :3] = [[0, -e, 0], [1, 0, 0], [0, 0, 1]]
                X[:3, 3] = (WX + .012 + .004 * i, y, -(xb - WX))
            else:
                X[:3, :3] = [[0, 0, -1], [1, 0, 0], [0, -e, 0]]
                X[:3, 3] = (xb, y, .014 + .004 * i)
            return X @ M
        return post
    S = [Dem(k, [(a, dict(x=0, y=0, yaw=0, armR=(-10, 40, 0), armL=(-10, -40, 0))), (96.4, dict(armR=(-20, 60, 0), armL=(-20, -30, 0))), (97.2, dict(armR=(-20, 150, 0), armL=(-20, -60, 0))), (97.8, dict(armR=(-20, 70, 0), armL=(-20, -150, 0))), (98.4, dict(armR=(-20, 150, 0), armL=(-20, -70, 0))), (b, dict(armL=(-20, -140, 0)))], walk=False, eyes=3.4, post=flat(i, w), seed=i,
             diss=lambda t, i=i: float(1 - ss(t, N[i][3], N[i][3] + .7))) for i, (k, *_) in enumerate(N) for w in (False, True)]
    c = Cam((95., dict(eye=(1.9, 1.9, 2.5), tgt=(-.5, 5.6, .15), fov=50, ap=5, f=(0, 5.5, .1))), (96.5, dict(eye=(1.95, 2.3, 2.1), tgt=(-1.2, 5.8, .6), fov=52)), (98.8, dict(eye=(2.0, 2.5, 1.5), tgt=(-2.2, 5.8, 3.0), fov=58, f=(-2.3, 5.6, 2.8))), hand=.6, seed=35)
    g = np.random.default_rng(6)
    n = 260
    p0 = np.stack([g.uniform(-1.6, 2.6, n), 5.4 + g.uniform(-2.2, 2.2, n), np.full(n, .02)], 1)

    def f(t):
        q = Frame(t, A6, c.at(t)).add(*S)
        # гладкая стена с решёткой над шкафами
        q.db += [bx((WX - .02, 5.6, 2.5), (.018, 2.9, 2.5), "light_gray_concrete#8f989f", wet=.05, tex=.7)]
        q.W.append(("grille", SP.lay("grille", (WX + .02, 5.4, 4.35), (0, 0, 1.), (1., 0, 0), 1.)))
        k = float(ss(t, 95., 96.0))
        q0 = np.array([.2, 5.5, .02])
        p = p0 + (q0 + (p0 - (0.5, 5.4, .02)) * (.55, .25, 1) - p0) * k
        p[:, 2] = .02 + .22 * np.sin(np.pi * k) * g.random(n) if False else .02 + .18 * np.sin(np.pi * k) * (np.arange(n) % 7) / 7
        if t < 96.4:
            for i in range(n):                                      # хлопья пепла сползаются
                q.db.append(bx(tuple(p[i]), (.022, .022, .004), "black_concrete#101014", models.rot("z", i * 40), wet=0., tex=.2))
        blaze(q, t, q.c["eye"], k=.55, pts=[(1.9, 8.8, 1.), (-1.6, 9.6, 1.1), (.6, 10.2, 1.3)])
        q.L = [((.4, 5.0, 2.9), 6.5, (1.9, 1.5, 1.2), .5), ((1.2, 8.2, 1.2), 5., (2.6, 1.05, .3), .3)]
        q.sp = [spot((1.9, 1.2, 4.2), (-1.6, 5.8, 1.6), 90, 16, (40, 38, 40)), spot((2.4, 10.6, 4.2), (-1.6, 5.8, 1.4), 80, 16, (24, 30, 42))]
        q.sm.append(fog(24, (-2., 6, .05), (2.2, 12, .4), (.5, 1.2), (.040, .046, .058), .18, 2))
        return q.out(dict(expo=1.2, con=.16, shad=(0, .001, .004), black=float(ss(t, 98.75, 99.05))))
    return f


SHOTS = [("s6_23", 74.6, 77.8, x_enter), ("s6_24", 77.8, 80.4, y_master), ("s6_25", 80.4, 85.4, z_pov), ("s6_26", 85.4, 89.6, z_wrist), ("s6_27", 89.6, 95.0, z_fire), ("s6_28", 95.0, 99.1, z_shadows)]
