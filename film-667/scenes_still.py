"""Первые кадры фильма: архив, лифт, напарники."""
import numpy as np
import fx
import figure as F
import guns
import models
import move
from stills import ROOM, cam, fr, fog, hold

E = None
LOG, ARMS = [], []
N0 = dict(dip=0., foot=0.)


def man(model, d, w=None, grip=None, D=None, edge=None, layer=0, vest=False, eyes=1., world=False, ew=.5, **kw):
    d = dict(N0, **d)
    if D is not None:
        d = hold(dict(move.BASE, **d), grip, D, edge, world, wpn=w, ew=ew)
    s, p = F.human(d)
    if d.get("_err", (0, 0))[0] > .05:
        print("   рука не дотянулась:", model, w, [round(v, 2) for v in d["_err"]])
    LOG.append((f"{model}{len(LOG)}", s, 0))
    if w:
        ARMS.append((w, s["W"][0], LOG[-1][0]))
    C = F.ent(BODY(layer) if model == "std" else model, s, p, layer=layer, eyes=eyes, extra=("vest",) if vest else (), **kw)
    return C, ([(w, s["W"][0])] if w else []), s


TWO = dict(tw=1., twx=.222, twy=.035, twz=.045)                     # левый кулак накрывает правый с пистолетом


def BODY(layer):
    """Тонкие руки (модель Алекс) — по скину."""
    return "slim" if next(k for k, v in E.skin.items() if v == layer).split("_")[0] in models.SLIM else "std"


def archive():
    S = dict(ROOM, haze=.040, svol=1.9, emk=.0)
    b = F.boss(x=.25, y=7.6, yaw=3, ang=dict(head=(-12, 0, -4), armR=(-46, 16, 0), foreR=(-20, 0, 0), armL=(-24, -15, 0), foreL=(-26, 0, 0), thighR=(-30, 6, 0), shinR=(36, 0, 0), footR=(-12, -5, 0), **F.claws(.25)))
    q = [dict(model="boss", M=b, tex=(0, 0, 5., 0))]
    A, wa, s = man("std", dict(x=-.95, y=1.2, yaw=172, hp=-6, cp=4, **TWO), "pistol", (.12, .40, 1.26), (.02, 1., .06), (0, 0, -1), ew=1.6, layer=E.skin["dex"], vest=True)
    m = s["W"][0]
    lamp = m[:3, 3] + m[:3, :3] @ guns.LIGHT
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
    add("master", dict(x=-.62, y=7.45, yaw=3, cp=2, tw=1., twy=.46), "sg_master", (.36, .30, 1.02), (-.82, .16, -.52), (-.52, 0, -.82), ew=1.6, sway=(4, 7, 9, 12))
    add("cook", dict(x=-1.92, y=8.05, yaw=11, alp=6, alo=12, alb=20), "sg_cook", (.46, .26, 1.10), (.10, .04, .99), (-.98, 0, .10), ew=1.6)
    add("teach", dict(x=2.10, y=8.10, yaw=-11, alp=10, alo=8, alb=26), "sg_teach", (.42, .24, .90), (.10, -.16, .98), (-.98, 0, .10), ew=1.6, sway=(3, 5, 7, 9))
    add("mute", dict(x=.66, y=7.6, yaw=-3, hy=3, alp=44, alo=4, alt=66, alb=78), "godsword", (.38, .38, 1.26), (.20, .87, -.445), (1, 0, 0), ew=1.2, sway=(3, 5, 7, 10))
    gl, li = guns.aura(W[-1][1], 1., .42)
    m = F.shield(LOG[-1][1], low=3.4)
    W.append(("shield", m)), ARMS.append(("shield", m, LOG[-1][0]))
    sp = [dict(p=(0, 10.7, 3.75), d=(0, -1, -.62), a=128, r=22, c=(74, 58, 36), soft=.6), dict(p=(-3.6, 1.0, 3.4), d=(.44, .88, -.34), a=46, r=18, c=(46, 50, 60), soft=.8)]
    L = [((0, 10.2, 3.2), 5., (2.6, 2.0, 1.25), .4), ((0, 7.4, 3.45), 2.4, (.9, .06, .04), .2), ((1.7, 4.0, 1.7), 7.5, (1.9, 1.8, 1.72), .5), ((-2.2, 4.6, 1.9), 6., (.7, .8, 1.05), .5)]
    sm = fog(80, (-4, 3.5, .02), (4, 10.5, .25), (.5, 1.2), (.040, .035, .030), .22, 4)
    return fr(S, cam((-.05, 1.9, .44), (.02, 8.0, 1.16), 38, 0, 12, 5.7), C, W, spots=sp, lights=L + li, smoke=sm, glow=np.vstack([gl, fx.motes(1., (0., 1.9, .70), (0, 1, .05), col=(1., .8, .55), k=.8)]), post=dict(expo=1.1, con=.2, shad=(0, .001, .004)))


