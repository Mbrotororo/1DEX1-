"""Сцена 3: один на один с Херобрином и финал (36–56 бит)."""
from common import *                                                # noqa: F401,F403
import ruinscene as R1
from ruinscene import UP, set_, slam_inst, slam_debris, clear, LAY

H0 = bt(35)
CR = set_(name="crater")


def wv(yaw, v):
    """(вправо, вперёд, вверх) бойца → мир."""
    a = np.radians(yaw)
    x, y = -v[0], -v[1]
    return np.array([np.cos(a) * x - np.sin(a) * y, np.sin(a) * x + np.cos(a) * y, v[2]])


#         замах, клинок атакующего, клинок защиты, точка (вправо от атакующего, доля пути, высота), от кулака до касания
KIND = dict(over=("high", (-.06, .90, .28), (-.78, .34, .52), (.0, .52, 1.60), .86, .36),
            right=("rwind", (.10, .97, .10), (.12, .26, .95), (.32, .50, 1.22), .84, .52),
            left=("lwind", (-.10, .97, .08), (-.16, .26, .95), (-.32, .50, 1.22), .84, .52),
            low=("low", (.05, .93, -.30), (-.42, .40, -.80), (.10, .52, .92), .80, .50))


def exch(a, d, t, kind, hits, *, wind=.17, dist=1.62, step=0., rec=.05, ka=None, kd=None):
    """Удар a → блок d в момент t. Бойцы стоят лицом друг к другу на расстоянии dist."""
    w, da, dd, (r, k, h), la, ld = KIND[kind]
    two = 0. if kind == "over" else 1.                              # сверху бьёт одной рукой: вторая не закрывает лицо
    ya, yd = a.d["yaw"], d.d["yaw"]
    f, rt = wv(ya, (0, 1, 0)), wv(ya, (1, 0, 0))
    pa, pd = np.array([a.d["x"], a.d["y"], 0]), np.array([d.d["x"], d.d["y"], 0])
    m = (pa + pd) / 2 + f * step
    pa, pd = m - f * dist / 2, m + f * dist / 2
    a.st(t - wind * .55, w, "io", x=(a.d["x"] + pa[0]) / 2, y=(a.d["y"] + pa[1]) / 2, tw=two)
    d.st(t - wind * .5, "guard", "io", x=(d.d["x"] + pd[0]) / 2, y=(d.d["y"] + pd[1]) / 2)
    P = pa + f * dist * k + rt * r + UP * h
    cy = dict(over=0, right=14, left=-16, low=6)[kind]
    clash(a, d, t, P, wv(ya, da), wv(yd, dd), la, ld,
          ka=dict(dict(x=pa[0], y=pa[1], cp=18, cy=cy, hy=-cy, hp=-10, dip=.14, sf=.55, sw=.36, tw=two, twy=-.23), **(ka or {})),
          kb=dict(dict(x=pd[0], y=pd[1], cp=4, cy=0, hy=0, hp=-4, dip=.12, sf=.50, sw=.36, tw=1, twy=.50 if kind == "over" else -.23), **(kd or {})))
    a.to(t + rec, "out", dip=a.d["dip"] + .02)
    b = wv(ya, (0, .07, 0))
    d.to(t + rec, "out", x=d.d["x"] + b[0], y=d.d["y"] + b[1], dip=d.d["dip"] + .03)
    hits.append((t, P))
    return P


def hitfx(hits, t, W=float, *, n=120, kind="fire", k=1.0):
    """Искры, вспышка и свет от всех ударов: t — экранное, W — часы мира."""
    g, l = [], []
    s = float(W(t))
    for i, (h, P) in enumerate(hits):
        g += [fx.sparks(s, h, P, n=n, seed=i, d=(0, 0, .5), kind=kind), fx.flash(s, h, P, r=.30 * k)]
        a = s - h
        if 0 <= a < .5:
            l.append((P, 4.6, tuple(np.array((7, 4.2, 2.1)) * k * np.exp(-a / .06)), .4))
    return g, l


def shake(hits, t, W, a=.035):
    return sum(kick(float(W(t)), h, a) for h, _ in hits)


