"""Сцена 6 «Штурм», финал: крестоносцы вступают в бой, крест на затворе, архив, Хозяин теряет кисть с папкой."""
import numpy as np
import blood
import figure as F
import fx
import guns
import models
import play as P
import scenes_places as SP
import scenes_still as SS
from play import Act, Cam, Dem, Frame, Rigid, Shells, T4, ash, bx, cue, fade, fling, fog, gun, halves, hang, infist, kf, neck, office_chair, papers, say, shade, spot, ss, steps, table, twoh, xf
from sc6b import ALARM, DARK, evil, four

T33 = say(33, 70.7)
T34 = say(34, 75.5, "demon")
T35 = say(35, 78.0)
T36 = say(36, 91.6, "demon")

LIT = dict(DARK, emk=.0, haze=.013, skyc=(.105, .108, .122), gnd=(.046, .045, .048))
WARM = [((0, 9.6, 3.0), 6., (3.2, 2.5, 1.6), .4), ((0, 6.6, 2.4), 7., (1.3, 1.1, .85), .5)]      # свет из открытого лифта
REC = {"sg_master": "дробовик Магистра", "sg_cook": "четыре ствола Повара", "sg_teach": "дробовик Учителя"}


def hallfog(c=(.034, .036, .042), a=.20):
    return fog(44, (-6, -8, .05), (6, 7, .8), (.8, 2.0), c, a, 3)


# ---------------------------------------------------------- шесть выстрелов
SIX = [(45.72, 0, (-.62, 3.3)), (45.98, 1, (-1.55, 4.0)), (46.28, 2, (1.66, 3.8)), (46.72, 1, (-1.75, 1.9)), (46.98, 0, (-.50, 1.4)), (47.28, 2, (1.55, 1.8))]
for _t, _k, _ in SIX:
    cue(_t, REC[("sg_master", "sg_cook", "sg_teach")[_k]], 1.), cue(_t + .05, "демон стал пеплом", .45)


def n_six():
    """1DEX1 пригнулся: шесть выстрелов, шесть теней рассыпаются."""
    a, b = 45.2, 48.6
    X = four(a, b, a - 1.)
    for i, x in enumerate(X):
        x.kick, x.kickk = [t for t, k, _ in SIX if k == i], 1.7
    me = Act("std", [(a, dict(x=.10, y=5.4, yaw=150, z=-.50, lrp=60, llp=60, lrb=96, llb=96, foot=0., cp=62, hp=34, arp=150, alp=150, arb=70, alb=70, aro=10, alo=10)), (47.7, dict()), (b, dict(cp=40, hp=-10, arp=110, alp=110))], a, b, skin="dex", vest=True, seed=2, shiver=.8, left=lambda t, so: [neck(so, t)])
    N = []
    for i, (t0, k, (x, y)) in enumerate(SIX):
        N.append((t0 + .02, shade([*P.walkto((x * 1.25, y - 2.6), (x, y), 44.9, t0, run=.8, arp=70, alp=80), (t0 + .5, dict(run=0., cp=-26, hp=-24, y=y - .35), "out")], a - .4, b, die=t0 + .06, seed=20 + i)))
    c = Cam((45.4, dict(eye=(3.9, .2, 2.75), tgt=(-.45, 5.6, .95), fov=48, ap=4, f=(-.3, 5.4, 1.2))), (48.2, dict(eye=(3.4, .9, 2.45), tgt=(-.30, 6.2, 1.05), fov=46)), hand=.8, seed=21, shake=[(t, (.5, 1.0, .5)[k], 7) for t, k, _ in SIX])

    def f(t):
        q = Frame(t, LIT, c.at(t)).add(*X, me, *[n for _, n in N])
        for i, x in enumerate(X[:3]):
            q.fire(x, x.kick, k=(1.5, 2.6, 1.5)[i], L=8)
        for i, (t0, k, (x, y)) in enumerate(SIX):
            s, g = ash(t, t0 + .06, (x, y - .15, 1.1), seed=i, n=34)
            q.sm.append(s), q.gl.append(g)
        w = [m for n, m in X[3].at(t, clash=False)[1] if n == "godsword"][0]
        gl, li = guns.aura(w, t, .42)
        q.gl.append(gl)
        q.L += li[:1] + WARM + [((.0, 7.0, 2.4), 4.5, (1.6, 1.4, 1.1), .5)]
        q.sp = [dict(p=(0, 11.6, 3.7), d=(0, -1, -.40), a=128, r=22, c=(74, 60, 40), soft=.6), spot((4.6, 4.6, 3.6), (-.4, 4.0, 1.), 84, 14, (34, 37, 48))]
        q.sm.append(hallfog())
        return q.out(dict(expo=1.25, con=.18, shad=(0, .001, .003)))
    return f


# ------------------------------------------------------------------- Молчун
cue(48.4, "шаги в доспехе", .9, d=1.6), cue(48.95, "щит держит удар", 1.), cue(49.35, "щит держит удар", .9), cue(49.75, "щит держит удар", .9), cue(49.4, "стол опрокинут", .8)
CUT0, CUT1 = 51.55, 51.95
cue(51.5, "божий меч", 1.), cue(51.6, "меч рубит", 1.), cue(51.75, "меч рубит", .8), cue(52.5, "демон стал пеплом", .8), cue(52.75, "демон стал пеплом", .7), cue(53.2, "Обломок узнал", .7)
SW = dict(hold=((.30, .40, 1.22), (.30, .95, .0), (.95, -.30, 0), dict(ew=1.)), alp=20, alo=34, alb=50)      # меч параллельно полу
SHP = dict(Ll=(-.02, .40, 1.30), alt=20)


