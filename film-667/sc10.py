"""После титров: шкафы 666, 667 и открытый пустой 668. Телефон."""
import numpy as np
import play as P
P.scene("10")
import assets as A_                                                 # noqa: E402,F401
import fx                                                           # noqa: E402
import models                                                       # noqa: E402
import scenes_places as SP                                          # noqa: E402
import scenes_still as SS                                           # noqa: E402
from play import Act, Cam, Frame, bx, cue, fog, say, spot, ss, wob      # noqa: E402

T48 = say(48, 11.9, "phone")
V = dict(SS.ROOM, name="vault", haze=.030, svol=1.4, emk=1., blk=.5, skyc=(.016, .018, .024), gnd=(.010, .010, .012))
RING = [3.9, 6.1, 8.3, 10.3]
PH = np.array([5.10, 1.62, .83])
UP = 10.95
cue(0., "архив гул", .8, d=15.6), cue(1.0, "капля", .5), cue(5.2, "капля", .4), cue(2.9, "дверца скрипит", .6), cue(UP, "сняли трубку", 1.), cue(15.25, "глаза открылись", 1.1), cue(15.45, "свет погас", 1.)
for _t in RING:
    cue(_t, "старый телефон", .5 if _t < 8 else .9, d=1.4, pan=.5 if _t < 8 else 0.)


def red(q, k=1.):
    q.L = [((x, 2.2, 3.1), 3.6, (2.0 * k, .14 * k, .10 * k), .3) for x in (-3.2, 0, 3.2)]


def ringing(t):
    return any(a <= t < a + 1.4 for a in RING) and t < UP


