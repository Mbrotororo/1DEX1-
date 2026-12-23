"""Первые кадры фильма: архив, лифт, напарники."""
import numpy as np
import fx
import figure as F
import blood
import assets as A_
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


# дробовик в двух руках: правая на рукояти у спуска, левая на цевье снизу. (хват, ствол, низ оружия, левая рука вдоль ствола, поза)
CARRY = dict(sg_master=((.15, .33, 1.02), (-.80, .13, .58), dict(twy=.46, twz=.10, twx=.09)),
             sg_cook=((.10, .35, 1.06), (-.80, .20, .56), dict(twy=.35, twz=.10, twx=.09)),
             sg_teach=((.17, .32, 1.00), (-.72, .10, .69), dict(twy=.52, twz=.10, twx=.09)))
AIM = dict(sg_master=((.12, .37, 1.10), (0, 1., .0), dict(twy=.36, twz=.09, cy=24)),
           sg_cook=((.12, .33, 1.10), (0, 1., .02), dict(twy=.32, twz=.09, cy=22)),
           sg_teach=((.14, .43, 1.10), (0, 1., .0), dict(twy=.36, twz=.09, cy=16)))


def gunner(model, d, how=CARRY, tilt=0., **k):
    """Крестоносец с дробовиком в двух руках. tilt — ствол выше (+) или ниже (−)."""
    w = "sg_" + model
    g, D, t = how[w]
    D = np.array(D, float) + (0, 0, tilt)
    E_ = (-.58, 0, -.80) if how is CARRY else (0, 0, -1)
    return man(model, dict(t, **{**d, "tw": 1.}), w, g, D, E_, ew=1.6, **k)


def cop(k, d, w="pistol", grip=(.13, .40, 1.22), D=(0, 1., .0), two=True, **kw):
    """Полицейский: пистолет двумя руками."""
    return man("std", dict(TWO, **d) if two else d, w, grip, D, (0, 0, -1), ew=1.6, layer=E.skin[k], **kw)


def me(d, w=None, grip=None, D=None, edge=None, lean=0., hip=None, eye=(0, -2.6, 28.2), **k):
    """1DEX1 от первого лица: тело с руками и ногами без головы. lean — откинуться назад (сидит, лежит), hip — высота таза.
    → (запись, оружие, место глаз, решение)."""
    C, W, s = man("std", d, w, grip, D, edge, ew=1.6, layer=E.skin["dex"], vest=True, **k)
    M, a = s["M"][0], np.radians(d.get("yaw", 0.))
    if lean:
        f, n = np.array([np.sin(a), -np.cos(a), 0]), np.array([0, 0, 1.])
        n = np.cross(n, -f)
        t = np.radians(lean)
        X = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0]])
        T = np.eye(4)
        T[:3, :3] = np.eye(3) + np.sin(t) * X + (1 - np.cos(t)) * X @ X
        p = (M[A_.HIPS] @ np.array([0, 0, 12, 1.]))[:3]
        T[:3, 3] = p * (1, 1, 0) + (0, 0, hip) - T[:3, :3] @ p
        s["M"][0] = T @ M
        if w:
            s["W"][0] = T @ s["W"][0]
            W = [(w, s["W"][0])]
            ARMS[-1] = (w, s["W"][0], LOG[-1][0])
    e = (s["M"][0][A_.HEAD] @ np.append(np.array(eye, float), 1))[:3]
    for q in C:
        q["M"] = np.array(s["M"][0])
        q["M"][A_.HEAD] = 0
    return C, W, e, s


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