def o_shield():
    """Молчун идёт со щитом, как стена: искажённые разлетаются вместе со столами."""
    a, b = 48.0, 50.8
    H = ((.40, .06, 1.02), (.52, -.72, .42), (.7, .1, -.7), dict(ew=1.))
    Mu = Act("mute", [(a, dict(x=.1, y=8.4, yaw=0, run=.8, cp=20, hp=-14, sf=.4, hold=H, **SHP)), (b, dict(y=-2.6), "lin")], a, b, w="godsword", shield=True, eyes=2.2, seed=5, stride=1.5)
    HIT = [(48.95, -.55, 3.4, (-3.4, -5.4, 3.8)), (49.28, .62, 2.1, (3.6, -5.0, 3.4)), (49.72, -.35, .2, (-2.4, -5.8, 4.4)), (50.05, .70, -1.1, (3.2, -5., 3.6)), (50.3, -.70, -2.1, (-3.6, -4.6, 3.2))]
    N = [evil(n, P.walkto((x + 1.9 * np.sign(x), y - 1.5), (x, y), t0 - .8, t0, arp=80, alp=86), 20 + i, t0 - 1.1, b) for i, (n, (t0, x, y, v)) in enumerate(zip((1, 6, 3, 8, 5), HIT))]
    TB = [(49.36, (-1.15, 1.5), (-4.0, -4.6, 2.2), (2., 5., -4.)), (49.85, (1.25, -.6), (4.2, -4.2, 2.4), (3., -4., 4.))]
    D = [Rigid((.75, .38, .38), T4((x, y, .39)), v, w, t0, 2., e=.2, mu=.5, hz=240) for t0, (x, y), v, w in TB]
    c = Cam((48.2, dict(eye=(.55, -1.2, 1.15), tgt=(.05, 5.4, 1.25), fov=50, ap=4, f=(.1, 5.4, 1.3))), (49.4, dict(eye=(.75, -3.4, 1.10), tgt=(.02, 1.8, 1.25), fov=52, f=(.1, 1.6, 1.3))), (50.6, dict(eye=(1.0, -6.4, 1.05), tgt=(.05, -2.0, 1.30), fov=54, f=(.1, -2.2, 1.3))), hand=1., seed=22, shake=[(t0, .55, 6) for t0, *_ in HIT])

    def f(t):
        q = Frame(t, LIT, c.at(t)).add(Mu)
        for i, (n, (t0, x, y, v)) in enumerate(zip(N, HIT)):
            C, W = n.at(t)
            if t > t0:
                C, W, _ = fling(C, W, t, t0, v, (1., .4 * (-1) ** i, .3), 300 + 40 * i)
                q.gl.append(fx.sparks(t, t0, (x * .5, y + .45, 1.25), n=40, d=(np.sign(v[0]) * .5, -1, .5), speed=(2, 8), kind="fire", life=.4, seed=i))
            q.C += C
        for i, (d, (t0, (x, y), v, w)) in enumerate(zip(D, TB)):
            q.db += xf(table((0, 0, -.39), (.75, .38, .78)), d.at(t) if t > t0 else T4((x, y, .39)))
            q.db += papers(t, t0, np.array([[x, y, .82]] * 9) + np.random.default_rng(i).normal(size=(9, 3)) * (.3, .15, 0), seed=i)
        gl, li = guns.aura(Mu.sol(t)[0]["W"][0], t, .5)
        y = float(Mu.pose(t)["y"][0])
        q.gl.append(gl)
        q.L += li + WARM + [((.9, y - 2.0, 1.7), 3.6, (.9, .86, .8), .5)]
        q.sp = [dict(p=(0, 11.6, 3.7), d=(0, -1, -.32), a=128, r=24, c=(74, 60, 40), soft=.6), spot((2.6, -7.4, 3.5), (0, 0., 1.), 80, 16, (30, 33, 42))]
        q.sm.append(hallfog())
        return q.out(dict(expo=1.25, con=.18, shad=(0, .001, .003)))
    return f


RING = [(28, 1.75), (66, 2.15), (100, 1.7), (138, 2.05), (172, 1.65), (208, 2.1), (240, 1.75), (276, 2.15), (312, 1.75), (350, 2.05)]