def duo():
    """Спина к спине, пистолеты наготове."""
    S = dict(ROOM, name="lobby", haze=.012, svol=1., emk=1., blk=.8, skyc=(.05, .055, .065), gnd=(.03, .03, .032))
    A, wa, _ = man("std", dict(x=-.36, y=-2.2, yaw=-50, hy=32, hp=2, cr=1, alp=-6, alo=8, alb=16), "jonypistol", (.24, .42, 1.10), (.06, 1., .02), (0, 0, -1), ew=1.6, layer=E.skin["jony"], vest=True)
    B, wb, _ = man("std", dict(x=.36, y=-2.3, yaw=50, hy=-38, hp=2, cr=-1, **TWO), "pistol", (.13, .38, 1.15), (.0, 1., .02), (0, 0, -1), ew=1.6, layer=E.skin["dex"], vest=True)
    sp = [dict(p=(-2.6, -5.6, 3.5), d=(.55, .75, -.52), a=60, r=14, c=(46, 43, 38), soft=.8), dict(p=(2.8, 1.8, 3.7), d=(-.5, -.8, -.5), a=70, r=14, c=(30, 38, 54), soft=.8)]
    L = [((.4, -4.8, 1.5), 4.5, (.62, .58, .55), .5), ((1.2, -3.8, 1.9), 2.4, (.8, .7, .6), .4), ((1.6, -1.4, 1.5), 2.2, (.5, .8, 1.5), .3), ((-1.7, -1.4, 1.5), 2.2, (1.2, .5, 1.5), .3)]
    return fr(S, cam((.05, -5.7, 1.35), (0, -2.2, 1.12), 36, 0, 22), [A, B], wa + wb, spots=sp, lights=L, post=dict(expo=1.1, con=.2, shad=(0, .001, .003)))


def hand():
    """Крупно: пистолет в двух руках у 1DEX1, Джони целится за ним."""
    S = dict(ROOM, name="lobby", haze=.014, svol=1., emk=1., blk=.8, skyc=(.05, .055, .065), gnd=(.03, .03, .032))
    A, wa, _ = man("std", dict(x=0., y=-2., yaw=38, hy=-22, hp=2, **TWO), "pistol", (.13, .40, 1.22), (0, 1., .01), (0, 0, -1), ew=1.6, layer=E.skin["dex"], vest=True)
    B, wb, _ = man("std", dict(x=2.05, y=-1.15, yaw=26, hy=-22, hp=2, alp=8, alo=8, alb=18), "jonypistol", (.22, .42, 1.20), (0, 1., .01), (0, 0, -1), ew=1.6, layer=E.skin["jony"], vest=True)
    sp = [dict(p=(-3.2, -5.0, 3.6), d=(.66, .62, -.46), a=60, r=14, c=(44, 41, 36), soft=.8), dict(p=(2.8, 1.8, 3.7), d=(-.5, -.8, -.5), a=70, r=14, c=(34, 42, 60), soft=.8)]
    L = [((-1.2, -4.4, 1.7), 4., (.62, .58, .55), .5), ((1.6, -.2, 1.7), 2.6, (1.2, .5, 1.5), .3)]
    return fr(S, cam((-.95, -4.25, 1.40), (.55, -2.0, 1.24), 39, 0, 8, 2.0), [A, B], wa + wb, spots=sp, lights=L, post=dict(expo=1.1, con=.2, shad=(0, .001, .003)))