def phone(q, t, hs=None):
    """Старый телефон на столике: трубка дрожит от звонка, мигает лампочка."""
    j = .006 * np.sin(t * 160) if ringing(t) else 0.
    q.db += [bx(tuple(PH + (0, 0, .045)), (.115, .10, .045), "black_concrete#38383c"), bx(tuple(PH + (0, -.02, .10)), (.085, .07, .014), "black_concrete#48484e"), bx(tuple(PH + (-.075, .03, .115)), (.012, .03, .02), "black_concrete#38383c"), bx(tuple(PH + (.075, .03, .115)), (.012, .03, .02), "black_concrete#38383c")]
    q.db += [bx(tuple(PH + ((i % 3 - 1) * .032, -.045 + (i // 3) * .024 - .02, .116)), (.011, .008, .004), "white_concrete#b8b8bc") for i in range(9)]
    if hs is None:
        q.W.append(("handset", SP.lay("handset", PH + (0, .04, .145 + abs(j)), (1, .02 + j, 0), (0, 0, 1.), 1.)))
    on = ringing(t) and np.sin(t * 26) > -.2
    p = PH + (.09, -.085, .098)
    q.db.append(bx(tuple(p), (.010, .008, .006), "red_concrete"))
    if on:
        q.gl.append(np.array([[*p, .012, 0, 0, 0, 0, 6., .4, .3, 0], [*p, .07, 0, 0, 0, 0, .9, .05, .04, 0]]))
        q.L.append((tuple(p + (0, -.06, .08)), .9, (1.4, .10, .07), .1))


def a_row():
    """Камера едет вдоль шкафов: 666, 667, 668. Дверца открыта."""
    SS.E.need("vault")
    c = Cam((0., dict(eye=(-4.5, -1.35, 1.72), tgt=(-3.3, 1.6, 1.62), fov=46, ap=4, f=(-3.2, 1.6, 1.8))), (2.6, dict(eye=(-1.2, -1.45, 1.70), tgt=(-.15, 1.6, 1.62), fov=46, f=(0, 1.6, 1.8))), (5.4, dict(eye=(2.35, -1.75, 1.66), tgt=(3.15, 1.7, 1.55), fov=48, f=(3.2, 1.6, 1.8))), (7.6, dict(eye=(3.10, -1.35, 1.60), tgt=(3.25, 1.9, 1.42), fov=46, f=(3.2, 2., 1.4))), path=True, hand=.35, seed=1)

    def f(t):
        q = Frame(t, V, c.at(t))
        red(q)
        e = np.array(q.c["eye"], float)
        q.sp = [spot(tuple(e + (-.5, -1.2, 1.9)), tuple(np.array(q.c["tgt"]) + (0, 0, -.1)), 40, 10, (9, 10, 12.5)), spot((3.2, -3.4, 3.7), (3.3, 2.2, .9), 34, 9, np.array([9, 10, 12]) * float(ss(t, 3.2, 5.)))]
        phone(q, t)
        q.gl.append(fx.motes(t, e, np.array(q.c["tgt"]) - e, col=(.9, .9, .95), k=.5))
        q.sm.append(fog(50, (-6, -2, .05), (6, 2, .35), (.5, 1.2), (.030, .034, .042), .26, 2))
        return q.out(dict(expo=1.3, con=.18, shad=(0, .001, .004), black=float(1 - ss(t, .1, 1.2))))
    return f


def b_empty():
    """Внутри пусто."""
    SS.E.need("vault")
    c = Cam((7.6, dict(eye=(3.12, -1.05, 1.52), tgt=(3.2, 2.0, 1.16), fov=44, ap=5, f=(3.2, 2.2, 1.))), (9.8, dict(eye=(3.16, -.55, 1.46), tgt=(3.2, 2.0, 1.10), fov=44)), hand=.35, seed=2)

    def f(t):
        q = Frame(t, V, c.at(t))
        red(q)
        q.sp = [spot((3.5, -2.6, 2.3), (3.2, 2.3, 1.0), 36, 9, (17, 18, 21))]
        q.gl.append(fx.motes(t, q.c["eye"], (0, 1, 0), col=(.9, .9, .95), k=.5))
        q.sm.append(fog(26, (2.5, 1.5, .05), (3.9, 2.3, .5), (.25, .6), (.020, .020, .024), .45, 5))
        return q.out(dict(expo=1.3, con=.18, shad=(0, .001, .004)))
    return f


def c_phone():
    """Телефон звонит. Чёрная рука снимает трубку. В темноте открываются белые глаза."""
    SS.E.need("vault")
    h = PH + np.array([0, .04, .145])
    bx_, by_ = 5.35, 2.02
    X = 5.58
    ear = np.array([X - .37, 2.27, 1.60])
    A = Act("std", [(9., dict(x=X, y=2.12, yaw=-34, hp=6, alp=4, alb=10, arp=10, arb=20)), (10.5, dict()), (UP - .05, dict(R=tuple(h + (.0, .02, .10)), cp=16, hp=16)), (UP + .12, dict()), (11.75, dict(R=tuple(ear), cp=2, hp=4)), (16.2, dict(hp=0))], 9., 16.2, skin=lambda t: "shade_shut" if t < 15.22 else "shade_lit", eyes=lambda t: 7. * float(ss(t, 15.22, 15.30)), blink=False, seed=3)
    del bx_, by_
    M0 = SP.lay("handset", h, (1, .02, 0), (0, 0, 1.), 1.)
    F0 = P.fistm(A.sol(UP + .05)[0], "R")
    F1 = P.fistm(A.sol(11.9)[0], "R")
    G1 = SP.lay("handset", F1[:3, 3] + (.04, -.03, .0), (-.12, -.20, 1.), (.83, -.56, 0), 1.)      # у уха
    L0, L1 = np.linalg.inv(F0) @ M0, np.linalg.inv(F1) @ G1

    def hs(t):
        f = P.fistm(A.sol(t)[0], "R")
        return P.blend4(f @ L0, f @ L1, float(ss(t, UP + .1, 11.7)))
    c = Cam((9.8, dict(eye=(4.42, .62, 1.18), tgt=(5.10, 1.66, .96), fov=40, ap=9, f=tuple(PH + (0, 0, .1)))), (UP + .1, dict(eye=(4.42, .66, 1.18), tgt=(5.12, 1.66, .98), fov=38)), (12.1, dict(eye=(4.40, .50, 1.36), tgt=(5.60, 2.0, 1.56), fov=42, f=(X, 1.95, 1.62))), (15.6, dict(eye=(4.55, .68, 1.44), tgt=(5.66, 2.0, 1.62), fov=36)), hand=.4, seed=3)

    def f(t):
        q = Frame(t, V, c.at(t)).add(A)
        red(q, .8)
        q.sp = [spot((3.4, -.9, 2.9), tuple(PH), 34, 7, (15, 16, 19)), spot((7.3, 1.5, 2.5), (X, 2.1, 1.45), 60, 6, (34, 2.4, 1.7))]
        if t < UP + .05:
            phone(q, t)
        else:
            phone(q, t, hs=1)
            m = hs(t)
            q.W.append(("handset", m))
            q.db += SP.wire([tuple(PH + (-.10, .05, .05)), SP.tip(m, -.17)], sag=.10, n=150, loops=18)
        q.L += [((4.7, 1.0, 1.9), 1.9, (.75, .82, 1.0), .3)]
        q.gl.append(fx.motes(t, q.c["eye"], (.6, .8, .2), col=(.9, .9, .95), k=.5))
        q.sm.append(fog(26, (4.4, 1.4, .8), (6.4, 2.6, 1.1), (.2, .5), (.016, .016, .020), .3, 7))
        return q.out(dict(expo=1.25, con=.18, shad=(0, .001, .004)))
    return f


def black():
    def f(t, W, H):
        return np.zeros((H, W, 3), "u1")
    f.flat = True
    return f


SHOTS = [("s10_01", 0., 7.6, a_row), ("s10_02", 7.6, 9.8, b_empty), ("s10_03", 9.8, 15.55, c_phone), ("s10_04", 15.55, 17., black)]
END = 17.