def p_slash():
    """Один взмах по кругу: золотая дуга, десять теней разрублены. Обломок узнаёт меч и отступает."""
    a, b = 50.4, 55.0
    X0, Y0 = 0., -2.6
    low = dict(hold=((.36, .26, 1.0), (.62, .72, -.30), (.7, -.6, 0), dict(ew=1.)), alp=20, alo=34, alb=50)
    Mu = Act("mute", [(a, dict(x=X0, y=Y0, yaw=-46, foot=0., sf=.5, cp=8, cy=-10, **low)), (51.35, dict(yaw=-78, cy=-26, cp=12, dip=.12, **SW)), (CUT0, dict(yaw=-70)), (CUT1, dict(yaw=290, cy=6, cp=6), "lin"), (52.2, dict(yaw=318, cy=16), "out"), (53.0, dict(cp=2, dip=0., **{**low, "hold": ((.36, .30, 1.04), (.40, .84, -.16), (.8, -.3, 0), dict(ew=1.))})), (b, dict(yaw=340, hy=20))], a, b, w="godsword", shield=True, eyes=2.4, seed=5)
    fi = lambda t: np.radians(float(Mu.pose(t)["yaw"][0]) - 90)     # noqa: E731
    blade = lambda t: np.arctan2(*(Mu.sol(t)[0]["W"][0][:2, 1][::-1]))      # noqa: E731
    T = np.linspace(CUT0, CUT1, 80)
    B = np.unwrap([blade(t) for t in T])
    N = []
    for i, (an, r) in enumerate(RING):
        th = np.radians(an)
        p = np.array([X0 + r * np.cos(th), Y0 + r * np.sin(th)])
        q0 = np.array([X0 + (r + 2.2) * np.cos(th + .2), Y0 + (r + 2.2) * np.sin(th + .2)])
        w = B[0] + np.mod(th - B[0], 2 * np.pi)
        tc = float(np.interp(w, B, T))
        d = np.array([-np.sin(th), np.cos(th), .0]) * .8 + np.array([np.cos(th), np.sin(th), 0]) * .5
        yw = np.degrees(np.arctan2(p[0] - X0, -(p[1] - Y0))) + 180
        N.append((tc, tc + .75 + .06 * (i % 4), d, p, shade([(a, dict(x=q0[0], y=q0[1], yaw=yw, run=.8, arp=80, alp=80, cp=10)), (51.3, dict(x=p[0], y=p[1], run=0., arp=84, alp=70)), (b, dict())], a, b, seed=30 + i)))
    Ob = Dem(3, [(a, dict(x=1.2, y=-9.6, yaw=186)), (52.0, dict(y=-7.6), "out"), (52.9, dict(head=(8, -14, 0))), (53.3, dict(head=(14, -20, 8), armL=(-120, -10, 0), foreL=(-104, 0, 0))), (53.9, dict(head=(16, -8, 6))), (54.2, dict(armL=(-40, -20, 0), foreL=(-60, 0, 0), y=-8.0)), (b, dict(y=-9.8, armL=(0, -14, 0), foreL=(-10, 0, 0)), "in")], eyes=5.)
    c = Cam((50.6, dict(eye=(3.9, 1.9, 2.35), tgt=(.1, -2.9, .95), fov=52, ap=4, f=(0, -2.6, 1.2))), (52.1, dict(eye=(3.7, 2.0, 2.25), tgt=(.1, -2.9, .95), fov=52)), (53.0, dict(eye=(2.7, 1.2, 1.85), tgt=(.5, -4.6, 1.35), fov=46, f=(.8, -7.6, 1.8))), (54.6, dict(eye=(2.5, .9, 1.75), tgt=(.8, -6.4, 1.75), fov=40)), hand=.7, seed=23, shake=[(51.6, .6, 6), (51.8, .5, 6)])

    def f(t):
        q = Frame(t, LIT, c.at(t)).add(Mu, Ob)
        for i, (tc, ta, d, p, n) in enumerate(N):
            C, Bx = halves(n, t, tc, d, seed=i)
            k = float(ss(t, ta, ta + .45))
            q.C += fade(C, k)
            if k < .5:
                q.db += Bx
            if tc < t < ta + 1.:
                q.db += P.drops((*p, .78), d * 3.2 + (0, 0, 1.4), 90, t, tc, dt=.10, spread=.6, seed=i, tone="dark")
            s, g = ash(t, ta, (p[0] + d[0] * .5, p[1] + d[1] * .5, .45), seed=i, n=22, k=.8)
            q.sm.append(s), q.gl.append(g)
        so, _ = Mu.sol(t)
        gl, li = guns.aura(so["W"][0], t, .55 + 1.1 * float(ss(t, 51.3, 51.6) * (1 - ss(t, 52., 52.6))))
        q.gl.append(gl)
        if CUT0 < t < CUT1 + .35:                                   # дуга меча
            e = min(t, CUT1)
            a1 = float(np.interp(e, T, B))
            a0 = max(a1 - np.radians(210) * (1 - float(ss(t, CUT1, CUT1 + .3))), B[0])
            o = np.array([X0, Y0, so["W"][0][2, 3]])
            q.rb.append(SS.slash(o, (1, 0, 0), (0, 1, 0), np.degrees(a0), np.degrees(a1), 1.1, 3.05, k=1.2 * (1 - float(ss(t, CUT1 + .05, CUT1 + .35)))))
        q.L += li + WARM[1:] + [((1.6, -.6, 2.4), 5., (.8, .8, .86), .5), ((.4, -6.4, 3.0), 4.5, (.7, .85, 1.3), .4)]
        q.sp = [spot((3.6, 3.6, 3.7), (.0, -2.8, .8), 84, 16, (40, 42, 50)), spot((-3.4, -10.6, 3.6), (.4, -4.5, 1.2), 80, 16, (36, 44, 64))]
        q.sm.append(hallfog())
        return q.out(dict(expo=1.25, con=.18, shad=(0, .001, .003)))
    del fi
    return f


# ------------------------------------------------------------------ Учитель
TSH = [(55.35, -1, .9), (55.75, 1, .2), (56.15, -1, -.9), (56.55, 1, -1.6), (56.95, -1, -2.6), (57.3, 1, -3.0)]
cue(54.7, "прыжок на стол", .8), cue(54.9, "скольжение", .8, d=2.4), cue(55.2, "Шип стрекочет", .8)
for _t, _s, _ in TSH:
    cue(_t, REC["sg_teach"], .9, pan=.4 * _s), cue(_t + .06, "демон стал пеплом", .4, pan=.4 * _s), cue(_t + .5, "гильза", .4)


