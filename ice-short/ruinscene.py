"""Сцена 2: руины под сиянием, бой с тремя (12–36 бит)."""
from common import *                                                # noqa: F401,F403

UP = np.array([0, 0, 1.])


def set_(**kw):
    return dict(RUINS, **kw)


def mad(t):
    return "mad"


def r1():
    """1DEX1 один против платформы, над руинами сияние."""
    t0, t1 = bt(12), bt(15)
    d = C(0, -8.5, 180, "dex").st(t0 - .5, "shoulder")
    d.to(t1, hy=-6, cp=1)
    acts = [Act("dex", d.track(t0 - .5, t1 + .2))]
    for k, x, y, s in (("hero", 0, 16.6, "side"), ("ten", -2.3, 16.2, "low"), ("reap", 2.3, 16.2, "shoulder"), ("red", 4.4, 16.8, "staff")):
        acts.append(Act(k, C(x, y, 0, k, gz=3.).st(t0 - .5, s).track(t0 - .5, t1 + .2), "mad", eyes=lambda t: 2.4, aura=1.6))
    St = set_(shc=(0, -7, 1), yaw=.35)

    def f(t):
        u = ez("io", (t - t0 + .25) / (t1 - t0 + .25))
        e = lerp((1.75, -11.4, .62), (1.25, -13.0, 2.15), u)
        c = cam(e, lerp((-.55, 0, 3.5), (-.35, 4, 4.7), u), 50, roll=-1.5 * (1 - u))
        lt = [((0, 17.5, 6.), 9., (3.5, 5., 6.5), .3)]
        return shot(t, t, St, (.45, .55, .55), c, acts, lights=lt, fill=.75, side=-.8, motes=1.4, post=dict(dir=(0, .6 * np.exp(-(t - t0) / .05))))
    return f


def r2():
    """Крупно 1DEX1: крутит топор и берёт двумя руками."""
    t0, t1 = bt(15), bt(17)
    d = C(0, -8.5, 180, "dex").st(t0 - .4, "shoulder", hp=16, hy=0)
    d.st(t0 + .22, "ready", "io", grip=(.60, .34, 1.12), dir=(.02, .30, .95), cy=-4, hp=4, hy=4, cp=4, alb=30, alp=10)
    d.to(t0 + .26, spin=0)
    d.to(t0 + .66, "sin", spin=720)
    d.st(t0 + .86, "guard", "out", spin=720, hp=0, grip=(.34, .34, .98), dir=(.34, .26, .90), cy=-4, hy=4)
    d.to(t1 + .2, dip=.10)
    T = d.track(t0 - .4, t1 + .2)
    A = [Act("dex", T, "open")]
    St = set_(shc=(0, -8.5, 1), sh0=4., sky="pink", yaw=2.4, sun=(1.5, 1.9, 2.5))

    def f(t):
        u = (t - t0) / (t1 - t0)
        e = lerp((.95, -6.35, 1.10), (.35, -6.55, 1.32), ez("out", u)) + kick(t, bt(16) + .12, .012)
        c = cam(e, lerp((.05, -8.5, 1.42), (0, -8.5, 1.40), u), 40, focus=1.75, ap=13, roll=3 - 4 * u)
        return shot(t, t, St, (-.55, .35, .65), c, A, fill=1.15, side=.7)
    return f


def r3():
    """Херобрин указывает мечом — трое срываются с места."""
    t0, t1 = bt(17), bt(20)
    h = C(0, 16.6, 0, "hero", gz=3.).st(t0 - .3, "side", hp=6)
    h.to(t0 + .22)
    h.st(bt(18), "point", "in", hp=2)
    h.to(t1 + .2, "out", hp=-2)
    A = [Act("hero", h.track(t0 - .3, t1 + .2), "mad", eyes=lambda t: 1.5 + 1.2 * np.exp(-abs(t - bt(18)) / .12))]
    for k, x, y, s, dt, sx in (("ten", -1.75, 16.0, "low", .0, -.55), ("reap", 1.95, 15.9, "shoulder", .09, .55), ("red", 3.5, 16.6, "low", .18, .7)):
        c = C(x, y, 0, k, gz=3.).st(t0 - .3, s if k != "red" else "tback", tw=0, hp=2)
        g = bt(18) + .42 + dt
        c.to(g - .12)
        c.to(g + .06, "io", dip=.24, cp=26, hp=-18)
        c.to(g + .22, "in", y=y - 1.6, run=1., dip=.02)
        c.to(g + .52, "lin", y=y - 4.6, x=x + sx * .5, gz=1.5, hop=.35)
        c.to(g + .80, "lin", y=y - 8.0, x=x + sx, gz=0., hop=0.)
        c.to(g + 1.2, "lin", y=y - 13.0, x=x + sx)
        A.append(Act(k, c.track(t0 - .3, t1 + .2, idle=.4), "mad", eyes=lambda t: 1.5, aura=1.5))
    St = set_(shc=(0, 14, 4), sh0=6., yaw=.35)

    def f(t):
        u = (t - t0) / (t1 - t0)
        e = lerp((-.75, 12.3, 3.75), (-.35, 11.6, 3.45), ez("io", u)) + kick(t, bt(18), .025) + .02 * noise(t, 1.6) * ez("in", (t - bt(19)) / .3)
        c = cam(e, lerp((.05, 16.6, 4.55), (.15, 16.6, 4.75), u), 46, focus=4.6, ap=9, roll=-2)
        s = [fx.puffs(t, bt(18) + .48 + q, (x, 15.4, 3.), n=14, r=.1, speed=1.4, al=.3, life=.7) for x, q in ((-1.75, 0), (1.75, .09), (3.4, .18))]
        o = ez("in", (t - t1 + .2) / .2)
        return shot(t, t, St, (.3, .5, .66), c, A, lights=[((0, 18.5, 7.), 9., (3., 4.6, 6.), .3)], fill=1.0, side=-.6, smoke=s, post=dict(dir=(0, .7 * o)))
    return f


