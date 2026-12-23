"""Сцена 6 «Штурм», середина: бой агентов в темноте, 1DEX1 прижат к лифту, двери открываются."""
import numpy as np
import blood
import figure as F
import fx
import guns
import play as P
import scenes_places as SP
import scenes_still as SS
from play import Act, Cam, Dem, Frame, Held, Rigid, T4, between, bx, cue, extinguisher, fling, fog, gun, hang, horns, infist, kf, mouth, neck, office_chair, say, shade, spot, ss, steps, torch, twoh, xf

T32 = say(32, 43.2)
VOL = [25.7, 25.86, 26.1, 26.22, 26.5, 26.75, 26.9, 27.2, 27.35, 27.7, 27.9, 28.1]
for _t in VOL:
    cue(_t, "пистолет", .7, pan=(-.4, .3)[int(_t * 10) % 2])
cue(25.6, "искажённые идут", .8), cue(28.5, "Бык ревёт", 1.), cue(29.06, "Обломок бьёт", 1.), cue(29.5, "стекло стены разбито", 1.), cue(29.1, "крик мужской", .5), cue(31.2, "Шип стрекочет", .9), cue(32.0, "крик мужской", .7), cue(33.65, "рука упала", .8)
cue(34.95, "стул сломан", 1.), cue(35.7, "огнетушитель", .9, d=1.2), cue(37.05, "удар по голове", .9), cue(38.0, "крестик жжёт", .8), cue(37.7, "искажённые идут", .8), cue(39.35, "упал на пол", .7), cue(39.8, "лифт приехал", 1.), cue(40.5, "музыка лифта", .7, d=4.9), cue(44.75, "зарядить патроны", .7)
for _t in (31.15, 31.4, 31.65):
    cue(_t, "пистолет", .7)

DARK = dict(SS.ROOM, name="lobby", haze=.013, svol=1., emk=0., blk=0., skyc=(.060, .068, .088), gnd=(.030, .031, .036))
ALARM = ((0, 7.6, 3.3), 9., (2.4, .22, .14), .3)                     # аварийная лампа над лифтом


def drop(p, t0, q=None, t1=None, yaw=0., **k):
    """Ключи тени: выпала из вентиляции в p, присела, побежала к q."""
    o = [(t0, dict(x=p[0], y=p[1], z=3.2, yaw=yaw, foot=0., arp=150, alp=150, arb=20, alb=20, lrb=20, llb=30)), (t0 + .62, dict(z=0.), "in"), (t0 + .72, dict(dip=.34, cp=34, arp=40, alp=40, arb=30, alb=30, lrb=0, llb=0)), (t0 + 1.0, dict(dip=.10, cp=14, hp=-10))]
    if q is not None:
        o += [(t0 + 1.05, dict(run=1., yaw=np.degrees(np.arctan2(q[0] - p[0], p[1] - q[1])))), (t1, dict(x=q[0], y=q[1], dip=0., arp=70, alp=80), "lin")]
    return [(a[0], dict(a[1], **k), *a[2:]) if i == 0 else a for i, a in enumerate(o)]


def climb(x, y, t0, yaw=0., q=(0, -1.), t1=None):
    """Ключи: искажённый лезет через перегородку стола (стол y, перегородка y + .5) и спрыгивает вперёд."""
    return [(t0 - 1.2, dict(x=x, y=y + 1.25, yaw=yaw, foot=0., arp=130, alp=140, arb=30, alb=20, cp=6, hp=-14)), (t0, dict(cp=20, arp=110, alp=120)), (t0 + .45, dict(y=y + .72, z=1.0, cp=58, hp=-50, lrp=80, lrb=90, llp=10, llb=40, arp=60, alp=70)), (t0 + .85, dict(y=y + .15, z=.92, cp=64, llp=80, llb=100, lrp=40, lrb=60)),
            (t0 + 1.15, dict(y=y - .30, z=.80, cp=40, lrp=50, lrb=80, llp=50, llb=80)), (t0 + 1.5, dict(y=y - 1.0, z=0., cp=26, lrp=0, lrb=0, llp=0, llb=0, dip=.24, arp=40, alp=60), "in"), (t0 + 1.8, dict(run=1., dip=0., cp=16, hp=-14)), ((t1 or t0 + 3.2), dict(x=x + q[0], y=y - 1.0 + 4.2 * q[1] / max(abs(q[1]), .1)), "lin")]


def evil(n, keys, i, t0=None, t1=None, **k):
    return Act("std", keys, t0, t1, skin=f"man{n}_evil", eyes=3., blink=False, seed=40 + i, name=f"искажённый{i}", shiver=1.2, **k)