def faces():
    from stills import STUD
    C = []
    for i, k in enumerate(("master", "cook", "teach", "mute")):
        a, _, _ = man(k + "_face", dict(x=-1.95 + i * 1.3, y=0., yaw=12 - i * 8, alp=6, alo=8, alb=12, arp=6, aro=8, arb=12))
        C.append(a)
    return fr(dict(STUD), cam((0, -7.5, 1.30), (0, 0, 1.12), 23.5), C, L=(-.35, -.75, .55), post=dict(shad=(0, .001, .003)))


NIGHT = dict(ROOM, name="flat", sky="city", emk=1., blk=1., skyc=(.030, .030, .036), gnd=(.020, .016, .013), haze=.018, svol=1.2, ssr=.6)


GIRL = dict(x=-.4, y=-.27, yaw=180, dip=.62, lrp=95, lrb=95, llp=100, llb=110, lro=4, llo=6, cp=2, alp=60, alo=-14, alb=96)


def girl(layer="girl", **kw):
    """Девушка на полу за диваном, телефон у правого уха."""
    d = dict(GIRL, **kw)
    return man("std", d, "phone_on", (.36, .10, .66), (-.10, -.12, .98), (0, 1, 0), layer=E.skin[layer])


def call():
    """Девушка за диваном, лампа над ней, вентиляция напротив."""
    S = dict(NIGHT)
    A, wa, _ = girl(hp=-14, hy=-10)
    sp = [dict(p=(-.4, .9, 3.15), d=(0, 0, -1), a=112, r=9, c=(13.5, 9.6, 5.6), soft=.7), dict(p=(2.2, -12., 5.), d=(-.15, .9, -.28), a=40, r=24, c=(36, 48, 76), soft=.5)]
    return fr(S, cam((.7, 2.5, .62), (-.38, -.5, .72), 40, 0, 14), [A], wa, spots=sp, lights=[((3.9, -3.7, 1.7), 6., (2.2, 1.45, .75), .3), ((-.68, -.1, .95), .8, (.25, .5, .8), .1)],
              glow=fx.motes(1., (.7, 2.5, .6), (0, -1, .05), col=(1., .8, .6), k=.6), post=dict(expo=1.05, con=.2, shad=(0, .001, .003)))


def window():
    """Из окна квартиры: горящий город (потом он гаснет)."""
    return fr(dict(NIGHT, blk=2.2, emk=2.2, skyc=(.05, .06, .09)), cam((.2, -2.9, 1.95), (-.4, -12., -.6), 62, 0, 0), [], [], post=dict(expo=1.35, con=.2, shad=(0, .001, .003)))


def crawl(roll=74., look=(0., 0.), out=.15, k=.35):
    """Хозяин в трубе: тело лежит, голова набок (рога в стороны), пальцы на краю."""
    ang = dict(pelvis=(74, 0, 0), belly=(6, 0, 0), chest=(4, 0, 0), head=(-82 + look[0], look[1], roll), thighR=(0, 0, 0), thighL=(0, 0, 0), shinR=(0, 0, 0), shinL=(0, 0, 0), footR=(0, 0, 0), footL=(0, 0, 0))
    kw = dict(yaw=0, lock=False, ang=ang)
    at = (3.0, 3.0 + .32 - out, 3.50)
    M = F.put(F.boss(**kw), "head", F.FACE, at)
    d = M[0, :3, 3] - F.boss(**kw)[0, :3, 3]
    kw.update(x=d[0], y=d[1], z=d[2])
    for s, x in (("R", 2.34), ("L", 3.66)):
        ang.update(F.reach(kw, s, (x, 3.02, 3.16), tip=(0, -.86, -.5), wide=(1, 0, 0)))
    ang.update(F.claws(k))
    return F.boss(**kw)