# ------------------------------------------------------------------ бой
def f1():
    """Рывок Тени: катана сверху в подставленный топор, потом боковой удар."""
    t0, t1 = bt(20), bt(22)
    h1, h2 = bt(21), bt(21.5)
    d = C(0, -7.5, 180, "dex").st(t0 - .3, "guard")
    n = C(.15, 1.8, 0, "ten").st(t0 - .3, "low", run=1., rl=30)
    n.to(t0, y=.6)
    n.to(h1 - .20, "lin", y=-4.6)
    n.st(h1 - .12, "high", "io", y=-5.35, run=.4)
    d.to(h1 - .16, dip=.10)
    P = (.0, -6.72, 1.66)
    clash(d, n, h1, P, (-.78, .34, .52), (-.10, -.88, .38), .34, .92, ea=(0, 1, 0), eb=(0, -.4, -1),
          ka=dict(dip=.18, sf=.55, cp=4, hp=-10, cy=0, hy=0, tw=1, twy=.52, y=-7.55), kb=dict(y=-5.72, run=0., cp=22, dip=.12, hp=-10, sf=.5, tw=0, cy=0, hy=0))
    d.to(h1 + .07, "out", dip=.24, y=-7.62)
    n.to(h1 + .07, "out", cp=24)
    n.st(h2 - .09, "rwind", "io", y=-5.95, tw=1)
    d.st(h2 - .07, "guard", "io", twy=-.23, y=-7.6)
    clash(d, n, h2, (.32, -6.80, 1.22), (.10, .30, .95), (-.35, -.93, .06), .52, .82, ea=(1, .5, 0), eb=(-1, .3, 0),
          ka=dict(cy=-14, hy=12, dip=.12, twy=-.23, cp=8), kb=dict(cy=6, hy=-6, cp=16, dip=.12, y=-5.85))
    d.to(h2 + .05, "out", y=-7.66)
    d.st(t1 + .02, "lwind", "io", y=-7.45)
    n.st(t1 + .02, "rwind", "out", y=-5.30, dip=.14)
    d.to(t1 + .2)
    n.to(t1 + .2)
    A = [Act("dex", d.track(t0 - .3, t1 + .2)), Act("ten", n.track(t0 - .3, t1 + .2, phase=.2), "mad", eyes=lambda t: 1.6, aura=1.6)]
    St = set_(shc=(0, -6.5, 1), sh0=6., yaw=1.6)
    W = Warp([(t0, 1.), (h1 - .05, 1.), (h1, .30), (h1 + .10, .30), (h1 + .16, 1.35), (h2, 1.0), (t1, 1.)], h1)
    d1, d2 = float(W(h1)), float(W(h2))

    def f(t):
        s = float(W(t))
        u = (t - t0) / (t1 - t0)
        e = lerp((3.5, -7.4, .85), (2.6, -8.5, 1.35), ez("io", u)) + kick(t, h1, .045) + kick(t, h2, .035)
        c = cam(e, lerp((0, -5.0, 1.15), (0, -6.75, 1.28), ez("out", u * 1.9)), 43, focus=3.2, ap=7, roll=3 - 5 * u)
        g = [fx.sparks(s, h1, P, n=150, d=(.2, -.2, .6)), fx.flash(t, h1, P, r=.35), fx.sparks(s, h2, (.32, -6.8, 1.22), n=110, d=(.4, 0, .3)), fx.flash(t, h2, (.32, -6.8, 1.22), r=.3)]
        lt = [(P, 4.5, tuple(np.array((7, 4.2, 2)) * np.exp(-max(t - h1, 0) / .07) * (t >= h1)), .4), ((.32, -6.8, 1.22), 4., tuple(np.array((6, 3.6, 1.8)) * np.exp(-max(t - h2, 0) / .06) * (t >= h2)), .4)]
        return shot(t, s, St, (-.6, .25, .6), c, A, glow=g, lights=lt, fill=1.0, side=.5, post=dict(dir=(0, .5 * np.exp(-(t - t0) / .04))))
    f.need = (d1, d2)
    return f


def f2():
    """Коса сзади — присел, развернулся и ударил ногой."""
    t0, t1 = bt(22), bt(24)
    k = bt(23.25)
    d = C(0, -6.6, 180, "dex").st(t0 - .3, "lwind")
    d.st(t0 + .06, "guard", "io", dip=.12, cp=14, hy=20)
    d.st(t0 + .26, "guard", "in", dip=.45, sw=.62, sf=.45, cp=56, hp=-14, hy=0, grip=(.16, .46, .86), dir=(-.35, .72, .55))
    d.to(t0 + .46, "lin", dip=.42)
    d.st(k - .16, "low", "io", yaw=20, y=-6.75, dip=.16, sw=.36, cp=4, tw=0, grip=(.50, .05, .95), dir=(.55, -.55, -.30))
    d.to(k - .06, "in", fr=0., lrp=70, lrb=95, lro=6, yaw=4)
    d.to(k, "in", lrp=92, lrb=4, cp=-22, hp=16, y=-6.90, dip=.10)
    d.to(k + .10, "out", lrp=96, cp=-26)
    d.st(t1 + .05, "guard", "io", fr=1., lrp=0, lrb=2, dip=.10, y=-7.05)
    d.to(t1 + .3)
    r = C(.25, -9.3, 180, "reap").st(t0 - .3, "rwind", tw=1, dg=(0, 0, -.06))
    r.to(t0 + .10, "io", y=-8.55)
    r.st(t0 + .24, "rcut", "in", y=-8.35, grip=(.26, .50, 1.46), dir=(.55, .82, .14), edge=(-1, .4, 0), cy=-10, cp=2, hp=2)
    r.st(t0 + .36, "lcut", "lin", y=-8.32, grip=(-.12, .48, 1.46), dir=(-.80, .58, .14), edge=(-.5, -1, 0), cy=34, cp=2, hp=2)
    r.st(t0 + .50, "lcut", "out", grip=(-.24, .34, 1.40), dir=(-.95, -.28, .10), cy=42, y=-8.35)
    r.st(k - .02, "guard", "io", y=-8.30, dir=(-.55, .12, .85), grip=(-.10, .34, 1.02), dip=.05)
    r.to(k + .03, "in", cp=30, hp=20, y=-8.40)
    r.to(k + .16, "out", foot=0., pitch=-24, cp=22, y=-9.6, hop=.42, lrp=48, llp=34, lrb=40, llb=52, hp=24)
    r.to(k + .42, "lin", y=-11.4, hop=.10, pitch=-46)
    r.to(t1 + .3, "lin", y=-12.6, hop=.0, pitch=-60)
    A = [Act("dex", d.track(t0 - .3, t1 + .3)), Act("reap", r.track(t0 - .3, t1 + .3), "mad", eyes=lambda t: 1.6, aura=1.5)]
    St = set_(shc=(0, -7.6, 1), sh0=6., sky="pink", yaw=2.2)
    W = Warp([(t0, 1.3), (t0 + .12, 1.3), (t0 + .20, .32), (t0 + .42, .32), (t0 + .50, 1.35), (k, 1.2), (k + .05, .35), (k + .2, .5), (t1, 1.)], k)

    def f(t):
        s = float(W(t))
        u = (t - t0) / (t1 - t0)
        e = lerp((-2.9, -5.9, .80), (-3.1, -7.6, 1.05), ez("io", u)) + kick(t, k, .05)
        c = cam(e, lerp((.05, -7.1, 1.10), (.05, -8.0, 1.15), ez("io", u)), 46, focus=3.0, ap=7, roll=-3 + 5 * u)
        p = (.12, -7.86, 1.15)
        g = [fx.sparks(s, k, p, n=40, kind="violet", d=(0, -1, .3), life=.45), fx.ring(s, k, p, r=1.1, col=(1.0, .5, 2.), life=.22, w=.012, tilt=np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]))]
        return shot(t, s, St, (.6, .3, .6), c, A, glow=g, smoke=[fx.puffs(s, k, p, n=16, r=.05, speed=1.6, al=.35, life=.6)], fill=1.0, side=-.5)
    return f


