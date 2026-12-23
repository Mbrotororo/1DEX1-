"""Сцена 8 «Крыша», первая половина: гроза, четверо демонов против четверых крестоносцев."""
import numpy as np
import assets as A_
import blood
import figure as F
import fx
import guns
import models
import play as P
P.scene("8")
import scenes_places as SP                                          # noqa: E402
import scenes_still as SS                                           # noqa: E402
from play import Act, Cam, Dem, Frame, Rigid, Shells, T4, ash, bx, cue, fling, fog, gun, infist, kf, moved, neck, say, spot, ss, twoh, wob      # noqa: E402

RF = dict(SS.ROOM, name="roof", sky="storm", emk=1., blk=.6, off=(0, 0, 200, 1), sun=(1.2, 1.5, 2.1), skyc=(.085, .105, .142), gnd=(.022, .025, .031), fogc=(.030, .036, .050), haze=.008, fog=.007, svol=.7, ssr=1.0, skyg=1.0)
LS = (.25, .8, .55)
T41 = say(41, 5.8, "demon")
T42 = say(42, 40.0)
T43 = say(43, 52.1, "whisper")
T44 = say(44, 55.2, "demon")
T45 = say(45, 61.4)
T46 = say(46, 64.4, "whisper")
# молнии: (время, сила, где в небе x, верх)
BOLT = [(.45, 1.0, -8., 60.), (1.75, .7, 14., 52.), (3.3, 1.3, -2., 64.), (6.9, 1.1, 4., 66.), (9.5, .9, 10., 58.), (10.8, .8, -16., 50.), (13.95, 1.2, -18., 62.), (18.75, 1., 20., 60.), (21.9, 1., -6., 62.), (25.2, .9, 8., 60.), (28.5, .8, -12., 54.), (30.9, 1.4, 0., 66.),
        (34.6, .8, 12., 54.), (37.2, .7, -9., 56.), (42.9, 1., 6., 62.), (47.4, .7, -11., 60.), (54.9, 1.1, -4., 64.), (58.4, .9, 9., 60.)]
for _t, _k, _x, _ in BOLT:
    cue(_t + .12, "гром", .55 * _k, pan=float(np.clip(_x / 24, -.8, .8)))
cue(0., "дождь", .8, d=70.), cue(0., "ветер", .35, d=70.)


def flash(t):
    """Вспышка молнии: резкий удар и два дрожания."""
    k = 0.
    for t0, a, *_ in BOLT:
        x = t - t0
        if 0 <= x < .6:
            k += a * (np.exp(-x * 16) + .75 * np.exp(-max(x - .11, 0) * 14) * (x > .11) + .35 * np.exp(-max(x - .24, 0) * 9) * (x > .24))
    return float(k)


def storm(t, **k):
    g = flash(t)
    return dict(RF, **{**dict(sun=tuple(np.array([1.2, 1.5, 2.1]) * (1 + 2.4 * g)), skyc=tuple(np.array(RF["skyc"]) * (1 + 1.4 * g)), skyg=1.0 + 1.9 * g), **k})


BACK = dict(p=(9., 15., 12.), d=(-.55, -1, -.80), a=52, r=38, c=(230, 290, 420), soft=.8)