# ------------------------------------------------------------------- опенспейс
def g_volley():
    """Агенты стреляют из-за столов. Тени падают из вентиляции, искажённые лезут через перегородки."""
    a, b = 25.0, 28.6
    A = [Act("std", [(a, twoh(x=-4.55, y=-6.6, yaw=172, dip=.16)), (26.6, dict(yaw=168)), (b, dict(yaw=160, dip=.05))], a, b, w="pistol", skin="agent1", vest=True, seed=1, kick=[VOL[i] for i in (0, 3, 6, 9)]),
         Act("std", [(a, twoh(x=-1.75, y=-8.2, yaw=184, sf=.4)), (27., dict(yaw=190)), (b, dict(y=-8.8, foot=1.))], a, b, w="pistol", skin="cop6", seed=2, kick=[VOL[i] for i in (1, 4, 7, 10)]),
         Act("std", [(a, twoh(x=4.5, y=-6.5, yaw=190, dip=.2)), (27.3, dict(dip=.04, yaw=192)), (b, dict())], a, b, w="pistol", skin="agent3", vest=True, seed=3, kick=[VOL[i] for i in (2, 5, 8, 11)]),
         Act("std", [(a, twoh(x=1.85, y=-8.0, yaw=172, hp=-4, sf=.3)), (b, dict(y=-8.6, foot=1., yaw=166))], a, b, w="pistol", skin="cop9", seed=4, kick=[26.0, 27.05, 28.0])]
    N = [shade(drop((-1.4, -2.2), 25.55, (-1.9, -6.6), 28.6), a, b, seed=1), shade(drop((1.7, -1.2), 25.95, (1.7, -6.2), 28.8), a, 28.8, seed=2), shade(drop((.2, .8), 26.4, (.0, -3.8), 28.8), a, 28.8, seed=3)]
    K = [evil(2, climb(-5.8, -2.5, 25.5, q=(.6, -1.), t1=28.8), 1), evil(5, climb(6.2, -2.5, 25.9, q=(-.6, -1.), t1=29.2), 2), evil(3, climb(-6.4, 1.5, 26.0, q=(.6, -1.)), 3), evil(7, climb(5.6, 1.5, 25.4, q=(-.4, -1.)), 4)]
    G = [Rigid((.03, .5, 1.0), SP.lay("grille", (x, y, 3.92), (1., 0, 0), (0, 0, 1.), .8), (.3, 0, -1.), (.8, 1.6, .3), t0, 3., e=.25) for x, y, t0 in ((-1.4, -2.2, 25.5), (1.7, -1.2, 25.9))]
    D = Dem(3, [(a, dict(x=.6, y=6.2, yaw=2)), (b, dict(y=2.6), "lin")], eyes=5.)
    D2 = Dem(1, [(a, dict(x=-2.6, y=7.0, yaw=8)), (b, dict(y=4.6), "lin")], eyes=5.)
    c = Cam((25.2, dict(eye=(-.5, -11.5, 1.62), tgt=(.0, -3.0, 1.70), fov=46, ap=4, f=(0, -6, 1.4))), (28.4, dict(eye=(.1, -10.9, 1.56), tgt=(.0, -2.6, 1.42), fov=46)), hand=1., seed=7, shake=[(t, .12, 8) for t in VOL[::2]])
    cuts = [(0, 0, 25.7, 26.22, 26.9, 27.7), (1, 25.86, 26.5, 27.2, 27.9)]

    def f(t):
        q = Frame(t, DARK, c.at(t)).add(*A, *K, D, D2)
        q.add(*[n for i, n in enumerate(N) if t > (25.55, 25.95, 26.4)[i]])
        for i, a_ in enumerate(A):
            q.fire(a_, a_.kick, L=11)
        for r, (x, y) in zip(G, ((-1.4, -2.2), (1.7, -1.2))):
            q.W.append(("grille", r.at(t)))
        q.sp = [spot((-4.6, -11.6, 3.7), (.2, -5.0, .9), 86, 18, (40, 44, 54)), spot((3.4, 6.6, 3.8), (-.2, -3.5, .9), 80, 18, (38, 46, 66))]
        q.L += [ALARM, ((0, -9.6, 2.2), 5., (.6, .64, .78), .5), ((0, -3.0, 2.8), 7., (1.1, 1.3, 1.9), .5)]
        q.sm.append(fog(50, (-6, -8, .05), (6, 6, .8), (.8, 2.0), (.030, .034, .044), .22, 3))
        return q.out(dict(expo=1.25, con=.18, shad=(0, .001, .004)))
    del cuts
    return f