# ---------------------------------------------------------------------- сквозь обломки
def d1():
    """Летящий блок — пополам."""
    t0, t1 = bt(36), bt(37.25)
    W = Warp([(t0, .40), (t0 + .25, .75), (bt(37) - .04, .75), (bt(37) + .02, .22), (bt(37.25), .35)], t0, H0 + .33)
    c = float(W(bt(37)))
    s0 = float(W(t0))
    P = np.array([.05, -5.02, 1.42])
    d = C(-.4, -4.75, 180, "dex").st(s0 - .3, "low", dip=.24, y=-4.7)
    d.to(s0 + .05, y=-5.6)
    d.st(c - .12, "rwind", "io", x=-.1, y=-5.9, tw=1)
    d.at(c, P + (.0, -.18, .0), (-.35, .92, .05), (-1, 0, 0), "in", l=.95, x=-.1, y=-5.95, cy=6, cp=14, dip=.14, sf=.6, tw=1)
    d.st(c + .11, "lcut", "lin", y=-5.85)
    d.st(c + .5, "guard", "io")
    A = [Act("dex", d.track(s0 - .3, c + .6))]
    r = np.random.default_rng(5)
    m = 40
    v0 = np.array([-.2, -5.2, .6])
    sz = np.r_[.42, .42, .36, r.uniform(.07, .22, m - 3)]
    p0 = P + np.r_[[(-.28, .05, .1), (.28, .05, -.1), (0, .1, .3)], r.uniform(-.35, .35, (m - 3, 3))]
    v = np.r_[[(-2.8, -.2, 1.2), (3.0, -.3, .8), (.4, 1.4, 2.6)], np.stack([r.normal(size=m - 3) * 2.4, r.normal(size=m - 3) * 1.4 + .6, r.uniform(.2, 3.4, m - 3)], 1)]
    B2 = fx.Bodies(p0, v, sz, r.normal(size=m) * 6, c, 1.2, low=.5, avoid=[((-.1, -5.9, 0), .5)])
    St = dict(CR, shc=(0, -5, 1), sh0=7., yaw=-2.2, sky="pink")
    k = np.zeros(m) + 4

    def view(t):
        u = (t - t0) / (t1 - t0)
        return lerp((2.3, -3.3, .9), (1.75, -3.35, 1.15), ez("io", u)), lerp((-.2, -5.4, 1.35), (-.05, -5.7, 1.38), u)
    b, z, _ = slam_debris()
    ts = [(q, float(W(q))) for q in np.linspace(t0, t1, 16)]
    ok, ok2 = clear(b, z, view, ts, 1.0), clear(B2, sz, view, [q for q in ts if q[1] > c], .1)

    def f(t):
        s = float(W(t))
        u = (t - t0) / (t1 - t0)
        e, g = view(t)
        ca = cam(e + kick(t, bt(37), .05), g, 46, focus=2.9, ap=6, roll=-4 + 5 * u)
        db = [slam_inst(s, ok)]
        if s < c:
            q = P + (0, .32, 0) + v0 * (s - c) + UP * (-.5 * 9.81 * (s - c) ** 2)
            db.append(fx.inst(q[None], fx.rotv(np.array([[.5, .6, .62]]), np.array([(s - c) * 5])), np.array([.86]), np.array([[LAY(np.array([4]))[0], LAY(np.array([4]))[0], 0, 1.]])))
        else:
            p, Q = B2.at(s)
            db.append(fx.inst(p, Q, sz, np.stack([LAY(k.astype(int)), LAY(k.astype(int)), 0 * sz, np.minimum(1, sz * 1.6)], 1))[ok2])
        g, l = hitfx([(c, P)], t, W, n=90, kind="ice")
        sm = [fx.puffs(s, c, P, n=26, r=.1, speed=2.2, up=.6, al=.45, life=.7, size=(.15, .6)), fx.puffs(s, H0, (0, 1, 0), n=60, r=2.4, speed=3.5, ring=True, al=.4, life=1.6, size=(.5, 1.4))]
        return shot(t, s, St, (-.5, .4, .62), ca, A, debris=db, glow=g, lights=l + [((0, 1, 1.5), 9., (3.2, 1., .6), .3)], smoke=sm, fill=1.0, side=.5)
    return f


def d1b():
    """Из пыли выпрыгивает Херобрин."""
    t0, t1 = bt(37.25), bt(38)
    h = C(0, 1.35, 0, "hero", gz=-1.).st(t0 - .3, "low", dip=.24, cp=30, hp=-20, tw=0)
    h.to(t0 + .05, dip=.32, cp=36, hp=-26)
    h.st(t0 + .20, "rwind", "up", tw=0, alp=40, alo=40, alb=40, gz=0., foot=0., hop=.95, y=-1.0, lrp=70, lrb=95, llp=-10, llb=50, cp=10, hp=-6)
    h.to(t0 + .30, "lin", hop=1.02, y=-2.2)
    h.to(t1 + .02, "dn", hop=.45, y=-3.4, lrp=50)
    h.to(t1 + .3, hop=.1)
    A = [Act("hero", h.track(t0 - .3, t1 + .3), "mad", eyes=lambda t: 2.4, aura=1.5)]
    St = dict(CR, shc=(0, -1, 1), sh0=7., yaw=.35)
    W = Warp([(t0, .5), (t1, .5)], t0, H0 + .95)

    def f(t):
        u = (t - t0) / (t1 - t0)
        e = lerp((-.55, -5.9, .70), (-.35, -5.6, 1.0), ez("io", u)) + .015 * noise(t, 2.)
        c = cam(e, lerp((0, 1.0, .9), (0, -2.5, 1.75), ez("io", u * 1.2)), 48, focus=np.linalg.norm(e - A[0].tr.pos(t)[0][0] - (0, 0, 1.4)), ap=7, roll=5 - 6 * u)
        s = float(W(t))
        sm = [fx.puffs(s, H0, (0, 1, -.6), n=70, r=1.4, speed=1.6, up=1.6, al=.5, life=2.2, size=(.5, 1.5), col=(.26, .20, .22)), fx.puffs(t, t0 + .06, (0, 1, -.5), n=20, r=.2, speed=3., al=.4, life=.6)]
        return shot(t, t, St, (.3, .5, .62), c, A, debris=[slam_inst(s)], lights=[((0, 1.6, .4), 8., (6., 1.6, .8), .3), ((0, 3, 4), 9., (3, 4.4, 6), .3)], smoke=sm, fill=1.0, side=-.6, post=dict(dir=(.5 * np.exp(-(t - t0) / .035), 0)))
    return f


# ----------------------------------------------------------------------- обмен
def d2():
    """Три удара подряд по битам."""
    t0, t1 = bt(38), bt(40)
    H = []
    d = C(0, -6.5, 180, "dex").st(t0 - .4, "guard")
    h = C(0, -4.4, 0, "hero").st(t0 - .4, "rwind", y=-3.6)
    h.to(t0, y=-4.4)
    exch(h, d, bt(38.5), "over", H, step=-.05)
    exch(h, d, bt(39), "right", H, step=-.15)
    exch(d, h, bt(39.5), "left", H, step=.15)
    h.st(t1 - .06, "high", "io")
    d.st(t1 - .06, "guard", "io")
    h.to(t1 + .3)
    d.to(t1 + .3)
    A = [Act("dex", d.track(t0 - .4, t1 + .3)), Act("hero", h.track(t0 - .4, t1 + .3), "mad", eyes=lambda t: 1.6)]
    St = dict(CR, shc=(0, -5.7, 1), sh0=6., yaw=1.7)

    def f(t):
        u = (t - t0) / (t1 - t0)
        a = np.radians(-18 + 62 * ez("io", u))
        m = np.array([0, -5.65, 1.25])
        e = m + np.array([np.cos(a) * 3.1, -np.sin(a) * 3.1, -.35 + .35 * u]) + shake(H, t, float)
        c = cam(e, m, 45, focus=3.0, ap=6, roll=4 - 8 * u)
        g, l = hitfx(H, t)
        return shot(t, t, St, (-.6, .2, .62), c, A, glow=g, lights=l, fill=1.05, side=.5)
    return f


