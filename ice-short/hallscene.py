"""Сцена 1: зал с лавой, четверо во льду (0–12 бит)."""
import poses
from common import *                                                # noqa: F401,F403

HOME = dict(hero=(0., -.5, 0.), ten=(-1.75, .35, 8.), reap=(1.75, .35, -8.), red=(-3.35, 1.25, 16.))
HANG = dict(hero=((.36, .05, .86), (.25, .35, -.9)), ten=((.38, .10, .86), (.2, -.75, -.6)), reap=((.42, .22, 1.10), (.05, .1, 1.)), red=((.42, .16, 1.05), (.05, .12, 1.)))
WALL = [((0, 3.5, 5.5), 9., (5., 1.7, .35), .3)]


def frozen(c, t, **kw):
    n = c.name
    c.d.update(dict(hp=20, cp=6, sf=.1, sw=.28, dip=.02), **kw)
    c.d = aim(c.d, *HANG[n], note=n + " лёд", wpn=poses.CASTW[n])
    c.k.append((t, dict(c.d), "io"))
    return c


def actors():
    return {k: C(*HOME[k], k) for k in HOME}


_B = []


def burst():
    if not _B:
        _B.append(fx.Burst([(*HOME[k][:2], 0) for k in HOME], bt(0), avoid=[((*HOME[k][:2], 0), .33) for k in HOME]))
    return _B[0]


def shells(cr):
    return {12 + i: fx.inst(np.array([[*HOME[k][:2], 0.]]), np.eye(3)[None], 1., np.array([[i * 1.7, cr, .13, .10]])) for i, k in enumerate(HOME)}


HIT = (.45, .94, 1.43)


def cracks(t):
    return sum(.24 * float(ez("out", (t - h) / .16)) for h in HIT) + .05 * t


def chips(t):
    return [fx.sparks(t, h, (*HOME[k][:2], 1.2 + .3 * i), n=46, spread=1.0, speed=(1, 5), kind="ice", life=.5, seed=j, w=.005) for i, h in enumerate(HIT) for j, k in enumerate(HOME)]


def a1():
    """Темнота, лава, лёд трещит на каждый акцент."""
    A = actors()
    acts = [Act(k, frozen(A[k], 0).track(0, 3, idle=.2), "shut", eyes=lambda t: 0., aura=0) for k in HOME]

    def f(t):
        u = ez("out", t / 1.6)
        e = lerp((1.5, -9.2, .85), (.75, -5.6, 1.15), u) + sum(kick(t, h, .02) for h in HIT)
        c = cam(e, lerp((-.9, 0, 1.75), (-.75, 0, 1.25), u), 42 - 3 * u, focus=np.linalg.norm(e - (0, -.6, 1.2)), ap=10)
        fl = sum(np.exp(-(t - h) / .10) * (t >= h) for h in HIT)
        lt = LAVA + [((0, -.2, 1.2), 5., tuple(np.array((.8, 1.5, 2.0)) * fl), .6)]
        return shot(t, t, HALL, HALL_L, c, acts, lights=lt, ice=shells(cracks(t)), glow=chips(t), post=dict(black=1 - ez("io", t / .35)), fill=.55)
    return f


def a1b():
    """Глаза Херобрина загораются внутри льда."""
    A = actors()
    acts = [Act(k, frozen(A[k], 0).track(0, 3, idle=.2), "calm" if k == "hero" else "shut", eyes=(lambda t: 2.2 * ez("in", (t - 1.56) / .12)) if k == "hero" else (lambda t: 0.), aura=0) for k in HOME]

    def f(t):
        u = (t - 1.43) / .5
        e = np.array([.16, -2.62 + .26 * u, 1.42]) + kick(t, 1.43, .012)
        g = ez("in", (t - 1.56) / .12)
        lt = LAVA + [((0, -.95, 1.62), 2.2, tuple(np.array((1.6, 1.8, 2.2)) * .16 * g), .6)]
        return shot(t, t, HALL, HALL_L, cam(e, (0, -.5, 1.55), 30, focus=1.75, ap=8), acts, lights=lt, ice=shells(cracks(t)), glow=chips(t), fill=.6)
    return f