def q_table():
    """Учитель скользит на коленях по длинному столу и бьёт в обе стороны. Шип бежит за ним по потолку."""
    a, b = 54.4, 58.4
    kn = dict(z=.44, foot=0., lrp=4, llp=4, lrb=94, llb=94, lro=8, llo=8)
    keys = [(a, gun("teach", "AIM", x=0., y=4.4, yaw=0, z=.35, foot=0., lrp=60, llp=30, lrb=80, llb=70, cp=10)), (54.85, dict(y=3.1, **kn), "in")]
    pos = lambda t: 3.1 - 7.0 * (1 - (1 - min(max((t - 54.85) / 3.1, 0), 1)) ** 1.6)      # noqa: E731
    for i, (t0, s, _) in enumerate(TSH):
        keys += [(t0 - .07, dict(y=pos(t0 - .07), yaw=-62 * s), "io"), (t0 + .10, dict(y=pos(t0 + .10), yaw=-58 * s))]
    keys += [(58.0, dict(y=pos(58.0), yaw=0)), (b, dict())]
    A = Act("teach", keys, a, b, w="sg_teach", seed=4, kick=[t for t, *_ in TSH], kickk=1.6)
    N = []
    for i, (t0, s, y) in enumerate(TSH):
        yw = np.radians(-62 * s)
        p, d = A.muz(t0)
        x = p[0] + d[0] * .95
        yy = p[1] + d[1] * .95
        N.append((t0, (x, yy), shade([*P.walkto((x * 2.3, yy - .8), (x, yy), t0 - 1.2, t0, arp=86, alp=80), (b, dict(run=0., cp=-20))], a - .6, b, die=t0 + .05, seed=50 + i)))
        del yw
    Sp = Dem(2, [(a, dict(pelvis=(30, 0, 0), chest=(20, 0, 0), head=(-44, 0, 0), x=.1, y=7.6, yaw=0)), (b, dict(y=-1.4), "lin")], eyes=5., post=hang(3.98))
    sh = Shells([(t0 + .12, A.muz(t0)[0] - A.muz(t0)[1] * .55, P.shell_side(A, t0)) for t0, *_ in TSH], item="shell", floor=0.)
    g = np.random.default_rng(12)
    pp = np.stack([g.uniform(-.45, .45, 46), np.linspace(3.2, -4.2, 46) + g.normal(0, .1, 46), np.full(46, .80)], 1)
    ys = np.array([pos(t) for t in np.linspace(54.85, 58, 120)])
    pt = np.array([np.linspace(54.85, 58, 120)[np.argmin(np.abs(ys - (y + .5)))] for y in pp[:, 1]])
    c = Cam((54.6, dict(eye=(1.55, -5.4, 1.52), tgt=(.0, 2.6, 1.15), fov=50, ap=4, f=(0, 2.4, 1.2))), (56.2, dict(eye=(1.70, -5.9, 1.42), tgt=(.0, .2, 1.40), fov=54, f=(0, 0, 1.3))), (58.2, dict(eye=(1.85, -6.6, 1.36), tgt=(.0, -2.8, 1.60), fov=58, f=(0, -3.0, 1.3))), hand=.9, seed=24, shake=[(t0, .35, 7) for t0, *_ in TSH])

    def f(t):
        q = Frame(t, LIT, c.at(t)).add(A, Sp, *[n for _, _, n in N])
        q.db += table((0, -.55, 0), (.55, 4.1, .78)) + papers(t, pt, pp, seed=3)
        q.fire(A, A.kick, k=1.6, L=5)
        for i, (t0, (x, y), n) in enumerate(N):
            s, g_ = ash(t, t0 + .05, (x, y, 1.1), seed=i, n=28)
            q.sm.append(s), q.gl.append(g_)
        W, D = sh.at(t)
        q.W += W
        q.db += D
        y = float(A.pose(t)["y"][0])
        q.L += WARM + [((.9, y - 1.8, 1.9), 3.6, (.95, .92, .88), .5), ((0, y + 2.2, 2.9), 3.6, (.6, .8, 1.3), .4)]
        q.sp = [dict(p=(0, 11.6, 3.7), d=(0, -1, -.30), a=128, r=24, c=(74, 60, 40), soft=.6), spot((2.8, -7.6, 3.3), (0, -.5, 1.4), 84, 16, (32, 35, 44))]
        q.sm.append(hallfog())
        return q.out(dict(expo=1.25, con=.18, shad=(0, .001, .003)))
    return f


# -------------------------------------------------------------------- Повар
TB4 = 59.75
cue(58.5, "Бык ревёт", 1.), cue(TB4, REC["sg_cook"], 1.2), cue(TB4 + .03, REC["sg_cook"], 1., pitch=.8), cue(60.35, "стену проломили", .9), cue(60.2, "кресло катится", .8, d=1.6)