_L = {}


def lock1():
    """Клинч: общая расстановка для трёх планов."""
    if "a" not in _L:
        t0, t1 = bt(40), bt(42)
        P = np.array([0., -5.65, 1.27])
        d, h = C(0, -6.50, 180, "dex"), C(0, -4.80, 0, "hero")
        clash(d, h, t0, P, (-.555, .45, .70), (.528, -.45, .72), .62, .60, e="io", ka=dict(cp=2, dip=.14, sf=.6, sw=.36, hp=0, tw=1), kb=dict(cp=2, dip=.10, sf=.6, sw=.36, hp=4, tw=1))
        d.k[0], h.k[0] = (t0 - .4, *d.k[0][1:]), (t0 - .4, *h.k[0][1:])
        yd, yh = d.d["y"], h.d["y"]
        r = np.random.default_rng(4)
        for q in np.arange(.08, t1 - t0 + .3, .09):                 # дрожь напряжения
            o = r.normal() * .022 - .05 * ez("io", q / 1.0)
            cr = r.normal() * 1.4
            d.to(t0 + q, "io", y=yd + o, cr=cr, cp=2 + r.normal(), hr=r.normal() * 1.5)
            h.to(t0 + q, "io", y=yh + o, cr=-cr, cp=2 + r.normal(), hr=r.normal() * 1.5)
        T = (d.track(t0 - .4, t1 + .3, idle=.4), h.track(t0 - .4, t1 + .3, idle=.4))
        _L["a"] = (P, T)
    return _L["a"]


def grind(t, t0, t1, P, kind="fire"):
    """Искры, пока клинки скребут друг о друга."""
    g = [fx.sparks(t, q, P + UP * .02, n=26, d=(np.sin(i * 2.4), 0, .5), speed=(1, 7), life=.38, seed=i, kind=kind) for i, q in enumerate(np.arange(t0, t1, .045))]
    k = .5 + .5 * np.sin(t * 71) * np.sin(t * 43)
    return g, [(P + (.35, 0, .12), 2.6, tuple(np.array((1.2, .74, .40)) * (.35 + .65 * k)), .5), (P + (-.35, 0, .12), 2.6, tuple(np.array((1.2, .74, .40)) * (.35 + .65 * k)), .5)]


def d3(which):
    def make():
        P, (Td, Th) = lock1()
        t0, t1 = dict(a=(bt(40), bt(40.75)), b=(bt(40.75), bt(41.4)), c=(bt(41.4), bt(42)))[which]
        A = [Act("dex", Td, trail=0), Act("hero", Th, "mad", eyes=lambda t: 1.7 + .5 * np.sin(t * 50), trail=0)]
        St = dict(CR, shc=(0, -5.65, 1.2), sh0=4., yaw=1.7 if which == "a" else .35 if which == "b" else 2.4, sky="green" if which != "c" else "pink")
        L = (-.6, .2, .62) if which == "a" else (.35, .5, .6) if which == "b" else (-.45, -.5, .6)

        def f(t):
            u = (t - t0) / (t1 - t0)
            j = .012 * noise(t, 2.4)
            if which == "a":
                c = cam(lerp((2.55, -5.9, 1.35), (2.15, -5.7, 1.42), ez("out", u)) + j + kick(t, t0, .06), P + (0, 0, .12), 42, focus=2.2, ap=8, roll=5 - 3 * u)
            elif which == "b":
                q = Th.pos(t)[0][0] + (0, 0, 1.50)
                c = cam(q + lerp((-.86, -.98, .02), (-.76, -.86, .04), u) + j, q + (.02, -.10, .06), 36, focus=1.15, ap=11, roll=-4 + 2 * u)
            else:
                q = Td.pos(t)[0][0] + (0, 0, 1.48)
                c = cam(q + lerp((.74, 1.12, -.10), (.62, 1.0, -.08), u) + j, q + (-.02, .10, -.03), 36, focus=1.15, ap=11, roll=4 - 2 * u)
            g, l = grind(t, bt(40), bt(42), P)
            if which != "a":
                l = [(p, r, tuple(.22 * np.array(q)), z) for p, r, q, z in l]
            if which == "c":
                g = g[::3]
            if which == "a":
                g.append(fx.flash(t, bt(40), P, r=.4))
            return shot(t, t, St, L, c, A, glow=g, lights=l, fill=1.1 if which == "a" else .75, side=.5 if which != "b" else -.5, post=dict(expo=dict(a=1., b=.55, c=.75)[which]))
        return f
    return make


