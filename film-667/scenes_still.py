"""Первые кадры фильма: архив, лифт, напарники."""
import numpy as np
import fx
import figure as F
import move
from stills import ROOM, cam, fr, fog, hold

E = None
LOG, ARMS = [], []
N0 = dict(dip=0., foot=0.)


def man(model, d, w=None, grip=None, D=None, edge=None, layer=0, vest=False, eyes=1., world=False, **kw):
    d = dict(N0, **d)
    if D is not None:
        d = hold(dict(move.BASE, **d), grip, D, edge, world, wpn=w)
    s, p = F.human(d)
    LOG.append((f"{model}{len(LOG)}", s, 0))
    if w:
        ARMS.append((w, s["W"][0], LOG[-1][0]))
    C = F.ent(model, s, p, layer=layer, eyes=eyes, extra=("vest",) if vest else (), **kw)
    return C, ([(w, s["W"][0])] if w else []), s


def archive():
    S = dict(ROOM, haze=.040, svol=1.9, emk=.0)
    b = F.boss(x=.25, y=7.6, yaw=3, ang=dict(head=(-12, 0, -4), armR=(-46, 16, 0), foreR=(-20, 0, 0), armL=(-24, -15, 0), foreL=(-26, 0, 0), thighR=(-30, 6, 0), shinR=(36, 0, 0), footR=(-12, -5, 0), **F.claws(.25)))
    q = [dict(model="boss", M=b, tex=(0, 0, 5., 0))]
    A, wa, s = man("std", dict(x=-.95, y=1.2, yaw=172, hp=-6, cp=4), "pistol", (.05, .62, 1.42), (.02, 1., .06), (0, 0, -1), layer=E.skin["dex"], vest=True)
    m = s["W"][0]
    lamp = m[:3, 3] + np.array([.10, .30, .06])
    e = b[F.BI["head"]] @ np.array([0, -4.6, 37.8, 1.])
    sp = [dict(p=(0.2, 15.5, 4.2), d=(-.02, -1, -.24), a=86, r=30, c=(62, 82, 116), soft=.7),
          dict(p=lamp, d=(e[:3] - lamp) + (0, 0, -.9), a=22, r=20, c=(20, 19, 16), soft=.8)]
    L = [(tuple(e[:3] + (0, -.5, 0)), 2.6, (.30, .32, .36), .4), ((-1.6, -1.5, 2.6), 5.5, (1.5, 1.6, 2.0), .4)]
    sm = np.vstack([fog(60, (-2.2, 4, .05), (2.2, 15, .5), (.5, 1.2), (.040, .046, .058), .30, 2), fog(34, (-1.4, 8.1, .4), (1.8, 9.6, 3.6), (.35, .9), (.0015, .0015, .002), .50, 5)])
    return fr(S, cam((.55, -1.9, 1.28), (-.02, 7.6, 1.80), 40, 0, 22, 8.2), [q, A], wa, spots=sp, lights=L, smoke=sm, glow=fx.motes(1., (.55, -1.9, 1.28), (0, 1, .05), col=(.8, .8, .9), k=.5), post=dict(expo=1.15, con=.18, shad=(0, .001, .004)))