def lift(pov=False):
    S = dict(ROOM, name="lobby", haze=.020, svol=1.15, emk=1., blk=0., gnd=(.010, .010, .012))
    C, W = [], []

    def add(*a, **k):
        c, w, _ = man(*a, **k)
        C.append(c), W.extend(w)
    for k, d in (("master", dict(x=-.72, y=7.45, yaw=6, cp=2, hy=-4)), ("cook", dict(x=-2.02, y=8.0, yaw=16, hy=-8)), ("teach", dict(x=2.02, y=8.0, yaw=-8, hy=4))):
        c, w, _ = gunner(k, d, sway=(3, 6, 8, 10))
        C.append(c), W.extend(w)
    add("mute", dict(x=.66, y=7.6, yaw=-3, hy=3, alp=44, alo=4, alt=66, alb=78), "godsword", (.38, .38, 1.26), (.20, .87, -.445), (1, 0, 0), ew=1.2, sway=(3, 5, 7, 10))
    gl, li = guns.aura(W[-1][1], 1., .42)
    m = F.shield(LOG[-1][1], low=3.4)
    W.append(("shield", m)), ARMS.append(("shield", m, LOG[-1][0]))
    sp = [dict(p=(0, 10.7, 3.75), d=(0, -1, -.62), a=128, r=22, c=(74, 58, 36), soft=.6), dict(p=(-3.6, 1.0, 3.4), d=(.44, .88, -.34), a=46, r=18, c=(46, 50, 60), soft=.8)]
    L = [((0, 10.2, 3.2), 5., (2.6, 2.0, 1.25), .4), ((0, 7.4, 3.45), 2.4, (.9, .06, .04), .2), ((1.7, 4.0, 1.7), 7.5, (1.9, 1.8, 1.72), .5), ((-2.2, 4.6, 1.9), 6., (.7, .8, 1.05), .5)]
    sm = fog(80, (-4, 3.5, .02), (4, 10.5, .25), (.5, 1.2), (.040, .035, .030), .22, 4)
    if pov:
        A, wa, e, _ = me(dict(x=.05, y=3.0, yaw=180, lrp=52, llp=60, lrb=24, llb=10, alp=66, alo=26, alt=30, alb=52), "pistol", (.40, .38, 1.02), (-.25, .92, .30), (0, .3, -.95), lean=36, hip=.16)
        L.append((tuple(e + (0, .3, .5)), 2.2, (.55, .50, .42), .5))
        return fr(S, cam(e, (.0, 8.0, 1.20), 62, -2, 5, 5.), C + [A], W + wa, spots=sp, lights=L + li, smoke=sm, glow=np.vstack([gl, fx.motes(1., tuple(e), (0, 1, .05), col=(1., .8, .55), k=.8)]), post=dict(expo=1.1, con=.2, shad=(0, .001, .004)))
    return fr(S, cam((-.05, 1.9, .44), (.02, 8.0, 1.16), 38, 0, 12, 5.7), C, W, spots=sp, lights=L + li, smoke=sm, glow=np.vstack([gl, fx.motes(1., (0., 1.9, .70), (0, 1, .05), col=(1., .8, .55), k=.8)]), post=dict(expo=1.1, con=.2, shad=(0, .001, .004)))


def knights():
    """Трое с дробовиками целятся: видно, как руки держат оружие."""
    S = dict(ROOM, name="lobby", haze=.016, svol=1., emk=1., blk=.6, skyc=(.05, .052, .058), gnd=(.03, .03, .03))
    C, W = [], []
    for k, d, h, t in (("cook", dict(x=-1.75, y=-.4, yaw=38), AIM, .0), ("master", dict(x=0., y=0., yaw=34, hp=2), AIM, .0), ("teach", dict(x=1.7, y=.35, yaw=30, hp=2), AIM, .0)):
        c, w, _ = gunner(k, dict(d, hy=-d["yaw"] * .35, sf=.3), h, t, sway=(3, 6, 8, 10))
        C.append(c), W.extend(w)
    sp = [dict(p=(-3.6, -5.0, 3.6), d=(.62, .70, -.44), a=74, r=16, c=(62, 56, 46), soft=.8), dict(p=(2.8, 3.2, 3.7), d=(-.4, -.9, -.5), a=80, r=14, c=(44, 52, 72), soft=.8)]
    L = [((-1.2, -4.4, 1.7), 5., (.9, .84, .76), .5)]
    return fr(S, cam((.9, -5.0, 1.42), (.16, -.1, 1.12), 41, 0, 14, 5.), C, W, spots=sp, lights=L, post=dict(expo=1.1, con=.2, shad=(0, .001, .003)))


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
    for k, d in (("cop4", dict(x=.55, y=-23.0, yaw=176, sf=.4)), ("cop8", dict(x=-1.05, y=-20.6, yaw=184, sf=.4)), ("cop11", dict(x=3.95, y=-26.0, yaw=172)), ("cop5", dict(x=-4.9, y=-24.7, yaw=178)),
                 ("cop9", dict(x=-3.1, y=-25.0, yaw=188, sf=.3)), ("cop10", dict(x=4.6, y=-20.6, yaw=184, sf=.4))):
        a, w, _ = cop(k, d)
        G.append(a), wc.extend(w)
    for i, (x, y, k) in enumerate(((-1.9, -3.4, "man1"), (.6, -4.6, "man4"), (-3.4, 1.2, "man2"), (3.0, -1.0, "man7"), (-.7, 1.8, "agent3"), (-5.2, 3.6, "man5"), (1.6, 4.4, "man3"))):      # искажённые в темноте
        c, _, _ = man("std", dict(x=x, y=y, yaw=(-9, 6, 14, -12, 2, 20, -6)[i], hr=(24, -28, 18, 30, -22, 26, -30)[i], hp=8, cp=10, alp=(4, 22, -6, 12, 30, 2, 10)[i], arp=(16, 2, 26, -4, 8, 20, 4)[i], alb=20, arb=14), layer=E.skin[k + "_evil"], eyes=3.)
        G.append(c)
    G += [F.demon(k, x, y, yaw, eyes=7.) for k, x, y, yaw in ((1, -4.6, 8.6, 6), (0, -2.0, 7.6, 3), (3, .9, 8.8, 0), (2, 3.6, 7.4, -6))]      # и четверо позади
    e = (-3.1, -34.6, 2.15)
    sp = [dict(p=(-4.6, -33.2, 3.6), d=(3.5, 4.6, -2.3), a=30, r=14, c=(34, 28, 20), soft=.9)]
    L = [((1.2, -25.2, 2.5), 7., (.35, .45, 2.6), .3), ((2.9, -24.0, 2.5), 6., (1.6, .12, .10), .3), ((-1.6, -30.6, 2.9), 8., (1.5, 1.35, 1.1), .5)]
    return fr(S, cam(e, (.9, -22., 1.75), 46, 0, 10, 9.), G, wc, spots=sp, lights=L, L=(-.5, -.35, .8), glow=np.vstack([rain(1., np.array(e), 2200, k=.8), halos(off, .10, .9, 90., e)]), smoke=fog(30, (-8, -20, .1), (8, 4, .7), (1.0, 2.4), (.03, .035, .05), .20, 6), post=dict(expo=1.1, con=.2, shad=(0, .001, .004)))


