"""Сцена 9 «Поровну»: кладбище, фото с пустым местом, «Дело закрыто», титры."""
import numpy as np
import play as P
P.scene("9")
import assets as A_                                                 # noqa: E402
import blood                                                        # noqa: E402,F401
import figure as F                                                  # noqa: E402,F401
import fx                                                           # noqa: E402
import models                                                       # noqa: E402
import places                                                       # noqa: E402
import scenes_places as SP                                          # noqa: E402
import scenes_still as SS                                           # noqa: E402
import titles                                                       # noqa: E402
from play import Act, Cam, Frame, T4, bx, cue, fog, infist, mouth, neck, say, spot, ss, steps, wob      # noqa: E402

T47 = say(47, 22.0)
GX, GY, _ = places.GRAVE
SUN = (.34, .92, .20)
MN = SP.MORN
CR = np.array([GX + .43, GY - .125, 1.045])                          # здесь повиснет крестик
CK = np.array([GX + .30, GY - .22, .14])
FS = np.array([GX + .42, GY - .26, .80])                            # кулак на камне
KN = dict(x=GX + .79, y=GY - .64, yaw=214, dip=.34, lrp=92, lrb=92, llp=-6, llb=88, foot=0.)
HG, BR, LAY, EAT, BMP = 6.75, 9.55, 10.75, 12.0, 14.75
cue(0., "утро", .5, d=28.), cue(0., "ветер", .35, d=28.), cue(HG, "крестик звяк", .9), cue(HG + .35, "крестик звяк", .4), cue(BR, "сломал печенье", 1.), cue(LAY, "печенье на камень", .5), cue(EAT + .25, "печенье хрустнуло", .8), cue(EAT + .75, "печенье хрустнуло", .5), cue(BMP, "кулак по камню", .9)
steps(.6, 2.2, 4, g=.35), steps(18.6, 20.1, 4, "доспех", .35), cue(21.1, "бумага", .7)


def things(t):
    o = [("badge", SP.lay("badge", (GX - .40, GY - .125, 1.045 + .0), (0, 0, 1), (0, -1, 0), 1.))]
    if t >= HG:                                                     # повис и качается
        a = np.radians(24) * np.exp(-(t - HG) * 1.6) * np.cos((t - HG) * 8.2)
        y = np.array([np.sin(a), 0, np.cos(a)])
        o.append(("cross", SP.lay("cross", CR + (0, 0, .11) - y * .11, y, (0, -1, 0), .8)))
    if t >= LAY:
        o.append(("halfcookie", SP.lay("halfcookie", CK, (1, .3, 0))))
    return o


def day(q, t, **k):
    q.gl.append(fx.motes(t, q.c["eye"], np.array(q.c["tgt"]) - q.c["eye"], col=(1., .8, .5), k=.8))
    p = dict(sat=1.05, expo=1.05, con=.12, shad=(.001, .001, .002))
    p.update(k)
    return q.out(p, L=k.get("L", SUN)) if "L" not in k else q.out({a: b for a, b in p.items() if a != "L"}, L=k["L"])


def crossin(t, so):
    """Крестик в пальцах правой руки."""
    return [infist(so, "R", "cross", (0, .10, .02), (0, 1, 0), (0, 0, 1), .8)] if t < HG else []


def walker(a, b, **k):
    return Act("std", [(a, dict(x=.05, y=-1.9, yaw=182, foot=1., hp=10, alp=6, alb=14, Rl=(.16, .30, 1.02))), (2.4, dict(y=-.35, x=.12)), (4.0, dict(hp=14)), (5.0, dict(y=.22, x=.14, hp=12)), (6.2, dict(cp=8, R=tuple(CR + (.02, -.16, -.02)), hp=8)), (HG, dict()), (7.3, dict(Rl=(.18, .34, 1.06), hp=6)), (b, dict(cp=2, hp=14))], a, b, skin="dex", vest=True, seed=1, left=crossin, **k)


def a_hill():
    """Утро, холм над живым городом. 1DEX1 подходит к камню."""
    SS.E.need("grave")
    A = walker(-.2, 8.8)
    c = Cam((0., dict(eye=(-2.35, -3.6, 2.55), tgt=(.30, 1.6, 1.15), fov=50, ap=3, f=(0, .6, 1.))), (4.4, dict(eye=(-1.70, -2.75, 1.75), tgt=(.30, 1.6, .98), fov=48)), hand=.3, seed=1)

    def f(t):
        q = Frame(t, MN, c.at(t)).add(A)
        q.W += things(t)
        q.sp = [dict(p=(-3.0, -4.6, 3.4), d=(.55, .80, -.40), a=60, r=12, c=(16, 14.6, 14), soft=.9)]
        q.L += [((-.7, -.6, 1.2), 2.8, (.9, .84, .78), .5)]
        return day(q, t, black=float(1 - ss(t, 0., .7)))
    return f