def h_bull():
    """Бык проносит агента на рогах через стеклянную перегородку, по полу тянется красная полоса."""
    a, b, th, tg = 28.0, 31.2, 29.5, 29.05
    run = dict(pelvis=(24, 0, 0), chest=(30, 0, 0), head=(6, 0, 0), armR=(-10, 26, 0), armL=(-10, -26, 0))
    B = Dem(1, [(a, dict(x=.3, y=11.0, yaw=-2, **run)), (tg, dict(y=2.7), "lin"), (th, dict(y=.35), "lin"), (30.55, dict(y=-6.4, head=(-6, 0, 0)), "lin"), (b, dict(y=-10.4), "lin")], eyes=6.)
    G = Act("std", [(a, twoh(x=.3, y=.9, yaw=180, sf=.4, hp=-4)), (28.9, dict(y=.6, foot=1., hp=-14, cp=-6)), (tg, dict(cp=26, hp=10, foot=0.)), (29.4, dict(cp=56, hp=24, arp=70, arb=30, alp=76, alo=20, alb=20, lrp=54, llp=40, lrb=24, llb=40, tw=0., Rl=(.3, .5, 1.0), free=True)), (30.2, dict(arp=100, alp=60, lrp=30, llp=60)), (b, dict(arp=70, alp=96))], a, b, w=[(0, "pistol"), (29.12, None)], skin="agent2", vest=True, seed=6, kick=[28.45, 28.7, 28.92])
    E2 = [Act("std", [(a, twoh(x=x, y=y, yaw=w)), (29.6, dict(yaw=w)), (29.9, dict(cp=-10, x=x * 1.12, foot=1.)), (b, dict(yaw=w - 60 * np.sign(x), x=x * 1.2))], a, b, w="pistol", skin=k, seed=i, kick=[28.6, 28.85 + .1 * i, 29.2]) for i, (k, x, y, w) in enumerate((("cop3", -3.7, -4.4, 160), ("agent4", 3.9, -5.3, 196)))]
    g = np.random.default_rng(8)
    X0 = [(x, z) for x in np.arange(-2.1, 2.2, .2) for z in np.arange(.15, 2.5, .2)]
    p = np.array([(x + .3, -.9, z) for x, z in X0])
    r = np.hypot(p[:, 0] - .3, p[:, 2] - 1.6)
    v = np.stack([(p[:, 0] - .3) * g.uniform(1., 2.6, len(p)), -np.maximum(7.5 - 2.2 * r, 1.) * g.uniform(.5, 1.1, len(p)), g.uniform(-.5, 2.6, len(p))], 1)
    S = fx.Bodies(p, v, np.full(len(p), .19), g.uniform(-16, 16, len(p)), th, 2.2, seed=9)
    glass = SS.E.B("white_concrete#a9c4cc")
    red = SS.E.B("red_concrete#8a1014")
    st = np.stack([g.uniform(.4, 1., len(p)), np.full(len(p), .07), g.uniform(.4, 1., len(p))], 1)
    c = Cam((28.4, dict(eye=(2.9, -8.4, .95), tgt=(.2, 1.0, 1.55), fov=48, ap=4, f=(.3, 0, 1.5))), (29.6, dict(eye=(3.0, -8.2, .90), tgt=(.2, -.8, 1.60), fov=50)), (30.5, dict(eye=(3.4, -8.0, .92), tgt=(.3, -5.6, 1.85), fov=58)), (31., dict(eye=(3.4, -8.0, .95), tgt=(-.2, -8.2, 1.85), fov=60)), hand=.9, seed=8, shake=[(tg, .6, 7), (th, 1.3, 5), (30.3, .8, 6)])

    def f(t):
        q = Frame(t, DARK, c.at(t)).add(*E2, B)
        C, W = G.at(t)
        if t > tg:
            k = float(ss(t, tg, tg + .12))
            C2, W2 = horns(C, W, B, t, tilt=(-62, 0, 0), at=(0., -9., 41.))
            C, W = (C2, W2) if k >= 1 else (P.lerp_ent(C, C2, k), W)
            hp = (C[0]["M"][P.A_.CHEST] @ np.array([0, 0, 13., 1.]))[:3]
            q.db += P.drops(hp, (0, -3.2, 1.8), 380, t, tg, dt=.6, spread=.6, seed=5)
            if t > th:
                for i in range(int((t - th) * 22)):                 # полоса по полу
                    u = th + i / 22
                    q.db += blood.pool(.3 + .10 * np.sin(i * 1.7), .3 - 6.6 * (u - th), .07 + .05 * ((i * 7) % 3), seed=i, stretch=(.7, 1.8))
        q.C += C
        q.W += W
        q.fire(G, [28.45, 28.7, 28.92], L=6)
        for a_ in E2:
            q.fire(a_, a_.kick, L=8)
        fr = [bx((.3 + x, -.9, 1.28), (.018, .02, 1.26), "iron_block#9aa0a6") for x in (-.73, .73)] + [bx((.3, -.9, 1.28), (2.2, .02, .018), "iron_block#9aa0a6")] if t < th else P.rows(S, t, [glass, glass, glass, red], .9, .2, st)
        if t < th:                                                  # само стекло видно по бликам
            q.gl.append(np.array([[.3 + x, -.92, z, .035 * w, .16 * w, 0, .22 * w, 0, .16, .19, .24, 0] for x, z, w in ((-1.6, 1.9, 1.6), (-1.3, 1.8, .8), (-.2, .7, 1.4), (.1, .62, .6), (1.3, 1.95, 1.5), (1.65, 1.86, .8), (1.2, .6, 1.2))]))
        q.db += fr + [bx((s * 2.2 + .3, -.9, 1.28), (.05, .05, 1.28), "iron_block#9aa0a6") for s in (-1, 1)] + ([bx((.3, -.9, 2.56), (2.25, .05, .05), "iron_block#9aa0a6")] if t < th else [])
        q.sp = [spot((4.6, -9.2, 3.2), (.2, -.8, 1.5), 80, 18, (62, 66, 78)), spot((-2.6, 6.8, 3.8), (.3, -2.5, 1.2), 80, 18, (44, 52, 74))]
        q.L += [ALARM, ((1.8, -5.6, 1.6), 5.5, (1.5, 1.5, 1.6), .5), ((.3, 2.6, 2.6), 4.5, (1.4, 1.5, 1.9), .5)]
        q.sm += [fog(40, (-6, -8, .05), (6, 6, .8), (.8, 2.0), (.030, .034, .044), .20, 3), fx.puffs(t, th, (.3, -1.2, 1.4), n=30, r=1., speed=2.8, up=.4, life=1.6, size=(.2, .9), col=(.10, .11, .12), al=.35, seed=1)]
        return q.out(dict(expo=1.25, con=.18, shad=(0, .001, .004)))
    return f