def police():
    """Глазами демонов: тринадцать полицейских держат проспект."""
    E.need("city")
    S = dict(CITY, off=(0., 40., 52., 1), blk=3.4)
    G, W = [], []
    P = [("cop4", -.80, -18.6, 178, 0), ("cop8", .62, -19.0, 182, 0), ("cop2", 2.98, -18.9, 190, 0), ("cop12", 4.9, -24.0, 192, 1), ("cop9", -4.3, -19.0, 170, 0), ("cop10", -2.45, -18.9, 174, 0),
         ("cop3", -4.7, -24.6, 174, 1), ("cop6", -3.2, -25.3, 178, 1), ("cop5", -1.35, -24.4, 180, 1), ("cop7", 2.9, -27.2, 184, 1), ("cop11", .10, -25.6, 184, 1), ("cop13", 1.2, -27.0, 182, 1)]
    for i, (k, x, y, yaw, back) in enumerate(P):
        a, w, _ = cop(k, dict(x=x, y=y, yaw=yaw, sf=(.0, .4, .25)[i % 3], cp=(0, 4, 2)[i % 3], hp=(-6, -3, -8)[i % 3], hr=(0, 5, -4)[i % 3]), D=(0, 1., .05))
        G.append(a), W.extend(w)
    c, w, _ = man("std", dict(x=1.98, y=-18.4, yaw=192, hy=-10, hp=-6, alp=62, alo=10, alb=30), "radio", (.34, .40, 1.06), (-.16, -.10, .98), (0, 1, 0), layer=E.skin["cop"])      # старший кричит в рацию
    G.append(c), W.extend(w)
    D = [F.demon(0, 3.75, -14.9, 176, dict(armR=(-30, 26, 0), armL=(-34, -30, 0)))]
    e = (.45, -8.3, 2.55)
    sp = [dict(p=(-2.6, -10.6, 5.2), d=(.26, -.90, -.44), a=74, r=26, c=(330, 318, 296), soft=.8), dict(p=(3., -34., 6.), d=(-.2, .95, -.30), a=80, r=34, c=(170, 140, 108), soft=.8)]
    L = [((-3.0, -21.8, 2.6), 7., (2.8, .18, .14), .3), ((2.1, -24.2, 2.6), 7., (.35, .5, 3.4), .3), ((4.3, -30.9, 2.6), 6., (2.4, .18, .14), .3), ((2.0, -12.0, 3.2), 5.5, (5.5, 6.0, 7.6), .5)]
    return fr(S, cam(e, (.35, -20., 1.42), 38, 0, 9, 10.6), G + D, W, spots=sp, lights=L, L=(-.5, -.35, .8), glow=np.vstack([rain(1., np.array(e), 2200, k=.7), halos(S["off"], .10, .9, 90., e)]),
              smoke=fog(30, (-8, -18, .1), (8, -11, .8), (1.0, 2.4), (.05, .05, .06), .20, 6), post=dict(expo=1.25, con=.2, shad=(0, .001, .004)))