def f3():
    """Копьё Багрового: шаг в сторону, топор сбивает древко, удар обухом."""
    t0, t1 = bt(24), bt(26)
    h, h2 = bt(25), bt(25.55)
    d = C(.05, -7.0, 180, "dex").st(t0 - .3, "guard")
    d.to(h - .24)
    d.st(h - .10, "rwind", "io", x=-.42, yaw=196, cy=-24, hy=16)
    r = C(.10, -.2, 0, "red").st(t0 - .3, "tback", run=1., rl=26, tw=1)
    r.to(h - .34, "lin", y=-3.2)
    r.st(h - .16, "tback", "lin", y=-4.25, run=0., dip=.14)
    r.st(h, "thrust", "in", y=-4.75, grip=(.18, .52, 1.12), dir=(-.03, 1, -.02), dip=.18, sf=.7)
    P = np.array([.28 - .30, -6.35, 1.13])
    P[0] = -.02
    d.at(h + .03, P + UP * .07, (.62, .72, -.18), (-.3, 0, -1), "in", l=.78, x=-.62, yaw=196, cy=-10, cp=14, dip=.14, hy=10, sf=.4, tw=1, twy=-.23)
    d.to(h + .16, "out", dip=.22)
    r.to(h + .16, "out", wp=r.d["wp"] - 8, y=-4.85, cp=24)
    d.st(h2 - .10, "low", "io", x=-.62, y=-6.1, tw=1, twy=-.30, dip=.18, grip=(.36, .16, .98), dir=(.30, -.70, -.30), yaw=184)
    d.st(h2, "low", "in", y=-5.78, x=-.42, tw=1, twy=-.30, dip=.08, grip=(.12, .50, 1.18), dir=(.62, -.45, -.25), cp=8, cy=22, yaw=186)
    r.to(h2 - .02, "io", y=-4.72)
    r.to(h2 + .06, "in", hp=-34, cp=-16, y=-4.60)
    r.to(h2 + .20, "out", foot=0, pitch=-20, hop=.25, y=-3.9, lrp=40, llp=20, lrb=30, llb=40)
    r.to(t1 + .3, "lin", y=-2.9, hop=0, pitch=-38)
    d.to(h2 + .08, "out", dip=.06)
    d.to(t1 + .3)
    A = [Act("dex", d.track(t0 - .3, t1 + .3)), Act("red", r.track(t0 - .3, t1 + .3), "mad", eyes=lambda t: 1.6, aura=1.4)]
    St = set_(shc=(0, -5.8, 1), sh0=6., yaw=-1.7)
    W = Warp([(t0, 1.), (h - .10, 1.), (h, .28), (h + .16, .28), (h + .24, 1.4), (h2, 1.1), (t1, .9)], h)
    q = (-.22, -5.18, 1.25)

    def f(t):
        s = float(W(t))
        u = (t - t0) / (t1 - t0)
        e = lerp((-2.5, -8.3, 1.55), (-3.0, -6.3, 1.0), ez("io", u)) + kick(t, h + .06, .04) + kick(t, h2, .04)
        c = cam(e, lerp((.0, -5.2, 1.12), (-.1, -5.35, 1.2), u), 44, focus=2.9, ap=7, roll=4 - 5 * u)
        g = [fx.sparks(s, h + .03, P, n=150, d=(.3, -.6, .5)), fx.flash(t, h + .08, P, r=.32), fx.sparks(s, h2, q, n=50, kind="red", d=(0, .8, .5), life=.4)]
        lt = [(P, 4.2, tuple(np.array((7, 4, 2)) * np.exp(-max(t - h - .06, 0) / .08) * (t >= h + .06)), .4)]
        return shot(t, s, St, (.55, -.3, .6), c, A, glow=g, lights=lt, fill=1.0, side=-.4)
    return f