def i_spike():
    """Шип с потолка хватает агента и утаскивает. Вниз падает только рука с пистолетом."""
    a, b, tg, ta = 30.8, 34.3, 31.95, 33.05
    A = Act("std", [(a, twoh(x=-.35, y=-4.6, yaw=150, sf=.3)), (31.7, dict(yaw=196)), (tg, dict(hp=-18)), (tg + .1, dict(foot=0., alp=150, alo=20, alb=40, tw=0., Rl=(.24, .34, 1.0), hold=((.24, .34, 1.0), (.2, .6, -.7), (0, -.7, -.6)))), (32.3, dict(lrp=40, llp=-30, lrb=50, llb=30)), (32.6, dict(lrp=-30, llp=44)), (32.9, dict(lrp=40, llp=-30)), (b, dict())], a, b, w="pistol", skin="agent3", vest=True, seed=9, kick=[31.15, 31.4, 31.65])
    so, _ = A.sol(tg)
    hd = (so["M"][0][P.A_.HEAD] @ np.array([0, 0, 29., 1.]))[:3]
    h = 3.98
    x0, y0 = -.25, -3.5
    inv = lambda p: (2 * x0 - p[0], p[1], h - p[2])                  # noqa: E731
    base = dict(pelvis=(30, 0, 0), chest=(30, 0, 0), head=(-50, 0, 0), thighR=(-40, 14, 0), thighL=(-40, -14, 0), shinR=(60, 0, 0), shinL=(60, 0, 0))
    D = Dem(2, [(a, dict(base, x=x0, y=y0 + 4.5, yaw=0, armR=(-60, 20, 0), foreR=(-30, 0, 0), armL=(-70, -20, 0), foreL=(-20, 0, 0))), (31.6, dict(y=y0), "lin"), (tg - .02, dict(reach=dict(S="R", p=inv(hd), tip=(0, -.2, 1), palm=(-7.6, 0, 9.0)), gripR=.1)), (tg + .12, dict(gripR=1.)), (tg + .4, dict(reach=dict(S="R", p=inv(hd + (0, .1, .75)), tip=(0, -.2, 1), palm=(-7.6, 0, 9.0)))), (32.5, dict(y=y0 + .2)), (33.4, dict(y=y0 + 7.), "in"), (b, dict(y=y0 + 14.), "lin")], eyes=5., walk=False, post=hang(h))
    H = Held(A, D, "R", tg + .1, swing=(16., 1.6))
    g0 = Act("std", [(33., dict(x=0, y=0, yaw=0, hold=((.2, .4, 1.2), (0, 1., 0), (0, 0, -1)), arb=20))], 33., 35., w="pistol", skin="agent3", vest=True, seed=9)
    R0 = P.models.rot("z", 30) @ P.models.rot("x", -70) @ P.models.rot("y", 30)
    M0 = T4((.42, -6.15, 3.9), R0)
    RB = Rigid((.10, .34, .10), M0, (-.05, -.35, -3.6), (3.4, 1.2, -2.), ta, 3., c=(0, 0, 0), e=.20)
    c = Cam((31., dict(eye=(1.75, -8.6, 1.02), tgt=(-.3, -4.4, 1.75), fov=50, ap=5, f=(-.3, -4.6, 1.5))), (32., dict(eye=(1.65, -8.5, .95), tgt=(-.3, -4.2, 2.15), fov=54)), (33.0, dict(eye=(1.55, -8.5, .60), tgt=(-.1, -4.0, 1.75), fov=54)), (33.7, dict(eye=(1.50, -8.4, .42), tgt=(.25, -6.0, .35), fov=46, f=(.4, -6.4, .1))), (34.2, dict(eye=(1.48, -8.3, .40), tgt=(.28, -6.1, .25), fov=44)), hand=.9, seed=9, shake=[(tg, .5, 7), (33.66, .3, 9)])

    def f(t):
        q = Frame(t, DARK, c.at(t)).add(D)
        C, W = (H if t > tg + .1 else A).at(t)
        if t > ta - .25:                                            # руки больше нет
            bone = P.A_.ARM_R
            pc, B = blood.sever(C, bone, (0, 0, -9.), np.eye(3))
            sh = (C[0]["M"][P.A_.CHEST] @ np.array([-4.2, 0, 21.9, 1.]))[:3]
            q.db += [x for x in B if x[11] > -5] + P.drops(sh, (.6, -.6, -1.), 420, t, ta - .25, dt=1.2, spread=.7, seed=4)
            W = [w for w in W if w[0] != "pistol"]
        q.C += C
        q.W += W
        if t > ta:                                                  # рука с пистолетом
            C1, W1 = g0.at(33.5)
            so1, _ = g0.sol(33.5)
            m = np.array(C1[0]["M"][P.A_.ARM_R], float)
            el = (m @ np.array([-6., 0, 16.5, 1.]))[:3]
            d = P.fistm(so1, "R")[:3, 3] - (m @ np.array([-6., 0, 22., 1.]))[:3]
            d /= np.linalg.norm(d)
            z = np.array([0, 0, 1.]) - d * d[2]
            z /= np.linalg.norm(z)
            K = T4(el + d * .04, np.stack([np.cross(d, z), d, z], 1))   # y — вдоль руки к кулаку
            T = RB.at(t) @ np.linalg.inv(K)
            keep = []
            for e in C1:
                M = np.zeros_like(np.array(e["M"], float))
                M[P.A_.ARM_R] = T @ np.array(e["M"][P.A_.ARM_R], float)
                bd = np.array(e.get("bend", np.zeros(4)), float)
                keep.append(dict(e, M=M, bend=np.array([bd[0], 0, 0, 0])))
            q.C += keep[:1]
            q.W += [(k, T @ m_) for k, m_ in W1]
            s1 = (keep[0]["M"][P.A_.ARM_R] @ np.array([-6., 0, 24., 1.]))[:3]
            q.db += [blood.cap(keep[0]["M"][P.A_.ARM_R], (-6., 0, 24.1), (0, 0, 1), (3.7, 3.7), "red")] + P.drops(s1, (0, .3, .5), 200, t, ta, dt=.5, spread=.8, seed=7)
            if t > 33.7:
                e_ = RB.at(34.2)[:3, 3]
                q.db += blood.pool(*e_[:2], .10 + .22 * float(ss(t, 33.7, 34.3)), seed=11)
        q.fire(A, [31.15, 31.4, 31.65], L=10)
        q.sp = [spot((3.6, -9.4, 2.6), (-.2, -4.4, 2.0), 84, 16, (52, 55, 66)), spot((-2.6, 3.8, 1.2), (-.3, -4.4, 3.2), 80, 16, (44, 54, 76))]
        q.L += [ALARM, ((1.6, -7.2, 1.4), 3.6, (.9, .9, 1.0), .5), ((-.4, -5.6, 2.7), 3.4, (1.0, 1.15, 1.5), .4)]
        q.sm.append(fog(40, (-6, -8, .05), (6, 6, .8), (.8, 2.0), (.030, .034, .044), .20, 3))
        return q.out(dict(expo=1.25, con=.18, shad=(0, .001, .004)))
    return f


