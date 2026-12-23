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


def demons():
    """Все четверо: Бык, Хозяин, Шип, Обломок."""
    C = [F.demon(k, x, y, yaw, eyes=3.) for k, x, y, yaw in ((1, -4.1, .3, 20), (0, -1.45, 0, 10), (2, 1.25, -.5, -6), (3, 4.0, .3, -16))]
    S = dict(STUD, sun=(.05, .055, .07), skyc=(.030, .034, .046), gnd=(.020, .018, .018), svol=.35, haze=.006, ssr=.8)
    sp = [dict(p=(-7.5, -8., 5.5), d=(.66, .72, -.36), a=74, r=30, c=(110, 100, 86), soft=.8), dict(p=(0., 7.5, 5.5), d=(0, -.90, -.36), a=120, r=26, c=(900, 130, 100), soft=.8)]
    return fr(S, cam((0, -13.5, 1.3), (0, 0, 1.74), 29), C, L=(-.35, -.75, .55), spots=sp, smoke=fog(70, (-6, -.5, .05), (6, 5, .6), (.8, 1.9), (.10, .03, .026), .20, 5), post=dict(expo=1.8, con=.20))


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


def std(name, x, yaw, layer, vest=True, y=0., **kw):
    d = dict(x=x, y=y, yaw=yaw, arp=4, aro=6, arb=8, alp=4, alo=6, alb=8, dip=0., foot=0.)
    d.update(kw)
    s, p = F.human(d)
    return F.ent(body(layer), s, p, layer=E.skin[layer], extra=("vest",) if vest else ())


def body(layer):
    """Тонкие или обычные руки — по скину."""
    return "slim" if layer.split("_")[0] in __import__("models").SLIM else "std"


def cast():
    C = [std("jony", -3.0, 16, "jony", False), std("jony", -2.0, 200, "jony", False), std("jony", -1.0, 16, "jony"), std("jony", 0., 16, "jony_evil"), std("jony", 1., 200, "jony"), std("dex", 2., 16, "dex"), std("dex", 3., 200, "dex")]
    return fr(STUD, cam((0, -9, 1.4), (0, 0, .98), 40), C, L=(-.35, -.75, .55))


def guns():
    """Всё оружие в ряд, боком: дуло влево, рукоять вниз; меч Молчуна сверху."""
    import guns as gn
    W, gl, li = [], [], []
    for k, x, z in (("godsword", 1.55, 2.62), ("sg_master", -.15, 2.05), ("sg_teach", -.05, 1.60), ("sg_cook", -.5, 1.05), ("pistol", 1.75, 1.72), ("pistol_cross", 1.75, 1.18), ("jonypistol", 1.75, .64), ("badge", .62, .95), ("shell", .62, .55)):
        m = np.eye(4)
        m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = (0, 1, 0), (-1, 0, 0), (0, 0, -1), (x, 0, z)
        if k in ("badge", "shell"):
            m[:3, 0], m[:3, 1], m[:3, 2] = (0, -1, 0), (0, 0, 1), (-1, 0, 0)
        m[:3, :3] = rot("z", 14 if k == "godsword" else 24) @ m[:3, :3]
        W.append((k, m))
        if k == "godsword":
            gl, li = gn.aura(m, 1., .8)
    return fr(dict(STUD, sun=(.8, .8, .78), skyc=(.17, .18, .21)), cam((0, -7., 1.7), (.45, 0, 1.62), 24), [], W, L=(-.35, -.75, .55), glow=gl, lights=li)


def web():
    """Скины из интернета: обычный, искажённый, вид сзади."""
    C, n = [], list(__import__("models").WEB)
    for i, k in enumerate(n):
        x, y = -4.2 + (i % 9) * 1.05, 2.4 * (i // 9)
        for j, (s, dy, yaw) in enumerate((("", 0, 14), ("_evil", 1.15, 14))):
            C.append(std(k, x + .5 * j, yaw, k + s, False, y=y + dy))
    return fr(STUD, cam((0, -11, 4.2), (0, 1.3, .9), 42), C, L=(-.35, -.75, .55))


def girl_ref():
    C = [std("girl", -1.5, 16, "girl", False), std("girl", -.5, 200, "girl", False), std("girl", .5, 16, "girl_blink", False), std("girl", 1.5, 16, "girl_evil", False)]
    return fr(STUD, cam((0, -8, 1.3), (0, 0, .98), 24), C, L=(-.35, -.75, .55))


ALL = dict(guns=guns, demons=demons, web=web, girl_ref=girl_ref, boss_ref=boss_ref, crus_ref=crus_ref, crus_all=crus_all, cast=cast)

if __name__ == "__main__":
    W, H = map(int, sys.argv[1].split("x"))
    n, out = int(sys.argv[2]), sys.argv[3]
    import scenes_still
    import scenes_places
    ALL.update(scenes_still.ALL)
    ALL.update(scenes_places.ALL)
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