def r_cook():
    """Четыре ствола в Быка в упор: того выносит вместе с дверью, Повара откатывает на кресле."""
    a, b = 58.0, 62.4
    ch = lambda t: 2.95 + kf(t, [(TB4 + .12, 0.), (62.4, 4.4, "out")])      # noqa: E731  кресло едет к лифту
    sit = dict(z=-.10, foot=0., lrp=86, llp=80, lrb=70, llb=62, lro=8, llo=8)
    A = Act("cook", [(a, gun("cook", "AIM", x=0., y=2.2, yaw=0, sf=.4, cp=4)), (TB4 - .02, dict(hp=6)), (TB4 + .16, dict(sit, y=2.85, cp=-14), "out"), (60.6, dict(y=ch(60.6) - .10, cp=-8, yaw=70), "lin"), (61.2, dict(y=ch(61.2) - .06, yaw=190), "lin"), (61.8, dict(y=ch(61.8), yaw=300), "lin"), (b, dict(y=ch(b), yaw=352, hp=-8), "out")], a, b, w="sg_cook", seed=3, kick=[TB4], kickk=3.2)
    run = dict(pelvis=(24, 0, 0), chest=(30, 0, 0), head=(-6, 0, 0), armR=(-40, 30, 0), armL=(-40, -30, 0), foreR=(-50, 0, 0), foreL=(-50, 0, 0))
    hit = dict(pelvis=(-30, 0, 0), chest=(-20, 0, 0), head=(-40, 0, 0), armR=(-90, 40, 0), armL=(-90, -40, 0), foreR=(-20, 0, 0), foreL=(-20, 0, 0), thighR=(-50, 0, 0), thighL=(-40, 0, 0), shinR=(30, 0, 0), shinL=(40, 0, 0))
    B = Dem(1, [(a, dict(x=0., y=-9.5, yaw=180, **run)), (TB4, dict(y=.10), "lin"), (TB4 + .14, dict(y=-1.0, z=.35, **hit), "out"), (60.3, dict(y=-5.6, z=.75), "lin"), (60.9, dict(y=-9.6, z=-.3, pelvis=(-74, 0, 0)), "lin"), (b, dict(y=-10.4), "out")], eyes=lambda t: 6. if t < TB4 else 6. * (.4 + .6 * float(np.sin(t * 40) > 0)) if t < 60.6 else 1.5)
    g = np.random.default_rng(5)
    XZ = [(x, z) for x in np.arange(-1.05, 1.1, .3) for z in np.arange(.15, 2.7, .3)]
    p = np.array([(x, -6.6, z) for x, z in XZ])
    n = len(p)
    td = 60.36
    S = fx.Bodies(p, np.stack([p[:, 0] * g.uniform(.6, 2.2, n), -g.uniform(3, 9, n), g.uniform(-.5, 3.2, n)], 1), np.full(n, .28), g.uniform(-12, 12, n), td, 2., seed=2)
    st = np.stack([g.uniform(.5, 1., n), np.full(n, .22), g.uniform(.5, 1., n)], 1)
    lay = [SS.E.B("spruce_planks"), SS.E.B("spruce_planks#6a4a2c")]
    c = Cam((58.4, dict(eye=(3.7, 2.7, 1.42), tgt=(-.4, -.8, 1.42), fov=58, ap=4, f=(0, 1.0, 1.4))), (59.72, dict(eye=(3.6, 2.4, 1.36), tgt=(-.2, .6, 1.45), fov=56)), (60.25, dict(eye=(3.4, 1.6, 1.40), tgt=(-.5, -4.2, 1.35), fov=54, f=(0, -5., 1.3))), (60.6, dict(eye=(3.4, 1.7, 1.38), tgt=(-.5, -4.4, 1.30), fov=54)), (61.05, dict(eye=(3.8, 3.4, 1.34), tgt=(-.2, 5.2, 1.10), fov=54, f=(0, 5., 1.2))), (62.2, dict(eye=(3.7, 4.2, 1.32), tgt=(-.1, 6.8, 1.05), fov=50, f=(0, 7, 1.2))), hand=.9, seed=25, shake=[(59.2, .3, 8), (TB4, 2.4, 4), (td, 1., 6)])

    def f(t):
        q = Frame(t, LIT, c.at(t)).add(A, B)
        q.fire(A, [TB4], k=3.4, L=3)
        y = 2.95 if t < TB4 + .12 else ch(t)
        yw = 180. if t < TB4 + .16 else float(A.pose(t)["yaw"][0]) + 180
        q.db += office_chair(T4((0, y, 0), models.rot("z", yw - 180)))
        ds = [bx((s * 1.32, -6.6, 1.4), (.09, .09, 1.4), "gray_concrete#6a7078") for s in (-1, 1)] + [bx((0, -6.6, 2.86), (1.41, .09, .08), "gray_concrete#6a7078")]
        q.db += ds[:2] + (ds[2:] + [bx((x, -6.6, z), (.15, .03, .15), "spruce_planks") for x, z in XZ] if t < td else P.rows(S, t, lay, .1, .6, st))
        if t > TB4:
            h = B.bone(t, "chest", (0, -4, 30))
            h0 = np.array([0, .10 - .55, 1.7])
            q.db += P.drops(h0, (0, -6.5, 2.4), 620, t, TB4, dt=.06, spread=.5, seed=1, tone="dark") + P.drops(h0, (0, 1.2, 2.2), 260, t, TB4, dt=.05, spread=.9, seed=2, tone="dark") + P.drops(h, (0, -2., 2.), 420, t, TB4 + .05, dt=.5, spread=.9, seed=3, tone="dark")
            q.db += [z for i in range(int(min((t - TB4) * 14, 9))) for z in blood.pool((i * 37 % 11 - 5) * .11, -1.0 - .62 * i, .10 + .03 * (i % 3), seed=i, tone="dark")]
            q.sm.append(fx.puffs(t, TB4, (0, 1.0, 1.4), n=18, r=.3, speed=2.2, up=.5, life=1.1, size=(.12, .6), col=(.16, .155, .15), al=.32, seed=4))
        by = float(B._pos(t)[1])
        q.L += WARM + [((1.7, by + .8, 2.2), 4.6, (1.5, 1.55, 1.8), .5), ((1.4, y - .8, 1.8), 3.8, (1.3, 1.22, 1.1), .5)]
        q.sp = [dict(p=(0, 11.6, 3.7), d=(0, -1, -.30), a=128, r=24, c=(74, 60, 40), soft=.6), spot((4.4, -.6, 3.4), (-.3, -4.2, 1.2), 104, 18, (74, 78, 94))]
        q.sm.append(hallfog())
        return q.out(dict(expo=1.25, con=.18, shad=(0, .001, .003)))
    return f


# ------------------------------------------------------------------ Магистр
cue(62.4, "зарядить патроны", 1.), cue(63.75, "рычаг дробовика", .9), cue(64.85, REC["sg_master"], 1.1), cue(64.9, "демон стал пеплом", .6)