SLOW = Warp([(bt(0), 1.), (bt(0) + .06, 1.), (bt(0) + .20, .16), (bt(3), .16), (bt(4), .5), (bt(6), .8)], bt(0))
S0 = bt(0)


def broke(names=HOME):
    """Освобождение: рывок наружу, выпрямились."""
    A = actors()
    for k, c in A.items():
        frozen(c, S0 - .5)
        c.st(S0 + .16, "side", "out", dg=(.10, .02, .12), cp=-10, hp=-16, dip=.10, sw=.46, alo=58, alp=-12, alb=42, cy=-6 if k != "ten" else 8)
        c.to(S0 + .55, hp=-12, cp=-6, alo=46, dip=.07)
        c.st(S0 + 1.05, "side", hp=14, cp=6, hy=0, sw=.36)
    return A


def a2():
    """Взрыв льда: осколки зависают."""
    A = broke()
    acts = [Act(k, A[k].track(S0 - .5, S0 + 3), "slit", eyes=lambda t: 1.6, aura=.8) for k in HOME]
    b = burst()

    def f(t):
        s = float(SLOW(t))
        u = (t - S0) / (2 * B)
        e = lerp((.9, -5.0, .95), (.2, -4.25, .75), ez("out", u)) + kick(t, S0, .07, .12)
        c = cam(e, lerp((-.75, 0, 1.25), (-.55, 0, 1.45), u), 44, focus=np.linalg.norm(e - (0, -.5, 1.3)), ap=13, roll=-2 * u)
        w = np.exp(-(t - S0) / .10)
        lt = LAVA + WALL + [((-.8, .2, 1.4), 9., tuple(np.array((2.2, 4.2, 6.)) * w * 2.2), .6)]
        dst = [fx.puffs(s, S0, (*HOME[k][:2], .5), n=22, r=.3, speed=3., col=(.26, .33, .42), al=.42, life=1.2, seed=i, em=.3) for i, k in enumerate(HOME)]
        return shot(t, s, HALL, HALL_L, c, acts, lights=lt, ice=b.ice(s), glow=[b.dust(s)], smoke=dst, post=dict(white=.75 * np.exp(-(t - S0) / .045), zoom=.10 * w), fill=.8)
    return f


def a2b():
    """Сбоку сквозь осколки: Херобрин поворачивает голову."""
    A = broke()
    h = A["hero"]
    h.k = h.k[:3]
    h.to(S0 + .52, hp=6, cp=0, hy=-6)
    h.to(S0 + .86, "io", hp=-2, hy=52, cy=16)
    acts = [Act(k, A[k].track(S0 - .5, S0 + 3), "slit", eyes=lambda t: 1.6, aura=.8) for k in HOME]
    b = burst()

    def f(t):
        s = float(SLOW(t))
        u = (t - bt(2)) / (2 * B)
        e = lerp((2.05, -2.35, 1.28), (1.55, -2.35, 1.42), u)
        c = cam(e, (-.02, -.5, 1.50), 32, focus=np.linalg.norm(e - (.1, -.7, 1.55)), ap=15)
        lt = LAVA + WALL
        return shot(t, s, HALL, HALL_L, c, acts, lights=lt, ice=b.ice(s), glow=[b.dust(s, .8)], fill=.9, side=-.6)
    return f