def d4():
    """Отброшен назад, юз; меч идёт понизу — сальто через Херобрина."""
    t0, t1 = bt(42), bt(44)
    j = bt(43)
    d = C(0, -6.45, 180, "dex").st(t0 - .3, "block")
    d.to(t0 + .02)
    d.st(t0 + .07, "ready", "out", y=-7.2, skid=1., dip=.22, sf=.8, sw=.42, cp=18, dg=(.12, .06, .06))
    d.st(t0 + .18, "low", "out", y=-7.9, dg=(.06, 0, .02), skid=1., dip=.26, sf=.8, sw=.42, cp=24, hp=-20)
    d.to(t0 + .30, "out", y=-8.35)
    d.to(j - .10, "io", dip=.32, cp=30, y=-8.35)
    d.st(j + .06, "low", "up", tw=0, skid=0., foot=0., y=-7.6, hop=1.40, dg=(.06, 0, .02), pitch=30, cp=34, lrp=70, llp=78, lrb=100, llb=104, dip=.02, alp=60, alb=60)
    d.to(j + .20, "lin", y=-6.3, hop=2.32, pitch=130, cp=44)
    d.to(j + .33, "lin", y=-5.3, hop=2.15, pitch=235)
    d.to(j + .46, "lin", y=-4.3, hop=.95, pitch=325, cp=20, lrb=60, llb=60, lrp=40, llp=40)
    d.to(j + .56, "dn", y=-3.75, hop=0., foot=1., pitch=360, dip=.30, sw=.5, sf=.4, cp=26)
    d.to(j + .9, "out", dip=.22)
    h = C(0, -4.9, 0, "hero").st(t0 - .3, "lcut")
    h.st(t0 + .14, "rwind", "io", y=-5.0)
    h.to(j - .20, "io", y=-5.5, run=.8)
    h.to(j - .02, "lin", y=-6.6, run=.3)
    h.st(j + .10, "rcut", "in", run=0., y=-6.75, grip=(.30, .46, .98), dir=(.45, .88, -.02), dip=.22, cp=24)
    h.st(j + .20, "lcut", "lin", y=-6.8, dip=.24, cp=24)
    h.to(j + .5, "out", hy=-10)
    h.to(j + .9)
    A = [Act("dex", d.track(t0 - .3, t1 + .5)), Act("hero", h.track(t0 - .3, t1 + .5), lambda t: "mad" if t < bt(43.4) else "wide", eyes=lambda t: 1.6)]
    St = dict(CR, shc=(0, -6.2, 1), sh0=7., yaw=-1.6)
    W = Warp([(t0, 1.1), (j - .02, 1.1), (j + .08, .50), (j + .30, .42), (j + .42, 1.3), (t1, 1.3)], j)

    def f(t):
        s = float(W(t))
        u = (t - t0) / (t1 - t0)
        v = ez("io", (t - j + .1) / .7)
        e = lerp((-3.7, -8.1, .55), (-3.6, -5.6, .75), v) + .01 * noise(t, 1.5)
        m = lerp((0, -6.5, 1.0), (0, -5.8, 1.35), v)
        c = cam(e, m, 54, focus=3.6, ap=4, roll=-5 + 8 * v)
        p, _ = A[0].tr.pos(s)
        g, sm = [], []
        if s < t0 + .45:
            for i, q in enumerate(np.arange(t0 + .02, t0 + .3, .025)):
                w = A[0].tr.pos(q)[0][0]
                g.append(fx.sparks(s, q, w + (.35, .3, .03), n=14, d=(0, .8, .5), speed=(1, 5), life=.35, seed=i))
                sm.append(fx.puffs(s, q, w, n=3, r=.1, speed=.8, al=.35, life=.7, seed=i))
        sm.append(fx.puffs(s, j + .56, (0, -3.75, 0), n=18, r=.2, speed=2., ring=True, al=.35, life=.6))
        return shot(t, s, St, (.6, .1, .62), c, A, glow=g, smoke=sm, fill=1.0, side=-.4)
    return f


def d5():
    """Быстрый обмен, камера облетает кругом."""
    t0, t1 = bt(44), bt(46)
    H = []
    d = C(0, -3.9, 0, "dex").st(t0 - .3, "guard")
    h = C(0, -5.9, 180, "hero").st(t0 - .3, "guard", yaw=150)
    h.to(t0 + .06, yaw=180)
    exch(d, h, bt(44.5), "over", H, step=.05)
    exch(h, d, bt(45), "left", H, step=-.10)
    exch(d, h, bt(45.5), "right", H, step=.15)
    h.st(t1 - .05, "rwind", "io")
    d.st(t1 - .05, "guard", "io")
    h.to(t1 + .3)
    d.to(t1 + .3)
    A = [Act("dex", d.track(t0 - .3, t1 + .3)), Act("hero", h.track(t0 - .3, t1 + .3), "mad", eyes=lambda t: 1.6)]
    St = dict(CR, shc=(0, -4.9, 1), sh0=6., yaw=.8, sky="teal")

    def f(t):
        u = (t - t0) / (t1 - t0)
        a = np.radians(222 - 84 * ez("io", u))
        m = np.array([0, -4.95, 1.25])
        e = m + np.array([np.cos(a) * 3.0, np.sin(a) * 3.0 * (1 if np.sin(a) < 0 else .9), .05 + .45 * np.sin(np.pi * u)]) + shake(H, t, float)
        c = cam(e, m, 46, focus=2.9, ap=6, roll=-6 + 10 * u)
        g, l = hitfx(H, t)
        return shot(t, t, St, (.3, .3, .8), c, A, glow=g, lights=l, fill=1.1, side=.5)
    return f


