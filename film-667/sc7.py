"""Сцена 7 «Последняя страница»: тишина, капает вода. «Сердце он прячет в первом, кого обратил»."""
import numpy as np
import play as P
P.scene("7")
import fx                                                           # noqa: E402
import scenes_places as SP                                          # noqa: E402
from play import Act, Cam, Frame, bx, cue, fog, gun, infist, neck, say, spot, ss      # noqa: E402
from sc6d import A6, blaze                                          # noqa: E402

S7 = dict(A6, haze=.026, svol=1.2, skyc=(.070, .078, .098), gnd=(.034, .033, .034))
COLD = dict(p=(0.6, 13.5, 4.2), d=(-.03, -1, -.26), a=86, r=28, c=(52, 66, 92), soft=.7)
T37 = say(37, 2.3)
T38 = say(38, 10.0, "whisper")
T39 = say(39, 18.0)
T40 = say(40, 22.6, "helmet")
DRIP = [(1.78, 1.9, .35 + 1.17 * i) for i in range(27)] + [(-1.86, 3.4, .9 + 1.63 * i) for i in range(19)]
cue(0., "архив гул", .35, d=30.5), cue(0., "огонь", .22, d=30.5)
for _x, _y, _t in DRIP:
    cue(_t + .92, "капля", .34, pan=.5 if _x > 0 else -.5, pitch=1. + .12 * np.sin(_t * 7))
cue(5.2, "доспех", .5), cue(6.0, "бумага", .7), cue(7.7, "бумага", .8), cue(8.3, "бумага", .5), cue(14.6, "печенье хрустнуло", .3), cue(20.9, "доспех", .4), cue(21.3, "бумага", .5), cue(28.7, "гром далеко", 1.)
DX = dict(x=-.62, y=1.15, yaw=88)
MX = dict(x=.66, y=1.05, yaw=-90)


def drip(q, t):
    """Капли с труб: летят 4,6 м вниз и разбиваются в лужицах."""
    for x, y, t0 in DRIP:
        a = t - t0
        h = 4.52 - 4.9 * a * a * 1.08
        if 0 <= a and h > .02:
            q.gl.append(np.array([[x, y, h, .009, 0, 0, .02 + .05 * min(a, 1), 0, .30, .36, .46, 0]]))
        q.gl.append(fx.sparks(t, t0 + .92, (x, y, .03), n=12, d=(0, 0, 1.4), spread=.7, speed=(.4, 1.3), kind="fire", life=.32, seed=int(t0 * 10), w=.004) * np.array([1, 1, 1, 1, 1, 1, 1, 1, .05, .12, .4, 1.]))
    for x, y in ((1.78, 1.9), (-1.86, 3.4)):                        # лужи
        g = np.random.default_rng(int(abs(x) * 100))
        for i in range(26):
            r, a = .34 * np.sqrt(g.random()), g.uniform(0, 6.28)
            q.db.append(bx((x + r * np.cos(a) * 1.3, y + r * np.sin(a), .006 + .0002 * i), (g.uniform(.05, .12), g.uniform(.05, .12), .004), "polished_deepslate#5c646e", wet=1., tex=.1))


def common(q, t):
    drip(q, t)
    blaze(q, t, q.c["eye"], k=.45, pts=[(1.7, 7.4, .8), (-1.4, 8.6, 1.), (.8, 9.4, .9), (-2.0, 6.8, .6)])
    q.L = [((-1.2, 7.4, .7), 5.5, (1.5, .62, .2), .3), ((1.4, 7.6, .7), 5., (1.4, .58, .18), .3)] + [z for z in q.L if z[0][1] < 5]
    q.gl.append(fx.motes(t, q.c["eye"], (0, 1, .05), col=(1., .62, .35), k=.45))
    q.sm.append(fog(44, (-2.4, 2.5, .05), (2.4, 12, .5), (.5, 1.2), (.040, .046, .058), .26, 2))


PT_ = (.07, .77, 1.47)                                             # куда упирается палец Магистра: зачёркнутое лицо
GUN = ((.33, .16, .98), (.22, .10, .97), (-.3, .9, 0), dict(ew=1.2))        # дробовик стволом вверх у правого плеча