def a3():
    """Крупно: поднимает взгляд."""
    x, y, a = HOME["hero"]
    h = C(x, y, 0, "hero")
    t0 = bt(4)
    h.st(t0 - .3, "side", hp=30, cp=10, hy=0, cy=0)
    h.to(t0 + .18, hp=28)
    h.to(t0 + .62, "io", hp=-3, cp=2)
    h.to(t0 + 1.0, "io", hp=-5, hr=7)
    T = h.track(t0 - .3, t0 + 1.2)
    o = actors()
    acts = [Act("hero", T, lambda t: "calm" if t < t0 + .42 else "mad", eyes=lambda t: .7 + 1.9 * ez("in", (t - t0 - .36) / .12))]
    acts += [Act(k, frozen(o[k], t0 - 1, hp=6).track(t0 - 1, t0 + 1.2), "mad") for k in ("ten", "reap", "red")]
    b = burst()

    def f(t):
        u = (t - t0) / (2 * B)
        e = lerp((.10, -2.75, 1.30), (.05, -2.28, 1.42), ez("out", u)) + kick(t, bt(5) - .06, .012)
        c = cam(e, (0, -.55, lerp([1.50], [1.56], u)[0]), 31, focus=np.linalg.norm(e - (0, -.78, 1.55)), ap=20, roll=2 * u)
        g = ez("in", (t - t0 - .36) / .12)
        lt = LAVA + WALL + [((0, -1.0, 1.62), 2.0, tuple(np.array((1.6, 1.8, 2.2)) * .13 * g), .6)]
        s = S0 + 1.2 + (t - t0) * .35
        return shot(t, t, HALL, HALL_L, c, acts, lights=lt, ice=b.ice(s), glow=[b.dust(s, .5)], fill=.8, side=.7)
    return f


def a4():
    """Тень: взмах катаной на камеру."""
    t0 = bt(6)
    c = C(-1.75, .35, 0, "ten")
    c.st(t0 - .3, "lwind", hp=2)
    c.to(t0 + .04)
    c.st(t0 + .12, "rcut", "in", dir=(.55, .80, .15))
    c.st(t0 + .30, "rcut", "out", dir=(.95, -.1, .25), dg=(.04, -.08, .05))
    c.st(t0 + .5, "ready", "io")
    T = c.track(t0 - .3, t0 + .6)

    def f(t):
        u = (t - t0) / B
        e = lerp((-1.35, -2.35, 1.22), (-1.95, -2.10, 1.30), ez("out", u)) + kick(t, t0 + .1, .03)
        k = cam(e, (-1.72, .30, 1.34), 40, focus=2.35, ap=16, roll=-5 + 6 * u)
        return shot(t, t, HALL, HALL_L, k, [Act("ten", T, "mad", eyes=lambda t: 1.6, aura=1.5)], lights=LAVA + WALL + [((-1.75, 1.6, 2.4), 4., (3.4, 1.5, .5), .2)], glow=[fx.sparks(t, t0 + .1, (-1.6, -.6, 1.2), n=50, kind="white", life=.4)],
                    post=dict(dir=(.5 * np.exp(-(t - t0) / .035), 0)), fill=1.0)
    return f


def a5():
    """Жнец: коса описывает круг и ложится на плечо."""
    t0 = bt(7)
    c = C(1.75, .35, 0, "reap")
    c.st(t0 - .3, "low", hp=2)
    c.to(t0 + .02)
    c.st(t0 + .12, "ready", "in", dir=(.35, .85, .3), grip=(.44, .42, 1.15), edge=(0, .3, -1))
    c.st(t0 + .24, "ready", "lin", dir=(.0, .1, 1.), grip=(.38, .30, 1.30), edge=(0, 1, 0))
    c.st(t0 + .40, "shoulder", "out", hp=6, hr=-8)
    c.to(t0 + .6, hr=-10)
    T = c.track(t0 - .3, t0 + .7)

    def f(t):
        u = (t - t0) / B
        e = lerp((1.05, -2.45, 1.00), (1.45, -2.25, 1.08), ez("out", u))
        k = cam(e, (1.78, .30, 1.42), 42, focus=2.4, ap=15, roll=5 - 5 * u)
        return shot(t, t, HALL, HALL_L, k, [Act("reap", T, "mad", eyes=lambda t: 1.7, aura=1.4)], lights=LAVA + WALL + [((2.4, 1.6, 2.4), 4., (3.2, 1.2, .5), .2)], post=dict(dir=(-.5 * np.exp(-(t - t0) / .035), 0)), fill=1.0)
    return f