def f4():
    """Прыжок с топором: удар в пол, всех разбрасывает кольцом."""
    t0, t1 = bt(26), bt(28)
    h = bt(27)
    d = C(0, -7.2, 180, "dex").st(t0 - .3, "low", tw=1, dip=.2)
    d.to(t0 + .02, dip=.30, cp=24)
    d.st(t0 + .22, "high", "up", foot=0., hop=1.35, y=-6.6, lrp=42, lrb=80, llp=14, llb=70, cp=-14, hp=16)
    d.to(t0 + .30, "lin", hop=1.42, y=-6.4)
    d.st(h, "chop", "dn", hop=0., foot=1., y=-6.0, dip=.40, sw=.5, sf=.6, cp=38, grip=(.05, .52, .40), dir=(0, .93, -.30), edge=(0, -.3, -1), lrp=20, lrb=30, llp=20, llb=30)
    d.to(h + .20, "out", dip=.46)
    d.to(t1 + .3, "io", dip=.30, cp=20, hp=-16)
    V = [("ten", .0, -3.6, 0.), ("reap", 1.75, -6.9, None), ("red", -1.75, -6.6, None)]
    A = [Act("dex", d.track(t0 - .3, t1 + .3))]
    for i, (k, x, y, a) in enumerate(V):
        o = np.array([x, y + 6.0 + (.9 if k == "ten" else 0)])
        o = np.array([x, y + 5.4])
        o /= np.hypot(*o)
        a = yaw_to(x, y, 0, -5.4)
        c = C(x + o[0] * 1.6, y + o[1] * 1.6, a, k).st(t0 - .3, "rwind", tw=1)
        c.to(h - .22, "io", x=x + o[0] * .5, y=y + o[1] * .5)
        c.to(h - .02, "in", x=x + o[0] * .35, y=y + o[1] * .35, cp=0)
        p0 = np.array([x, y]) + o * .4
        c.to(h + .10, "out", foot=0., x=p0[0] + o[0] * 1.2, y=p0[1] + o[1] * 1.2, hop=.8, pitch=-34, cp=24, hp=22, lrp=52, llp=30, lrb=42, llb=60, tw=0, alp=70, alo=60, alb=30)
        c.to(h + .34, "lin", x=p0[0] + o[0] * 2.5, y=p0[1] + o[1] * 2.5, hop=.95, pitch=-58)
        c.to(t1 + .3, "lin", x=p0[0] + o[0] * 4.2, y=p0[1] + o[1] * 4.2, hop=.25, pitch=-80)
        A.append(Act(k, c.track(t0 - .3, t1 + .3), "wide" if i else "mad", eyes=lambda t: 1.5, aura=1.4))
    St = set_(shc=(0, -5.6, 1), sh0=7., yaw=.9)
    W = Warp([(t0, 1.), (h, 1.05), (h + .05, .9), (h + .12, .22), (h + .36, .22), (t1, .7)], h)
    P = np.array([0., -5.05, .05])
    r = np.random.default_rng(3)
    m = 46
    an = r.uniform(0, 6.283, m)
    sp = r.uniform(1.5, 4.2, m)
    sz = r.uniform(.07, .24, m)
    vv = np.stack([np.cos(an) * sp, np.sin(an) * sp, r.uniform(2.2, 5.6, m)], 1)
    vv[:, 1] += .6
    deb = fx.Bodies(P + np.stack([np.cos(an) * .35, np.sin(an) * .35, 0 * an + .1], 1), vv, sz, r.normal(size=m) * 6, h, 1.6, low=.5, avoid=[((0, -6.0, 0), .55)])
    lay = r.integers(0, 6, m)

    def f(t):
        s = float(W(t))
        u = (t - t0) / (t1 - t0)
        e = lerp((2.0, -9.6, .55), (2.5, -9.2, 2.1), ez("io", (t - h + .25) / .9)) + kick(t, h, .10, .13)
        z = 1.2 + 1.2 * np.sin(np.pi * np.clip((t - t0) / (h - t0), 0, 1)) * (t < h)
        c = cam(e, (0, -5.7, z if t < h else 1.15), 52, focus=4.2, ap=5, roll=-4 + 6 * u)
        p, R = deb.at(s)
        db = np.hstack([fx.inst(p, R, sz, np.stack([LAY(lay), LAY(lay), 0 * sz, np.minimum(1., sz * 2)], 1))]) if t >= h else ()
        g = [fx.ring(s, h, P + UP * .1, r=5.5, life=.6, col=(1.6, 2.6, 3.8)), fx.ring(s, h + .03, P + UP * .3, r=4., life=.5, col=(.8, 1.4, 2.6), w=.02), fx.sparks(s, h, P, n=220, kind="ice", d=(0, 0, .8), speed=(2, 12)), fx.flash(t, h, P + UP * .2, r=.8)]
        lt = [(P + UP * .7, 8., tuple(np.array((6, 9, 13)) * np.exp(-max(t - h, 0) / .12) * (t >= h)), .4)]
        sm = [fx.puffs(s, h, P, n=46, r=.4, speed=7., ring=True, al=.42, life=1.1, size=(.2, .8), col=(.22, .26, .32)), fx.puffs(s, h, P, n=20, r=.1, speed=1.5, up=2.4, al=.35, life=1.)]
        return shot(t, s, St, (-.45, .4, .65), c, A, glow=g, lights=lt, smoke=sm, debris=[db], fill=.9, side=.3, post=dict(white=.35 * np.exp(-max(t - h, 0) / .03) * (t >= h), zoom=.12 * np.exp(-max(t - h, 0) / .08) * (t >= h)))
    return f


DEB = {}


def LAY(i):
    """Номер блока для обломков → слой текстуры (заполняет рендер)."""
    return DEB["layer"][i] if "layer" in DEB else np.asarray(i, float) * 0