def vent():
    """Глаза и пальцы в вентиляции над головой девушки."""
    S = dict(NIGHT, emk=.0, blk=.05, haze=.03)
    A, wa, _ = girl(hp=-30, hy=22, y=-.17)
    sp = [dict(p=(-3.4, -9.5, 4.2), d=(.455, .88, -.045), a=30, r=26, c=(260, 340, 500), soft=.5)]
    return fr(S, cam((1.95, .35, 1.75), (2.72, 3.0, 2.98), 46, 0, 9, 3.0), [A, [dict(model="boss", M=crawl(), tex=(0, 0, 5., 0))]], wa, spots=sp,
              lights=[((2.0, 1.4, 3.3), 3.0, (.55, .65, .85), .2), ((-.68, -.1, .95), 1.0, (.4, .75, 1.2), .1)], post=dict(expo=1.35, con=.2, shad=(0, .001, .003)))


def bath():
    """Хозяин держит Джони за голову, фонарик 1DEX1 из коридора."""
    S = dict(NIGHT, emk=.0, blk=.0, haze=.030, svol=1.3)
    J, wj, sj = man("std", dict(x=3.80, y=9.08, z=.66, yaw=280, foot=0., hp=-6, arp=10, aro=16, arb=26, alp=-8, alo=22, alb=34, lrp=6, lrb=22, llp=-8, llb=34, art=20), None, layer=E.skin["jony_half"], vest=True, eyes=2.)
    hd = sj["M"][0, 2] @ np.array([0, 0, 32.8, 1.])
    ang = dict(pelvis=(10, 0, 0), belly=(6, 0, 0), chest=(16, 0, 0), head=(-20, 0, -8), **F.claws(.2, "R"), **F.grab(1., "L"))
    ang["armR"], ang["foreR"] = (-20, 24, 0), (-34, 0, 0)
    kw = dict(x=5.0, y=10.75, yaw=288, ang=ang)
    ang.update(F.reach(kw, "L", hd[:3], tip=(-.30, -.05, -.95), wide=(-1, .1, 0), palm=(7.6, 0, 9.0), w=1.6))
    b = F.boss(**kw)
    return fr(S, cam((1.75, 8.62, 1.05), (4.2, 9.62, 1.86), 58, 0, 10), [J, [dict(model="boss", M=b, tex=(0, 0, 5., 0))]],
              spots=[dict(p=(1.3, 8.25, 1.5), d=(2.6, 1.15, .28), a=50, r=16, c=(6.5, 6.3, 5.8), soft=.7), dict(p=(5.7, 11.6, 3.9), d=(-.62, -.62, -.45), a=90, r=10, c=(12, 17, 26), soft=.8)],
              lights=[((2.6, 11.0, 2.6), 3.6, (.5, .7, .95), .4)], post=dict(expo=1.1, con=.2, shad=(0, .001, .003)))


def rain(t, eye, n=2600, box=14., v=(1.6, .8, -17.), k=1., seed=3):
    r = np.random.default_rng(seed)
    v = np.array(v, float)
    c = np.asarray(eye, float) - box / 2 + np.array([0, 0, 1.5])
    p = (r.random((n, 3)) * box + v * (t + 9.) * r.uniform(.9, 1.1, (n, 1)) - c) % box + c
    p = p[np.linalg.norm(p - eye, axis=1) > 1.2]
    p = p[p[:, 2] > .02]
    ax = v / np.linalg.norm(v) * .34
    return np.hstack([p, np.full((len(p), 1), .0022), np.tile(ax, (len(p), 1)), np.zeros((len(p), 1)), np.tile(np.array([.30, .36, .46]) * k, (len(p), 1)), np.zeros((len(p), 1))])