def lift():
    S = dict(ROOM, name="lobby", haze=.020, svol=1.15, emk=1., blk=0., gnd=(.010, .010, .012))
    C, W = [], []

    def add(*a, **k):
        c, w, _ = man(*a, **k)
        C.append(c), W.extend(w)
    add("master", dict(x=-.62, y=7.45, yaw=3, cp=2, alp=8, alo=9, alb=14), "revolver", (.42, .14, .86), (.10, .75, -.66), (0, -.6, -.7), sway=(4, 7, 9, 12))
    add("cook", dict(x=-1.92, y=8.05, yaw=11, alp=6, alo=12, alb=20), "crossaxe", (.36, .36, .94), (-.02, -.10, .99), (1, .25, 0))
    add("teach", dict(x=1.98, y=8.15, yaw=-11, alp=6, alo=8, alb=14), "crosssword", (.30, .46, .96), (-.03, .10, .99), (0, 1, 0), sway=(3, 5, 7, 9))
    add("mute", dict(x=.68, y=7.6, yaw=-3, hy=3, alp=44, alo=4, alt=66, alb=78), "mace", (.44, .28, .98), (.04, .14, .98), (0, 1, 0), sway=(3, 5, 7, 10))
    m = F.shield(LOG[-1][1], low=3.4)
    W.append(("shield", m)), ARMS.append(("shield", m, LOG[-1][0]))
    sp = [dict(p=(0, 10.7, 3.75), d=(0, -1, -.62), a=128, r=22, c=(74, 58, 36), soft=.6), dict(p=(-3.6, 1.0, 3.4), d=(.44, .88, -.34), a=46, r=18, c=(46, 50, 60), soft=.8)]
    L = [((0, 10.2, 3.2), 5., (2.6, 2.0, 1.25), .4), ((0, 7.4, 3.45), 2.4, (.9, .06, .04), .2), ((1.7, 4.0, 1.7), 7.5, (1.9, 1.8, 1.72), .5), ((-2.2, 4.6, 1.9), 6., (.7, .8, 1.05), .5)]
    sm = fog(80, (-4, 3.5, .02), (4, 10.5, .25), (.5, 1.2), (.040, .035, .030), .22, 4)
    return fr(S, cam((-.05, 2.3, .62), (.02, 8.0, 1.22), 38, 0, 12, 5.4), C, W, spots=sp, lights=L, smoke=sm, glow=fx.motes(1., (0., 1.9, .70), (0, 1, .05), col=(1., .8, .55), k=.8), post=dict(expo=1.1, con=.2, shad=(0, .001, .004)))


def duo():
    S = dict(ROOM, name="lobby", haze=.012, svol=1., emk=1., blk=.8, skyc=(.05, .055, .065), gnd=(.03, .03, .032))
    A, wa, _ = man("std", dict(x=-.62, y=-2.2, yaw=24, hy=-10, cr=2, alp=20, alo=10, alb=30), "jonysword", (.34, .30, 1.10), (.30, -.42, .86), (0, 1, 0), layer=E.skin["jony"], vest=True)
    B, wb, _ = man("std", dict(x=.62, y=-2.3, yaw=-22, hy=8, cr=-2, alp=4, alo=8, alb=12), "axe", (.40, .16, .82), (.12, .60, -.78), (0, .8, .6), layer=E.skin["dex"], vest=True)
    sp = [dict(p=(-2.6, -5.6, 3.5), d=(.55, .75, -.52), a=60, r=14, c=(46, 43, 38), soft=.8), dict(p=(2.8, 1.8, 3.7), d=(-.5, -.8, -.5), a=70, r=14, c=(30, 38, 54), soft=.8)]
    L = [((.4, -4.6, 1.3), 4.5, (.9, .85, .8), .5)]
    return fr(S, cam((.05, -5.7, 1.35), (0, -2.2, 1.12), 36, 0, 22), [A, B], wa + wb, spots=sp, lights=L, post=dict(expo=1.1, con=.2, shad=(0, .001, .003)))


def faces():
    from stills import STUD
    C = []
    for i, k in enumerate(("master", "cook", "teach", "mute")):
        a, _, _ = man(k + "_face", dict(x=-1.95 + i * 1.3, y=0., yaw=12 - i * 8, alp=6, alo=8, alb=12, arp=6, aro=8, arb=12))
        C.append(a)
    return fr(dict(STUD), cam((0, -7.5, 1.30), (0, 0, 1.12), 23.5), C, L=(-.35, -.75, .55), post=dict(shad=(0, .001, .003)))


ALL = dict(archive=archive, lift=lift, duo=duo, faces=faces)