def f5():
    """Клинч со Жнецом: древко в древко, глаза в глаза; отбил и добил."""
    t0, t1 = bt(28), bt(30)
    h, h2 = bt(29), bt(29.45)
    P = np.array([0., -5.62, 1.26])
    d = C(0, -6.42, 180, "dex")
    r = C(0, -4.82, 0, "reap")
    clash(d, r, t0 - .02, P, (-.64, .30, .70), (.61, -.33, .72), .50, .40, ea=(0, 1, 0), eb=(0, -1, 0), e="io",
          ka=dict(cp=-4, dip=.14, sf=.6, sw=.36, hp=6, tw=1, twy=-.23), kb=dict(cp=-6, dip=.12, sf=.6, sw=.36, hp=8, tw=1, twy=-.40))
    d.k[0] = (t0 - .3, *d.k[0][1:])
    r.k[0] = (t0 - .3, *r.k[0][1:])
    for i, q in enumerate((.10, .22, .34)):                         # давят друг друга
        d.to(t0 + q, "io", y=d.k[0][1]["y"] + (-.05, .0, .05)[i], cr=(3, -3, 0)[i])
        r.to(t0 + q, "io", y=r.k[0][1]["y"] + (-.05, .0, .05)[i], cr=(-3, 3, 0)[i])
    r.to(h, "in", y=-4.55, cp=-6, hp=6)
    d.to(h, "in", y=-5.95, cp=18)
    r.st(h + .10, "high", "out", dir=(.55, -.45, .7), y=-4.45, cp=-14, tw=0, alp=40, alo=60)
    d.st(h + .09, "rwind", "io", y=-5.85, twy=-.23)
    d.at(h2, (.10, -4.80, 1.22), (-.62, .76, -.18), (-.7, -.6, 0), "in", l=.95, y=-5.95, cy=10, cp=16, dip=.14, tw=1)
    r.to(h2, "lin", y=-4.52)
    r.to(h2 + .08, "out", foot=0, cp=26, hp=26, y=-4.0, hop=.2, pitch=-14, lrp=34, llp=24, lrb=30, llb=36)
    r.to(t1 + .3, "lin", y=-2.6, hop=.35, pitch=-40)
    d.st(h2 + .13, "lcut", "out", y=-5.95)
    d.to(t1 + .3)
    A = [Act("dex", d.track(t0 - .3, t1 + .3)), Act("reap", r.track(t0 - .3, t1 + .3), lambda t: "mad" if t < h2 else "wide", eyes=lambda t: 1.8, aura=1.5, diss=lambda t: ez("lin", (t - h2 - .02) / .30))]
    St = set_(shc=(0, -5.6, 1), sh0=4., sky="pink", yaw=2.6)
    q = np.array([.05, -4.72, 1.22])

    def f(t):
        s = t
        u = (t - t0) / (h - t0)
        if t < h:
            e = lerp((2.30, -5.15, 1.30), (2.05, -6.0, 1.42), ez("io", u)) + .010 * noise(t, 2.2)
            c = cam(e, (0, -5.62, 1.44), 40, focus=2.1, ap=9, roll=3 * (1 - 2 * u))
        else:
            v = (t - h) / (t1 - h)
            e = lerp((2.5, -6.9, 1.05), (2.2, -7.2, 1.25), ez("out", v)) + kick(t, h2, .06)
            c = cam(e, (0, -5.0, 1.2), 44, focus=2.9, ap=7, roll=-3)
        g = [fx.sparks(t, t0 + q_, P, n=36, d=(.6, 0, .3), speed=(1, 6), life=.35, seed=i) for i, q_ in enumerate(np.arange(0, .46, .06))]
        g += [fx.sparks(t, h2, q, n=170, kind="violet", d=(0, .9, .4), speed=(1, 9), life=.7), fx.flash(t, h2, q, r=.5, col=(4, 2, 6)), fx.flash(t, t0, P, r=.25)]
        g += [pixels(t, h2 + .04, (0, -3.9, 1.1), "violet")]
        lt = [(P + (.5, 0, .1), 2.6, tuple(np.array((1.0, .62, .34)) * (.5 + .5 * np.sin(t * 61) ** 2) * (t < h)), .5), (q, 5., tuple(np.array((5, 2, 9)) * np.exp(-max(t - h2, 0) / .10) * (t >= h2)), .4)]
        return shot(t, s, St, (-.55, -.3, .6), c, A, glow=g, lights=lt, fill=1.05, side=.3)
    return f


def pixels(t, t0, p, kind, n=170, seed=2, v=1.0):
    """Распад злодея: квадратики-искры уходят вверх."""
    a = t - t0
    if a < 0 or a > .9:
        return np.zeros((0, 12))
    r = np.random.default_rng(seed)
    q = np.array(p, float) + r.uniform(-1, 1, (n, 3)) * (.35, .35, .85)
    w = r.normal(size=(n, 3)) * .5 + np.array([0, .5 * v, 1.1])
    q = q + w * a + .1 * np.sin(a * 5 + r.uniform(0, 6, (n, 3)))
    f = np.clip(1 - a / (.9 * r.uniform(.5, 1., n)), 0, 1)
    c = np.array(fx.SPK[kind][0]) * f[:, None] * .7
    return np.hstack([q, r.uniform(.008, .024, (n, 1)), np.zeros((n, 4)), c, np.zeros((n, 1))])


def axe_fly(p, spin, ax=(1, 0, 0), yaw=180.):
    """Матрица летящего топора: крутится вокруг своей середины."""
    M = np.eye(4)
    a = np.radians(yaw)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.]])
    R = Rz @ fx.rotv(np.array([ax], float), np.array([np.radians(spin)]))[0]
    M[:3, :3] = R
    M[:3, 3] = np.array(p) - R @ np.array([0, .52, 0])
    return M