def b_cross():
    """Крестик повис на камне рядом с жетоном."""
    SS.E.need("grave")
    A = walker(-.2, 8.8)
    c = Cam((4.4, dict(eye=(1.42, -.10, 1.36), tgt=(.16, .84, 1.04), fov=46, ap=8, f=tuple(CR))), (8.4, dict(eye=(1.22, .02, 1.28), tgt=(.20, .86, 1.02), fov=42)), hand=.35, seed=2)

    def f(t):
        q = Frame(t, MN, c.at(t)).add(A)
        q.W += things(t)
        q.sp = [dict(p=(3.4, -2.6, 2.8), d=(-.70, .80, -.44), a=56, r=9, c=(14, 12.8, 12), soft=.9)]
        q.L += [((1.2, .2, 1.3), 1.9, (.85, .80, .74), .5)]
        return day(q, t)
    return f


def halves_(t, so):
    """Печенье: целое, половинки, половинка во рту."""
    o = []
    if t < BR:
        r, l = P.fistm(so, "R")[:3, 3], P.fistm(so, "L")[:3, 3]
        o.append(("cookie", SP.lay("cookie", (r + l) / 2 + (-.05, .04, .06), r - l, (.35, -.5, .8), 1.)))
    else:
        if t < LAY:
            o.append(infist(so, "L", "halfcookie", (0, .06, .05), (.2, 1, .3), (1, 0, 0)))
        if t < EAT:
            o.append(infist(so, "R", "halfcookie", (0, .06, .05), (-.2, 1, .3), (1, 0, 0)))
        elif t < EAT + 1.0:
            o.append(mouth(so, side=-1., s=.62 * (1 - .75 * float(ss(t, EAT + .2, EAT + 1.)))))
    return o


def kneel(a, b, **k):
    """На колене у камня: ломает печенье, кладёт половину, ест половину, кулак о камень."""
    h = dict(KN, cp=10, hp=14, hy=0, x=GX + .50, y=GY - .84, yaw=184)
    chew = lambda t, p: p["hp"].__iadd__(3.2 * np.sin((t - EAT) * 16) * float(ss(t, EAT + .15, EAT + .3) * (1 - ss(t, EAT + 1.5, EAT + 1.9))))      # noqa: E731
    K = [(8.0, dict(h, Rl=(.14, .42, .98), Ll=(-.14, .42, .98))), (9.3, dict()), (BR, dict(Rl=(.20, .43, .99), Ll=(-.20, .43, .99)), "in"), (10.05, dict(hp=18)), (LAY, dict(cp=42, hp=2, hy=6, L=tuple(CK + (.02, -.17, .20)), Rl=(.24, .34, .92))), (11.05, dict()), (11.6, dict(cp=8, hp=4, hy=0, Ll=(-.24, .26, .92), Rl=(.12, .44, 1.04))), (EAT, dict(Rl=(.05, .43, 1.13), hp=10)), (12.6, dict(Rl=(.22, .34, .90), hp=6)), (13.59, dict(hp=12)), (13.6, dict(KN, x=GX + .70, hp=12)),
         (14.4, dict(cp=18, hp=8, x=GX + .70, R=tuple(FS + (.05, -.13, .03)))), (BMP, dict(R=tuple(FS)), "in"), (16.2, dict(hp=18)), (18., dict(hp=22))]
    return Act("std", K, a, b, skin="dex", vest=True, seed=1, left=halves_, mod=chew, breath=(.3, 1.), **k)