LIFT = [spot((4.2, 5.4, 3.3), (-.2, 5.2, 1.2), 84, 14, (46, 48, 56)), spot((-3.6, 7.4, 3.6), (0, 4.0, 1.), 80, 14, (30, 37, 54))]


def j_chair():
    """1DEX1 отбивается стулом: стул разлетается о голову тени."""
    a, b, th = 34.0, 35.6, 34.95
    A = Act("std", [(a, dict(x=-.45, y=5.7, yaw=8, sf=.45, cp=-8, Rl=(.22, .18, 1.72), Ll=(-.22, .18, 1.72))), (34.55, dict(cp=-16, y=5.75, Rl=(.22, .06, 1.74), Ll=(-.22, .06, 1.74))), (th, dict(cp=26, y=5.35, foot=1., hp=6, Rl=(.20, .50, 1.18), Ll=(-.20, .50, 1.18)), "in"), (35.15, dict(cp=36, Rl=(.20, .46, .86), Ll=(-.20, .46, .86))), (b, dict(cp=18, Rl=(.24, .42, .96), Ll=(-.24, .40, .98)))], a, b, skin="dex", vest=True, seed=1, left=lambda t, so: [neck(so, t)])
    N = shade([*P.walkto((-1.2, -.2), (-.40, 3.92), 33.7, 34.9, arp=80, alp=90)], a, b, seed=4)
    N2 = shade([*P.walkto((2.6, -1.4), (1.0, 3.2), 34.0, 35.7, arp=70, alp=80)], a, 35.7, seed=5)
    N3 = evil(4, P.walkto((-2.8, -2.6), (-1.9, 2.6), 33.9, 35.7, arp=80, alp=70), 5)
    g = np.random.default_rng(4)
    n = 26
    c0 = np.array([-.42, 4.20, 1.62])
    X = fx.Bodies(c0 + g.normal(size=(n, 3)) * .18, np.stack([g.normal(0, 2., n), g.uniform(-4.5, 1., n), g.uniform(-.5, 3., n)], 1), g.uniform(.06, .22, n), g.uniform(-14, 14, n), th, 1.6, seed=3)
    st = np.stack([np.ones(n), g.uniform(.12, .5, n), g.uniform(.15, .6, n)], 1)
    lay = [SS.E.B("gray_concrete#3a3f48"), SS.E.B("iron_block#8f959c"), SS.E.B("black_concrete")]
    c = Cam((34.2, dict(eye=(3.5, 3.3, 1.12), tgt=(-.5, 4.9, 1.30), fov=50, ap=5, f=(-.4, 5.0, 1.4))), (35.5, dict(eye=(3.3, 3.0, 1.05), tgt=(-.5, 4.7, 1.20), fov=48)), hand=1., seed=10, shake=[(th, .9, 6)])

    def f(t):
        q = Frame(t, DARK, c.at(t)).add(A, N2, N3)
        C, W = N.at(t)
        if t > th:
            C, W, _ = fling(C, W, t, th, (-2.4, -3.6, 1.2), (1., .5, .3), 200)
        q.C += C
        so, _ = A.sol(t)
        r, l = P.fists(so)
        m = (r + l) / 2
        sh = (so["M"][0][P.A_.CHEST] @ np.array([0, 0, 21., 1.]))[:3]
        d = (m - sh) / np.linalg.norm(m - sh)
        x = (r - l) / np.linalg.norm(r - l)
        d = d - x * (d @ x)
        d /= np.linalg.norm(d)
        # спинка кресла в кулаках, сиденье дальше: z кресла = −d (колёсами вперёд)
        R = np.stack([x, np.cross(-d, x), -d], 1)
        if t < th:
            q.db += office_chair(T4(m, R) @ T4((0, -.24, -1.0)))
        else:
            q.db += [bx(tuple(m), (.21, .035, .20), "gray_concrete#3a3f48", R)] + P.rows(X, t, lay, .1, .5, st)
        q.sm += [fx.puffs(t, th, tuple(c0), n=14, r=.3, speed=1.8, up=.2, life=.9, size=(.08, .4), col=(.03, .03, .034), al=.5, seed=2), fog(40, (-6, -4, .05), (6, 8, .8), (.8, 2.0), (.030, .034, .044), .20, 3)]
        q.sp = LIFT
        q.L += [ALARM, ((.9, 4.2, 1.6), 3.2, (.6, .6, .66), .5)]
        return q.out(dict(expo=1.25, con=.18, shad=(0, .001, .004)))
    return f