def f6():
    """Бросок топора: Багровый отлетает, топор возвращается в руку."""
    t0, t1 = bt(30), bt(31)
    rel, hit, cat = t0 + .12, t0 + .25, t1 - .03
    d = C(.0, -7.0, 180, "dex").st(t0 - .3, "high", tw=0, alp=70, alo=20, alb=20, grip=(.36, -.10, 1.72), dir=(.1, -.75, .6), cy=-26, hy=20)
    d.to(t0 + .03)
    d.st(rel, "ready", "in", grip=(.22, .56, 1.42), dir=(0, .72, .68), cp=20, cy=20, hy=-16, sf=-.5, dip=.12, alp=-30, alb=30)
    d.to(rel + .10, "out", cp=26, arp=40, arb=20)
    d.st(cat, "point", "io", grip=(.34, .42, 1.66), dir=(0, .35, .93), cp=-2, cy=0, hy=0, hp=-10)
    d.to(t1 + .2)
    r = C(.05, -1.6, 0, "red").st(t0 - .3, "tback", run=1., rl=24)
    r.to(hit, "lin", y=-3.4)
    r.to(hit + .06, "out", y=-3.0, run=0., foot=0., hop=.3, pitch=-20, cp=34, hp=26, lrp=48, llp=30, lrb=30, llb=46, tw=0, alp=70, alo=50)
    r.to(t1 + .3, "lin", y=1.2, hop=.6, pitch=-60)
    A = [Act("red", r.track(t0 - .3, t1 + .3), lambda t: "mad" if t < hit else "wide", eyes=lambda t: 1.6, aura=1.4, diss=lambda t: ez("lin", (t - hit - .05) / .26))]
    Td = d.track(t0 - .3, t1 + .3)
    hold, free = Act("dex", Td), Act("dex", Td, weapon=None)
    W0 = move.solve(Td.at(rel))["W"][0]
    W1 = move.solve(Td.at(cat))["W"][0]
    p0, p2 = (W0 @ [0, .52, 0, 1.])[:3], (W1 @ [0, .52, 0, 1.])[:3]
    p1 = np.array([.05, -4.02, 1.25])
    St = set_(shc=(0, -5., 1), sh0=6., yaw=1.0)

    def axe(t):
        if t < hit:
            u = (t - rel) / (hit - rel)
            return axe_fly(lerp(p0, p1, u) + UP * .10 * np.sin(np.pi * u), 47 - 360 * u)
        u = (t - hit) / (cat - hit)
        return axe_fly(lerp(p1, p2, u) + UP * 1.5 * np.sin(np.pi * u), 47 + 1080 * u + 20 * u)

    def f(t):
        u = (t - t0) / (t1 - t0)
        fly = rel <= t < cat
        e = lerp((-3.3, -7.6, 1.05), (-3.0, -8.2, 1.0), ez("out", u)) + kick(t, hit, .05)
        c = cam(e, lerp((.0, -5.3, 1.35), (.05, -5.9, 1.55), ez("io", u)), 50, focus=3.6, ap=4, roll=-3 + 3 * u)
        q = p1 + (0, .22, 0)
        g = [fx.sparks(t, hit, q, n=170, kind="red", d=(0, .8, .5), speed=(1, 9), life=.6), fx.flash(t, hit, q, r=.5, col=(6, 2, 1.5)), pixels(t, hit + .06, (.05, -2.4, 1.3), "red", v=3.)]
        lt = [(q, 5., tuple(np.array((9, 3, 1.6)) * np.exp(-max(t - hit, 0) / .10) * (t >= hit)), .4)]
        fr = shot(t, t, St, (-.4, .5, .6), c, [free if fly else hold] + A, glow=g, lights=lt, fill=.95, side=-.5, post=dict(dir=(.4 * np.exp(-(t - t0) / .035), 0)))
        if fly:
            fr["weapons"].append(("axe", axe(t)))
        return fr
    return f


def f6b():
    """Проход: Тень и 1DEX1 бегут навстречу, один удар — и Тень рассыпается."""
    t0, t1 = bt(31), bt(33)
    h = bt(32)
    y0 = -4.2
    d = C(-.66, y0 - 3.1, 180, "dex").st(t0 - .3, "rwind", run=1., rl=26, tw=1, y=y0 - 4.6)
    d.to(h - .12, "lin", y=y0 - .95)
    d.st(h, "rcut", "in", y=y0 - .10, run=.5, grip=(.40, .40, 1.02), dir=(.80, .60, -.02), edge=(-.5, 1, 0), cy=-6)
    d.st(h + .10, "lcut", "lin", y=y0 + 1.2, run=0., dip=.30, sf=.7, sw=.42, skid=1., grip=(-.12, .46, .98), dir=(-.86, .5, -.05), edge=(-.5, -1, 0), cy=30, cp=20)
    d.to(h + .34, "out", y=y0 + 2.2, dip=.34)
    d.to(t1 + .3, "lin", y=y0 + 2.4)
    n = C(.86, y0 + 3.1, 0, "ten").st(t0 - .3, "rwind", run=1., rl=28, tw=1, y=y0 + 4.6)
    n.to(h - .12, "lin", y=y0 + 1.05)
    n.st(h, "high", "in", y=y0 + .30, run=.5, grip=(.40, .36, 1.40), dir=(.60, .55, .58), tw=0)
    n.st(h + .10, "rcut", "lin", y=y0 - 1.0, run=0., dip=.26, sf=.7, skid=1., tw=0, grip=(.46, .30, 1.0), dir=(.80, .50, -.30))
    n.to(h + .34, "out", y=y0 - 1.9, dip=.28)
    n.to(t1 + .3, "lin", y=y0 - 2.0, hp=20, cp=24)
    A = [Act("dex", d.track(t0 - .3, t1 + .3, phase=.1)), Act("ten", n.track(t0 - .3, t1 + .3, phase=.35), lambda t: "mad" if t < h + .3 else "wide", eyes=lambda t: 1.7, aura=1.6, diss=lambda t: ez("lin", (t - h - .26) / .5))]
    St = set_(shc=(0, y0, 1), sh0=6., yaw=1.6)
    W = Warp([(t0, 1.15), (h - .06, 1.15), (h - .02, .12), (h + .08, .12), (h + .14, 1.25), (h + .4, 1.), (t1, .6)], h)
    P = np.array([.18, y0 + .18, 1.14])

    def f(t):
        s = float(W(t))
        u = (t - t0) / (t1 - t0)
        e = lerp((3.6, y0 - .5, .72), (3.35, y0 + .35, .95), ez("io", u)) + kick(t, h, .05)
        c = cam(e, (0, y0 + .1 - .55 * ez("io", (t - h) / .3), 1.08), 52, focus=3.4, ap=5, roll=2 - 3 * u)
        iv = 1. if h - .02 <= t < h + .085 else 0.
        g = [fx.sparks(s, h + .01, P, n=160, kind="ice", d=(0, .8, .4)), pixels(t, h + .34, (.78, y0 - 1.95, .9), "white", n=220, v=-.6)]
        p = np.array([.2, y0, 1.1])
        if h - .02 <= t < h + .16:                                  # росчерк удара
            k = np.exp(-max(t - h, 0) / .05)
            g.append(np.array([[*p, .010, 0, 5.2, .35, 0, *(np.array((5, 7, 9)) * k), 0]]))
        sm = [fx.puffs(s, h + .1, (-.4, y0 + 1.4, 0), n=16, r=.1, speed=1.4, al=.35, life=.8), fx.puffs(s, h + .1, (.6, y0 - 1.2, 0), n=16, r=.1, speed=1.4, al=.35, life=.8)]
        return shot(t, s, St, (-.6, .2, .6), c, A, glow=g, smoke=sm, fill=1.0, side=.4, post=dict(inv=iv))
    return f