def c_cookie():
    """Половину кладёт рядом, половину ест сам."""
    SS.E.need("grave")
    A = kneel(8.0, 18.)
    C3 = [Cam((8.4, dict(eye=(1.42, 1.42, 1.34), tgt=(.44, .42, 1.06), fov=40, ap=6, f=(.5, .45, 1.1))), (10.4, dict(eye=(1.30, 1.34, 1.30), fov=37)), hand=.35, seed=3),
          Cam((10.4, dict(eye=(-.80, .02, .98), tgt=(.38, .60, .52), fov=46, ap=6, f=tuple(CK))), (11.6, dict(eye=(-.74, .06, .94), tgt=(.38, .62, .54), fov=44)), hand=.35, seed=9),
          Cam((11.6, dict(eye=(1.34, 1.30, 1.30), tgt=(.46, .42, 1.12), fov=36, ap=6, f=(.5, .4, 1.2))), (13.6, dict(eye=(1.24, 1.22, 1.28), fov=34)), hand=.35, seed=10)]

    def f(t):
        q = Frame(t, MN, C3[0 if t < 10.4 else 1 if t < 11.6 else 2].at(t)).add(A)
        q.W += things(t)
        if BR < t < BR + 1.2:
            so = A.sol(BR)[0]
            p = (P.fistm(so, "R")[:3, 3] + P.fistm(so, "L")[:3, 3]) / 2 + (0, 0, .08)
            g = np.random.default_rng(3)
            v = g.normal(0, .30, (22, 3)) + (0, 0, .35)
            x = t - BR
            z = p + v * x + (0, 0, -4.9 * x * x)
            q.db += [bx(tuple(a), (.006, .006, .005), "oak_planks#c08a4c") for a in z if a[2] > .02]
        q.sp = [dict(p=(-2.4, -2.6, 2.6), d=(.66, .70, -.40), a=54, r=9, c=(12, 11, 10.4), soft=.9)]
        q.L += [((1.3, .9, 1.7), 2.2, (1.1, 1.0, .9), .5)] if not 10.4 <= t < 11.6 else [((-.3, .1, 1.2), 1.9, (1.0, .94, .86), .5)]
        return day(q, t)
    return f


def d_fist():
    """Кулак о камень. Внизу проснувшийся город."""
    SS.E.need("grave")
    A = kneel(13., 18.)
    c = Cam((13.6, dict(eye=(-1.30, -1.95, 1.42), tgt=(.42, 1.9, .82), fov=52, ap=4, f=tuple(FS))), (17.6, dict(eye=(-1.55, -2.45, 1.70), tgt=(.42, 1.9, .90), fov=52)), hand=.3, seed=4)

    def f(t):
        q = Frame(t, MN, c.at(t)).add(A)
        q.W += things(t)
        q.sp = [dict(p=(-3.0, -4.6, 3.4), d=(.55, .80, -.40), a=60, r=12, c=(24, 22, 22), soft=.9)]
        q.L += [((-.7, -.6, 1.2), 2.8, (1.2, 1.1, 1.0), .5)]
        return day(q, t)
    return f


# ------------------------------------------------------------ четверо и фото
D0 = np.array([.79, .02])
FW = np.array([np.sin(np.radians(32)), -np.cos(np.radians(32))])
M0 = D0 + FW * 1.14
GV = 21.35


def pic(so, side, to, k=1.):
    """Фото в кулаке, лицом к точке to."""
    f = P.fistm(so, side)[:3, 3]
    n = np.array(to, float) - f
    n /= np.linalg.norm(n)
    u = np.array([0, 0, 1.]) - n * n[2]
    u /= np.linalg.norm(u)
    return SP.lay("photo", f + u * .17 + n * .06, u, -n, k)


def ddex(a, b, **k):
    return Act("std", [(a, dict(x=D0[0], y=D0[1], yaw=200, foot=1., hp=16, alp=6, alb=14, arp=8, arb=14)), (19.0, dict()), (19.8, dict(yaw=38, hp=2)), (21.0, dict(Rl=(.10, .46, 1.10))), (GV, dict(Rl=(.10, .46, 1.13))), (22.0, dict(Rl=(.14, .40, 1.14), hp=14)), (24.2, dict(hp=18)), (25.2, dict(hp=20)), (b, dict())], a, b, skin="dex", vest=True, seed=1, breath=(.3, .8), **k)


def dmag(a, b, **k):
    p = M0 + FW * 1.9
    return Act("master_face", [(a, dict(x=p[0], y=p[1], yaw=212, foot=1., hp=8, alp=4, alb=12, arp=8, arb=20)), (18.4, dict()), (20.2, dict(x=M0[0], y=M0[1])), (20.5, dict(Rl=(.16, .26, 1.02))), (21.0, dict(Rl=(.02, .44, 1.14), cp=6)), (GV + .15, dict()), (22.0, dict(free=True, arp=10, arb=16, cp=2, hp=4)), (b, dict())], a, b, seed=2, talk=[(22.0, T47)], **k)