def k_foam():
    """Огнетушитель: струя в двоих, потом донышком по третьему."""
    a, b, t0, t1, th = 35.3, 37.8, 35.7, 36.75, 37.05
    hr, hl = (.16, .34, 1.16), (-.08, .36, 1.00)
    A = Act("std", [(a, dict(x=-.30, y=5.9, yaw=4, sf=.4, Rl=hr, Ll=hl, hp=2)), (36.0, dict(yaw=22)), (36.5, dict(yaw=-24)), (36.8, dict(yaw=-10, cp=-10, cy=30, Rl=(.34, .12, 1.50), Ll=(.10, .20, 1.36))), (th, dict(y=5.5, foot=1., cp=20, cy=-20, Rl=(.10, .48, 1.40), Ll=(-.16, .44, 1.30)), "in"), (37.3, dict(cy=-34, cp=26, Rl=(.06, .42, 1.2), Ll=(-.24, .36, 1.08))), (b, dict(cy=-10, cp=8, Rl=hr, Ll=hl, y=5.9))], a, b, skin="dex", vest=True, seed=2, left=lambda t, so: [neck(so, t)])
    N = [shade([*P.walkto((1.9, .6), (1.15, 3.7), 35.2, 36.1, arp=80, alp=80), (36.5, dict(run=0., cp=-22, hp=-20, arp=110, alp=120, arb=80, alb=80, x=1.4, y=3.2)), (b, dict(x=1.7, y=2.6, cp=-10))], a, b, seed=6),
         evil(6, [*P.walkto((-2.3, -.6), (-1.35, 3.0), 35.2, 36.4, arp=80, alp=70), (36.8, dict(run=0., cp=-20, hp=-20, arp=110, alp=120, arb=80, alb=80, y=2.6)), (b, dict(y=2.0))], 6)]
    N3 = shade([*P.walkto((-.2, .2), (-.34, 4.40), 35.7, 37.0, arp=80, alp=90)], a, b, seed=7)
    c = Cam((35.5, dict(eye=(-3.5, 6.2, 1.42), tgt=(.3, 4.55, 1.18), fov=50, ap=5, f=(-.3, 5.6, 1.3))), (37.7, dict(eye=(-3.3, 5.9, 1.36), tgt=(.2, 4.6, 1.14), fov=48)), hand=1., seed=11, shake=[(th, .8, 6)])

    def f(t):
        q = Frame(t, DARK, c.at(t)).add(A, *N)
        C, W = N3.at(t)
        if t > th:
            C, W, _ = fling(C, W, t, th, (2.6, -3.0, 1.4), (1., -.6, .3), 220)
        q.C += C
        so, _ = A.sol(t)
        r, l = P.fists(so)
        yw = np.radians(float(A.pose(t)["yaw"][0]) + float(A.pose(t)["cy"][0]) * .6)
        fw = np.array([np.sin(yw), -np.cos(yw), 0])
        u = r - l                                                   # от низа (левая) к вентилю (правая)
        z = u / np.linalg.norm(u) + np.array([0, 0, .9])
        z /= np.linalg.norm(z)
        y = -(fw - z * (fw @ z))
        y /= np.linalg.norm(y)
        M = T4(r - z * .46, np.stack([np.cross(y, z), y, z], 1))
        q.db += extinguisher(M)
        if t > t0:
            n0 = (M @ np.array([0, -.25, .45, 1.]))[:3]
            o = []
            for i in range(int(t0 * 60), int(min(t, t1) * 60)):     # струя порошка: клубы летят и расплываются
                s = i / 60
                if t - s < 1.4:
                    so_, _ = A.sol(s)
                    yy = np.radians(float(A.pose(s)["yaw"][0]))
                    g = np.random.default_rng(i)
                    d = np.array([np.sin(yy), -np.cos(yy), -.10]) + g.normal(size=3) * .09
                    k = t - s
                    p = P.fists(so_)[0] + d * .25 + d * 7.5 * (1 - np.exp(-3.2 * k)) / 3.2 + (0, 0, .10 * k)
                    o.append([*p, .07 + .75 * k ** .7, .20, .215, .235, .50 * (1 - k / 1.4) ** 1.2, g.random(), g.uniform(0, 6), 0., 1.6])
            if o:
                q.sm.append(np.array(o))
            del n0
        q.sm.append(fog(40, (-6, -4, .05), (6, 8, .8), (.8, 2.0), (.030, .034, .044), .20, 3))
        q.sp = [spot((-3.8, 6.8, 3.4), (.1, 4.4, 1.), 84, 14, (46, 48, 56)), spot((3.2, -.4, 3.6), (0, 4.2, 1.), 80, 14, (32, 39, 56))]
        q.L += [ALARM, ((-1.7, 5.0, 1.8), 3.4, (.8, .8, .88), .5)]
        return q.out(dict(expo=1.25, con=.18, shad=(0, .001, .004)))
    return f