def d6():
    """Меч раскалывает пол, 1DEX1 уходит вбок и бьёт в ответ."""
    t0, t1 = bt(46), bt(48)
    k, H = bt(46.75), []
    h = C(0, -6.4, 0, "hero").st(t0 - .3, "guard", y=-5.2)
    h.st(k - .16, "high", "io", y=-5.6)
    h.st(k, "chop", "in", y=-6.0, dip=.30, cp=38, grip=(.05, .52, .40), dir=(0, .93, -.30), edge=(0, -.3, -1))
    h.to(k + .14, "out", dip=.34)
    d = C(0, -7.9, 180, "dex").st(t0 - .3, "guard")
    d.to(k - .16)
    d.to(k - .01, "io", x=-1.05, y=-7.5, dip=.24, yaw=215, cr=10)
    d.st(k + .12, "rwind", "io", x=-1.15, y=-7.3, yaw=225, tw=1, cr=0)
    f_ = wv(225, (0, 1, 0))
    P = np.array([-.52, -6.62, 1.36])
    q = bt(47.5)
    h.st(q - .10, "guard", "io", yaw=38, y=-6.0, x=.05, dip=.12, cp=6)
    clash(d, h, q, P, wv(225, (-.20, .96, .10)), wv(45, (.10, .24, .96)), .84, .50, ka=dict(cp=18, cy=12, hy=-12, dip=.14, tw=1, x=-1.12, y=-7.22), kb=dict(cp=2, dip=.12, cy=0, hy=0, tw=1))
    H.append((q, P))
    d.to(q + .05, "out", dip=.16)
    h.to(q + .06, "out", y=h.d["y"] + .08, x=h.d["x"] + .06)
    d.st(t1 + .05, "guard", "io")
    h.st(t1 + .05, "rwind", "io")
    d.to(t1 + .3)
    h.to(t1 + .3)
    A = [Act("dex", d.track(t0 - .3, t1 + .3)), Act("hero", h.track(t0 - .3, t1 + .3), "mad", eyes=lambda t: 1.7)]
    G = np.array([0, -7.30, .03])
    r = np.random.default_rng(8)
    m = 60
    y = r.uniform(-1.5, .5, m)
    sz = r.uniform(.07, .30, m)
    deb = fx.Bodies(G + np.stack([r.normal(size=m) * .15, y, 0 * y + .1], 1), np.stack([r.choice([-1, 1], m) * r.uniform(.5, 2.6, m), r.normal(size=m) * .7, r.uniform(1.2, 4.0, m)], 1), sz, r.normal(size=m) * 6, k, 1.6, low=.5,
                    avoid=[((-1.05, -7.5, 0), .5), ((0, -6., 0), .5)])
    lay = r.integers(0, 6, m)
    St = dict(CR, shc=(0, -6.6, 1), sh0=6., yaw=1.7)
    W = Warp([(t0, 1.), (k, 1.05), (k + .06, .35), (k + .2, .35), (k + .28, 1.35), (q, 1.), (t1, 1.)], k)
    kk = float(W(k))

    def view(t):
        u = (t - t0) / (t1 - t0)
        return lerp((2.2, -9.6, .60), (.9, -9.9, 1.35), ez("io", u)), lerp((-.1, -6.6, 1.05), (-.45, -6.6, 1.25), u)
    ok = clear(deb, sz, view, [(q, float(W(q))) for q in np.linspace(k, t1, 14)], .9)

    def f(t):
        s = float(W(t))
        u = (t - t0) / (t1 - t0)
        e = lerp((2.2, -9.6, .60), (.9, -9.9, 1.35), ez("io", u)) + kick(s, kk, .08, .12) + shake(H, t, W)
        c = cam(e, lerp((-.1, -6.6, 1.05), (-.45, -6.6, 1.25), u), 47, focus=3.4, ap=5, roll=-4 + 6 * u)
        g, l = hitfx(H, t, W)
        g += [fx.sparks(s, k, G, n=170, kind="red", d=(0, 0, .8), speed=(2, 10)), fx.ring(s, k, G + UP * .06, r=2.6, life=.35, col=(2.6, .9, .6), w=.02), fx.flash(s, k, G + UP * .1, r=.6, col=(6, 3, 2))]
        l.append((G + UP * .5, 6., tuple(np.array((5, 1.9, 1.1)) * np.exp(-max(s - k, 0) / .10) * (s >= k)), .4))
        p, Q = deb.at(s)
        db = fx.inst(p, Q, sz, np.stack([LAY(lay), LAY(lay), 0 * sz, np.minimum(1, sz * 1.8)], 1))[ok] if s >= k else ()
        return shot(t, s, St, (-.5, .3, .62), c, A, glow=g, lights=l, debris=[db], smoke=[fx.puffs(s, k, G, n=34, r=.2, speed=2.6, up=1.2, al=.42, life=.9)], fill=1.05, side=.4)
    return f


def lock2():
    if "b" not in _L:
        t0, t1 = bt(48), bt(51)
        P = np.array([0., -6.60, 1.27])
        d, h = C(0, -7.45, 180, "dex"), C(0, -5.75, 0, "hero")
        clash(d, h, t0, P, (-.555, .45, .70), (.528, -.45, .72), .62, .60, e="io", ka=dict(cp=2, dip=.18, sf=.7, sw=.40, hp=0, tw=1), kb=dict(cp=2, dip=.14, sf=.7, sw=.40, hp=4, tw=1))
        a, b = d.k[0], h.k[0]
        d.k.insert(0, (t0 - .5, dict(a[1], y=a[1]["y"] - .5), "io"))
        h.k.insert(0, (t0 - .5, dict(b[1], y=b[1]["y"] + .5), "io"))
        yd, yh = d.d["y"], h.d["y"]
        r = np.random.default_rng(6)
        for q in np.arange(.07, t1 - t0 - .04, .075):
            k = 1 + 1.6 * ez("in", q / (t1 - t0))
            o = r.normal() * .016 * k
            cr = r.normal() * 1.2 * k
            d.to(t0 + q, "io", y=yd + o, cr=cr, cp=2 + 1.2 * k * r.normal(), hr=r.normal() * 1.5, dip=.18 + .04 * k * .5)
            h.to(t0 + q, "io", y=yh + o, cr=-cr, cp=2 + 1.2 * k * r.normal(), hr=r.normal() * 1.5, dip=.14 + .04 * k * .5)
        for c, s, x in ((d, -1, 0), (h, 1, 0)):                     # взрыв: обоих отбрасывает
            y = c.d["y"]
            c.to(t1, "io", cr=0, hr=0)
            c.st(t1 + .10, "block", "out", tw=0, foot=0., y=y + s * 1.0, hop=.55, pitch=-26, cp=22, hp=16, lrp=58, llp=36, lrb=40, llb=62, alp=70, alo=62, alb=24)
            c.to(t1 + .34, "lin", y=y + s * 2.5, hop=.85, pitch=-44)
            c.to(t1 + .62, "lin", y=y + s * 4.0, hop=.55, pitch=-40)
            c.to(t1 + 1.1, "lin", y=y + s * 6.2, hop=.0, pitch=-20)
        _L["b"] = (P, (d.track(t0 - .5, t1 + 1.1, idle=.4), h.track(t0 - .5, t1 + 1.1, idle=.4)))
    return _L["b"]