def lie(ent, x, y, yaw, down=False, roll=0.):
    """Уложить тело на пол: на спину или лицом вниз."""
    s = 1 if down else -1
    T = np.eye(4)
    T[:3, :3] = models.rot("z", yaw) @ models.rot("x", 90 * s) @ models.rot("z", roll)
    T[:3, 3] = (x, y, 2.3 * F.PX)
    for q in ent:
        M = np.array(q["M"], float)
        M[A_.HEAD] = M[A_.HEAD] @ np.array([[1, 0, 0, 0], [0, 1, 0, 2.1 * s], [0, 0, 1, 0], [0, 0, 0, 1.]])
        q["M"] = T @ M
    return ent


def dead(k, x, y, yaw, down=False, **d):
    """Погибший полицейский: сам по себе, вне проверки стоячих тел."""
    s, p = F.human(dict(N0, x=0., y=0., yaw=0., **d))
    return lie(F.ent(BODY(E.skin[k]), s, p, layer=E.skin[k], eyes=0.), x, y, yaw, down)


def slash(o, u, v, a0, a1, r0=1.9, r1=2.62, col=(1., .74, .34), k=1.):
    """След меча: лента-дуга вокруг кулака o в плоскости (u, v) от угла a0 до a1 (градусы), ярче к концу и к острию."""
    o, u, v = (np.array(q, float) for q in (o, u, v))
    n = 40
    A = np.radians(np.linspace(a0, a1, n + 1))
    f = np.linspace(0, 1, n + 1) ** 1.8 * .85 * k
    out = []
    for i in range(n):
        w = [(i, r0, 0.), (i, r1, 1.), (i + 1, r1, 1.), (i + 1, r0, 0.)]
        for j in (0, 1, 2, 0, 2, 3):
            m, R, y = w[j]
            out.append([*(o + (u * np.cos(A[m]) + v * np.sin(A[m])) * R), *col, f[m], m / n, y])
    return np.array(out)


def cut():
    """Крыша: Молчун отрубает Обломку руку божьим мечом."""
    S = dict(ROOM, name="roof", sky="storm", emk=1., blk=.6, off=(0, 0, 200, 1), sun=(1.2, 1.5, 2.1), skyc=(.075, .092, .125), gnd=(.018, .020, .026), fogc=(.030, .036, .050), haze=.012, fog=.010, svol=1., ssr=1.0, skyg=2.2)
    C, wc, s = man("mute", dict(x=-1.35, y=0., yaw=84, hy=-8, hp=-12, cp=8, cy=-10, sf=.5, alp=30, alo=22, alt=50, alb=80), "godsword", (.30, .34, 1.42), (.02, .66, .75), (0, -.75, .66), ew=1., sway=(10, 16, 20, 24))
    m = F.shield(LOG[-1][1], low=3.4)
    ARMS.append(("shield", m, LOG[-1][0]))
    W = wc[0][1]
    gl, li = guns.aura(W, 1., .55)
    ang = dict(pelvis=(2, 0, 0), chest=(4, 0, 0), head=(-14, 6, 34), armR=(-100, 6, 0), armL=(12, -34, 0), foreL=(-40, 0, 0), thighR=(-34, 0, 0), shinR=(40, 0, 0), thighL=(22, 0, 0), shinL=(18, 0, 0))
    stump = lambda D: (D[0]["M"][F.BI["armR"]] @ np.array([-8.6, 0, 22.4, 1.]))[:3]      # noqa: E731
    st = stump(F.demon(3, 0, 0, -78, ang))
    b = W[:3, 3] + W[:3, 1] / np.linalg.norm(W[:3, 1]) * np.linspace(.6, 2.4, 60)[:, None]      # клинок: точка на высоте среза
    b = b[np.abs(b[:, 2] - st[2]).argmin()]
    D = F.demon(3, *(b - st + (.06, 0, 0))[:2], -78, ang, grip=.0, eyes=6.)
    z = -np.array([.80, -.14, -.58])
    z /= np.linalg.norm(z)
    y = np.cross(z, (0, 0, 1.))
    y /= np.linalg.norm(y)
    R = np.stack([np.cross(y, z), y, z], 1)
    at = np.array([.02, -1.55, 1.42])
    L, B = blood.boss_sever(D, "foreR", at, R)
    st = stump(D)
    sp_ = lambda *a, **k: B.extend(blood.spray(*a, tone="dark", **k))      # noqa: E731
    sp_(st, (-1.6, -.5, 4.4), 520, spread=.34, t=.17, dt=.12, seed=1)
    sp_(st, (-3.6, -.7, .6), 620, spread=.36, t=.24, dt=.22, seed=2)
    sp_(at, at - st + np.array([-1.6, -.3, 1.4]), 260, spread=.5, t=.15, dt=.14, seed=3)
    sp_(st, (-2.2, -.9, 1.2), 500, spread=.7, t=1.3, dt=.5, seed=4)
    B += blood.pool(.75, -.75, .34, seed=5, tone="dark") + blood.pool(-.1, -1.5, .16, seed=6, tone="dark")
    e = (-.35, -5.9, 1.0)
    f = np.array([np.sin(np.radians(84)), -np.cos(np.radians(84)), 0])
    L_ = [((st[0] - .5, st[1] - 1.2, st[2]), 3., (1.5, 1.1, .6), .4), ((-1.0, -2.6, 1.8), 4.5, (.8, .8, .85), .5), ((1.2, -2.8, 3.0), 5., (1.9, 2.1, 2.7), .5)]
    sp = [dict(p=(9., 13, 11.), d=(-.60, -1, -.80), a=52, r=38, c=(230, 290, 420), soft=.8)]
    return fr(S, cam(e, (.45, 0., 1.80), 46, -2, 10, 5.8), [C, D, L], wc + [("shield", m)], L=(.25, .8, .55), spots=sp, lights=li + L_, debris=np.array(B),
              glow=np.vstack([rain(1., np.array(e)), fx.bolt((-20., 90., 66.), (-27., 90., 12.), 1., amp=2.6, w=.10, col=(16, 20, 30), n=16, seed=4), gl]), ribbon=slash(W[:3, 3], f, (0, 0, 1), -24, 47), post=dict(expo=1.15, con=.2, shad=(0, .001, .004)))