def photo_at(t, D, M):
    h1 = P.headm(D.sol(t)[0])[:3, 3]
    A = pic(M.sol(t)[0], "R", h1)
    B = pic(D.sol(t)[0], "R", h1)
    return P.blend4(A, B, float(ss(t, GV, GV + .28)))


def e_four():
    """За спиной четверо без шлемов. Магистр отдаёт фото. «Телефон держи включённым.»"""
    SS.E.need("grave")
    D, M = ddex(17., 25.6), dmag(17., 25.6)
    R = [Act(k + "_face", [(17., dict(x=x, y=y, yaw=yw, foot=1., hp=8, arp=4, alp=4, aro=6, alo=6, arb=12, alb=12, sf=.12)), (25.6, dict(hp=5))], 17., 25.6, seed=i + 3) for i, (k, x, y, yw) in enumerate((("mute", 3.05, -3.35, 212), ("cook", 3.75, -2.35, 226), ("teach", 4.25, -1.15, 242)))]
    c = Cam((17.6, dict(eye=(-1.45, -.35, 1.46), tgt=(1.55, -.75, 1.26), fov=48, ap=5, f=(.8, 0., 1.5))), (21.4, dict(eye=(-1.05, -.60, 1.46), tgt=(1.35, -.62, 1.32), fov=46, f=(1.1, -.5, 1.4))), (25., dict(eye=(-.80, -.72, 1.48), tgt=(1.32, -.60, 1.36), fov=43)), hand=.35, seed=5)

    def f(t):
        q = Frame(t, dict(MN, sun=(2.4, 1.75, 1.15)), c.at(t)).add(D, M, *R)
        q.W += things(t)
        if t > 20.3:
            q.W.append(("photo", photo_at(t, D, M)))
        q.sp = [dict(p=(2.6, 8., 6.), d=(-.32, -1, -.52), a=70, r=24, c=(20, 15, 10), soft=.9)]
        q.L += [((-.3, -.7, 1.8), 3.0, (1.2, 1.05, .9), .5)]
        return day(q, t, expo=1.0, L=(.34, .92, .30))
    return f


def f_photo():
    """Фото: рядом с зачёркнутым лицом пустое место."""
    SS.E.need("grave")
    D, M = ddex(17., 28.4, head=False), dmag(17., 28.4)
    Ph = photo_at(25.6, D, M)
    u, n = Ph[:3, 1] / np.linalg.norm(Ph[:3, 1]), -Ph[:3, 0] / np.linalg.norm(Ph[:3, 0])
    m = (Ph @ np.append(SP.lay.c["photo"], 1))[:3]
    r = np.cross(u, n)
    c = Cam((25., dict(eye=tuple(m + n * .56 + u * .05 - r * .04), tgt=tuple(m - r * .04), fov=40, ap=12, f=tuple(m))), (28., dict(eye=tuple(m + n * .42 + u * .04 + r * .10), tgt=tuple(m + r * .10), fov=36)), hand=.4, seed=6)

    def f(t):
        q = Frame(t, dict(MN, sun=(2.4, 1.75, 1.15)), c.at(t)).add(D)
        q.W.append(("photo", photo_at(t, D, M)))
        q.sp = [spot(tuple(m + n * 1.2 + u * 1.4), tuple(m), 44, 6, (7, 6.4, 5.8))]
        return day(q, t, expo=1.0, L=(.34, .92, .30), black=float(ss(t, 27.7, 28.)))
    return f


# ------------------------------------------------------------- «Дело закрыто»
from sc4 import ARCH, TB                                            # noqa: E402
ST = 29.35
cue(28., "архив гул", .6, d=9.2), cue(ST, "штамп", 1.2), cue(35.05, "свет погас", 1.2)