def f7():
    """Тишина: 1DEX1 поднимается, за спиной рассеивается дым, поднимает взгляд."""
    t0, t1 = bt(33), bt(34)
    d = C(-.4, -1.9, 180, "dex").st(t0 - .3, "side", dip=.20, cp=26, hp=20, sf=.4)
    d.to(t0 + .04)
    d.st(t0 + .26, "side", "io", dip=.04, cp=6, hp=10)
    d.to(t0 + .42, "out", hp=-26, cp=-6)
    d.to(t1 + .3)
    A = [Act("dex", d.track(t0 - .3, t1 + .3, idle=2.))]
    St = set_(shc=(-.4, -1.9, 1), sh0=4., sky="pink", yaw=2.2)

    def f(t):
        u = (t - t0) / (t1 - t0)
        e = lerp((-.05, -.05, 1.15), (-.20, .12, 1.02), ez("out", u))
        c = cam(e, lerp((-.40, -1.9, 1.38), (-.40, -1.9, 1.48), u), 42, focus=1.75, ap=14, roll=2)
        g = [pixels(t - .35, t0 - .5, (.3, -6.1, 1.0), "white", n=160, v=-.4)]
        k = ez("in", (t - t0 - .30) / .2)
        lt = [((-.5, .7, 3.4), 6., tuple(np.array((4.5, 1.1, .7)) * k), .3)]
        return shot(t, t, St, (-.5, .45, .6), c, A, glow=g, lights=lt, fill=1.1 * (1 - .4 * k), side=.6)
    return f


def e01p(p):
    return (p[0] - .25, p[1], p[2] + .75)


def leap():
    """Херобрин в прыжке: общий ключ для f7b и удара."""
    h = bt(35)
    c = C(0, 15.5, 0, "hero", gz=0.).st(h - 1.2, "high", grip=(.40, .0, 1.76), foot=0., hop=6.0, lrp=48, lrb=86, llp=10, llb=70, cp=-16, hp=20)
    c.to(h - .55, "lin", y=7.0, hop=8.2)
    c.to(h - .30, "lin", y=3.9, hop=6.4)
    c.to(h - .12, "lin", y=2.0, hop=3.0, cp=-20)
    c.st(h, "chop", "in", y=1.35, gz=-1., hop=0., foot=1., dip=.36, sw=.5, sf=.6, cp=40, grip=(.05, .52, .42), dir=(0, .93, -.30), edge=(0, -.3, -1), lrp=20, lrb=30, llp=20, llb=30)
    c.to(h + .22, "out", dip=.40)
    return c, h


def f7b():
    """Снизу вверх: Херобрин падает из сияния с занесённым мечом."""
    t0, t1 = bt(34), bt(35)
    c, h = leap()
    c.to(h + .5)
    H = Act("hero", c.track(h - 1.2, h + .5), "mad", eyes=lambda t: 3., aura=1.0)
    d = C(-.4, -1.9, 180, "dex").st(t0 - .3, "side", hp=-26, cp=-6)
    d.to(t0 + .10)
    d.st(t0 + .30, "ready", "io", hp=-24, dip=.14)
    d.to(t1 + .3)
    A = [Act("dex", d.track(t0 - .3, t1 + .3)), H]
    St = set_(shc=(0, 0, 2), sh0=7., yaw=.35, skyg=1.7)
    W = Warp([(t0, .42), (t1 - .16, .42), (t1 - .06, 1.4), (t1, 1.4)], h)

    def f(t):
        s = float(W(t))
        u = (t - t0) / (t1 - t0)
        p, _ = H.tr.pos(s)
        p = p[0]
        k = ez("in", (u - .62) / .38)
        e = lerp((-1.15, -4.0, .62), (-1.05, -4.1, .60), u) + .012 * noise(t, 1.2) * (1 + 3 * k)
        c = cam(e, lerp(lerp((-.35, 2.0, 4.1), (e01p(p)), ez("io", u / .6)), (.0, 1.4, 2.0), k) + np.array([0, 0, .5 * (1 - u)]), 50 - 14 * ez("io", u) + 14 * k, roll=-5 + 3 * u)
        lt = [(p + (0, 1.4, 1.6), 8., (5, 8, 11), .4), (p + (.5, -1.4, -.3), 4., (.9, 1.0, 1.3), .5)]
        return shot(t, s, St, (.3, .55, .55), c, [_Shift(A[0], t - s), A[1]], lights=lt, fill=.8, side=-.5, motes=1.6, post=dict(zoom=.10 * k))
    return f


class _Shift(Act):
    """Боец с собственным сдвигом времени."""

    def __init__(self, a, dt):
        self.__dict__.update(a.__dict__)
        self.tr = _ST(a.tr, dt)


class _ST:
    def __init__(self, tr, dt):
        self.t, self.dt = tr, dt

    def at(self, t):
        return self.t.at(np.asarray(t) + self.dt)

    def pos(self, t):
        return self.t.pos(np.asarray(t) + self.dt)


SLAM = dict(P=np.array([0., .45, -.90]))