def fallen():
    """Проспект после боя: полицейские лежат, один ещё стреляет."""
    E.need("city")
    S = dict(CITY, off=(0., 40., 52., 1), blk=3.2)
    AR, AL, HD = A_.ARM_R, A_.ARM_L, A_.HEAD
    G, W, B = [], [], []
    a = dead("cop10_blood", 1.75, -18.6, 250, arp=10, aro=30, alp=30, alo=44, alb=30, lrp=8, llp=-6, hy=30)      # без правой руки
    z = np.array([.42, .90, .05])                                  # ось руки: срез к камере
    z /= np.linalg.norm(z)
    y = np.cross(z, (0, 0, 1.))
    y /= np.linalg.norm(y)
    at = np.array([-.62, -16.95, 2.1 * F.PX])
    p, c = blood.sever(a, AR, at, np.stack([np.cross(y, z), y, z], 1), bend=.35)
    G += [a, p]
    B += c
    G.append(dead("cop2_blood", -2.15, -18.4, 205, True, arp=150, aro=20, alp=20, alo=40, hy=50))
    G.append(dead("cop7_blood", 3.3, -20.6, -30, arp=20, aro=60, alp=120, alo=30, hy=-40))
    G.append(dead("cop5_blood", .75, -21.6, 150, True, arp=60, aro=30, alp=100, alo=30, hy=-60))
    # выпавший пистолет рядом с рукой
    w = np.eye(4)
    w[:3, :3] = models.rot("z", 40) @ np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]]).T
    w[:3, 3] = (.22, -16.9, .045)
    W.append(("pistol", w))
    k, wk, _ = cop("cop3_blood", dict(x=-.95, y=-19.7, yaw=-34, sf=.35, cp=4, hp=-10, hy=10), grip=(.13, .40, 1.24), D=(0, .98, .16))
    G.append(k), W.extend(wk)
    mz = (wk[0][1] @ np.array([0, .46, -.03, 1.]))[:3]
    d = wk[0][1][:3, 1]
    G += [F.demon(0, .35, -24.6, 184, dict(armR=(-46, 30, 0), foreR=(-40, 0, 0), armL=(-40, -34, 0), foreL=(-30, 0, 0)), eyes=7.), F.demon(2, -2.75, -22.4, 196, z=1.92, eyes=7.)]
    b = lambda *q, **k: B.extend(blood.pool(*q, **k))               # noqa: E731
    b(1.35, -18.2, .60, seed=1), b(-.40, -16.55, .30, seed=2), b(-2.1, -18.0, .50, seed=3), b(3.2, -20.4, .45, seed=4), b(.8, -21.4, .45, seed=5)
    b(.45, -17.4, .22, seed=6, stretch=(3.0, .5), ang=-43)
    B += blood.spray((1.3, -18.4, .5), (-3.0, 2.6, 1.6), 420, spread=.6, t=2., dt=.2, seed=7, size=(.007, .018))
    B += blood.spray((-2.1, -18.6, .7), (1.5, 1.8, 1.4), 300, spread=.8, t=2., dt=.2, seed=8, size=(.007, .018))
    e = (-.10, -14.2, .95)
    fl = [np.array([[*mz, .16, 0, 0, 0, 0, 5., 3.4, 1.5, 0], [*(mz + d * .12), .06, *(d * .16), 0, 9., 6.5, 3., 0], [*mz, .5, 0, 0, 0, 0, .5, .32, .14, 0]])]
    sp = [dict(p=(-2.0, -13.0, 4.4), d=(.24, -.90, -.62), a=74, r=22, c=(110, 106, 100), soft=.8), dict(p=(2., -36., 6.), d=(-.15, .95, -.28), a=80, r=34, c=(150, 126, 98), soft=.8)]
    L = [((-3.0, -21.8, 2.6), 7., (2.8, .18, .14), .3), ((2.1, -24.2, 2.6), 7., (.35, .5, 3.4), .3), (tuple(mz + d * .2), 5., (3.2, 2.2, 1.), .3)]
    return fr(S, cam(e, (-.05, -20.6, 1.32), 48, 0, 14, 4.4), G, W, spots=sp, lights=L, L=(-.5, -.35, .8), debris=np.array(B), glow=np.vstack([rain(1., np.array(e), 2200, k=.7), halos(S["off"], .10, .9, 90., e), *fl]),
              smoke=fog(30, (-8, -28, .1), (8, -20, .8), (1.0, 2.4), (.05, .05, .06), .22, 6), post=dict(expo=1.25, con=.2, shad=(0, .001, .004)))