def mg(t0, t1, **k):
    """Магистр: дробовик в правой руке, левой достаёт лист и подаёт."""
    G = dict(hold=GUN, tw=0.)
    return Act("master", [(-.5, dict(MX, **G, hp=10, hy=4, Ll=(-.30, .06, .80), sf=.15)), (2.2, dict()), (3.6, dict(hp=2)), (4.6, dict(hp=20, cp=4)), (5.2, dict(Ll=(-.06, .22, 1.13), hp=24)), (5.8, dict()), (6.6, dict(Ll=(-.04, .50, 1.22), hp=4, cp=6)), (7.6, dict()), (8.4, dict(Ll=(-.28, .10, .82), cp=2, hp=8)), (14., dict(hp=14)), (18.2, dict(hp=6)), (20.2, dict(hp=20)), (20.5, dict(hp=24, cp=6)),
                          (20.6, dict(x=.42)), (21.3, dict(L=PT_)), (22.6, dict()), (23.4, dict(Ll=(-.26, .14, .86), hp=10, cp=2)), (24.4, dict(x=.60)), (25.0, dict(hp=20, hy=10)), (27.6, dict(hp=6, hy=0)), (28.9, dict(hp=-22)), (31., dict())],
               t0, t1, w="sg_master", seed=2, talk=[(22.6, T40)], left=lambda t, so: [infist(so, "L", "pagefold", (0, .165, .03), (0, 1, 0), (0, 0, 1), 1.35)] if 5.45 < t < 7.45 else [], **k)


def folder_l(so):
    return ("folder_char", SP.lay("folder_char", *hug(so), 1.))


def hug(so):
    """Папка прижата к груди левой рукой."""
    import assets as A_
    H = so["M"][0][A_.CHEST]
    R = H[:3, :3] / np.linalg.norm(H[:3, 0])
    return (H @ np.array([2.2, -4.0, 16.0, 1.]))[:3], R @ np.array([-.10, 0, 1.]), R @ np.array([0, -1., 0])


def page(so):
    """Лист в правой руке: лицом к читающему."""
    l = P.fistm(so, "R")[:3, 3]
    h = P.headm(so)[:3, 3]
    n = h - l
    n /= np.linalg.norm(n)
    u = np.array([0, 0, 1.]) - n * n[2]
    return ("page", SP.lay("page", l + u / np.linalg.norm(u) * .115 + n * .03, u, -n, 1.))


def dx(t0, t1, **k):
    f = (.02, .17, 1.03)
    return Act("std", [(-.5, dict(DX, Ll=f, Rl=(.27, .10, .74), hp=26, cp=6, hy=0, sf=.2)), (1.8, dict(hp=24)), (2.4, dict(hp=-6, cp=0, hy=2)), (4.8, dict(hp=2, Rl=(.27, .12, .80))), (6.8, dict(Rl=(.10, .40, 1.20), cp=6, hp=8)), (7.45, dict(Rl=(.09, .42, 1.22))), (8.3, dict(Rl=(.10, .44, 1.17), cp=2, hp=9)), (9.6, dict(hp=11)), (13.6, dict(hp=6)), (14.2, dict(hp=26, hy=6)), (14.4, dict(Rl=(.10, .42, 1.12), hp=30)), (17.0, dict()), (17.6, dict(hp=-4, hy=0, cp=0, Rl=(.26, .22, .86))), (20.3, dict(hp=-4)), (20.4, dict(Rl=(.06, .44, 1.18), hp=22)), (24.2, dict(hp=18)), (25.4, dict(hp=-6)), (28.7, dict()), (29.1, dict(hp=-30)), (31., dict())],
               t0, t1, skin="dex", vest=True, seed=1, talk=[(2.3, T37), (10., T38), (18., T39)], **k)


def held(t, so):
    """Что у 1DEX1 в руках: папка у груди, лист, печенье, фото."""
    o = [neck(so, t), folder_l(so)]
    if 7.45 <= t < 14.3:
        o.append(infist(so, "R", "pagefold", (0, .165, .03), (0, 1, 0), (0, 0, 1), 1.35) if t < 8.2 else page(so))
    elif 14.3 <= t < 17.4:
        p = P.fistm(so, "R")[:3, 3]
        o.append(("halfcookie", SP.lay("halfcookie", p + (.03, -.01, .118), (.1, 1, .05), (.16, -.10, 1.), .80)))
    elif t >= 20.35:
        o.append(photo(so))
    return o


def photo(so):
    F_ = P.fistm(so, "R")[:3, 3]
    n = P.headm(so)[:3, 3] + (.12, 0, 0) - F_
    n /= np.linalg.norm(n)
    u = np.array([0, 0, 1.]) - n * n[2]
    u /= np.linalg.norm(u)
    return ("photo", SP.lay("photo", F_ + u * .165 + n * .07 + np.cross(u, n) * .04, u, -n, 1.))