def bolts(t, P, k, n=7):
    """Молнии вокруг скрещённых клинков."""
    g = []
    r = np.random.default_rng(int(t * 30))
    for i in range(n):
        a = r.uniform(0, 6.283)
        e = P + np.array([np.cos(a) * r.uniform(.3, 1.5), np.sin(a) * r.uniform(.2, .8), r.uniform(-1.2, .9)]) * k
        e[2] = max(e[2], .03)
        g.append(fx.bolt(P, e, t, amp=.07 * k, w=.0055, col=(6, 1.3, .9) if i % 2 else (1.4, 4.2, 6.5), n=9, seed=i, hz=30))
    return g


def d7(which):
    def make():
        P, (Td, Th) = lock2()
        B_ = [bt(48), bt(49), bt(49.5), bt(50), bt(51)]
        i = "abcd".index(which)
        t0, t1 = B_[i], B_[i + 1]
        A = [Act("dex", Td, trail=0), Act("hero", Th, "slit" if which == "b" else "mad", eyes=lambda t: 1.8 + .7 * np.sin(t * 60), trail=0)]
        St = dict(CR, shc=(0, -6.6, 1.2), sh0=4. if which != "d" else 7., yaw=[-1.6, .35, 2.4, 1.7][i], sky="pink" if which == "c" else "green")
        L = [(.6, .1, .62), (.35, .5, .6), (-.45, -.5, .6), (-.55, .2, .62)][i]

        def f(t):
            u = (t - t0) / (t1 - t0)
            pw = (t - B_[0]) / (B_[-1] - B_[0])                     # нарастание силы
            j = (.010 + .022 * pw) * noise(t, 2.8)
            if which == "a":
                c = cam(lerp((-2.9, -7.6, .85), (-2.35, -6.9, 1.2), ez("out", u)) + j + kick(t, t0, .07), P + (0, 0, .05), 44, focus=2.5, ap=7, roll=-6 + 4 * u)
            elif which == "b":                                      # глаза Херобрина
                q = Th.pos(t)[0][0]
                h = move.solve(Th.at(t))["M"][0, 2] @ np.array([0, -4, 28.6, 1.])
                c = cam(h[:3] + lerp((.70, -.62, .0), (.58, -.58, .02), u) + j * .5, h[:3] + (0, 0, .0), 27, focus=.86, ap=12, roll=5 - 2 * u)
            elif which == "c":
                h = move.solve(Td.at(t))["M"][0, 2] @ np.array([0, -4, 27.6, 1.])
                c = cam(h[:3] + lerp((-.64, .86, -.10), (-.50, .80, -.08), u) + j * .5, h[:3] + (0, 0, -.03), 34, focus=.94, ap=11, roll=-5 + 2 * u)
            else:
                c = cam(lerp((3.0, -7.2, .55), (3.9, -7.5, .75), ez("in", u)) + j, P + (0, 0, -.05), 46, focus=3.4, ap=4, roll=4 - 3 * u)
            g, l = grind(t, B_[0], B_[-1], P)
            g = (g[::4] if which == "c" else g) + bolts(t, P, .35 + .8 * pw, n=2 if which in "bc" else 4 + int(6 * pw))
            l.append((P, 6., tuple(np.array((1.6, 1.0, 1.4)) * (.3 + 2.2 * pw) * (.6 + .4 * np.sin(t * 90))), .4))
            if which in "bc":
                l = [(p, r, tuple(.13 * np.array(q)), z) for p, r, q, z in l]
            sm = [fx.puffs(t, q, (0, -6.6, 0), n=16, r=.9, speed=2. + 2 * pw, ring=True, al=.22, life=.7, seed=n) for n, q in enumerate(np.arange(B_[0], B_[-1], .24))] if which in "ad" else []
            o = np.exp(-max(t1 - t, 0) / .05) if which == "d" else 0.
            return shot(t, t, St, L, c, A, glow=g, lights=l, smoke=sm, fill=1.05 if which in "ad" else .70, side=[-.4, -.5, .5, .5][i], post=dict(white=.6 * o, expo=dict(b=.45, c=.62).get(which, 1.)))
        return f
    return make


def d8():
    """Взрыв: обоих разбрасывает в стороны."""
    P, (Td, Th) = lock2()
    t0, t1 = bt(51), bt(52)
    A = [Act("dex", Td), Act("hero", Th, "wide", eyes=lambda t: 1.8)]
    St = dict(CR, shc=(0, -6.6, 1.2), sh0=8., yaw=1.7)
    W = Warp([(t0, 1.), (t0 + .04, 1.), (t0 + .12, .42), (t1, .42)], t0)

    def f(t):
        s = float(W(t))
        u = (t - t0) / (t1 - t0)
        e = lerp((4.4, -7.0, .80), (5.2, -6.8, 1.1), ez("out", u)) + kick(t, t0, .14, .14)
        c = cam(e, P + (0, 0, .05), 58, roll=-2 + 3 * u)
        g = [fx.ring(s, t0, P, r=6., life=.6, col=(2.4, 2.8, 4.), w=.03, k=5., tilt=np.array([[0, 0, 1], [0, 1, 0], [1, 0, 0.]])), fx.ring(s, t0, (0, -6.6, .08), r=9., life=.8, col=(3., 1.3, 1.), w=.04),
             fx.sparks(s, t0, P, n=260, d=(0, 0, .2), speed=(2, 14), life=.9), fx.sparks(s, t0, P, n=200, kind="ice", d=(0, 0, .2), speed=(2, 14), life=.9, seed=5), fx.flash(t, t0, P, r=1.3, col=(7, 6, 6), life=.16)]
        g += bolts(t, P, 1.5 * np.exp(-(t - t0) / .15), n=8) if t < t0 + .3 else []
        l = [(P, 13., tuple(np.array((22, 17, 17)) * np.exp(-(t - t0) / .12)), .4)]
        sm = [fx.puffs(s, t0, (0, -6.6, 0), n=60, r=.5, speed=9., ring=True, al=.45, life=1.2, size=(.25, 1.1), col=(.24, .25, .30))]
        return shot(t, s, St, (-.55, .2, .62), c, A, glow=g, lights=l, smoke=sm, fill=.9, side=.4, post=dict(white=.9 * np.exp(-(t - t0) / .045), zoom=.18 * np.exp(-(t - t0) / .07)))
    return f