def roof(flash=1.):
    S = dict(ROOM, name="roof", sky="storm", emk=1., blk=.6, off=(0, 0, 200, 1), sun=tuple(np.array([1.5, 1.9, 2.7]) * flash), skyc=(.075, .092, .125), gnd=(.018, .020, .026), fogc=(.030, .036, .050), haze=.012, fog=.010, svol=1., ssr=1.0, skyg=1.0 + 1.6 * flash, shafts=.5, shc1=(0, 0, 1), sh1=20.)
    dem = [F.demon(0, .35, 5.0, -5, dict(head=(-10, 0, 0), armR=(-40, 34, 0), foreR=(-34, 0, 0), armL=(-40, -34, 0), foreL=(-34, 0, 0)), grip=.1),
           F.demon(1, -4.7, 8.6, 18), F.demon(3, 3.65, 8.2, -10), F.demon(2, 7.0, 8.6, -30, z=4.0)]      # Шип сидит на будке
    J, wj, _ = man("std", dict(x=2.0, y=2.0, yaw=-50, hr=-9, cp=4, alp=-6, alo=14, alb=20), "jonypistol", (.22, .44, 1.24), (0, 1., -.03), (0, 0, -1), ew=1.6, layer=E.skin["jony_evil"], vest=True, eyes=2.)
    D, wd, _ = man("std", dict(x=-1.95, y=-1.2, yaw=128, cp=3, hp=-4, **TWO), "pistol_cross", (.12, .40, 1.22), (0, 1., -.02), (0, 0, -1), ew=1.6, layer=E.skin["dex"], vest=True)
    e = (-1.45, -4.9, .80)
    L = [((2.75, 1.6, .55), 2.2, (.8, .2, 1.1), .3), ((.65, 4.7, 2.7), 2.4, (.35, .38, .45), .3), ((-2.6, -2.2, 2.2), 5., (.8, .95, 1.3), .5)]
    sp = [dict(p=(9., 15, 12.), d=(-.55, -1, -.80), a=52, r=38, c=(230, 290, 420), soft=.8)]
    return fr(S, cam(e, (.35, 4.4, 1.72), 41, 1.5, 12, 8.), dem + [J, D], wj + wd, L=(.25, .8, .55), spots=sp, lights=L, glow=np.vstack([rain(1., np.array(e)), fx.bolt((-2., 90., 60.), (-9., 90., 8.), 1., amp=2.6, w=.10, col=(16, 20, 30), n=16, seed=4), fx.bolt((-6.6, 90., 34.), (-15., 90., 20.), 1., amp=1.6, w=.05, col=(7, 9, 14), n=9, seed=8)]), smoke=fog(50, (-6, 4, .05), (6, 11, .4), (.8, 1.7), (.05, .06, .08), .22, 6), post=dict(expo=1.0, con=.2, shad=(0, .001, .004)))


CITY = dict(ROOM, name="city", sky="city", emk=1., blk=3.0, skyc=(.035, .042, .066), gnd=(.020, .018, .018), fogc=(.030, .030, .042), haze=.004, fog=.0022, svol=1., ssr=1.0, shafts=.4, sh1=60., offl=1.)
MOON = dict(sun=(.26, .33, .54))


def halos(off=None, k=1., size=.55, far=260., eye=None):
    """Сияние вокруг фонарей и вывесок (гаснет вместе с ними)."""
    q = [(p, c) for p, c, w in E.lamps["city"]]
    p, c = np.array([a for a, _ in q]), np.array([b for _, b in q])
    w = np.ones(len(p))
    if off is not None and off[3]:
        g = p[:, :2] if abs(off[3]) < 1.5 else np.floor(p[:, :2] / 20) * 20 + 10
        w = np.clip((np.sign(off[3]) * (np.hypot(*(g - np.array(off[:2])).T) - off[2]) + 1.5) / 3, 0, 1)
    p = p + (0, 0, .55)
    d = np.linalg.norm(p - (np.array(eye) if eye is not None else p), axis=1)
    m = (w > .02) & (d < far)
    n = m.sum()
    return np.hstack([p[m], np.full((n, 1), size), np.zeros((n, 4)), c[m] * w[m, None] * k, np.zeros((n, 1))])