def slam_debris():
    """Вырванные блоки: один расчёт на удар и на первый шот дуэли."""
    if "b" not in SLAM:
        r = np.random.default_rng(9)
        m = 150
        an = r.uniform(0, 6.283, m)
        R0 = 1.1 + 1.4 * r.random(m)
        sz = np.where(r.random(m) < .22, r.uniform(.5, .9, m), r.uniform(.10, .45, m))
        sp = r.uniform(1.6, 5.6, m) * (1.25 - .45 * sz)
        v = np.stack([np.cos(an) * sp, np.sin(an) * sp, r.uniform(3.6, 9.4, m) * (1.15 - .30 * sz)], 1)
        p = np.stack([np.cos(an) * R0, 1. + np.sin(an) * R0, r.uniform(-.2, .3, m)], 1)
        SLAM["b"] = fx.Bodies(p, v, sz, r.normal(size=m) * 3.4 / (.4 + sz), bt(35), 3.2, low=.5, avoid=[((0, 1.35, 0), .8), ((-.4, -1.9, 0), .55), ((-.4, -3.2, 0), .6), ((-.4, -4.4, 0), .6)])
        SLAM["s"], SLAM["k"] = sz, r.integers(0, 6, m)
    return SLAM["b"], SLAM["s"], SLAM["k"]


def slam_inst(s, ok=None):
    b, sz, k = slam_debris()
    p, R = b.at(s)
    a = fx.inst(p, R, sz, np.stack([LAY(k), LAY(k), 0 * sz, np.minimum(1., sz * 1.5)], 1))
    return a if ok is None else a[ok]


def clear(b, size, view, ts, rad=.75):
    """Какие обломки за весь шот ни разу не закрывают героя: view(t) → (камера, цель), ts — [(экран, мир)]."""
    ok = np.ones(len(size), bool)
    for t, s in ts:
        e, g = (np.asarray(q, float) for q in view(t))
        p, _ = b.at(s)
        d = g - e
        L = np.linalg.norm(d)
        x = np.clip(((p - e) @ d) / L ** 2, 0, 1)
        r = np.linalg.norm(p - (e + x[:, None] * d), axis=1)
        ok &= (r > size * .87 + .25 + (rad - .25) * x) | (x >= .97)
        ok &= np.linalg.norm(p - e, axis=1) > size * .87 + 1.0
    return ok


def s1():
    """Удар: пол вздыбился, блоки летят, 1DEX1 отскакивает."""
    t0, t1 = bt(35), bt(36)
    c, h = leap()
    c.to(h + .9, dip=.38)
    H = Act("hero", c.track(h - 1.2, h + 1.), "mad", eyes=lambda t: 2.2)
    d = C(-.4, -1.9, 180, "dex").st(h - .3, "guard", hp=-24, dip=.14)
    d.to(h, "in", dip=.30, cp=20)
    d.to(h + .10, "up", foot=0., hop=.75, y=-2.9, cp=26, hp=-14, lrp=60, lrb=80, llp=40, llb=70)
    d.to(h + .30, "lin", hop=.85, y=-3.7)
    d.to(h + .62, "dn", hop=0., y=-4.6, foot=1., dip=.30, sf=.6, sw=.5)
    d.to(h + 1.)
    A = [Act("dex", d.track(h - .3, h + 1.)), H]
    St = set_(name="crater", shc=(0, 0, 1), sh0=7., yaw=.35)
    W = Warp([(t0, 1.), (t0 + .05, 1.), (t0 + .12, .55), (t1, .40)], h)
    P = SLAM["P"]

    def f(t):
        s = float(W(t))
        u = (t - t0) / (t1 - t0)
        e = lerp((2.6, -5.6, .55), (2.9, -6.2, .85), ez("out", u)) + kick(t, h, .16, .16)
        c = cam(e, (-.1, -.2, 1.45 + .35 * u), 54, roll=4 - 3 * u, focus=6., ap=0)
        g = [fx.ring(s, h, P + UP * .15, r=9., life=.8, col=(3.2, 1.1, .8), w=.05), fx.ring(s, h + .04, P + UP * .5, r=6., life=.6, col=(2., 2.4, 3.2), w=.03), fx.sparks(s, h, P, n=320, kind="red", d=(0, 0, .8), speed=(2, 15), life=.9), fx.flash(t, h, P + UP * .3, r=1.4, col=(8, 4, 3), life=.16)]
        for i in range(5):                                          # трещины-молнии по полу
            a = i * 1.257 + .4
            g.append(fx.bolt(P, P + np.array([np.cos(a), np.sin(a), .02]) * 3.4 * min(1, (t - h) / .06), t, amp=.12, w=.010, col=np.array((7, 1.5, 1.)) * np.exp(-(t - h) / .16), n=12, seed=i))
        lt = [(P + UP * 1.1, 13., tuple(np.array((26, 9, 5)) * np.exp(-(t - h) / .14)), .4), (P + UP * .5, 5., (3., .7, .4), .3)]
        sm = [fx.puffs(s, h, P, n=60, r=.8, speed=9., ring=True, al=.5, life=1.4, size=(.3, 1.3), col=(.24, .24, .30)), fx.puffs(s, h, P, n=34, r=.3, speed=2.2, up=4.5, al=.42, life=1.5, size=(.3, 1.1), col=(.24, .20, .22))]
        return shot(t, s, St, (.3, .5, .62), c, A, glow=g, lights=lt, smoke=sm, debris=[slam_inst(s)], fill=.8, side=-.3, post=dict(white=.8 * np.exp(-(t - h) / .04), zoom=.20 * np.exp(-(t - h) / .07)))
    return f


SHOTS = [("r1", bt(12), bt(15), r1), ("r2", bt(15), bt(17), r2), ("r3", bt(17), bt(20), r3), ("f1", bt(20), bt(22), f1), ("f2", bt(22), bt(24), f2), ("f3", bt(24), bt(26), f3), ("f4", bt(26), bt(28), f4),
         ("f5", bt(28), bt(30), f5), ("f6", bt(30), bt(31), f6), ("f6b", bt(31), bt(33), f6b), ("f7", bt(33), bt(34), f7), ("f7b", bt(34), bt(35), f7b), ("s1", bt(35), bt(36), s1)]