def s_master():
    """Магистр заряжает на ходу, крутит дробовик за рычаг и стреляет не глядя, через плечо."""
    a, b, tf = 62.0, 66.2, 64.85
    belt, port = (-.24, .12, .84), (-.04, .42, 1.16)
    c0 = gun("master", "CARRY")
    k = [(a, dict(c0, x=.35, y=4.6, yaw=0, foot=1., tw=0., Ll=belt, hp=16)), (62.45, dict(Ll=port)), (62.65, dict(Ll=port)), (62.9, dict(Ll=belt)), (63.15, dict(Ll=port)), (63.35, dict(Ll=port, hp=8)), (63.6, dict(hold=((.30, .40, 1.10), (0, 1., .0), (0, 0, -1), dict(ew=1.)), Ll=(-.30, .06, .90), hp=0))]
    for i in range(1, 9):                                           # полный оборот на рычаге
        th = np.radians(45 * i)
        k.append((63.6 + .045 * i, dict(hold=((.30, .40, 1.10 + .05 * np.sin(np.pi * i / 8)), (0, np.cos(th), np.sin(th)), (0, np.sin(th), -np.cos(th)), dict(ew=1.))), "lin"))
    for i, th in enumerate((70, 130, 172)):
        r = np.radians(th)
        k.append((64.25 + .13 * i, dict(hold=((.32, .36 - .06 * i, 1.24 + .10 * i), (0, np.cos(r), np.sin(r)), (0, np.sin(r), -np.cos(r)), dict(ew=1.)))))
    k += [(65.15, dict()), (65.7, dict(hold=((.30, .36, 1.12), (0, .6, .8), (0, .8, -.6), dict(ew=1.)))), (b, dict(y=1.0), "lin")]
    y = lambda t: 4.6 - 1.05 * (t - a)                              # noqa: E731
    k = [(q[0], dict(q[1], y=y(q[0])), *(q[2:] or ("lin",))) for q in k]
    A = Act("master", k, a, b, w="sg_master", seed=2, kick=[tf], kickk=1.2, stride=1.5, left=lambda t, so: [infist(so, "L", "shell", (0, 0, .05), (0, 1, .2), (1, 0, 0), 1.)] if t < 62.62 or 62.8 < t < 63.32 else [])
    p, d = A.muz(tf)
    N = shade([*P.walkto((-.5, 9.2), (p[0] - .05, p[1] + 1.05), 63.2, tf, arp=90, alp=96), (b, dict(run=0., cp=-24))], a, b, die=tf + .05, seed=70)
    M2 = Act("mute", [(a, dict(x=-2.6, y=7.0, yaw=120, sf=.5, hold=((.36, .30, 1.3), (.2, .6, .77), (0, -.7, .6)), alp=50, alo=20, alb=70)), (63.4, dict(yaw=160, hold=((.36, .40, 1.0), (.3, .9, -.2), (.8, 0, .2)))), (b, dict(yaw=130))], a, b, w="godsword", shield=True, eyes=2., seed=5)
    c = Cam((62.2, dict(eye=(-1.30, 1.15, 1.32), tgt=(.30, 4.4, 1.30), fov=44, ap=6, f=(.35, 4.2, 1.4))), (64.3, dict(eye=(-1.35, -.20, 1.34), tgt=(.30, 2.4, 1.38), fov=44, f=(.35, 2.2, 1.4))), (65.8, dict(eye=(-1.40, -1.20, 1.36), tgt=(.32, 1.6, 1.40), fov=46, f=(.35, 1., 1.4))), hand=.7, seed=26, shake=[(tf, .7, 6)])

    def f(t):
        q = Frame(t, LIT, c.at(t)).add(A, N, M2)
        q.fire(A, [tf], k=1.7, L=6)
        s, g_ = ash(t, tf + .05, (p[0], p[1] + 1.1, 1.1), seed=2, n=34)
        q.sm.append(s), q.gl.append(g_)
        gl, li = guns.aura(M2.sol(t)[0]["W"][0], t, .45)
        q.gl.append(gl)
        yy = float(A.pose(t)["y"][0])
        q.L += li[:1] + WARM + [((-.7, yy - 1.5, 1.8), 3.2, (.95, .9, .84), .5)]
        q.sp = [dict(p=(0, 11.6, 3.7), d=(0, -1, -.34), a=128, r=24, c=(74, 60, 40), soft=.6), spot((-2.6, -2.6, 3.2), (.3, 2.6, 1.3), 80, 14, (34, 35, 40))]
        q.sm.append(hallfog())
        return q.out(dict(expo=1.25, con=.18, shad=(0, .001, .003)))
    return f


# ----------------------------------------------------------- крест на затворе
BL = (.45, 1.35, 2.3)
for _t in (66.15, 66.55):
    cue(_t, "пистолет", .9)
cue(67.35, REC["sg_master"], 1.), cue(67.4, "демон стал пеплом", .5), cue(68.4, "нож по металлу", .9), cue(69.2, "нож по металлу", .9), cue(69.75, "крест загорелся", .9), cue(72.95, "пистолет с крестом", 1.), cue(73.0, "демон стал пеплом", .7)