# ----------------------------------------------------------------------- финал
def e1():
    """1DEX1 тормозит юзом и поднимает взгляд."""
    t0, t1 = bt(52), bt(53)
    d = C(0, -11.4, 180, "dex").st(t0 - .3, "low", dg=(.08, .0, .04), skid=1., dip=.30, sf=.85, sw=.46, cp=34, hp=-10, y=-10.4, tw=0)
    d.to(t0 + .24, "out", y=-12.6)
    d.to(t0 + .28, hp=-14)
    d.st(t1 + .02, "ready", "io", y=-12.6, dip=.12, cp=12, hp=-14, sf=.5)
    d.to(t1 + .3)
    A = [Act("dex", d.track(t0 - .3, t1 + .3, idle=2.))]
    St = dict(CR, shc=(0, -12.3, 1), sh0=5., yaw=2.4, sky="pink")

    def f(t):
        u = (t - t0) / (t1 - t0)
        e = lerp((.95, -9.9, .55), (.55, -10.35, .95), ez("out", u)) + .012 * noise(t, 1.5) * (1 - u)
        c = cam(e, lerp((.0, -12.0, .95), (0, -12.6, 1.30), ez("out", u * 1.4)), 42, focus=2.2, ap=9, roll=4 - 4 * u)
        g, sm = [], []
        for i, q in enumerate(np.arange(t0 - .15, t0 + .2, .025)):
            w = A[0].tr.pos(q)[0][0]
            g.append(fx.sparks(t, q, w + (.5, .1, .02), n=16, d=(0, .9, .5), speed=(1, 6), life=.35, seed=i, kind="ice"))
            sm.append(fx.puffs(t, q, w, n=4, r=.15, speed=.9, al=.35, life=.8, seed=i))
        return shot(t, t, St, (-.5, .45, .6), c, A, glow=g, smoke=sm, fill=1.1, side=.6)
    return f


def e2():
    """Херобрин встаёт, меч горит."""
    t0, t1 = bt(53), bt(54)
    h = C(0, -3.6, 0, "hero").st(t0 - .3, "chop", dip=.30, cp=34, hp=24, grip=(.30, .40, .62), dir=(.1, .72, -.68), tw=0, alp=10, alo=20, alb=30)
    h.to(t0 + .08)
    h.st(t0 + .34, "side", "io", dip=.04, cp=2, hp=-2, dg=(.1, .05, .1), alo=26, alb=30)
    h.to(t1 + .3, hp=4, hr=6)
    A = [Act("hero", h.track(t0 - .3, t1 + .3, idle=2.), "mad", eyes=lambda t: 1.2 + 2.4 * ez("in", (t - t0 - .22) / .12), aura=1.8)]
    St = dict(CR, shc=(0, -3.6, 1), sh0=5., yaw=.35)

    def f(t):
        u = (t - t0) / (t1 - t0)
        e = lerp((-.75, -6.2, .50), (-.45, -5.9, .85), ez("out", u))
        c = cam(e, lerp((0, -3.6, .95), (0, -3.6, 1.38), ez("out", u * 1.4)), 42, focus=2.4, ap=9, roll=-4 + 4 * u)
        k = ez("in", (t - t0 - .22) / .12)
        g = bolts(t, (move.solve(A[0].tr.at(t))["W"][0] @ np.array([0, .8, 0, 1.]))[:3], .35 * k, n=4) if k > .1 else []
        return shot(t, t, St, (.35, .5, .6), c, A, glow=g, lights=[((0, -1.6, .8), 6., (4.2, 1.1, .7), .3)], fill=1.05, side=-.6)
    return f


_E = {}


def charge():
    """Разбег и прыжок навстречу: одна расстановка на четыре плана."""
    if not _E:
        t0, h = bt(54), bt(56)
        ym = -7.9
        s0 = 3.9
        for k, y, a, s in (("dex", ym - 5.0, 180, 1), ("hero", ym + 5.0, 0, -1)):
            c = C(.0 if k == "dex" else 0., y, a, k).st(t0 - .3, "ready" if k == "dex" else "low", tw=0)
            c.to(t0 + .10)
            c.to(t0 + .22, "io", dip=.16, cp=22, hp=-14)
            c.to(t0 + .40, "in", y=y + s * .7, run=1., rl=26, dip=.02)
            c.to(h - .40, "lin", y=ym - s * 1.95)
            c.st(h - .20, "high", "up", grip=(.36, -.02, 1.74), run=0., foot=0., y=ym - s * 1.35, hop=1.0, lrp=70, lrb=92, llp=-14, llb=58, cp=-12, hp=4, tw=0, alp=20, alo=40, alb=40)
            _E[k] = c
        P = np.array([0, ym, 2.72])
        d, r = _E["dex"], _E["hero"]
        clash(d, r, h, P, (-.36, .80, .42), (.36, -.80, .42), .62, .66, e="in", ka=dict(y=ym - .86, hop=1.28, cp=18, hp=-8, tw=0, pitch=0), kb=dict(y=ym + .86, hop=1.28, cp=18, hp=-8, tw=0, pitch=0))
        for c in (d, r):
            c.to(h + .4)
        _E["T"] = (d.track(t0 - .3, h + .3, phase=.1, stride=2.3), r.track(t0 - .3, h + .3, phase=.6, stride=2.3))
        _E["P"] = P
    return _E["T"], _E["P"]