def burning(D, S="L", t=0., up=(0, 0, 1.), k=1.):
    """Папка 667 горит в кисти демона: → (оружие, огонёк-частицы, свет, середина папки)."""
    w = F.leaf(D, S)
    up = np.array(up, float)
    u = up * .8 + w[:3, 1] * .35
    u /= np.linalg.norm(u)
    W = [("folder_burn", w)]
    top = w @ np.array([0, 16.2 * .034, 0, 1.])
    for i, (x, z, s, j) in enumerate(((.012, .0, 1., 0), (-.040, .04, .62, 3))):      # два слоя языков: по краю и поменьше спереди
        m = np.eye(4)
        m[:3, 0], m[:3, 1], m[:3, 2] = w[:3, 0], u * s * k, w[:3, 2] * (.90 if i == 0 else -.66)
        m[:3, 3] = top[:3] + w[:3, 0] * x + w[:3, 2] * z - w[:3, 1] * (.0 if i else .03)
        W.append((f"flame{(int(t * 14) + j) % guns.FN}", m))
    g = np.random.default_rng(4)
    n = 26                                                          # редкие искры над огнём
    v = g.random(n)
    p = top[:3] + w[:3, 2] * g.uniform(-.2, .2, (n, 1)) + u * (.25 + v[:, None] * .8) + g.normal(size=(n, 3)) * .06 * (.4 + v[:, None])
    e = np.hstack([p, g.uniform(.004, .009, (n, 1)), np.zeros((n, 4)), np.array([4., 1.7, .4]) * (1.1 - v)[:, None], np.zeros((n, 1))])
    f = w[:3, 3] + w[:3, 1] * .32
    n_ = -w[:3, 0]                                                  # куда смотрит номер
    L = [(tuple(top[:3] + u * .30 - n_ * .16), 5.5, (3.6, 1.6, .5), .3), (tuple(f + n_ * .80 - w[:3, 1] * .10), 1.5, (.52, .32, .17), .4)]
    return W, e, L, f