def l_cross():
    """Крестик на цепочке: свет держит теней, но 1DEX1 прижимают к лифту. Он падает. За спиной «дзинь»."""
    a, b = 37.4, 40.4
    A = Act("std", [(a, dict(x=.05, y=4.6, yaw=0, sf=.35, hp=2, Ll=(-.10, .30, 1.30), hold=((.26, .30, 1.02), (0, .9, -.35), (0, -.35, -.9)))), (37.95, dict(Ll=(-.16, .50, 1.46), cp=4)), (38.4, dict(y=5.0, foot=1., cp=-4)), (38.9, dict(y=5.6)), (39.05, dict(cp=-12, lrp=30, arp=60)), (39.12, dict(foot=0.)), (39.42, dict(y=6.0, z=-.52, lrp=82, llp=74, lrb=14, llb=26, lro=8, llo=8, cp=-22, Ll=(-.24, .44, 1.36)), "in"), (39.75, dict(cp=-10, hp=-6)), (40.1, dict(hy=-60, cp=-6)), (b, dict(hy=-66, cy=-14))], a, b, w="pistol", skin="dex", vest=True, seed=3,
            left=lambda t, so: [infist(so, "L", "cross", (0, 0, .10), (0, .1, 1), (1, 0, 0), .8)])
    N = [shade([*P.walkto(p, q_, 37.0, 38.3 + .1 * i, arp=80, alp=80), (38.7 + .1 * i, dict(run=0., cp=-14, hp=-20, arp=110, alp=110, arb=70, alb=70, x=q_[0] * 1.1, y=q_[1] - .3)), (39.2, dict()), (b, dict(y=q_[1] + .7, x=q_[0], cp=10, arp=70, alp=80, arb=20, alb=20, hp=-10))], a, b, seed=10 + i) for i, (p, q_) in enumerate((((-1.6, -.6), (-1.0, 3.2)), ((1.4, -1.0), (.9, 3.0)), ((0., -2.4), (-.1, 2.4)), ((-3.2, -1.6), (-2.2, 3.0)), ((3.4, -.8), (2.1, 3.1)), ((2.8, -4.), (1.6, 1.8))))]
    D = [Dem(k, [(a, dict(x=x, y=y, yaw=w)), (b, dict(y=y + 2.2), "lin")], eyes=6.) for k, x, y, w in ((3, 1.6, -4.4, 184), (2, -2.0, -5.0, 176))]
    c = Cam((37.6, dict(eye=(1.75, 7.2, 1.50), tgt=(-.2, 3.4, 1.36), fov=54, ap=5, f=(0, 4.6, 1.4))), (39.0, dict(eye=(1.70, 7.9, 1.30), tgt=(-.1, 4.2, 1.20), fov=54)), (40.2, dict(eye=(1.35, 8.1, .95), tgt=(-.05, 5.2, .80), fov=52, f=(0, 6, .8))), hand=.9, seed=12, shake=[(39.35, .5, 7)])

    def f(t):
        q = Frame(t, DARK, c.at(t)).add(A, *N, *D)
        so, _ = A.sol(t)
        l = P.fists(so)[1]
        k = float(ss(t, 37.75, 38.05)) * (1 - .55 * float(ss(t, 39.1, 39.7)))
        cr = l + (0, -.04, .12)
        q.gl.append(np.array([[*cr, .05, 0, 0, 0, 0, 2.4 * k, 4.6 * k, 7. * k, 0], [*cr, .34, 0, 0, 0, 0, .14 * k, .34 * k, .56 * k, 0]]))
        dz = float(ss(t, 39.8, 39.95))
        q.L += [(tuple(cr + (0, -.15, .1)), 6., tuple(np.array([1.0, 2.0, 3.2]) * k), .3), ALARM, ((.9, 6.4, 1.7), 3., (.42, .42, .48), .5), ((0, 8.2, 1.4), 5., tuple(np.array([2.6, 2.0, 1.3]) * dz), .3)]
        q.sp = [spot((3.4, 7.0, 3.6), (-.1, 4.6, 1.), 80, 14, (30, 33, 42)), spot((-3.2, -2.4, 3.6), (0, 3.4, 1.), 84, 14, (34, 42, 60))]
        q.sm.append(fog(40, (-6, -4, .05), (6, 8, .8), (.8, 2.0), (.030, .034, .044), .20, 3))
        return q.out(dict(expo=1.25, con=.18, shad=(0, .001, .004)))
    return f


