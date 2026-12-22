"""Кадры на просмотр: stills.py ШхВ подкадры папка имя…"""
import os
import sys
import time
import numpy as np
from PIL import Image
import eng
import figure as F
import fx
import move
from sets import rot                                                # noqa: F401

E = None
L0 = (0.3, -.5, .8)
ROOM = dict(name="archive", sky="room", sun=(0, 0, 0), skyc=(.020, .024, .030), gnd=(.012, .012, .014), fogc=(.006, .007, .010), haze=.030, fog=.012, blk=0., emk=0., svol=3., ssr=1.0, steps=8)


def cam(eye, tgt, fov=40., roll=0., ap=0., focus=None):
    eye, tgt = np.array(eye, float), np.array(tgt, float)
    return dict(eye=eye, tgt=tgt, fov=fov, roll=roll, ap=ap, focus=float(np.linalg.norm(tgt - eye) if focus is None else focus), mx=16.)


def fr(S, c, chars=(), weapons=(), **k):
    d = dict(t=1., ts=1., set=S, L=L0, cam=c, chars=[q for g in chars for q in g], weapons=list(weapons), post={}, lights=[], spots=[], smoke=np.zeros((0, 12)), glow=np.zeros((0, 12)))
    d.update(k)
    return lambda t: d


def fog(n, lo, hi, size, col, al, seed=0):
    g = np.random.default_rng(seed)
    p = g.uniform(lo, hi, (n, 3))
    return np.hstack([p, g.uniform(*size, (n, 1)), np.broadcast_to(np.array(col, float), (n, 3)), g.uniform(.4, 1, (n, 1)) * al, g.uniform(0, 9, (n, 1)), g.uniform(0, 6, (n, 1)), np.zeros((n, 1)), np.full((n, 1), 1.3)])


def hold(d, grip, D, edge=None, world=False, **k):
    return move.aim(d, np.array(grip, float), np.array(D, float), edge, world=world, **k)


STUD = dict(ROOM, name="studio", sky="day", sun=(1.35, 1.32, 1.25), skyc=(.34, .36, .40), gnd=(.18, .175, .17), haze=0., fog=0., shafts=0., svol=0., ssr=0., blk=1.)


def boss_ref():
    q = [dict(model="boss", M=F.boss(yaw=26), tex=(0, 0, 3., 0))]
    return fr(STUD, cam((0, -9.5, 2.4), (0, 0, 1.75), 24), [q], L=(-.35, -.75, .55))


def crus(k, x, yaw=26, w=None, **kw):
    d = dict(x=x, yaw=yaw, arp=6, aro=7, arb=10, alp=6, alo=7, alb=10, hy=0., dip=0., foot=0.)
    s, p = F.human(d)
    return F.ent(k, s, p, **kw)


def crus_ref():
    return fr(STUD, cam((0, -6.5, 1.25), (0, 0, .98), 19), [crus("master", 0)], L=(-.35, -.75, .55))


def crus_all():
    ks = ["master", "cook", "teach", "mute"]
    C = [crus(k, -3.4 + i * .97, 18) for i, k in enumerate(ks)] + [crus(k + "_face", .75 + i * .97, 18) for i, k in enumerate(ks)]
    return fr(STUD, cam((0, -11, 1.5), (0, 0, .98), 40), C, L=(-.35, -.75, .55))


def std(name, x, yaw, layer, vest=True, **kw):
    d = dict(x=x, yaw=yaw, arp=4, aro=6, arb=8, alp=4, alo=6, alb=8, dip=0., foot=0.)
    d.update(kw)
    s, p = F.human(d)
    return F.ent("std", s, p, layer=E.skin[layer], extra=("vest",) if vest else ())


def cast():
    C = [std("jony", -3.0, 16, "jony", False), std("jony", -2.0, 200, "jony", False), std("jony", -1.0, 16, "jony"), std("jony", 0., 16, "jony_evil"), std("jony", 1., 200, "jony"), std("dex", 2., 16, "dex"), std("dex", 3., 200, "dex")]
    return fr(STUD, cam((0, -9, 1.4), (0, 0, .98), 40), C, L=(-.35, -.75, .55))


ALL = dict(boss_ref=boss_ref, crus_ref=crus_ref, crus_all=crus_all, cast=cast)

if __name__ == "__main__":
    W, H = map(int, sys.argv[1].split("x"))
    n, out = int(sys.argv[2]), sys.argv[3]
    import scenes_still
    ALL.update(scenes_still.ALL)
    E = eng.Engine(W, H)
    scenes_still.E = E
    for k in sys.argv[4:]:
        t0 = time.time()
        f = ALL[k]()
        im = E.frame(f, [1. + j / n / 120 for j in range(n)])
        Image.fromarray(im).save(os.path.join(out, k + ".jpg"), quality=93)
        if scenes_still.LOG:
            for q in F.clash(scenes_still.LOG, scenes_still.ARMS, E.solid[f(1.)["set"]["name"]]):
                print("   задевает:", *q)
            scenes_still.LOG.clear(), scenes_still.ARMS.clear()
        print(k, round(time.time() - t0, 1), "с", flush=True)