def shot():
    """Архив: 1DEX1 отстреливает Хозяину кисть с горящей папкой."""
    S = dict(ROOM, haze=.036, svol=1.7, emk=.0)
    D = F.demon(0, .55, 5.4, 4, dict(chest=(4, -10, 0), head=(-8, -16, 10), armL=(-50, -40, 0), foreL=(-62, 0, 0), armR=(-24, 20, 0), foreR=(-30, 0, 0), thighR=(-24, 6, 0), shinR=(30, 0, 0), footR=(-8, 0, 0), **F.pinch("L")), grip=.75, eyes=6.)
    A, wa, s = man("std", dict(x=-.95, y=1.2, yaw=170, hp=-8, cp=4, hy=-6, **TWO), "pistol_cross", (.12, .40, 1.26), (-.10, 1., .16), (0, 0, -1), ew=1.6, layer=E.skin["dex"], vest=True)
    M = D[0]["M"]
    wr = (M[F.BI["foreL"]] @ np.array([8.6, 0, 11., 1.]))[:3]
    at = wr + (.34, -.42, .05)
    R = models.rot("y", 24) @ models.rot("x", 12) @ np.array([[0, 1., 0], [1, 0, 0], [0, 0, -1]])      # пальцы вверх, номер к камере, кисть кувыркается
    P, B = blood.boss_sever(D, "handL", at, R)
    B += blood.spray(wr, (2.0, -1.4, 1.8), 620, spread=.6, t=.17, dt=.15, seed=1, tone="dark")
    B += blood.spray(wr, (.6, -1.0, 1.0), 320, spread=.6, t=.9, dt=.8, seed=2, tone="dark")
    B += blood.spray(at, (.8, -.4, .2), 200, spread=.9, t=.14, dt=.12, seed=3, tone="dark")
    B += blood.pool(wr[0] + .2, wr[1] - .4, .22, seed=4, tone="dark")
    wf, fire, lf, f = burning(P, t=.3, up=(.30, .1, 1.))
    m = wa[0][1]
    mz, d = (m @ np.array([0, .46, -.03, 1.]))[:3], wr - (m @ np.array([0, .46, -.03, 1.]))[:3]
    u = d / np.linalg.norm(d)
    x, y_ = m[:3, 0] / np.linalg.norm(m[:3, 0]), m[:3, 2] / np.linalg.norm(m[:3, 2])
    fl = [[*mz, .10, 0, 0, 0, 0, 1.6, 4., 6.5, 0], [*mz, .34, 0, 0, 0, 0, .16, .42, .7, 0], [*(mz + d / 2), .011, *d, 0, 1.2, 3., 4.6, 0], [*(mz + d / 2), .05, *d, 0, .08, .22, .36, 0], [*wr, .16, 0, 0, 0, 0, 1.2, 3., 4.4, 0]]
    fl += [[*(mz + v * .09), .016, *(v * .2), 0, 1.4, 3.4, 5.4, 0] for v in (x, -x, y_, -y_)] + [[*(mz + u * .12), .035, *(u * .26), 0, 1.6, 4., 6.5, 0]]      # вспышка крестом
    fl = np.array(fl, float)
    sp = [dict(p=(0.2, 15.5, 4.2), d=(-.02, -1, -.24), a=86, r=30, c=(62, 82, 116), soft=.7), dict(p=(-1.8, -1.4, 3.2), d=(.36, .9, -.22), a=50, r=16, c=(26, 25, 24), soft=.8)]
    L = lf + [(tuple(mz + (0, .1, 0)), 4., (.6, 1.8, 3.), .3), ((-.9, -1.2, 2.2), 3.4, (.5, .55, .7), .5)]
    sm = np.vstack([fog(60, (-2.2, 4, .05), (2.2, 15, .5), (.5, 1.2), (.040, .046, .058), .30, 2)])
    return fr(S, cam((.66, -1.5, 1.30), (.34, 5.4, 1.98), 44, 1, 16, 6.3), [D, P, A], wa + wf, spots=sp, lights=L, smoke=sm, debris=np.array(B),
              glow=np.vstack([fire, fl, fx.motes(1., (.55, -1.9, 1.28), (0, 1, .05), col=(1., .7, .4), k=.8)]), post=dict(expo=1.15, con=.18, shad=(0, .001, .004)))


def pov():
    """От лица 1DEX1: архив, пистолет с крестом в двух руках, Хозяин с горящей папкой тянется к камере."""
    S = dict(ROOM, haze=.036, svol=1.7, emk=.0)
    A = dict(chest=(16, -6, 0), head=(-16, -8, 6), armR=(-62, 46, 0), foreR=(-26, 0, 0), thighR=(-30, 6, 0), shinR=(36, 0, 0))
    A.update(F.reach(dict(x=.30, y=5.0, yaw=2, ang=A), "L", (1.34, 3.95, 2.40), tip=(.22, -.15, 1), face=(-.28, -1, -.05), palm=(7.43, .35, 7.8), seed=(-17, 23, 23, -117, -49, -37, -28)))
    D = F.demon(0, .30, 5.0, 2, {**A, **F.pinch("L")}, grip=.35, eyes=6.)
    A, wa, e, _ = me(dict(x=-.05, y=1.0, yaw=180, **TWO), "pistol_cross", (.14, .42, 1.36), (-.12, 1., .16), (0, 0, -1), eye=(0, 3.4, 29.6))
    M = D[0]["M"]
    wf, fire, lf, f = burning(D, t=.1)
    glow = [fire]
    B, L = [], []
    for i, (x, z, k) in enumerate(((-2.2, 30.4, "chest"), (2.6, 28.6, "chest"), (.6, 24.6, "belly"))):      # пробоины светятся голубым, из них течёт
        p = (M[F.BI[k]] @ np.array([x, -4.4 if k == "chest" else -2.8, z, 1.]))[:3]
        glow.append(np.array([[*p, .05, 0, 0, 0, 0, 2., 5., 7., 0], [*p, .22, 0, 0, 0, 0, .10, .30, .46, 0]]))
        L.append((tuple(p + (0, -.18, 0)), 1.4, (.3, 1., 1.6), .2))
        B += blood.spray(p, (.4 - .5 * i, -2.6, .8), 170, spread=.5, t=.30, dt=.30, seed=10 + i, tone="dark")
    B += blood.pool(.5, 3.7, .30, seed=4, tone="dark") + blood.pool(-.1, 3.2, .16, seed=8, tone="dark")
    sp = [dict(p=(0.2, 15.5, 4.2), d=(-.02, -1, -.24), a=86, r=30, c=(62, 82, 116), soft=.7), dict(p=tuple(wa[0][1][:3, 3] + (0, .2, 0)), d=(.10, 1, .10), a=46, r=14, c=(60, 62, 66), soft=.8)]
    L += lf + [(tuple(e + (-.5, -.1, .3)), 2.0, (.5, .58, .75), .5)]
    sm = np.vstack([fog(60, (-2.2, 4, .05), (2.2, 15, .5), (.5, 1.2), (.040, .046, .058), .30, 2)])
    return fr(S, cam(e, (.14, 4.6, 1.92), 62, 0, 4, 3.4), [D, A], wa + wf, spots=sp, lights=L, smoke=sm, debris=np.array(B), glow=np.vstack(glow), post=dict(expo=1.15, con=.18, shad=(0, .001, .004)))