def a6():
    """Багровый: удар копьём об пол, искры."""
    t0 = bt(8)
    c = C(-3.35, 1.25, 8, "red")
    c.st(t0 - .3, "staff", dg=(0, .05, .34), hp=-4)
    c.st(t0 + .10, "staff", "in3", hp=14, cp=6, dip=.06, dg=(0, .04, .0))
    c.st(t0 + .3, "staff", "out", hp=-6, cp=-2, dg=(0, .04, .02))
    c.to(t0 + .6, hp=-8)
    T = c.track(t0 - .3, t0 + .7)

    def f(t):
        u = (t - t0) / B
        e = lerp((-3.9, -1.55, .62), (-3.7, -1.40, .74), ez("out", u)) + kick(t, t0 + .1, .04)
        k = cam(e, (-3.38, 1.2, 1.32), 44, focus=2.75, ap=13, roll=-4 + 2 * u)
        p = (-3.80, .95, .03)
        return shot(t, t, HALL, HALL_L, k, [Act("red", T, "mad", eyes=lambda t: 1.6, aura=1.6)], lights=LAVA + WALL + [((-3.3, 2.8, 2.4), 4., (3.4, 1.3, .5), .2), ((-4.3, -.4, 1.9), 4., (2.2, .9, .8), .5)],
                    glow=[fx.sparks(t, t0 + .1, p, n=130, kind="red", d=(0, 0, .7), speed=(1, 7)), fx.ring(t, t0 + .1, p, r=1.6, col=(3, .5, .3), life=.35, w=.012)],
                    smoke=[fx.puffs(t, t0 + .1, p, n=18, r=.1, speed=1.6, col=(.22, .10, .08), al=.4, life=.8)], post=dict(dir=(.5 * np.exp(-(t - t0) / .035), 0)), fill=1.0)
    return f


def a7():
    """Четверо идут на камеру, за спиной лава."""
    t0, t1 = bt(9), bt(12)
    v = 1.35
    P = dict(hero=(0., 2.6, 0.), ten=(-1.35, 3.3, 3.), reap=(1.35, 3.3, -3.), red=(-2.75, 4.1, 6.))
    ST = dict(hero=("side", dict(hp=8)), ten=("side", dict(hp=4, cp=4)), reap=("shoulder", dict(hp=6)), red=("staff", dict(hp=4)))
    acts = []
    for i, (k, (x, y, a)) in enumerate(P.items()):
        c = C(x, y, a, k)
        c.st(t0 - .6, ST[k][0], sf=.0, sw=.26, y=y + .6 * v, **ST[k][1])
        d = t1 + .3 - (t0 - .6)
        for j in range(1, 7):                                       # покачивание плеч в такт шагам
            q = j / 6
            s = 1 if (j + i) % 2 else -1
            c.to(t0 - .6 + d * q, "sin" if 0 else "lin", y=y + .6 * v - v * d * q, cy=6 * s, hy=-5 * s, cr=2.5 * s, alp=14 * s)
        acts.append(Act(k, c.track(t0 - .6, t1 + .3, seed=i, idle=.5), "mad", eyes=lambda t: 1.3, aura=1.2))

    def f(t):
        u = (t - t0) / (t1 - t0)
        y = 2.6 - v * (t - t0)
        e = np.array([.55 - .3 * u, y - 3.9 + .5 * u, .55 + .15 * u]) + .008 * noise(t, .5)
        c = cam(e, (-.55, y + .3, 1.18), 43, focus=3.9 - .5 * u, ap=10, roll=1.5)
        o = ez("in", (t - t1 + .22) / .22)
        lt = LAVA + [((0, y + 2.2, 2.6), 7., (6., 2.3, .7), .2)]
        return shot(t, t, HALL, HALL_L, c, acts, lights=lt, post=dict(dir=(0, -.6 * o), white=.0), fill=.9, side=.4)
    return f


SHOTS = [("a1", 0, 1.43, a1), ("a1b", 1.43, bt(0), a1b), ("a2", bt(0), bt(2), a2), ("a2b", bt(2), bt(4), a2b), ("a3", bt(4), bt(6), a3),
         ("a4", bt(6), bt(7), a4), ("a5", bt(7), bt(8), a5), ("a6", bt(8), bt(9), a6), ("a7", bt(9), bt(12), a7)]