def a_silence():
    """Огонь догорает, капает вода. «Где страница?»"""
    A, B = dx(0, 5, left=held), mg(0, 5)
    c = Cam((0., dict(eye=(1.72, -1.9, .62), tgt=(.0, 2.4, 1.20), fov=44, ap=6, f=(1.78, 1.9, .1))), (1.9, dict(f=(-.4, 1.1, 1.3))), (3.7, dict(eye=(1.45, -1.6, .74), tgt=(-.02, 2.2, 1.24), fov=43)), hand=.4, seed=1)

    def f(t):
        q = Frame(t, S7, c.at(t)).add(A, B)
        common(q, t)
        q.sp = [COLD, spot((-.4, -2.8, 4.3), (0, 1.2, 1.1), 50, 12, (56, 58, 66))]
        q.L += [((.4, -.5, 1.9), 3.6, (.95, 1.0, 1.15), .5)]
        return q.out(dict(expo=1.2, con=.18, shad=(0, .001, .004), black=float(1 - ss(t, .05, .9))))
    return f


def b_page():
    """Магистр достаёт из-под доспеха сложенный лист и отдаёт."""
    A, B = dx(3, 8.6, left=held), mg(3, 8.6)
    c = Cam((3.7, dict(eye=(-.62, -.42, 1.62), tgt=(.50, 1.02, 1.36), fov=42, ap=9, f=(.6, 1.0, 1.5))), (5.4, dict(f=(.42, .95, 1.2))), (7.6, dict(eye=(-.42, -.62, 1.56), tgt=(.12, 1.02, 1.32), fov=44, f=(.1, .95, 1.25))), hand=.5, seed=2)

    def f(t):
        q = Frame(t, S7, c.at(t)).add(A, B)
        common(q, t)
        q.sp = [spot((-1.9, -2.2, 3.6), (.4, 1.0, 1.3), 50, 10, (30, 28, 26)), spot((1.8, 4.6, 3.8), (.4, 1.0, 1.5), 56, 12, (24, 30, 42))]
        q.L += [((-.3, -.3, 1.7), 2.8, (.60, .55, .50), .5)]
        return q.out(dict(expo=1.2, con=.18, shad=(0, .001, .004)))
    return f


def c_read():
    """Только лицо: 1DEX1 читает. «Сердце он прячет в первом, кого обратил»."""
    A = dx(7, 14.6, left=held)
    c = Cam((7.8, dict(eye=(.80, 1.34, 1.50), tgt=(-.55, 1.12, 1.57), fov=38, ap=12, f=(-.40, 1.12, 1.6))), (13.8, dict(eye=(.54, 1.28, 1.52), tgt=(-.55, 1.12, 1.60), fov=35)), hand=.4, seed=3)

    def f(t):
        q = Frame(t, S7, c.at(t)).add(A)
        common(q, t)
        q.sp = [spot((1.8, -.8, 2.6), (-.5, 1.15, 1.45), 44, 8, (15, 14.4, 13.6)), spot((-2.2, 3.4, 3.4), (-.6, 1.1, 1.5), 50, 9, (22, 28, 40))]
        q.L += [((.1, 1.05, 1.0), 1.4, (.42, .36, .24), .3)]          # отсвет от листа
        return q.out(dict(expo=1.2, con=.16, shad=(0, .001, .004)))
    return f


def d_cookie():
    """Половинка печенья в ладони."""
    A = dx(13.6, 18, left=held)
    c = Cam((13.8, dict(eye=(.34, .58, 1.70), tgt=(-.24, 1.08, 1.26), fov=38, ap=14, f=(-.18, 1.05, 1.16))), (16.6, dict(eye=(.26, .64, 1.63), tgt=(-.22, 1.07, 1.26), fov=35)), hand=.4, seed=4)

    def f(t):
        if t < 14.3:                                                # лист убран, ладонь пустая — начинаем сразу с печенья
            t = 14.3 + (t - 13.8) * .02
        q = Frame(t, S7, c.at(t)).add(A)
        common(q, t)
        q.sp = [spot((.9, .2, 2.6), (-.18, 1.05, 1.1), 40, 7, (8, 7.5, 6.8))]
        q.L += [((-.1, .4, 1.6), 1.8, (.5, .47, .42), .4), ((.6, 1.6, .9), 1.6, (.2, .3, .5), .4)]
        return q.out(dict(expo=1.2, con=.16, shad=(0, .001, .004)))
    return f