def g_stamp():
    """Папка на столе. Перчатка ставит печать: «ДЕЛО ЗАКРЫТО»."""
    SS.E.need("archive")
    p = TB + np.array([.02, -.02, .02])
    A = Act("master", [(27.8, dict(x=-.36, y=26.92, yaw=194, cp=14, hp=26, hy=-10, arp=8, arb=20, L=tuple(p + (.10, -.10, .42)))), (28.7, dict(L=tuple(p + (.0, -.02, .40)))), (ST - .28, dict(L=tuple(p + (0, 0, .46)))), (ST, dict(L=tuple(p + (0, 0, .215)), cp=20), "in"), (ST + .3, dict()), (30.2, dict(L=tuple(p + (.26, -.16, .46)), cp=12)), (32.2, dict(L=tuple(p + (.36, -.24, .40))))], 27.8, 32.2, seed=2)
    c = Cam((28., dict(eye=(-1.62, 26.72, 1.66), tgt=tuple(p + (0, .02, .06)), fov=42, ap=8, f=tuple(p))), (32., dict(eye=(-1.46, 26.86, 1.58), tgt=tuple(p + (0, .02, .0)), fov=36)), hand=.5, seed=7, shake=[(ST, .35, 9)])

    def f(t):
        q = Frame(t, ARCH, c.at(t)).add(A)
        q.W.append(("folder_char", SP.lay("folder_char", TB, (.04, 1., 0), (0, 0, -1))))
        if t >= ST:
            q.W.append(("closed", SP.lay("closed", TB + (.0, .02, .024), (.16, 1., 0), (0, 0, -1), 1.)))
        l = P.fistm(A.sol(t)[0], "L")[:3, 3]                        # штамп в кулаке
        q.db += [bx(tuple(l + (0, 0, -.115)), (.035, .035, .06), "spruce_planks"), bx(tuple(l + (0, 0, -.178)), (.13, .055, .018), "spruce_planks#6a4a2c"), bx(tuple(l + (0, 0, -.199)), (.125, .05, .006), "red_concrete")]
        q.sp = [spot((-.4, 24.6, 4.4), (-1.1, 27.2, 1.0), 70, 10, np.array([16, 15.4, 13.6])), spot((-2.0, 26.0, 3.2), tuple(TB), 40, 7, (9, 8.8, 8.2))]
        q.L = [((0, 28.4, 3.6), 5., (2.2, .16, .12), .3), ((-1.5, 26.9, 1.8), 2.0, (.7, .66, .6), .4)]
        q.gl.append(fx.motes(t, q.c["eye"], np.array(q.c["tgt"]) - q.c["eye"], col=(.9, .9, .95), k=.4))
        return q.out(dict(expo=1.15, con=.16, shad=(0, .001, .003), black=float(1 - ss(t, 28., 28.4))))
    return f


def h_close():
    """Шкаф 667 закрыт. Свет гаснет."""
    SS.E.need("archive")
    c = Cam((32., dict(eye=(.04, 25.6, 1.62), tgt=(0, 29.6, 1.45), fov=42, ap=5, f=(0, 29.1, 1.4))), (36.8, dict(eye=(.04, 23.4, 1.75), tgt=(0, 29.6, 1.50), fov=42)), hand=.35, seed=8)

    def f(t):
        k = float(1 - ss(t, 34.95, 35.05))
        r = float(1 - ss(t, 35.75, 35.85)) * (1. if t < 35.55 else .3 + .7 * float(np.sin(t * 70) > 0))
        q = Frame(t, dict(ARCH, emk=.02 + .98 * k, haze=.030, blk=.02 + .6 * k), c.at(t))
        q.sp = [spot((-.4, 24.6, 4.4), (-.1, 29.2, 1.4), 70, 10, np.array([18, 17.4, 15.6]) * k)]
        q.L = [((0, 28.4, 3.4), 5., (2.6 * r, .18 * r, .13 * r), .3), ((0, 31.9, 3.9), 1.0, (4 * r, .2 * r, .1 * r), .2)]
        q.sm.append(fog(40, (-2.2, 24, .05), (2.2, 30, .4), (.5, 1.2), (.030, .034, .042), .26, 2))
        return q.out(dict(expo=1.2, con=.18, shad=(0, .001, .004), black=float(ss(t, 36.2, 36.7))))
    return f


CD = round(titles.credits_len(1080) * 60) / 60


def credits():
    def f(t, W, H):
        return titles.credits(t - 37.3, W, H, CD)
    f.flat = True
    return f


SHOTS = [("s9_01", 0., 4.4, a_hill), ("s9_02", 4.4, 8.4, b_cross), ("s9_03", 8.4, 13.6, c_cookie), ("s9_04", 13.6, 17.6, d_fist), ("s9_05", 17.6, 25., e_four), ("s9_06", 25., 28., f_photo), ("s9_07", 28., 32., g_stamp), ("s9_08", 32., 36.8, h_close), ("s9_09", 36.8, 37.3 + CD, credits)]
END = SHOTS[-1][2]