def e3(which):
    def make():
        (Td, Th), P = charge()
        B_ = [bt(54), bt(54.9), bt(55.2), bt(55.5), bt(56)]
        i = "abcd".index(which)
        t0, t1 = B_[i], B_[i + 1]
        A = [Act("dex", Td), Act("hero", Th, "mad", eyes=lambda t: 2.0, aura=1.4)]
        St = dict(CR, shc=(0, -7.9, 1.5), sh0=9. if which == "a" else 6., yaw=[-1.5, 2.4, .35, -1.5][i], sky="pink" if which == "b" else "green", skyg=1.7 if which in "ad" else 1.4)
        L = [(.55, .1, .62), (-.45, -.5, .6), (.35, .5, .6), (.55, .1, .62)][i]
        W = Warp([(B_[0], 1.), (B_[3] - .03, 1.), (B_[3] + .06, .62), (B_[4] - .10, .62), (B_[4], 1.)], bt(56)) if which == "d" else float

        def f(t):
            s = float(W(t))
            u = (t - t0) / (t1 - t0)
            if which == "a":
                c = cam(lerp((-6.25, -8.2, .78), (-5.75, -8.1, .90), u), (0, -7.9, 1.9), 57)           # левее лежит колонна
            elif which == "b":
                y = Td.pos(s)[0][0]
                c = cam(y + (.42, 2.35 - .3 * u, .95) + .014 * noise(t, 2.6), y + (0, 0, 1.28), 42, focus=2.2, ap=9, roll=5)
            elif which == "c":
                y = Th.pos(s)[0][0]
                c = cam(y + (-.42, -2.35 + .3 * u, .95) + .014 * noise(t, 2.6), y + (0, 0, 1.28), 42, focus=2.2, ap=9, roll=-5)
            else:
                c = cam(lerp((-4.6, -8.3, 1.0), (-3.5, -7.9, 1.55), ez("io", u)), (0, -7.9, lerp([1.9], [2.35], u)[0]), 52, focus=4., ap=3, roll=4 - 4 * u)
            sm = []
            for T in (Td, Th):
                for n, q in enumerate(np.arange(bt(54) + .25, bt(55.3), .12)):
                    if q < s:
                        w = T.pos(q)[0][0]
                        sm.append(fx.puffs(s, q, (w[0], w[1], 0), n=5, r=.05, speed=1., al=.32, life=.7, seed=n))
            o = post = dict(white=.55 * np.exp(-max(t1 - t, 0) / .035)) if which == "d" else dict(dir=(.4 * np.exp(-(t - t0) / .018), 0)) if which in "bc" else {}
            lt = [((0, -7.9, 5.), 12., (2.2, 3.2, 4.2), .3)] if which in "ad" else []
            return shot(t, s, St, L, c, A, lights=lt, smoke=sm, fill=1.1 if which != "a" else .8, side=.5 if which != "c" else -.5, post=o, motes=1.5)
        return f
    return make


def e4():
    """Удар: негатив, вспышка, темнота. Кто победил — не видно."""
    (Td, Th), P = charge()
    h = bt(56)
    A = [Act("dex", Td), Act("hero", Th, "mad", eyes=lambda t: 2.4)]
    St = dict(CR, shc=(0, -7.9, 1.5), sh0=6., yaw=-1.5, skyg=1.7)

    def f(t):
        a = t - h
        s = h + min(a, .06) * .25
        c = cam(np.array([-3.5, -7.9, 1.55]) + kick(t, h, .14, .2), (0, -7.9, 2.35), 52 - 10 * min(a / .3, 1), focus=4., ap=0)
        g = [fx.sparks(h + a * .5, h, P, n=300, d=(0, 0, .1), speed=(2, 14), life=1.), fx.flash(t, h, P, r=1.6, col=(9, 8, 9), life=.5), fx.ring(h + a * .6, h, P, r=5., life=.6, col=(3, 3.4, 4.5), w=.03, tilt=np.array([[0, 0, 1], [0, 1, 0], [1, 0, 0.]]))]
        return shot(t, s, St, (.55, .1, .62), c, A, glow=g + bolts(t, P, 1.2, n=9), lights=[(P, 12., tuple(np.array((20, 17, 18)) * np.exp(-a / .2)), .4)], fill=1., side=.5,
                    post=dict(inv=1. if a < .075 else 0., white=(.0 if a < .075 else .95 * np.exp(-(a - .075) / .10)), black=float(ez("io", (a - .13) / .22))))
    return f


SHOTS = [("d1", bt(36), bt(37.25), d1), ("d1b", bt(37.25), bt(38), d1b), ("d2", bt(38), bt(40), d2), ("d3a", bt(40), bt(40.75), d3("a")), ("d3b", bt(40.75), bt(41.4), d3("b")), ("d3c", bt(41.4), bt(42), d3("c")),
         ("d4", bt(42), bt(44), d4), ("d5", bt(44), bt(46), d5), ("d6", bt(46), bt(48), d6), ("d7a", bt(48), bt(49), d7("a")), ("d7b", bt(49), bt(49.5), d7("b")), ("d7c", bt(49.5), bt(50), d7("c")), ("d7d", bt(50), bt(51), d7("d")),
         ("d8", bt(51), bt(52), d8), ("e1", bt(52), bt(53), e1), ("e2", bt(53), bt(54), e2), ("e3a", bt(54), bt(54.9), e3("a")), ("e3b", bt(54.9), bt(55.2), e3("b")), ("e3c", bt(55.2), bt(55.5), e3("c")), ("e3d", bt(55.5), bt(56), e3("d")),
         ("e4", bt(56), 30.0, e4)]
