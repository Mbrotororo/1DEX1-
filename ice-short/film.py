"""«Побег из льда»: шоты по битам трека (122,38 BPM)."""
import numpy as np
import fx
import move
from move import Track, Warp, aim, ez
from stage import *                                                 # noqa: F401,F403
from stage import B, T0, FPS, DUR, bt, HALL, HALL_L, LAVA, RUINS, Act, cam, shot, noise, lerp, kick

e01 = lambda t, a, b, k="io": float(ez(k, (t - a) / (b - a)))       # noqa: E731
HOME = dict(hero=(0., -.5, 0.), ten=(-1.75, .35, 8.), reap=(1.75, .35, -8.), red=(-3.35, 1.25, 16.))


def frozen(who):
    x, y, a = HOME[who]
    d = dict(x=x, y=y, yaw=a, hp=20, cp=6, sf=.1, sw=.28)
    g = dict(hero=((.36, .05, .86), (.25, .35, -.9)), ten=((.38, .10, .86), (.2, -.75, -.6)), reap=((.42, .22, 1.10), (.05, .1, 1.)), red=((.42, .16, 1.05), (.05, .12, 1.)))[who]
    return aim(d, *g)


FROZ = {k: frozen(k) for k in HOME}


def test_hall():
    tr = {k: Track([(0, FROZ[k])], 0, 9) for k in HOME}
    acts = [Act(k, tr[k], "mad") for k in HOME]
    bu = fx.Burst([(*HOME[k][:2], 0) for k in HOME], bt(0), avoid=[((*HOME[k][:2], 0), .33) for k in HOME])

    def f(t):
        c = cam((.8, -6.2, 1.25), (-.6, 0, 1.25), 44, focus=5.6, ap=14)
        fr = t < bt(0)
        ice = {12 + i: fx.inst(np.array([[*HOME[k][:2], 0.]]), np.eye(3)[None], 1., np.array([[i * 1.7, max(0, (t - .3) / 1.6), .16, .10]])) for i, k in enumerate(HOME)} if fr else bu.ice(t)
        return shot(t, t, HALL, HALL_L, c, acts, lights=LAVA, ice=ice, glow=[] if fr else [bu.dust(t)])
    return f


def test_ruins():
    d = aim(dict(x=.0, y=-9, yaw=180, sf=.3), (.36, .15, .9), (.1, .5, -.8))
    a = Track([(0, d)], 0, 60)

    def f(t):
        c = cam((1.6, -14.5, 1.7), (0, 4, 4.2), 52)
        return shot(t, t, RUINS, (.35, .55, .62), c, [Act("dex", a)])
    return f


SHOTS = [("hall", 0, 9, test_hall), ("ruins", 9, 60, test_ruins)]