def folder():
    """Крупно: папка 667 горит в кисти Хозяина."""
    f = pov()
    f = f(1.) if callable(f) else f
    w = [m for k, m in f["weapons"] if k == "folder_burn"][0]
    c = w[:3, 3] + w[:3, 1] * .26
    d = np.array(f["cam"]["eye"], float) - c
    d /= np.linalg.norm(d)
    v = d * .86 + np.cross((0, 0, 1.), d) * .42
    v /= np.linalg.norm(v)
    q = dict(f, cam=cam(tuple(c + v * 2.5), tuple(c + (-.22, 0, .02)), 32, 0, 5.6, 2.5), chars=f["chars"][:1], weapons=[x for x in f["weapons"] if x[0] == "folder_burn" or x[0].startswith("flame")],
             lights=f["lights"] + [(tuple(c + v * 1.5 - w[:3, 1] * .3), 2.6, (.34, .30, .28), .4)])
    return lambda t: q


def pov_lift():
    """От лица 1DEX1: сидит на полу, рукой прикрывается от света, в лифте четверо."""
    return lift(True)


def pov_fist():
    """От лица 1DEX1: лежит без оружия, Джони целится в него, один глаз уже свой. Кулак протянут: стукнись."""
    S = dict(ROOM, name="roof", sky="storm", emk=1., blk=.6, off=(0, 0, 200, 1), sun=(1.2, 1.5, 2.1), skyc=(.075, .092, .125), gnd=(.018, .020, .026), fogc=(.030, .036, .050), haze=.012, fog=.010, svol=1., ssr=1.0, skyg=2.2)
    A, _, e, _ = me(dict(x=0., y=-.6, yaw=180, lrp=20, llp=34, lrb=10, llb=30, arp=52, aro=-16, art=0, arb=6, alp=-20, alo=40, alb=10), lean=54, hip=.16)
    J, wj, _ = man("std", dict(x=-.14, y=1.25, yaw=-4, hp=24, hr=9, cp=10, alp=-4, alo=10, alb=14, sf=.4), "jonypistol", (.24, .42, 1.06), (-.12, .90, -.40), (0, -.40, -.90), ew=1.6, layer=E.skin["jony_half"], vest=True, eyes=2.)
    D = F.demon(0, 1.1, 5.6, -8, dict(armR=(-40, 34, 0), armL=(-40, -34, 0)), eyes=6.)
    L = [((-.8, .1, 1.7), 3.4, (2.6, 2.7, 3.2), .4), ((.6, .0, 1.1), 2.6, (1.8, 1.7, 1.7), .5), ((1.1, 5.0, 2.8), 2.6, (.4, .45, .6), .3)]
    sp = [dict(p=(9., 15, 12.), d=(-.55, -1, -.80), a=52, r=38, c=(230, 290, 420), soft=.8)]
    return fr(S, cam(e, (.06, 1.3, 1.28), 60, 3, 4, 1.6), [A, J, D], wj, L=(.25, .8, .55), spots=sp, lights=L,
              glow=np.vstack([rain(1., e, 1800), fx.bolt((-6., 90., 70.), (-14., 90., 14.), 1., amp=2.6, w=.10, col=(16, 20, 30), n=16, seed=4)]), post=dict(expo=1.2, con=.2, shad=(0, .001, .004)))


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


ALL = dict(archive=archive, lift=lift, duo=duo, faces=faces, call=call, vent=vent, roof=roof, bath=bath, aerial=aerial, street=street, fbi=fbi, window=window, mute=mute, hand=hand, knights=knights, police=police, cut=cut, fallen=fallen, shot=shot, pov=pov, folder=folder, pov_lift=pov_lift, pov_fist=pov_fist)