def aerial(r=0.):
    """Город сверху: волна темноты идёт от окраины к зданию ФБР, дома гаснут целиком."""
    E.need("city")
    off = (-210., 330., 322. + r, 2)
    S = dict(CITY, **MOON, off=off, blk=9., skyc=(.066, .082, .130), fogc=(.040, .042, .062), fog=.0016)
    e = (-62., -138., 88.)
    return fr(S, cam(e, (2., 18., 6.), 42), [], [], L=(-.5, -.35, .8), spots=[dict(p=(-34., -6., 26.), d=(.74, .66, -.10), a=80, r=90, c=(1300, 1080, 780), soft=.9), dict(p=(20., -8., 30.), d=(-.42, .90, -.04), a=90, r=90, c=(1300, 1080, 780), soft=.9)], glow=halos(off, .55, .8, 400.), post=dict(expo=1.5, con=.16, shad=(0, .001, .004)))


def street():
    """Полицейский у машины кричит в рацию, в конце проспекта уже темно."""
    E.need("city")
    off = (0., 60., 66., 1)
    S = dict(CITY, off=off)
    C, wc, _ = man("std", dict(x=-1.05, y=-28.6, yaw=2, hy=-20, hp=-4, hr=-4, cp=4, alp=14, alo=16, alb=34), "radio", (.36, .42, 1.00), (-.16, -.10, .98), (0, 1, 0), layer=E.skin["cop"])
    G = [C]
    for i, (x, y, k) in enumerate(((-1.9, -3.4, "man1"), (.6, -4.6, "man4"), (-3.4, 1.2, "man2"), (3.0, -1.0, "man7"), (-.7, 1.8, "agent3"), (-5.2, 3.6, "man5"), (1.6, 4.4, "man3"))):      # искажённые в темноте
        c, _, _ = man("std", dict(x=x, y=y, yaw=(-9, 6, 14, -12, 2, 20, -6)[i], hr=(24, -28, 18, 30, -22, 26, -30)[i], hp=8, cp=10, alp=(4, 22, -6, 12, 30, 2, 10)[i], arp=(16, 2, 26, -4, 8, 20, 4)[i], alb=20, arb=14), layer=E.skin[k + "_evil"], eyes=3.)
        G.append(c)
    G += [F.demon(k, x, y, yaw, eyes=7.) for k, x, y, yaw in ((1, -4.6, 8.6, 6), (0, -2.0, 7.6, 3), (3, .9, 8.8, 0), (2, 3.6, 7.4, -6))]      # и четверо позади
    e = (-3.3, -34.2, 1.25)
    sp = [dict(p=(-4.6, -33.2, 3.6), d=(3.5, 4.6, -2.3), a=30, r=14, c=(34, 28, 20), soft=.9)]
    L = [((1.2, -25.2, 2.5), 7., (.35, .45, 2.6), .3), ((2.9, -24.0, 2.5), 6., (1.6, .12, .10), .3)]
    return fr(S, cam(e, (.9, -22., 1.75), 46, 0, 10, 9.), G, wc, spots=sp, lights=L, L=(-.5, -.35, .8), glow=np.vstack([rain(1., np.array(e), 2200, k=.8), halos(off, .10, .9, 90., e)]), smoke=fog(30, (-8, -20, .1), (8, 4, .7), (1.0, 2.4), (.03, .035, .05), .20, 6), post=dict(expo=1.1, con=.2, shad=(0, .001, .004)))