def weather(q, t, n=2300, k=1., sky=90.):
    """Дождь, молнии, брызги по крыше, пар."""
    q.gl.append(P.rainy(t, q.c["eye"], n, k=k))
    e, f = np.array(q.c["eye"], float), np.array(q.c["eye"], float)
    del f
    for i, (t0, a, x, h) in enumerate(BOLT):
        if 0 <= t - t0 < .34:
            z = float(np.exp(-(t - t0) * 7)) * a
            for d in SKYD:
                q.gl.append(fx.bolt((x + d[0] * sky, d[1] * sky, h), (x + d[0] * sky - 7, d[1] * sky, 8.), t0, amp=2.6, w=.10, col=tuple(np.array([22, 27, 40]) * z), n=16, seed=i + 2))
                q.gl.append(fx.bolt((x + d[0] * sky - 4, d[1] * sky, h * .55), (x + d[0] * sky - 15, d[1] * sky, 18.), t0, amp=1.7, w=.05, col=tuple(np.array([8, 10, 16]) * z), n=9, seed=i + 40))
    g = np.random.default_rng(int(t * 60) // 4)                      # всплески капель на плитах
    m = 150
    p = np.stack([e[0] + g.uniform(-6, 6, m), e[1] + g.uniform(-6, 6, m), np.full(m, .012)], 1)
    p = p[(np.abs(p[:, 0]) < 12.9) & (np.abs(p[:, 1]) < 12.9)]
    m = len(p)
    q.gl.append(np.hstack([p + (0, 0, .02), np.full((m, 1), .0035), np.zeros((m, 2)), g.uniform(.01, .035, (m, 1)), np.zeros((m, 1)), np.tile([.22, .27, .36], (m, 1)) * k, np.zeros((m, 1))]))


SKYD = [(0, 1)]


def out(q, t, **k):
    p = dict(expo=1.15, con=.2, shad=(0, .001, .004))
    p.update(k)
    return q.out(p, L=LS)


# ------------------------------------------------------- четверо под молнией
def a_reveal():
    """Молния: четверо рогатых на фоне неба, перед ними Джони с фиолетовым пистолетом. Наши выходят на крышу."""
    a, b = -.2, 5.6
    D = [Dem(0, [(a, dict(x=.75, y=2.9, yaw=-3, armR=(-40, 34, 0), foreR=(-34, 0, 0), armL=(-40, -34, 0), foreL=(-34, 0, 0), head=(-10, 0, 0))), (3.2, dict()), (4.6, dict(armR=(-60, 50, 0), armL=(-60, -50, 0), chest=(-8, 0, 0), head=(-18, 0, 0))), (b, dict())]),
         Dem(1, [(a, dict(x=-3.2, y=5.4, yaw=14)), (4., dict(y=4.9))]), Dem(3, [(a, dict(x=4.2, y=5.0, yaw=-12)), (4., dict(y=4.6))]), Dem(2, [(a, dict(x=6.6, y=6.9, yaw=-34, z=4.0)), (3.3, dict(head=(-20, 0, 20))), (b, dict())])]
    J = Act("std", [(a, dict(x=1.35, y=.9, yaw=-6, hr=-9, cp=4, alp=-6, alo=14, alb=20, hold=((.22, .30, .92), (.1, .7, -.6), (0, -.6, -.7), dict(ew=1.6)))), (2.4, dict()), (2.9, dict(hold=((.22, .44, 1.24), (0, 1., -.03), (0, 0, -1), dict(ew=1.6)))), (b, dict(hr=-12))], a, b, w="jonypistol", skin="jony_evil", vest=True, eyes=3., blink=False, seed=2)
    H = [Act("std", [(a, twoh(x=-.75, y=-5.2, yaw=180, foot=1., d=(0, 1, -.2))), (3.0, twoh(y=-3.1)), (b, dict(y=-2.9))], a, b, w="pistol_cross", skin="dex", vest=True, seed=1),
         Act("master", [(a, gun("master", "CARRY", x=-2.5, y=-5.6, yaw=184, foot=1.)), (3.2, dict(y=-3.4)), (b, dict())], a, b, w="sg_master", seed=2), Act("cook", [(a, gun("cook", "CARRY", x=-4.2, y=-5.2, yaw=188, foot=1.)), (3.3, dict(y=-2.9)), (b, dict())], a, b, w="sg_cook", seed=3),
         Act("mute", [(a, dict(x=2.75, y=-5.8, yaw=176, foot=1., hold=((.36, .20, 1.10), (.3, .85, -.36), (.8, -.4, 0), dict(ew=1.)), Ll=(-.24, .30, 1.12))), (3.1, dict(y=-3.5)), (b, dict())], a, b, w="godsword", shield=True, eyes=2.2, seed=5), Act("teach", [(a, gun("teach", "CARRY", x=4.3, y=-5.4, yaw=172, foot=1.)), (3.2, dict(y=-3.0)), (b, dict())], a, b, w="sg_teach", seed=4)]
    c = Cam((0., dict(eye=(.95, -8.6, 1.55), tgt=(.85, 3.0, 2.0), fov=40, ap=4, f=(.7, 2., 2.))), (5.2, dict(eye=(.90, -6.4, 1.30), tgt=(.85, 3.0, 2.05), fov=38)), hand=.6, seed=1, shake=[(.45, .3, 5), (3.3, .5, 5)])

    def f(t):
        q = Frame(t, storm(t), c.at(t)).add(J, *D, *H)
        weather(q, t)
        so, _ = H[3].sol(t)
        gl, li = guns.aura(so["W"][0], t, .5)
        q.gl.append(gl)
        q.sp = [BACK]
        q.L += li + [((-1.2, -6.4, 2.6), 5., (.62, .74, 1.05), .5), ((.95, 1.2, 2.9), 3.4, (.5, .55, .75), .3)]
        q.sm.append(fog(50, (-6, 4, .05), (6, 11, .4), (.8, 1.7), (.05, .06, .08), .22, 6))
        return out(q, t, black=float(1 - ss(t, .38, .47)))
    return f


# ------------------------------------------------------------ «Моё сердце здесь»
cue(5.4, "Хозяин рядом", .9)


def b_heart():
    """Хозяин кладёт лапу на голову Джони. «Моё сердце здесь. Бей, если сможешь.»"""
    a, b = 4.8, 9.8
    J = Act("std", [(a, dict(x=1.25, y=2.6, yaw=-8, hr=-6, cp=6, hp=8, alp=-6, alo=14, alb=20, hold=((.24, .20, .86), (.1, .5, -.8), (0, -.8, -.5), dict(ew=1.6)))), (6.2, dict(hp=18)), (8.6, dict(hp=2)), (b, dict())], a, b, w="jonypistol", skin="jony_evil", vest=True, eyes=3.2, blink=False, seed=2)
    r = dict(S="R", p=(1.18, 2.62, 1.98), tip=(.25, -1, -.10), face=(0, 0, -1.))
    D = Dem(0, [(a, dict(x=1.55, y=4.05, yaw=4, grip=.2, chest=(14, 0, 0), head=(-6, 0, 0), armL=(-30, -34, 0), foreL=(-30, 0, 0))), (5.7, dict(reach=r, chest=(20, 6, 0), head=(-14, -4, 4), gripR=.35)), (7.6, dict(head=(-10, 8, -4))), (8.8, dict(head=(-22, 0, 4), armL=(-60, -56, 0), foreL=(-20, 0, 0))), (b, dict())], talk=[(5.8, T41)], eyes=6., seed=1)
    c = Cam((5.2, dict(eye=(-.15, .35, 1.02), tgt=(1.30, 3.2, 2.02), fov=48, ap=7, f=(1.3, 3.2, 2.3))), (9.3, dict(eye=(.05, .62, 1.06), tgt=(1.32, 3.2, 2.10), fov=45)), hand=.6, seed=2, shake=[(6.9, .3, 5)])

    def f(t):
        q = Frame(t, storm(t), c.at(t)).add(J, D)
        weather(q, t)
        q.sp = [BACK, spot((-1.8, -1.6, 3.6), (1.2, 3.2, 1.9), 50, 14, (34, 38, 50))]
        q.L += [((.3, 1.2, 1.6), 3., (.55, .62, .85), .5), ((1.6, 2.1, .5), 1.8, (.5, .15, .7), .3)]
        return out(q, t)
    return f


# ----------------------------------------------------------------- вперёд
cue(9.35, "бег", .9, d=2.), cue(9.6, "доспех", .8), cue(10.4, "доспех", .8)


def c_charge():
    """Пятеро бегут сквозь дождь."""
    a, b = 8.8, 11.9
    v = lambda y0, y1: [(a, dict(y=y0)), (b, dict(y=y1), "lin")]      # noqa: E731

    def run(m, x, y0, w, base, s, **k):
        return Act(m, [(a, dict(base, x=x, y=y0, yaw=180, run=1., cp=16, hp=-14)), (b, dict(y=y0 + 7.6), "lin")], a, b, w=w, seed=s, **k)
    H = [run("std", .0, -4.4, "pistol_cross", dict(hold=((.26, .30, 1.1), (0, .9, .3), (0, .3, -.9), dict(ew=1.6))), 1, skin="dex", vest=True, left=lambda t, so: [neck(so, t)]), run("master", -1.45, -4.9, "sg_master", gun("master", "CARRY"), 2), run("cook", -2.9, -5.5, "sg_cook", gun("cook", "CARRY"), 3),
         run("mute", 1.5, -4.8, "godsword", dict(hold=((.40, .06, 1.02), (.52, -.72, .42), (.7, .1, -.7), dict(ew=1.)), Ll=(-.12, .36, 1.22), alt=20), 5, shield=True, eyes=2.2), run("teach", 2.95, -5.4, "sg_teach", gun("teach", "CARRY"), 4)]
    del v
    c = Cam((9.3, dict(eye=(.55, -.1, .62), tgt=(-.05, -4.0, 1.35), fov=54, ap=4, f=(0, -3.4, 1.4))), (11.3, dict(eye=(.75, 5.0, .60), tgt=(-.05, 1.0, 1.35), fov=56, f=(0, 1.8, 1.4)), "lin"), hand=1.5, seed=3)

    def f(t):
        q = Frame(t, storm(t), c.at(t)).add(*H)
        q.gl.append(P.rainy(t, q.c["eye"], 2300, k=.9))
        y = float(H[0].pose(t)["y"][0])
        g = np.random.default_rng(int(t * 60) // 2)                  # вода из-под сапог
        for h in H:
            x, yy = float(h.pose(t)["x"][0]), float(h.pose(t)["y"][0])
            n = 14
            q.gl.append(np.hstack([np.stack([x + g.normal(0, .16, n), yy + g.normal(0, .2, n), g.uniform(.02, .24, n) ** 1.3], 1), np.full((n, 1), .005), g.normal(0, .02, (n, 2)), g.uniform(.01, .05, (n, 1)), np.zeros((n, 1)), np.tile([.34, .40, .52], (n, 1)), np.zeros((n, 1))]))
        gl, li = guns.aura(H[3].sol(t)[0]["W"][0], t, .6)
        q.gl.append(gl)
        q.sp = [spot((3.4, y + 6.5, 4.2), (0, y, 1.2), 70, 16, (74, 82, 104)), spot((-2.5, y - 7., 5.), (0, y, 1.4), 70, 16, (90, 112, 160))]
        q.L += li + [((.4, y + 2.6, 1.5), 4.2, (.62, .68, .82), .5)]
        return out(q, t)
    return f


# ---------------------------------------------------------- Молчун и Обломок
TP, TC, TH = 12.15, 13.80, 15.45                                    # кулак в щит, рука, голова
cue(TP, "щит держит удар", 1.2), cue(TP - .5, "Обломок бьёт", .8), cue(13.3, "Обломок бьёт", .8), cue(TC, "меч рубит", 1.2), cue(TC, "божий меч", .9), cue(TC + .05, "время замедлилось", .5, d=1.3), cue(TH, "меч рубит", 1.2), cue(11.4, "божий меч", .4)


def slowmo(t, t0, d0, k):
    """Время после удара: d0 секунд медленнее в k раз."""
    x = t - t0
    return x if x <= 0 else x * k if x < d0 else d0 * k + (x - d0)


def d_mute():
    """Кулак в щит. Молчун уходит вбок и отрубает руку, вторым ударом голову."""
    a, b = 11., 16.8
    HI = ((.30, .34, 1.42), (.02, .66, .75), (0, -.75, .66), dict(ew=1.))
    LO = ((.34, .30, .96), (.10, .92, -.16), (0, -.2, -.97), dict(ew=1.))
    gd = dict(Ll=(-.02, .42, 1.30), alt=20)
    asd = dict(freeL=True, alp=30, alo=22, alt=50, alb=80)
    Mu = Act("mute", [(a, dict(x=-1.5, y=.95, yaw=84, sf=.4, cp=8, hold=((.40, .10, 1.04), (.3, -.60, .70), (.7, .1, -.7), dict(ew=1.)), **gd)), (TP - .05, dict(cp=14)), (TP + .10, dict(x=-1.9, cp=-4), "out"), (12.6, dict(x=-2.05, cp=8)), (13.25, dict(x=-1.75, y=.4, hold=LO)), (13.62, dict(x=-1.35, y=0., cy=14, cp=14, sf=.5, **asd)), (TC + .05, dict(hy=-8, hp=-12, cp=8, cy=-10, hold=HI), "in"), (14.4, dict(cy=-18)), (14.9, dict(yaw=60, hold=((.36, .20, 1.26), (.75, .55, .30), (.3, -.5, .8), dict(ew=1.)), cy=-34)),
                      (15.32, dict(x=-1.05, cy=-36)), (TH + .10, dict(yaw=118, cy=26, hold=((.10, .48, 1.40), (-.55, .80, .28), (.5, .3, -.1), dict(ew=1.))), "in"), (15.9, dict(cy=34)), (b, dict())], a, b, w="godsword", shield=True, eyes=2.4, seed=5)
    cut_ = dict(pelvis=(2, 0, 0), chest=(4, 0, 0), head=(-14, 6, 34), armR=(-100, 6, 0), armL=(12, -34, 0), foreL=(-40, 0, 0), foreR=(-10, 0, 0), thighR=(-34, 0, 0), shinR=(40, 0, 0), thighL=(22, 0, 0), shinL=(18, 0, 0))
    W = Mu.sol(TC)[0]["W"][0]
    st = (F.demon(3, 0, 0, -78, cut_)[0]["M"][F.BI["armR"]] @ np.array([-8.6, 0, 22.4, 1.]))[:3]
    bl = W[:3, 3] + W[:3, 1] / np.linalg.norm(W[:3, 1]) * np.linspace(.6, 2.4, 60)[:, None]
    bl = bl[np.abs(bl[:, 2] - st[2]).argmin()]
    px, py = (bl - st + (.06, 0, 0))[:2]
    sh = P.fistm(Mu.sol(TP)[0], "L")[:3, 3]
    D = Dem(3, [(a, dict(x=px + 1.6, y=py + 1.0, yaw=-84, armR=(40, 30, 0), foreR=(-60, 0, 0), chest=(6, -24, 0), gripR=1., armL=(-30, -26, 0))), (TP - .28, dict(armR=(50, 30, 0), chest=(6, -34, 0))), (TP, dict(x=px + .75, y=py + .9, chest=(26, 26, 0), reach=dict(S="R", p=tuple(sh + (.30, 0, .10)), tip=(-1, 0, 0))), "in"), (12.45, dict(chest=(18, 14, 0))), (13.05, dict(x=px + .5, y=py + .2, armR=(44, 30, 0), foreR=(-60, 0, 0), chest=(8, -32, 0), head=(-8, -10, 0))), (13.45, dict()), (TC, dict(x=px, y=py, yaw=-78, **cut_), "in"),
                (14.3, dict(chest=(-14, 14, 0), head=(-46, 10, 20), armR=(-70, 24, 0))), (15.0, dict(x=px + .25, chest=(14, 0, 0), head=(6, 0, 0), armL=(-50, 20, 0), foreL=(-70, 0, 0))), (TH, dict(chest=(18, 0, 0), head=(2, 10, 0))), (b, dict(z=-1.05, chest=(40, 0, 0), armL=(10, 0, 0), foreL=(-10, 0, 0), thighR=(-70, 0, 0), shinR=(110, 0, 0), thighL=(-60, 0, 0), shinL=(100, 0, 0)), "in")], eyes=6., seed=3)
    h0 = D.bone(TH, "head", (0, 0, 35))
    z = np.array([-.80, .14, .58])
    y_ = np.cross(z, (0, 0, 1.))
    y_ /= np.linalg.norm(y_)
    R0 = np.stack([np.cross(y_, z), y_, z], 1)
    c = Cam((11.3, dict(eye=(-1.2, -5.0, 1.05), tgt=(-.35, .8, 1.65), fov=50, ap=4, f=(-.6, .8, 1.5))), (13.2, dict(eye=(-.8, -5.6, 1.0), tgt=(.15, .3, 1.75), fov=48)), (14.9, dict(eye=(-.30, -5.7, 1.0), tgt=(.35, 0., 1.80), fov=46, f=(.3, 0, 1.7))), (16.3, dict(eye=(.3, -5.3, 1.0), tgt=(.30, 0., 1.70), fov=46)), hand=.9, seed=4, shake=[(TP, 1.4, 5), (TC, .9, 5), (TH, .9, 5)])

    def f(t):
        q = Frame(t, storm(t), c.at(t)).add(Mu)
        d = D.at(t)
        u = slowmo(t, TC, 1.2, .38)
        if t >= TC:
            v = np.array([-1.7, -2.3, 3.0])
            zz = st0 + v * u - np.array([0, 0, 4.9 * u * u])
            k = min(u, .78)
            zz[2] = max(zz[2], .20)
            at = st0 + v * k + (0, 0, zz[2] - st0[2] - v[2] * k) if u > .78 else zz
            Pc, B = blood.boss_sever(d, "foreR", at, models.rot("y", 330 * k) @ models.rot("x", 150 * k) @ R0)
            q.C += Pc
            q.db += B
            s2 = (d[0]["M"][F.BI["armR"]] @ np.array([-8.6, 0, 22.4, 1.]))[:3]
            sp_ = lambda *z_, **kk: q.db.extend(blood.spray(*z_, tone="dark", **kk))      # noqa: E731
            sp_(st0, (-1.6, -.5, 4.4), 460, spread=.34, t=u, dt=.12, seed=1)
            sp_(st0, (-3.6, -.7, .6), 460, spread=.36, t=u, dt=.16, seed=2)
            if u < 1.6:
                sp_(s2, (-2.0, -.8, 1.4), 420, spread=.6, t=min(u, .5) + .02, dt=min(u, .5), seed=4)
            q.db += [z_ for i in range(int(min(u * 7, 6))) for z_ in blood.pool(st0[0] - .2 * i, st0[1] - .28 * i, .13 + .05 * (i % 3), seed=5 + i, tone="dark")]
        if t >= TH:
            x = t - TH
            v = np.array([.9, -2.0, 3.4])
            k = min(x, .86)
            at = h0 + v * k + (0, 0, -4.9 * k * k)
            at[2] = max(at[2], .28)
            Pc, B = blood.boss_sever(d, "head", at, models.rot("z", -78) @ models.rot("x", -420 * k) @ models.rot("y", 160 * k))
            q.C += Pc
            q.db += B
            n_ = (d[0]["M"][F.BI["chest"]] @ np.array([0, 0, 35., 1.]))[:3]
            q.db += blood.spray(n_, (.2, -.4, 4.2), 560, spread=.35, t=min(x, .5) + .02, dt=min(x + .02, .5), seed=9, tone="dark") + blood.spray(h0, (1.6, -1.4, 1.4), 260, spread=.5, t=x + .01, dt=.08, seed=10, tone="dark")
        q.C += d
        W_ = Mu.sol(t)[0]["W"][0]
        gl, li = guns.aura(W_, t, .6 + 1. * float(np.exp(-abs(t - TC) * 5) + np.exp(-abs(t - TH) * 5)))
        q.gl.append(gl)
        for tt, (o, uu, vv, a0, a1) in ((TC, (W[:3, 3], f84, (0, 0, 1), -46, 47)), (TH, (HWs[:3, 3], (1, 0, 0), (0, 1, .0), -70, 62))):
            x = t - tt
            if -.12 < x < .30:
                e = float(np.clip((x + .12) / .15, 0, 1))
                q.rb.append(SS.slash(o, uu, vv, a0, a0 + (a1 - a0) * e, k=1.1 * float(1 - ss(x, .06, .30))))
        q.gl.append(fx.sparks(t, TP, tuple(sh + (.14, 0, .1)), n=70, d=(.2, -.5, .5), spread=1., speed=(2, 8), kind="fire", life=.5, seed=2, w=.0055))
        q.sp = [BACK, spot((-2.6, -5.2, 4.6), (.1, .4, 1.5), 60, 14, (46, 50, 62))]
        q.L += li + [((-1.0, -2.6, 1.8), 4.5, (.8, .8, .85), .5), ((1.2, -2.8, 3.0), 5., (1.5, 1.7, 2.2), .5)]
        weather(q, t, 2000)
        return out(q, t)
    st0 = D.bone(TC, "armR", (-8.6, 0, 22.4))
    f84 = np.array([np.sin(np.radians(84)), -np.cos(np.radians(84)), 0])
    HWs = Mu.sol(TH)[0]["W"][0]
    return f


# --------------------------------------------------------------- Повар и Бык
TB = 18.55
cue(16.4, "Бык ревёт", 1.1), cue(16.6, "бег демона", .9, d=1.9), cue(TB, "четыре ствола Повара", 1.3), cue(TB + .02, "меч рубит", .7), cue(TB + .75, "глухой удар", .8), cue(TB + .9, "глухой удар", .9)


def e_cook():
    """Бык несётся по крыше. Повар ждёт до последнего и бьёт из четырёх стволов в упор: полплеча долой, обоих отбрасывает."""
    a, b = 16., 20.4
    y0 = -2.6
    A = Act("cook", [(a, gun("cook", "CARRY", x=-2.4, y=y0, yaw=90, sf=.4, cp=4, hp=4)), (17.6, dict()), (18.05, gun("cook", "AIM", cp=8, sf=.5)), (TB - .02, dict(hp=6)), (TB + .1, dict(cp=-14)), (b, dict(cp=-6, alp=60))], a, b, w="sg_cook", seed=3, kick=[TB], kickk=3.)
    run = dict(pelvis=(24, 0, 0), chest=(30, 0, 0), head=(-6, 0, 0), armR=(-40, 30, 0), armL=(-40, -30, 0), foreR=(-50, 0, 0), foreL=(-50, 0, 0))
    hit = dict(pelvis=(-30, 0, 0), chest=(-20, 40, 0), head=(-40, 0, 0), armR=(-90, 40, 0), armL=(-90, -40, 0), foreR=(-20, 0, 0), foreL=(-20, 0, 0), thighR=(-50, 0, 0), thighL=(-40, 0, 0), shinR=(30, 0, 0), shinL=(40, 0, 0))
    B = Dem(1, [(a, dict(x=11.4, y=y0, yaw=-90, **run)), (TB, dict(x=-.35), "lin"), (TB + .14, dict(x=.9, z=.45, **hit), "out"), (TB + .75, dict(x=4.6, z=.2, yaw=-150, pelvis=(-60, 0, 0)), "lin"), (TB + 1.1, dict(x=5.8, z=-1.0, pelvis=(-86, 0, 0), yaw=-170), "out"), (b, dict(x=6.0))], eyes=lambda t: 6. if t < TB else 6. * (.4 + .6 * float(np.sin(t * 40) > 0)) if t < 19.7 else 1.2)
    c = Cam((16.3, dict(eye=(-4.5, -4.3, 1.02), tgt=(3.5, -2.3, 1.50), fov=46, ap=4, f=(4, -2.6, 1.5))), (18.0, dict(eye=(-4.1, -4.9, 1.05), tgt=(1.6, -2.4, 1.50), fov=50, f=(0, -2.6, 1.5))), (18.7, dict(eye=(-3.0, -7.0, 1.15), tgt=(-1.0, -2.4, 1.45), fov=58, f=(-.6, -2.6, 1.5))), (20.2, dict(eye=(-1.9, -8.6, 1.15), tgt=(-.5, -2.4, 1.10), fov=62)), hand=1., seed=5, shake=[(17., .25, 4), (17.5, .3, 4), (18.0, .4, 4), (TB, 2.6, 4)])
    s0 = B.bone(TB, "chest", (-6, 0, 31))

    def f(t):
        q = Frame(t, storm(t), c.at(t))
        C, W = A.at(t)
        if t > TB + .05:                                            # отдача: кувырком назад и юзом по мокрому
            C, W, tl = fling(C, W, t, TB + .05, (-5.4, -.2, 2.0), (0, -1., 0), 118., floor=.34, drag=1.1)
            q.gl.append(fx.sparks(t, tl, (-5.0, y0, .1), n=80, d=(-1.2, 0, .5), spread=.8, speed=(1, 5), kind="fire", life=.4, seed=6) * np.array([1, 1, 1, 1, 1, 1, 1, 1, .10, .26, .9, 1.]))
        q.C += C
        q.W += W
        d = B.at(t)
        if t >= TB:
            x = t - TB
            k = min(x, 1.05)
            at = s0 + np.array([1.3, -.9, 4.9]) * k + (0, 0, -4.9 * k * k)
            at[2] = max(at[2], .25)
            Pc, K = blood.boss_sever(d, "armR", at, models.rot("z", -90) @ models.rot("y", 300 * k) @ models.rot("x", 260 * k))
            q.C += Pc
            q.db += K
            n_ = (d[0]["M"][F.BI["chest"]] @ np.array([-6., 0, 30.6, 1.]))[:3]
            sp_ = lambda *z_, **kk: q.db.extend(blood.spray(*z_, tone="dark", **kk))      # noqa: E731
            sp_(s0, (4.2, -1.4, 2.6), 700, spread=.6, t=x + .01, dt=.07, seed=1)
            sp_(s0, (-.8, -2.0, 3.4), 420, spread=.7, t=x + .01, dt=.06, seed=2)
            sp_(n_, (.4, -1.6, 2.2), 380, spread=.6, t=min(x, .45) + .02, dt=min(x + .02, .45), seed=3)
            q.db += [z_ for i in range(int(min(x * 12, 9))) for z_ in blood.pool(-.2 + .62 * i, y0 + .25 * np.sin(i * 2.1), .12 + .04 * (i % 3), seed=i, tone="dark")]
        q.C += d
        q.fire(A, [TB], k=3.6, L=3)
        q.sm.append(fx.puffs(t, TB, (-1.0, y0, 1.4), n=18, r=.3, speed=2.4, up=.5, life=1.0, size=(.12, .6), col=(.14, .14, .15), al=.34, seed=4))
        x = float(B._pos(t)[0])
        g = np.random.default_rng(int(t * 60) // 2)
        if t < TB:                                                  # вода летит из-под копыт
            n = 60
            q.gl.append(np.hstack([np.stack([x + g.uniform(-.5, 1.2, n), y0 + g.normal(0, .45, n), g.uniform(.03, .8, n) ** 1.6], 1), np.full((n, 1), .007), g.normal(0, .03, (n, 2)), g.uniform(.02, .08, (n, 1)), np.zeros((n, 1)), np.tile([.40, .47, .60], (n, 1)), np.zeros((n, 1))]))
        q.sp = [BACK, spot((-4.2, -7.0, 4.4), (.2, y0, 1.4), 84, 18, (54, 58, 72))]
        q.L += [((x + .4, y0 - 1.6, 2.4), 4.4, (.9, 1.05, 1.5), .5), ((-2.6, -4.4, 1.9), 3.6, (.75, .78, .85), .5)]
        weather(q, t, 2000)
        return out(q, t)
    return f


# ------------------------------------------------------------- Учитель и Шип
TS1, TS2 = 21.95, 22.42
cue(20.5, "Шип стрекочет", 1.), cue(21.0, "прыжок на стол", .7), cue(TS1, "дробовик Учителя", 1.2), cue(TS1 + .03, "меч рубит", .7), cue(TS2, "дробовик Учителя", 1.1), cue(TS2 + .5, "гильза", .5), cue(23.0, "глухой удар", .8), cue(23.35, "глухой удар", .7)
TX, TY = 3.0, .9


def f_teach():
    """Шип прыгает с будки. Учитель падает на спину и стреляет вверх: ногу отрывает, она падает рядом."""
    a, b = 19.9, 24.6
    up = dict(hold=((.10, .30, 1.42), (0, 1., .10), (0, 0, -1), dict(ew=1.6)))
    A = Act("teach", [(a, gun("teach", "AIM", x=TX, y=TY, yaw=200, sf=.4, hp=-14, cp=-4)), (20.9, dict(hp=-26, cp=-10)), (21.2, dict(yaw=206)), (21.62, dict(pitch=-82, z=-.50, foot=0., hp=24, cp=6, lrp=30, lrb=50, llp=14, llb=20), "in"), (TS1, dict(hp=20)), (23.0, dict(hp=26)), (23.8, dict(hp=34, hy=20)), (b, dict())], a, b, w="sg_teach", seed=4, kick=[TS1, TS2], kickk=1.3)
    cr = dict(pelvis=(30, 0, 0), chest=(24, 0, 0), head=(-44, 0, 0))
    fly = dict(pelvis=(40, 0, 0), chest=(6, 0, 0), head=(-30, 0, 0), armR=(-150, 24, 0), armL=(-150, -24, 0), foreR=(-20, 0, 0), foreL=(-20, 0, 0), thighR=(30, 12, 0), thighL=(20, -12, 0), shinR=(30, 0, 0), shinL=(40, 0, 0))
    D = Dem(2, [(a, dict(x=5.6, y=6.3, z=4., yaw=-22, **cr)), (20.85, dict(z=3.75, y=6.2)), (21.05, dict(x=5.4, y=5.9, z=4.5, **fly), "in"), (TS1, dict(x=3.25, y=2.0, z=1.55), "lin"), (TS1 + .16, dict(z=1.85, pelvis=(10, 0, 0), chest=(-20, 0, 0), head=(-50, 20, 0)), "out"), (TS2, dict(x=2.8, y=.7, z=1.9), "lin"), (TS2 + .12, dict(z=2.1, chest=(-40, 0, 0))), (23.0, dict(x=1.5, y=-3.0, z=-.6, pelvis=(86, 0, 0), chest=(20, 0, 0), yaw=-40), "in"), (b, dict(x=1.4, y=-3.3, z=-.8), "out")], eyes=lambda t: 6. if t < 23.2 else 6. * float(1 - ss(t, 23.2, 23.9)), walk=False, lock=False)
    s0 = D.bone(TS1, "thighR", (-3.6, 0, 9.4))
    k0 = D.bone(TS2, "chest", (0, -3, 28))
    sh = Shells([(TS1 + .16, A.muz(TS1)[0] - A.muz(TS1)[1] * .55, P.shell_side(A, TS1)), (TS2 + .16, A.muz(TS2)[0] - A.muz(TS2)[1] * .55, P.shell_side(A, TS2))], item="shell", floor=0.)
    c = Cam((20.2, dict(eye=(.15, -2.6, .72), tgt=(4.3, 4.2, 3.6), fov=58, ap=4, f=(3., .9, 1.5))), (21.1, dict(eye=(-.1, -2.9, .62), tgt=(3.9, 3.0, 3.0), fov=60)), (21.8, dict(eye=(-.7, -2.7, .50), tgt=(3.0, 1.3, 1.85), fov=64, f=(3, 1., 1.))), (22.6, dict(eye=(-.6, -2.9, .52), tgt=(2.8, 1.0, 1.80), fov=64)), (23.2, dict(eye=(1.0, 3.6, .62), tgt=(2.6, .6, .55), fov=52)), (24.2, dict(eye=(1.1, 3.7, .62), tgt=(2.6, .6, .50), fov=50)), hand=1., seed=6, shake=[(TS1, 1.3, 5), (TS2, 1.1, 5), (23.0, .8, 6)])

    def f(t):
        q = Frame(t, storm(t), c.at(t if t < 22.75 else max(t, 23.2))).add(A)
        d = D.at(t)
        if t >= TS1 and d:
            x = slowmo(t, TS1, .35, .45)
            k = min(x, 1.02)
            v = np.array([.55, -1.0, 2.6])
            at = s0 + v * k + (0, 0, -4.9 * k * k)
            fl = .16
            if at[2] < fl:
                at[2] = fl
            Pc, B = blood.boss_sever(d, "shinR", at, models.rot("z", 40) @ models.rot("x", min(420 * k, 450)))
            q.C += Pc
            q.db += B
            n_ = (d[0]["M"][F.BI["thighR"]] @ np.array([-3.6, 0, 9.4, 1.]))[:3]
            sp_ = lambda *z_, **kk: q.db.extend(blood.spray(*z_, tone="dark", **kk))      # noqa: E731
            sp_(s0, (.4, 1.0, 3.0), 520, spread=.6, t=x + .01, dt=.07, seed=1)
            sp_(n_, (.2, -.5, -1.0), 360, spread=.6, t=min(x, .5) + .02, dt=min(x + .02, .5), seed=2)
            q.db += [z_ for i in range(int(min(x * 6, 6))) for z_ in blood.pool(TX - .3 + .3 * np.sin(i * 2.4), TY + 1.0 - .3 * i, .11 + .04 * (i % 3), seed=i, tone="dark")]
        if t >= TS2:
            q.db += blood.spray(k0, (-.4, -1.6, 3.2), 420, spread=.7, t=t - TS2 + .01, dt=.06, seed=4, tone="dark")
        q.C += d
        q.fire(A, [TS1, TS2], k=2.0, L=4)
        W, B_ = sh.at(t)
        q.W += W
        q.db += B_
        q.gl.append(fx.sparks(t, 21.6, (TX, TY, .06), n=70, d=(0, 0, .5), spread=1.2, speed=(1, 3.4), kind="fire", life=.4, seed=6) * np.array([1, 1, 1, 1, 1, 1, 1, 1, .10, .26, .9, 1.]))
        q.sp = [BACK, spot((-1.4, -4.2, 4.6), (TX, TY + .4, 1.4), 70, 15, (54, 58, 72))]
        q.L += [((1.4, .0, 1.6), 3.6, (.7, .74, .85), .5), ((3.6, 3.2, 3.6), 4.2, (.8, .95, 1.4), .4)]
        weather(q, t, 2000)
        return out(q, t)
    return f


# ----------------------------------------------------------- Магистр и Хозяин
TM = [25.05, 25.75]
RG0, RG1 = 26.5, 27.65
cue(24.3, "шаги Хозяина", 1.), cue(24.8, "шаги Хозяина", 1.), cue(TM[0], "дробовик Магистра", 1.2), cue(TM[0] + .04, "меч рубит", .8), cue(25.4, "рычаг дробовика", .9), cue(TM[1], "дробовик Магистра", 1.1), cue(26.15, "рычаг дробовика", .9), cue(RG0, "рука отрастает", 1., d=1.2), cue(27.8, "Хозяин кричит", .9), cue(28.62, "глухой удар", 1.2)


def g_master():
    """Магистр отстреливает Хозяину руку по плечо. Кровь заливает крышу, а рука отрастает заново."""
    a, b = 23.9, 29.4
    A = Act("master", [(a, gun("master", "AIM", x=-.7, y=-2.0, yaw=172, sf=.5, cp=4)), (TM[0], dict(hp=0)), (25.4, dict(cp=2)), (TM[1], dict()), (26.4, dict(hp=-6)), (27.4, dict(y=-2.5, foot=1., hp=-16, cp=-4)), (28.45, dict(y=-2.8, hp=-22)), (b, dict())], a, b, w="sg_master", seed=2, kick=TM, kickk=1.7)
    up = dict(armR=(-120, 40, 0), foreR=(-40, 0, 0))
    D = Dem(0, [(a, dict(x=.35, y=3.2, yaw=2, chest=(10, 0, 0), head=(-10, 0, 0), **up)), (TM[0], dict(y=1.3, chest=(18, 10, 0)), "lin"), (TM[0] + .16, dict(y=1.6, chest=(-16, -34, 0), head=(-36, -20, 10)), "out"), (TM[1], dict(chest=(0, -20, 0), head=(-14, 0, 0))), (TM[1] + .14, dict(chest=(-22, 6, 0), y=1.9), "out"), (26.5, dict(chest=(8, -14, 0), head=(20, 30, 0), armR=(-60, 70, 0), foreR=(-20, 0, 0), gripR=0.)), (27.5, dict(chest=(-4, -6, 0), head=(4, 34, 0), armR=(-70, 84, 0), foreR=(-50, 0, 0))), (27.85, dict(gripR=1., head=(-20, 0, 0), chest=(-14, 0, 0))), (28.35, dict(y=.6, chest=(4, -46, 0), armR=(-70, 70, 0), foreR=(-30, 0, 0))), (28.62, dict(y=.2, chest=(22, 40, 0), armR=(-86, -34, 0), foreR=(-10, 0, 0)), "in"), (b, dict(chest=(16, 50, 0)))], eyes=lambda t: 6. + 5 * float(ss(t, 27.6, 27.9) * (1 - ss(t, 28.4, 28.8))), seed=1)
    s0 = D.bone(TM[0], "chest", (-7, 0, 32))
    c = Cam((24.2, dict(eye=(2.6, -4.1, 1.12), tgt=(-.1, .4, 1.75), fov=52, ap=4, f=(-.4, 0., 1.7))), (25.9, dict(eye=(2.45, -3.7, 1.10), tgt=(-.05, .5, 1.75), fov=50)), (26.35, dict(eye=(2.3, -3.2, 1.08), tgt=(-.05, .8, 1.80), fov=50)), (26.75, dict(eye=(-2.5, -2.3, 1.25), tgt=(-.45, 1.7, 1.95), fov=54, f=(-.3, 1.7, 2.1))), (27.9, dict(eye=(-2.4, -2.0, 1.20), tgt=(-.45, 1.6, 2.00), fov=52)), (28.5, dict(eye=(-2.2, -5.0, 1.10), tgt=(-.2, -.8, 1.55), fov=56, f=(-.3, -1, 1.5))), (29.0, dict(eye=(-2.5, -5.4, 1.05), tgt=(-1.6, -1.6, 1.25), fov=60)), hand=1., seed=7, shake=[(TM[0], 1., 5), (TM[1], .9, 5), (28.62, 1.6, 5)])

    def f(t):
        q = Frame(t, storm(t), c.at(t))
        C, W = A.at(t)
        if t > 28.62:
            C, W, _ = fling(C, W, t, 28.62, (-6.2, -2.4, 3.0), (.4, -1, .3), 330., floor=.34, drag=.7)
        q.C += C
        q.W += W
        d = D.at(t)
        if TM[0] <= t:
            x = t - TM[0]
            M0 = np.array(d[0]["M"], float)
            if t < RG1 + .1:
                k = min(x, 1.0)
                at = s0 + np.array([-1.8, .9, 3.6]) * k + (0, 0, -4.9 * k * k)
                at[2] = max(at[2], .25)
                Pc, B = blood.boss_sever(d, "armR", at if t < 26.6 else None, models.rot("z", 30) @ models.rot("y", -330 * k) @ models.rot("x", 90 + 130 * k))
                q.C += Pc
                if t < RG0 + .2:
                    q.db += B
            n_ = (d[0]["M"][F.BI["chest"]] @ np.array([-7., 0, 31., 1.]))[:3]
            sp_ = lambda *z_, **kk: q.db.extend(blood.spray(*z_, tone="dark", **kk))      # noqa: E731
            if t < 26.6:
                sp_(s0, (-2.4, 1.2, 3.6), 620, spread=.55, t=x + .01, dt=.07, seed=1)
                sp_(n_, (-2.0, -1.6, 1.6), 620, spread=.6, t=min(x, .6) + .02, dt=min(x + .02, .6), seed=2)
            q.db += [z_ for i in range(int(min(x * 9, 12))) for z_ in blood.pool(-.3 - .22 * (i % 4), 1.5 - .20 * i, .14 + .05 * (i % 3), seed=i, tone="dark")]
            if t > RG0:                                             # рука вытягивается из плеча
                k = float(ss(t, RG0, RG1))
                e = 1. + (.16 * np.sin(t * 38) * (1 - k))
                i0 = F.BI["armR"]
                ids = [i0]
                for i, b_ in enumerate(models.BOSS):
                    if b_[1] in ids:
                        ids.append(i)
                pv = np.array([*models.BOSS[i0][2], 1.])
                pw = (M0[i0] @ pv)[:3]
                S_ = np.eye(4)
                S_[:3, :3] *= max(k * e, .02)
                S_[:3, 3] = pw - S_[:3, :3] @ pw
                M_ = np.array(d[0]["M"], float)
                for i in ids:
                    M_[i] = S_ @ M0[i]
                d[0]["M"] = M_
                n = 60
                g = np.random.default_rng(int(t * 60) // 2)
                w = (M_[F.BI["foreR"]] @ np.array([-8.6, 0, 18., 1.]))[:3]
                u = g.random((n, 1))
                p = pw * (1 - u) + w * u + g.normal(0, .10, (n, 3))
                if k < .98:
                    q.sm.append(np.hstack([p, g.uniform(.05, .16, (n, 1)), np.full((n, 3), .010), np.full((n, 1), .55 * (1 - k) + .1), g.uniform(0, 9, (n, 1)), g.uniform(0, 6, (n, 1)), np.zeros((n, 1)), np.full((n, 1), 1.4)]))
                    q.gl.append(np.hstack([p[:24], np.full((24, 1), .006), np.zeros((24, 4)), np.tile([3.2, .5, .12], (24, 1)), np.zeros((24, 1))]))
        q.C += d
        q.fire(A, TM, k=1.8, L=4)
        q.sp = [BACK, spot((3.6, -5.0, 4.6), (0, .2, 1.6), 74, 15, (52, 56, 70)), spot((-4.2, -3.4, 4.0), (-.2, 1.4, 1.9), 60, 13, (34, 38, 50))]
        q.L += [((.6, -1.4, 1.9), 3.4, (.7, .74, .85), .5)]
        weather(q, t, 2000)
        return out(q, t)
    return f


# ------------------------------------------------------------ собираются снова
cue(29.2, "демон стал пеплом", 1.), cue(29.9, "пепел собирается", 1., d=1.4), cue(31.0, "Хозяин кричит", 1.1), cue(31.05, "Бык ревёт", .8), cue(31.1, "Шип стрекочет", .7)
RISE = [(0, 1.0, 3.4, 0), (1, -3.6, 1.6, 22), (2, 4.6, 1.0, -30), (3, -1.4, 6.0, 8)]


def h_rise():
    """Все четверо рассыпаются пеплом и встают снова, целые. Наши на коленях."""
    a, b = 28.8, 33.2
    f0 = dict(pelvis=(60, 0, 0), chest=(30, 0, 0), head=(20, 0, 0))
    st = dict(pelvis=(0, 0, 0), chest=(-12, 0, 0), head=(-24, 0, 0), armR=(-60, 60, 0), armL=(-60, -60, 0), foreR=(-40, 0, 0), foreL=(-40, 0, 0))
    D = [Dem(k, [(a, dict(x=x, y=y, yaw=yw, z=-1.1, **f0)), (30.1, dict()), (31.1, dict(z=0., **st), "out"), (32., dict(chest=(-4, 0, 0), head=(-10, 0, 0))), (b, dict())], walk=False, eyes=lambda t: 7. * float(ss(t, 30.7, 31.1)) + 2., diss=lambda t, i=i: float(max(ss(t, 29.05 + .1 * i, 29.65 + .1 * i) if t < 30. else 1 - ss(t, 30.15 + .1 * i, 31.0 + .1 * i), 0))) for i, (k, x, y, yw) in enumerate(RISE)]
    kn = dict(foot=0., z=-.34 * 1.0, lrp=4, lrb=94, llp=84, llb=84, cp=16, hp=6)
    H = [Act("master", [(a, dict(gun("master", "CARRY", x=-1.5, y=-3.2, yaw=170), **kn)), (30.4, dict(hp=-10)), (b, dict(hp=-14))], a, b, w="sg_master", seed=2), Act("cook", [(a, dict(gun("cook", "CARRY", x=-3.9, y=-2.6, yaw=160), **kn)), (30.6, dict(hp=-12)), (b, dict())], a, b, w="sg_cook", seed=3),
         Act("teach", [(a, dict(gun("teach", "CARRY", x=3.2, y=-2.4, yaw=196), **kn)), (30.5, dict(hp=-10)), (b, dict())], a, b, w="sg_teach", seed=4), Act("mute", [(a, dict(kn, x=1.0, y=-3.6, yaw=184, hold=((.32, .34, .98), (.10, .62, .78), (.9, 0, 0), dict(ew=1.)), Ll=(-.24, .34, 1.1))), (30.6, dict(hp=-10)), (b, dict())], a, b, w="godsword", shield=True, eyes=2.2, seed=5)]
    c = Cam((29.0, dict(eye=(-.4, -9.0, 3.4), tgt=(.3, 1.5, .9), fov=52, ap=3, f=(.3, 0, 1.))), (30.4, dict(eye=(-.2, -8.2, 2.6), tgt=(.3, 1.5, 1.1), fov=50)), (32.4, dict(eye=(.1, -7.2, 1.3), tgt=(.35, 1.5, 1.75), fov=48)), hand=.7, seed=8, shake=[(31.05, 1.3, 3)])
    g = np.random.default_rng(3)
    n = 110
    A0 = g.uniform(0, 6.28, (4, n))
    R0, Z0, F0 = g.uniform(.3, 1.9, (4, n)), g.uniform(0, 2.6, (4, n)), g.uniform(3.2, 5.2, (4, n))

    def f(t):
        q = Frame(t, storm(t), c.at(t)).add(*D, *H)
        weather(q, t, 2000)
        for i, (_, x, y, _) in enumerate(RISE):                     # пепел закручивается столбом
            u = t - .1 * i
            k = float(ss(u, 29.2, 29.8) * (1 - ss(u, 30.6, 31.1)))
            if k > 0:
                r = R0[i] * (1 - .72 * float(ss(u, 29.8, 30.9))) + .1
                an = A0[i] + F0[i] * (u - 29.) * (1 + .5 * float(ss(u, 29.7, 30.7)))
                z = Z0[i] * float(ss(u, 29.1, 30.4)) + .08
                p = np.stack([x + r * np.cos(an), y + r * np.sin(an), z], 1)
                q.sm.append(np.hstack([p, np.full((n, 1), .13), np.full((n, 3), .010), np.full((n, 1), .5 * k), A0[i][:, None], an[:, None], np.zeros((n, 1)), np.full((n, 1), 1.4)]))
                m = p[::3]
                q.gl.append(np.hstack([m, np.full((len(m), 1), .008), np.stack([-np.sin(an[::3]), np.cos(an[::3]), np.zeros(len(m))], 1) * .05, np.zeros((len(m), 1)), np.tile(np.array([3.0, .55, .12]) * k, (len(m), 1)), np.zeros((len(m), 1))]))
        gl, li = guns.aura(H[3].sol(t)[0]["W"][0], t, .4)
        q.gl.append(gl)
        for i in range(16):
            q.db += blood.pool(-1.6 + 3.4 * np.sin(i * 2.3), -.2 + 1.8 * np.cos(i * 1.7), .14 + .05 * (i % 4), seed=i, tone="dark")
        q.sp = [BACK, spot((-3.0, -8.4, 5.0), (0, -.8, 1.2), 84, 18, (62, 68, 86))]
        q.L += li + [((.4, -4.8, 2.2), 4.6, (.62, .70, .95), .5)]
        return out(q, t)
    return f


cue(32.6, "нет патронов", .7), cue(33.0, "патрон в руке", .8)


def i_last():
    """В ладони Магистра один патрон."""
    a, b = 32., 34.6
    A = Act("master", [(a, dict(x=0., y=0., yaw=90, foot=0., z=-.34, lrp=4, lrb=94, llp=84, llb=84, cp=14, hp=26, hold=((.32, .16, .98), (.2, .9, -.2), (0, -.2, -1), dict(ew=1.2)), Ll=(-.08, .52, 1.10))), (33.6, dict(hp=30)), (b, dict(hp=6, cp=10))], a, b, w="sg_master", seed=2)
    p = P.fistm(A.sol(33.)[0], "L")[:3, 3]
    c = Cam((32.4, dict(eye=tuple(p + (.62, .74, .30)), tgt=tuple(p + (-.10, 0, .14)), fov=44, ap=9, f=tuple(p + (0, 0, .12)))), (34.2, dict(eye=tuple(p + (.56, .66, .28)), tgt=tuple(p + (-.10, 0, .15)), fov=42)), hand=.5, seed=9)

    def f(t):
        q = Frame(t, storm(t), c.at(t)).add(A)
        l = P.fistm(A.sol(t)[0], "L")[:3, 3]
        q.W.append(("shell", SP.lay("shell", l + (0, 0, .150), (.3, 1, .05), (0, 0, 1.), 1.5)))
        weather(q, t, 1500, k=.7)
        q.sp = [BACK, spot(tuple(p + (1.2, -1.0, 1.8)), tuple(p), 44, 8, (15, 15.5, 17))]
        q.L += [(tuple(p + (.5, .5, .5)), 1.6, (.45, .48, .56), .4)]
        return out(q, t)
    return f


SHOTS = [("s8_01", 0., 5.2, a_reveal), ("s8_02", 5.2, 9.3, b_heart), ("s8_03", 9.3, 11.3, c_charge), ("s8_04", 11.3, 16.3, d_mute), ("s8_05", 16.3, 20.2, e_cook), ("s8_06", 20.2, 24.2, f_teach), ("s8_07", 24.2, 29.0, g_master), ("s8_08", 29.0, 32.4, h_rise), ("s8_09", 32.4, 34.2, i_last)]
import sc8b                                                         # noqa: E402

SHOTS += sc8b.SHOTS
END = SHOTS[-1][2]