def u_point():
    """Пуля проходит тень насквозь. Магистр сносит её и забирает пистолет."""
    a, b, tm = 65.6, 68.4, 67.35
    A = Act("std", [(a, twoh(x=-.35, y=2.4, yaw=0, sf=.4)), (66.6, dict(y=2.6, foot=1., hp=-6)), (67.0, dict(y=3.0, cp=-10)), (67.4, dict(yaw=24, hp=4)), (67.75, dict(yaw=58, cp=0, tw=0., hold=((.10, .50, 1.12), (-.5, .8, .1), (0, 0, -1), dict(ew=1.6)), Ll=(-.24, .30, 1.0))), (b, dict())], a, b, w="pistol", skin="dex", vest=True, seed=1, kick=[66.15, 66.55], left=lambda t, so: [neck(so, t)])
    N = shade([(a, dict(x=-.36, y=-.2, yaw=180, run=.5, arp=88, alp=94)), (tm, dict(y=1.95), "lin"), (b, dict(run=0.))], a, b, die=tm + .05, seed=71)
    Mg = Act("master", [(a, gun("master", "CARRY", x=1.9, y=4.6, yaw=-40, foot=1.)), (66.9, gun("master", "AIM", x=1.05, y=3.3, yaw=-46, foot=1., hp=2)), (tm + .1, dict()), (67.7, dict(x=.72, y=3.25, yaw=-60, tw=0., Ll=(.02, .52, 1.14))), (b, dict())], a, b, w="sg_master", seed=2, kick=[tm], kickk=1.6)
    c = Cam((65.8, dict(eye=(2.3, .7, 1.40), tgt=(-.3, 1.9, 1.28), fov=48, ap=6, f=(-.35, 2.2, 1.4))), (67.2, dict(eye=(2.4, .8, 1.40), tgt=(.1, 2.6, 1.28), fov=48)), (68.0, dict(eye=(2.2, 1.1, 1.38), tgt=(.15, 2.9, 1.24), fov=42)), hand=.8, seed=27, shake=[(tm, .7, 6)])

    def f(t):
        q = Frame(t, LIT, c.at(t)).add(A, N, Mg)
        q.fire(A, A.kick, L=6)                                      # след пули идёт дальше тени
        q.fire(Mg, [tm], k=1.7, L=3)
        for i, t0 in enumerate(A.kick):                             # дыра в тени: дымок, и она идёт дальше
            p, d = A.muz(t0)
            y = float(N.pose(t0)["y"][0])
            q.sm.append(fx.puffs(t, t0 + .01, (p[0], y - .25, p[2]), n=10, r=.05, speed=1.4, up=.1, life=.6, size=(.03, .2), col=(.014, .014, .016), al=.7, seed=i))
        s, g_ = ash(t, tm + .05, (-.36, 1.9, 1.1), seed=2, n=34)
        q.sm.append(s), q.gl.append(g_)
        q.L += WARM + [((.9, 1.2, 1.9), 3.8, (.95, .9, .86), .5)]
        q.sp = [dict(p=(0, 11.6, 3.7), d=(0, -1, -.36), a=128, r=24, c=(74, 60, 40), soft=.6), spot((3.8, 2.6, 3.5), (-.2, 2.2, 1.2), 84, 14, (40, 42, 50))]
        q.sm.append(hallfog())
        return q.out(dict(expo=1.25, con=.18, shad=(0, .001, .003)))
    return f


def v_carve():
    """Крупно: кинжал вырезает на затворе крест, крест загорается голубым."""
    a, b = 67.8, 70.6
    PTm, NR = guns.PT, 29                                           # строк в рисунке пистолета
    # пистолет лежит в левой ладони, левой щекой к камере; кинжал в правой
    st = [((12.5, 5.2), (12.5, 9.8), 68.3, 68.85), ((10.2, 7.5), (16.8, 7.5), 69.05, 69.6)]      # (строка, столбец) от → до, время
    loc = lambda r, c: np.array([3.5 * PTm, (NR - r - 7.) * PTm, (c - 18.6) * PTm])      # noqa: E731

    def tip(t):
        for i, (p, q_, t0, t1) in enumerate(st):
            if t < t0:
                return np.array(p) if i == 0 else None
            if t <= t1:
                return np.array(p) + (np.array(q_) - p) * float((t - t0) / (t1 - t0))
        return None
    MP = T4((.20, 2.6, 1.03), np.stack([np.array([0, -1., 0]), np.array([-1., 0, 0]), np.array([0, 0, -1.])], 1))      # ствол влево, щека +x к камере
    GR = (MP @ np.append(loc(23, 19), 1))[:3] + (0, .13, -.02)     # левый кулак держит рукоять сзади

    def tipw(t):
        K = [(68.1, st[0][0]), (68.3, st[0][0]), (68.85, st[0][1]), (69.05, st[1][0]), (69.6, st[1][1]), (69.9, (10., 2.))]
        lift = kf(t, [(68.1, .10), (68.3, 0.), (68.85, 0.), (68.95, .03), (69.05, 0.), (69.6, 0.), (69.9, .12)])
        r, c = kf(t, [(x, np.array(v, float), "lin") for x, v in K])
        return (MP @ np.append(loc(r, c) + (lift * .6, 0, -lift * .8), 1))[:3]
    Mg = Act("master", [(a, dict(x=.02, y=3.12, yaw=0, hp=30, cp=10, L=tuple(GR), R=(.2, 2.6, 1.3))), (b, dict())], a, b, seed=2)

    def mod(t, p):
        return None
    Mg.mod = mod
    c = Cam((68.0, dict(eye=(.10, 1.94, 1.30), tgt=(.03, 2.60, 1.18), fov=42, ap=14)), (70.4, dict(eye=(.08, 1.99, 1.28), tgt=(.03, 2.60, 1.18), fov=38)), hand=.4, seed=28)

    def f(t):
        q = Frame(t, dict(LIT, ssr=0.), c.at(t))
        tw = tipw(t)
        # рука с кинжалом
        ax = np.array([.46, .24, -.85])
        ax /= np.linalg.norm(ax)
        x = np.cross(ax, (0, 0, 1.))
        x /= np.linalg.norm(x)
        R = np.stack([x, ax, np.cross(x, ax)], 1)
        kn = T4(tw - ax * .285, R)
        q.W += [("pistol_cross" if t > 69.72 else "pistol", MP), ("dagger", kn)]
        A2 = Act("master", [(a, dict(x=.02, y=3.12, yaw=0, hp=30, cp=10, L=tuple(GR), R=tuple(kn[:3, 3])))], a, b, seed=2)
        q.add(A2)
        for i, (p, q_, t0, t1) in enumerate(st):                    # прорезь светится всё ярче
            k = float(np.clip((t - t0) / (t1 - t0), 0, 1))
            if k > 0 and t < 69.76:
                for u in np.linspace(0, k, max(int(k * 14), 1)):
                    r, c_ = np.array(p) + (np.array(q_) - p) * u
                    w = (MP @ np.append(loc(r, c_), 1))[:3]
                    q.gl.append(np.array([[*w, .007, 0, 0, 0, 0, .5, 1.3, 2.4, 0]]))
            if 0 < k < 1:
                n = 14
                g = np.random.default_rng(int(t * 60) + i)
                w = tw + g.normal(size=(n, 3)) * .012
                v = np.stack([g.normal(0, .05, n), -g.uniform(.02, .10, n), g.uniform(-.06, .08, n)], 1)
                q.gl.append(np.hstack([w + v * .5, np.full((n, 1), .0022), v * .22, np.zeros((n, 1)), np.tile([4., 2.2, .8], (n, 1)), np.zeros((n, 1))]))
        g = float(ss(t, 69.7, 69.9)) * (1 + .6 * np.exp(-max(t - 69.75, 0) * 4))
        w = (MP @ np.append(loc(12.5, 7.5), 1))[:3]
        q.gl.append(np.array([[*w, .06, 0, 0, 0, 0, .06 * g, .18 * g, .28 * g, 0], [*w, .16, 0, 0, 0, 0, .012 * g, .034 * g, .055 * g, 0]]))
        q.L += [((.4, 1.9, 1.9), 2.2, (.85, .78, .68), .4), ((-.6, 2.0, 1.1), 1.8, (.35, .40, .55), .4), (tuple(w + (0, -.12, .02)), 1.0, tuple(np.array([.05, .16, .26]) * g), .2)]
        q.sp = [spot((1.6, 6.8, 3.4), (.05, 2.7, 1.2), 60, 12, (26, 22, 16))]
        return q.out(dict(expo=1.25, con=.18, shad=(0, .001, .003)))
    return f