def e_why():
    """«Почему вы сразу не сказали?»"""
    A, B = dx(16, 21, left=held), mg(16, 21)
    c = Cam((16.6, dict(eye=(1.10, -.10, 1.70), tgt=(-.50, 1.10, 1.50), fov=40, ap=9, f=(-.45, 1.1, 1.6))), (20.4, dict(eye=(1.00, -.02, 1.69), tgt=(-.52, 1.10, 1.52), fov=37)), hand=.5, seed=5)

    def f(t):
        q = Frame(t, S7, c.at(t)).add(A, B)
        common(q, t)
        q.sp = [spot((1.9, -1.6, 3.3), (-.6, 1.1, 1.4), 46, 10, (26, 24, 22)), spot((-1.8, 4.0, 3.6), (-.4, 1.2, 1.5), 52, 10, (24, 30, 42))]
        q.L += [((.4, .0, 1.7), 2.4, (.52, .48, .44), .5)]
        return q.out(dict(expo=1.2, con=.17, shad=(0, .001, .004)))
    return f


def f_photo():
    """Фото: пятеро, последнее лицо зачёркнуто. Рука в латной перчатке показывает на него."""
    A, B = dx(20, 24, left=held, head=False), mg(20, 24)
    Ph = photo(A.sol(21.6)[0])[1]
    m, u, n = Ph[:3, 3], Ph[:3, 1] / np.linalg.norm(Ph[:3, 1]), -Ph[:3, 0] / np.linalg.norm(Ph[:3, 0])
    m = (Ph @ np.append(SP.lay.c["photo"], 1))[:3]
    c = Cam((20.4, dict(eye=tuple(m + n * .52 + u * .04), tgt=tuple(m), fov=40, ap=12, f=tuple(m))), (22.5, dict(eye=tuple(m + n * .40 + u * .04 - np.cross(u, n) * .04), tgt=tuple(m - np.cross(u, n) * .06), fov=36)), hand=.4, seed=6)

    def f(t):
        q = Frame(t, S7, c.at(t)).add(A, B)
        common(q, t)
        q.sp = [spot(tuple(m + n * 1.4 + u * 1.5), tuple(m), 40, 6, (13, 12.4, 11.4))]
        q.L += [(tuple(m + n * .8 + u * .2), 1.6, (.42, .40, .36), .4)]
        return q.out(dict(expo=1.2, con=.15, shad=(0, .001, .003)))
    return f


def g_friend():
    """«Это был мой лучший друг. Я тогда не смог. Поэтому он и вернулся.»  Наверху гром: оба поднимают головы."""
    A, B = dx(22, 31, left=held), mg(22, 31)
    c = Cam((22.5, dict(eye=(-.98, .34, 1.50), tgt=(.60, 1.05, 1.52), fov=40, ap=10, f=(.55, 1.05, 1.5))), (27.8, dict(eye=(-.62, .30, 1.50), tgt=(.62, 1.05, 1.58), fov=37)), (28.8, dict(eye=(-.9, -1.1, 1.22), tgt=(.05, 1.3, 1.62), fov=46, f=(0, 1.1, 1.5)), "io"), (30.6, dict(eye=(-.9, -1.15, 1.20), tgt=(.05, 1.3, 1.68), fov=46)), hand=.5, seed=7, shake=[(28.75, .7, 3)])

    def f(t):
        q = Frame(t, dict(S7, emk=.5 * float(np.exp(-max(t - 28.75, 0) * 3) * (t > 28.75) * (np.sin(t * 60) > 0))), c.at(t)).add(A, B)
        common(q, t)
        q.sp = [spot((-1.8, -1.6, 3.4), (.6, 1.05, 1.4), 46, 10, (27, 25, 23)), spot((1.8, 4.0, 3.6), (.6, 1.1, 1.6), 52, 10, (24, 30, 42))]
        q.L += [((-.6, -.2, 1.5), 2.4, (.50, .47, .44), .5)]
        return q.out(dict(expo=1.2, con=.17, shad=(0, .001, .004), black=float(ss(t, 30.0, 30.5))))
    return f


SHOTS = [("s7_01", 0., 3.7, a_silence), ("s7_02", 3.7, 7.8, b_page), ("s7_03", 7.8, 13.8, c_read), ("s7_04", 13.8, 16.6, d_cookie), ("s7_05", 16.6, 20.4, e_why), ("s7_06", 20.4, 22.5, f_photo), ("s7_07", 22.5, 30.6, g_friend)]
END = SHOTS[-1][2]