def fbi():
    """Здание ФБР с угла перекрёстка, 1DEX1 и Джони идут к входу."""
    E.need("city")
    e = (-46.8, -3.6, 1.55)
    A, wa, _ = man("std", dict(x=-42.6, y=.4, yaw=140, hy=-10, foot=0., lrp=20, llp=-18, llb=20, alp=20, alo=6, alb=16), "pistol", (.34, .12, .90), (0, .62, -.78), (0, -.8, -.6), ew=1., layer=E.skin["dex"], vest=True)
    B, wb, _ = man("std", dict(x=-40.6, y=-.9, yaw=146, hy=18, foot=0., lrp=-18, lrb=20, llp=20, alp=-18, alo=6, alb=16), "jonypistol", (.34, .10, .90), (0, .62, -.78), (0, -.8, -.6), ew=1., layer=E.skin["jony"], vest=True)
    sp = [dict(p=(-47., -3., 10.), d=(.60, .74, .10), a=84, r=70, c=(520, 430, 310), soft=.9), dict(p=(-14., 1.5, 9.), d=(.52, .82, .16), a=96, r=60, c=(330, 270, 190), soft=.9)]      # прожекторы на фасад
    li = [((-44.6, -2.2, 3.0), 7., (5.5, 4.9, 4.0), .4), ((-39., 2.6, 2.4), 5., (1.6, 2.2, 4.2), .4)]
    return fr(dict(CITY, skyc=(.055, .066, .100)), cam(e, (-9., 24., 12.0), 68), [A, B], wa + wb, L=(-.5, -.35, .8), spots=sp, lights=li,
              glow=np.vstack([rain(1., np.array(e), 1800, k=.6), halos(None, .10, .9, 90., e)]), post=dict(expo=1.5, con=.16, shad=(0, .001, .004)))


def mute():
    """Молчун с божьим мечом один против четверых перед ФБР."""
    E.need("city")
    S = dict(CITY, off=(0., -60., 57., 1))
    C, wc, s = man("mute", dict(x=.55, y=-13.2, yaw=-6, hy=4, hp=2, cp=2, sf=.35, alp=40, alo=10, alt=56, alb=74), "godsword", (.50, .30, .98), (.10, .10, .99), (1, 0, -.1), ew=1.2, sway=(4, 7, 10, 14))
    m = F.shield(LOG[-1][1], low=3.4)
    ARMS.append(("shield", m, LOG[-1][0]))
    gl, li = guns.aura(wc[0][1], 1., .6)
    e = (.1, -19.6, .70)
    D = [F.demon(k, x, y, yaw, eyes=6.) for k, x, y, yaw in ((1, -5.9, -1.2, 18), (0, -3.0, .8, 8), (3, 4.6, 2.6, -12), (2, 5.3, -3.6, -26))]
    sp = [dict(p=(0., 13., 6.5), d=(0, -1, -.30), a=110, r=34, c=(120, 128, 170), soft=.8), dict(p=(-3.2, -19., 3.6), d=(.62, .92, -.38), a=44, r=14, c=(34, 30, 24), soft=.8)]
    return fr(S, cam(e, (.35, -13., 1.80), 47, 0, 11, 6.6), [C] + D, wc + [("shield", m)], L=(-.5, -.35, .8), spots=sp, lights=li + [((-.9, -16., 1.6), 4., (.9, .84, .76), .4)],
              glow=np.vstack([rain(1., np.array(e), 2400, k=.8), halos(S["off"], .10, .9, 90., e), gl]), smoke=fog(50, (-9, -6, .1), (9, 9, 1.4), (1.2, 3.0), (.10, .10, .13), .26, 6), post=dict(expo=1.2, con=.2, shad=(0, .001, .004)))


ALL = dict(archive=archive, lift=lift, duo=duo, faces=faces, call=call, vent=vent, roof=roof, bath=bath, aerial=aerial, street=street, fbi=fbi, window=window, mute=mute, hand=hand)