def w_blessed():
    """«Вот теперь ты вооружён.» Следующий выстрел превращает тень в пепел."""
    a, b, tf = 70.2, 75.0, 72.95
    A = Act("std", [(a, dict(x=-.42, y=3.0, yaw=62, sf=.2, hp=12, hold=((.10, .46, 1.14), (-.2, .9, .3), (0, .2, -.95), dict(ew=1.6)), Ll=(-.16, .40, 1.02))), (71.6, dict(hp=8)), (72.3, dict(hp=2, hy=-10)), (72.7, twoh(yaw=2, hy=0, hp=0, sf=.4)), (74., dict()), (b, dict(yaw=-20, hold=((.16, .36, 1.18), (0, .9, .4), (0, .4, -.9), dict(ew=1.6))))], a, b, w="pistol_cross", skin="dex", vest=True, seed=1, kick=[tf], left=lambda t, so: [neck(so, t)])
    Mg = Act("master", [(a, dict(x=.62, y=3.45, yaw=-62, hp=10, sf=.2, Rl=(.12, .40, 1.10), Ll=(-.2, .26, .96))), (71.0, dict(Rl=(.24, .22, .92), hp=4)), (72.4, dict(x=.95, y=3.9, yaw=-40, foot=1.)), (73.3, dict(yaw=-20, hy=-10)), (b, dict())], a, b, seed=2, talk=[(70.7, T33)])
    N = shade([(a, dict(x=-.9, y=-4.6, yaw=180, run=.9, arp=88, alp=94)), (tf, dict(x=-.44, y=1.0), "lin"), (73.6, dict(run=0., cp=-30, hp=-20, y=.7), "out"), (b, dict())], a, b, die=tf + .06, seed=72)
    c = Cam((70.4, dict(eye=(-.55, 1.15, 1.44), tgt=(.12, 3.2, 1.38), fov=44, ap=7, f=(0, 3.1, 1.4))), (72.2, dict(eye=(-.40, 1.25, 1.42), tgt=(.12, 3.2, 1.36), fov=42)), (72.6, dict(eye=(2.35, 1.5, 1.42), tgt=(-.4, 2.0, 1.28), fov=50, f=(-.4, 2.4, 1.4))), (74.6, dict(eye=(2.2, 1.55, 1.40), tgt=(-.42, 1.95, 1.26), fov=48)), hand=.6, seed=29, shake=[(tf, .5, 7)])

    def f(t):
        q = Frame(t, LIT, c.at(t)).add(A, N)
        if t < 72.5 or True:
            q.add(Mg)
        q.fire(A, [tf], k=1.3, L=2.2, col=(.35, .95, 1.6))
        w = A.sol(t)[0]["W"][0]
        p = w[:3, 3] + w[:3, 1] * (5.2 * guns.PT)
        q.gl.append(np.array([[*p, .06, 0, 0, 0, 0, .10, .28, .44, 0]]))
        s, g_ = ash(t, tf + .06, (-.44, .9, 1.15), seed=2, n=40)
        q.sm.append(s), q.gl.append(g_)
        q.gl.append(fx.sparks(t, tf + .02, (-.44, 1.15, 1.35), n=60, d=(0, -.6, .3), spread=1., speed=(1, 6), kind="magic" if False else "fire", life=.6, seed=4) * np.array([1] * 8 + [.18, .8, 4.0] + [1]))
        q.L += WARM + [((.5, .4, 2.2), 4.2, (1.0, .95, .9), .5), (tuple(p + (0, -.1, .06)), 1.2, (.05, .15, .24), .2)]
        q.sp = [dict(p=(0, 11.6, 3.7), d=(0, -1, -.36), a=128, r=24, c=(74, 60, 40), soft=.6), spot((2.6, -1.4, 3.4), (-.3, 2.4, 1.2), 84, 14, (38, 40, 50))]
        q.sm.append(hallfog())
        return q.out(dict(expo=1.25, con=.18, shad=(0, .001, .003), black=float(ss(t, 74.35, 74.6))))
    return f


SHOTS = [("s6_14", 45.4, 48.2, n_six), ("s6_15", 48.2, 50.6, o_shield), ("s6_16", 50.6, 54.6, p_slash), ("s6_17", 54.6, 58.2, q_table), ("s6_18", 58.2, 62.2, r_cook), ("s6_19", 62.2, 65.8, s_master), ("s6_20", 65.8, 68.0, u_point), ("s6_21", 68.0, 70.4, v_carve), ("s6_22", 70.4, 74.6, w_blessed)]