def four(t0, t1, aim=99.):
    """Четыре крестоносца в лифте."""
    o = []
    for k, x, y, w, hy in (("master", -.72, 7.45, 6, -4), ("cook", -2.02, 8.0, 16, -8), ("teach", 2.02, 8.0, -8, 4)):
        j = dict(master=0, cook=.10, teach=.18)[k]
        yy = y + 1.55
        o.append(Act(k, [(t0, gun(k, "CARRY", x=x * .8, y=yy, yaw=w, hy=hy)), (aim + j, dict()), (aim + j + .32, gun(k, "AIM", x=x * .8, y=yy, yaw=0, hy=0, hp=2)), (t1, dict())], t0, t1, w="sg_" + k, seed=len(o) + 2, sway=(3, 6, 8, 10), talk=[(43.2, T32)] if k == "master" else [], left=(lambda t, so: [mouth(so, "slice0", .5)] if t < 42.9 else []) if k == "cook" else None))
    o.append(Act("mute", [(t0, dict(x=.72, y=9.15, yaw=-3, hy=3, hold=((.38, .38, 1.26), (.20, .87, -.445), (1, 0, 0), dict(ew=1.2)), alp=44, alo=4, alt=66, alb=78)), (t1, dict())], t0, t1, w="godsword", shield=True, eyes=1.6, seed=5, sway=(3, 5, 7, 10)))
    return o


def m_lift():
    """От лица 1DEX1: рука закрывает от света, двери разъехались, лифтовая музыка, четверо. «Пригнись, сынок.»"""
    a, b = 40.0, 45.6
    X = four(a, b, 44.85)
    me = Act("std", [(a, dict(x=.05, y=4.4, yaw=180, z=-.52, lrp=80, llp=74, lrb=14, llb=24, lro=8, llo=8, foot=0., Ll=(-.10, .34, 1.62), cp=-8, hold=((.40, .38, 1.02), (-.25, .92, .30), (0, .3, -.95)))), (40.9, dict(Ll=(-.02, .36, 1.60))), (42.0, dict(Ll=(-.06, .36, 1.60))), (42.7, dict(Ll=(-.34, .36, 1.06))), (44.9, dict()), (45.4, dict(Ll=(-.20, .30, 1.50), cp=30))], a, b, w="pistol", skin="dex", vest=True, seed=2, head=False)
    op = lambda t: float(ss(t, 40.45, 41.7))                         # noqa: E731
    e0 = np.array([.05, 4.42, 1.06])
    c = Cam((40.2, dict(eye=tuple(e0), tgt=(.0, 9.0, 1.16), fov=56, ap=4, f=(0, 8.6, 1.3))), (42.4, dict(fov=54)), (44.8, dict(eye=tuple(e0 + (0, .05, .02)), tgt=(.0, 9.0, 1.24), fov=42)), (45.4, dict(eye=tuple(e0 + (-.05, -.25, -.46)), tgt=(.0, 9.0, 1.10), fov=60), "in"), hand=.9, seed=13, shake=[(40.45, .25, 8)])

    def f(t):
        k = op(t)
        q = Frame(t, dict(DARK, emk=.9 * k, haze=.018, skyc=(.03, .034, .044), gnd=(.012, .012, .014)), c.at(t)).add(*X, me)
        for s in (-1, 1):                                           # створки
            q.db.append(bx((s * (1.42 + 2.7 * k), 8.62, 1.5), (1.42, .03, 1.5), "iron_block#a9aeb4", wet=.3, tex=.6))
        w = [m for n, m in X[3].at(t)[1] if n == "godsword"][0]
        gl, li = guns.aura(w, t, .42)
        q.gl += [gl * np.array([1] * 8 + [k] * 3 + [1]), fx.motes(t, tuple(e0), (0, 1, .05), col=(1., .8, .55), k=.8 * k)]
        q.L += li + [((0, 10.8, 3.2), 5., tuple(np.array([2.6, 2.0, 1.25]) * k), .4), ((0, 8.0, 3.45), 2.4, (.9, .06, .04), .2), ((1.5, 6.2, 1.7), 7., tuple(np.array([1.5, 1.42, 1.36]) * k), .5), ((-2., 6.6, 1.9), 6., tuple(np.array([.6, .7, .95]) * k), .5), (tuple(e0 + (0, .3, .5)), 2.2, tuple(np.array([.55, .50, .42]) * (.25 + .75 * k)), .5)]
        q.sp = [dict(p=(0, 11.6, 3.7), d=(0, -1, -.52), a=128, r=22, c=tuple(np.array([74, 58, 36]) * k), soft=.6), dict(p=(-3.2, 2.6, 3.4), d=(.44, .90, -.34), a=50, r=18, c=tuple(np.array([40, 44, 54]) * (.12 + .88 * k)), soft=.8)]
        q.sm.append(fog(80, (-4, 5., .02), (4, 11., .25), (.5, 1.2), tuple(np.array([.040, .035, .030]) * (.2 + .8 * k)), .22, 4))
        return q.out(dict(expo=1.1, con=.2, shad=(0, .001, .004)))
    return f


SHOTS = [("s6_07", 25.2, 28.4, g_volley), ("s6_08", 28.4, 31.0, h_bull), ("s6_09", 31.0, 34.2, i_spike), ("s6_10", 34.2, 35.5, j_chair), ("s6_11", 35.5, 37.6, k_foam), ("s6_12", 37.6, 40.2, l_cross), ("s6_13", 40.2, 45.4, m_lift)]
