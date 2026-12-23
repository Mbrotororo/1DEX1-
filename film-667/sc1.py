"""Сцена 1 «Звонок»: девушка, вентиляция, четыре пары глаз, телефон, название."""
import numpy as np
import blood
import figure as F
import fx
import move
import play as P
import scenes_still as SS
from play import Act, Cam, Dem, Frame, Rigid, cue, flick, fog, kf, mat4, say, ss, wob
from scenes_still import NIGHT, GIRL

P.scene("1")
# ---------------------------------------------------------------- разметка времени
T1 = say(1, 2.45, "phone")
T2 = say(2, 6.3, "whisper")
T3 = say(3, 12.9, "phone")
T4 = say(4, 15.9, "whisper")
T5 = say(5, 42.3, "phone")
T6 = say(6, 46.7, "demon")
BAD = [(6.9, 7.25), (10.9, 11.5), (14.25, 14.7), (18.6, 18.95), (22.6, 23.0), (25.0, 25.7), (27.3, 27.6), (29.0, 29.4), (31.7, 32.6), (33.0, 33.4), (35.2, 35.9), (39.4, 40.3)]
OFF = 40.42                                                         # свет погас совсем
SCR = [10.0, 14.2, 17.6]                                            # скрежет в трубе
FN = [29.05, 29.5, 29.95, 30.75, 30.95, 31.15]                      # пальцы ложатся по одному
TEAR = 32.0                                                         # решётка вылетает

for t in (.35, 1.45):
    cue(t, "гудок", .5)
cue(2.2, "сняли трубку", .5)
for t, g in zip(SCR, (.55, .8, .5)):
    cue(t, "скрежет в трубе", g, pan=.5)
for a, b in BAD:
    cue(a, "лампа трещит", .35, d=b - a)
cue(20.4, "сердце", .35), cue(22.2, "сердце", .45), cue(23.9, "сердце", .55)
cue(24.95, "проигрыватель", .85, pan=-.6, d=OFF - 24.95)
for t in FN:
    cue(t, "коготь по металлу", .55, pan=.35)
cue(TEAR, "решётка сорвана", .9, pan=.3), cue(TEAR + .74, "решётка упала", .9, pan=.4)
cue(33.55, "глаза открылись", .8), cue(36.25, "глаза открылись", .55), cue(37.05, "глаза открылись", .65), cue(37.85, "глаза открылись", .8)
cue(39.85, "крик", .8, d=.62), cue(OFF, "свет погас", .9)
cue(41.35, "телефон упал", .9), cue(44.75, "коготь по стеклу", .6), cue(48.85, "экран треснул", .8), cue(49.25, "экран погас", .8)
cue(50.2, "название", 1.)


def lamp(t):
    return 0. if t > OFF else flick(t, BAD)


# ------------------------------------------------------------------- свет
def flat(t, k=None, moon=1., **kw):
    """Комната с мигающей лампой: (набор, прожекторы, точечные)."""
    f = lamp(t) if k is None else k
    S = dict(NIGHT, emk=f, blk=f * .9 + .02, **kw)
    sp = [dict(p=(-.4, .9, 3.15), d=(0, 0, -1), a=112, r=9, c=tuple(np.array([13.5, 9.6, 5.6]) * f), soft=.7), dict(p=(2.2, -12., 5.), d=(-.15, .9, -.28), a=40, r=24, c=tuple(np.array([36, 48, 76.]) * moon), soft=.5)]
    return S, sp, [((3.9, -3.7, 1.7), 6., tuple(np.array([2.2, 1.45, .75]) * f), .3)]


# ----------------------------------------------------------------- девушка
def headw(d):
    q = move._pose({**move.BASE, **SS.N0, **d})
    r, h, c = move._chest(q)
    from rig import _R, _about
    return (r @ c @ _about(1, (0, 0, 24), _R("z", q["hy"]) @ _R("x", q["hp"]) @ _R("y", q["hr"])))[0]


_g0 = dict(GIRL, hp=-14, hy=-10)
_H0 = headw(_g0)
_o = np.array([_g0["x"], _g0["y"], 0.])
_K0 = np.linalg.inv(_H0) @ np.append(_o + move.local(_g0, (.37, .13, .655)), 1)
_D0 = np.linalg.inv(_H0[:3, :3]) @ move.local(_g0, (-.10, -.12, .98))
_E0 = np.linalg.inv(_H0[:3, :3]) @ move.local(_g0, (0, 1, 0))


def ear(**kw):
    """Поза девушки, телефон идёт за ухом."""
    d = {**GIRL, "alp": 52, "alo": -16, "alb": 26, **kw}             # левая рука на колене
    d["y"] = kw.get("y", -.235 + max(-d["cp"], 0) * .013 + max(-d["hp"] - 6, 0) * .0055)            # откинулась — не вжимается в спинку дивана
    H = headw(d)
    n = lambda v: v / np.linalg.norm(v)                              # noqa: E731
    d["hold"] = ((H @ _K0)[:3], n(H[:3, :3] @ _D0), n(H[:3, :3] @ _E0), dict(world=True, ew=.5))
    return d


def girl(keys, t0, t1, **kw):
    k = dict(w="phoneA", skin="girl", seed=3, breath=(1.05, 1.9), shiver=.7, idle=.4)
    k.update(kw)
    return Act("std", keys, t0, t1, **k)


def glow_ear(act, t):
    """Экран светит ей в щёку."""
    so, _ = act.sol(t)
    return [(tuple(so["W"][0][:3, 3] + so["W"][0][:3, 1] * .1 + (0, .12, 0)), .8, (.09, .18, .29), .1)]


CR = dict(col=(1., .8, .6), k=.6)


# ------------------------------------------------------------------- шоты
def a_window():
    """Город за окном → отъезд в комнату → девушка за диваном."""
    g = girl([(4., ear(hp=-4, hy=6)), (7., ear(hp=-10, hy=-6)), (9.6, ear(hp=2, hy=10))], 4., 9.6, talk=[(6.3, T2)])
    c = Cam((4.4, dict(eye=(.10, -4.55, 2.12), tgt=(-.6, -12., 1.0), fov=58)), (6.2, dict(eye=(.20, -3.6, 2.12), tgt=(-.5, -10., 1.0), fov=56), "in"), (9.4, dict(eye=(.55, 1.35, 1.72), tgt=(-.42, -.75, .92), fov=48), "out"), hand=.5, path=True)

    def f(t):
        S, sp, L = flat(t)
        w = 1 - ss(t, 5.6, 8.2)
        S.update(blk=S["blk"] + 2.4 * w, skyg=1 + 1.6 * w, skyc=tuple(np.array([.030, .030, .036]) * (1 - w) + np.array([.06, .07, .11]) * w))
        q = Frame(t, S, c.at(t)).add(g)
        q.sp, q.L = sp, L + glow_ear(g, t)
        q.gl.append(fx.motes(t, c.at(t)["eye"], (0, -1, 0), **CR))
        return q.out(dict(expo=1.05 + .45 * w, black=float(1 - ss(t, 4.5, 5.6))))
    return f


def b_girl():
    """Близко: дышит часто, поднимает глаза на скрежет."""
    g = girl([(9.2, ear(hp=-2, hy=-4)), (10.05, ear(hp=-3, hy=-6)), (10.35, ear(hp=-24, hy=20, cp=-2), "out"), (11.7, ear(hp=-27, hy=24, cp=-3)), (12.8, ear(hp=-29, hy=23, cp=-3))], 9.2, 12.8, seed=5, breath=(1.25, 2.2), shiver=lambda t: .5 + .9 * ss(t, 10, 10.4))
    c = Cam((9.4, dict(eye=(.62, 1.45, .74), tgt=(-.36, -.42, .86), fov=40, ap=9)), (12.6, dict(eye=(.36, .92, .82), tgt=(-.37, -.42, .95), fov=36)), hand=.7)

    def f(t):
        S, sp, L = flat(t)
        q = Frame(t, S, c.at(t)).add(g)
        q.sp, q.L = sp, L + glow_ear(g, t) + [((.4, .9, 1.5), 2.2, tuple(np.array([.5, .38, .26]) * lamp(t)), .4)]
        q.gl.append(fx.motes(t, (.7, 2.5, .6), (0, -1, .05), **CR))
        return q.out(dict(expo=1.12))
    return f


GR0 = mat4((3., 2.955, 3.5), (0, -1, 0), (0, 0, 1))                  # решётка на месте


def grille(ang, push=0., rattle=0.):
    """Решётка на верхней петле: угол от стены, градусы."""
    a = np.radians(ang)
    y, n = np.array([0, np.sin(a), np.cos(a)]), np.array([0, -np.cos(a), np.sin(a)])
    top = np.array([3. + .012 * rattle, 2.955 - push, 4.0])
    return mat4(top - y * .5, n, y)


def rattle(t):
    return sum(np.exp(-7 * (t - q)) * np.sin(95 * (t - q)) for q in [*SCR, *[s + .28 for s in SCR]] if t >= q)


def dust(t, times, n=26, seed=0):
    """Пыль сыплется из-под решётки: крошки и облачко."""
    gl, sm = [], []
    for i, t0 in enumerate(times):
        a = t - t0
        if 0 <= a < 2.4:
            r = np.random.default_rng(seed + i)
            x = r.uniform(2.1, 3.9, n)
            v = r.uniform(.25, 1., n)
            z = 3.05 - .5 * r.uniform(.6, 1.6, n) * a * a - v * a * .25
            y = 2.93 - r.uniform(.02, .30, n) * a
            ok = z > .02
            c = np.array([.30, .27, .23]) * (1 - a / 2.4)
            gl.append(np.hstack([np.stack([x, y, z], 1), r.uniform(.003, .008, (n, 1)), np.zeros((n, 4)), np.tile(c, (n, 1)), np.zeros((n, 1))])[ok])
            m = 12
            sm.append(np.hstack([np.stack([r.uniform(2.1, 3.9, m), 2.85 - .15 * r.random(m) * a, 3.0 - .45 * a * r.uniform(.5, 1.2, m)], 1), (.10 + .22 * a)[None].repeat(m)[:, None] if np.ndim(a) else np.full((m, 1), .10 + .22 * a),
                                 np.full((m, 3), .050), np.full((m, 1), .30 * (1 - a / 2.4) ** 1.5 * min(a / .1, 1)), r.uniform(0, 9, (m, 1)), r.uniform(0, 6, (m, 1)), np.zeros((m, 1)), np.full((m, 1), 1.3)]))
    return gl, sm


def c_vent():
    """Через её плечо: вентиляция под потолком, решётка дрожит, сыплется пыль."""
    g = girl([(12.4, ear(hp=-29, hy=23, cp=-3)), (15.8, ear(hp=-31, hy=25, cp=-4))], 12.4, 15.8, seed=6)
    c = Cam((12.6, dict(eye=(-1.35, -.62, 1.02), tgt=(2.35, 2.9, 2.72), fov=46, ap=4, f=(3, 3, 3.5))), (15.6, dict(eye=(-1.02, -.44, 1.08), tgt=(2.62, 3.0, 3.06), fov=38)), hand=.8)

    def f(t):
        S, sp, L = flat(t, haze=.022)
        q = Frame(t, S, c.at(t)).add(g)
        q.sp, q.L = sp, L + glow_ear(g, t) + [((1.9, 1.5, 2.9), 3.0, tuple(np.array([.50, .42, .32]) * lamp(t)), .3)]
        q.W.append(("grille", grille(1.4 * abs(rattle(t)), 0, rattle(t))))
        gl, sm = dust(t, [14.2, 14.5], seed=3)
        q.gl += gl + [fx.motes(t, (-.6, 0, 1.2), (.7, .7, .3), **CR)]
        q.sm += sm
        return q.out(dict(expo=1.12))
    return f


def d_girl():
    """«Муж пошёл посмотреть. Десять минут назад.» — смотрит в тёмный коридор."""
    g = girl([(15.3, ear(hp=-6, hy=-2)), (16.9, ear(hp=-3, hy=2)), (17.75, ear(hp=-16, hy=16), "out"), (18.4, ear(hp=-4, hy=-4)), (19.8, ear(hp=2, hy=-9))], 15.3, 19.8, seed=8, talk=[(15.9, T4)], shiver=.9)
    c = Cam((15.6, dict(eye=(-1.55, 1.25, .92), tgt=(-.42, -.42, .92), fov=37, ap=9)), (19.6, dict(eye=(-1.22, .98, .95), tgt=(-.42, -.42, .98), fov=34)), hand=.8, seed=4)

    def f(t):
        S, sp, L = flat(t)
        q = Frame(t, S, c.at(t)).add(g)
        q.sp, q.L = sp, L + glow_ear(g, t) + [((-1.0, 1.0, 1.4), 2.2, tuple(np.array([.45, .34, .24]) * lamp(t)), .4)]
        q.gl.append(fx.motes(t, (-1.3, 1.6, .8), (.5, -1, .05), **CR))
        return q.out(dict(expo=1.12))
    return f


TORCH = mat4((-.30, 7.35, .075), (0, .15, 1), (.42, .90, 0))         # фонарик мужа на полу


def drag():
    """След: лужа у фонарика, полосы волоком в дверь ванной, ладонь на косяке."""
    b = blood.pool(-.05, 7.75, .30, z=.024, seed=4)
    g = np.random.default_rng(7)
    for i in range(46):                                             # полосы вдоль дуги
        u = g.uniform(0, 1)
        o = g.choice([-.17, -.10, .02, .12, .19]) + g.normal() * .02
        x = -.05 + 1.35 * u ** 1.5
        y = 7.8 + 1.2 * np.sin(u * 1.45)
        d = np.array([1.35 * 1.5 * u ** .5, 1.2 * 1.45 * np.cos(u * 1.45)])
        d /= np.linalg.norm(d) + 1e-9
        p = np.array([x, y]) + np.array([-d[1], d[0]]) * o
        L, w = g.uniform(.16, .42), g.uniform(.025, .07)
        z = .024 + .003 if abs(p[0]) < .55 else .002
        M = np.eye(4)
        M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (d[0] * L, d[1] * L, 0), (-d[1] * w, d[0] * w, 0), (0, 0, .008), (*p, z + .004 + i * 1e-5)
        b.append(blood.box(M, blood.LAY["red", int(g.integers(3))], .8, .5))
    for i, (y, z, h) in enumerate(((8.02, 1.02, .05), (8.02, 1.10, .16), (8.07, 1.12, .19), (8.12, 1.11, .17), (8.17, 1.08, .12), (8.10, 1.0, .10))):       # ладонь съехала по стене у двери
        M = np.diag([.008, .036, h * 2.1, 1.])
        M[:3, 3] = (.998, y - .30, z - h * .6)
        b.append(blood.box(M, blood.LAY["red", i % 3], .7, .5))
    return b


def e_corridor():
    """Медленно по коридору: фонарик мужа ещё светит."""
    c = Cam((19.6, dict(eye=(-.30, 1.15, 1.45), tgt=(.02, 8.2, .95), fov=50, ap=3, f=(-.2, 7.5, .1))), (24.8, dict(eye=(-.42, 5.35, .62), tgt=(.12, 8.25, .30), fov=46), "lin"), hand=1., seed=7)
    B = []

    def f(t):
        if not B:
            B.extend(drag())
        k = flick(t, [(21.3, 21.7), (23.6, 24.0)])
        S, sp, L = flat(t, haze=.045)
        d = TORCH[:3, 1]
        p = TORCH[:3, 3] + d * .27 + (0, 0, .02)
        q = Frame(t, S, c.at(t))
        q.W.append(("lamp", TORCH))
        q.sp = [sp[0], dict(p=tuple(p), d=(d[0], d[1], .10), a=58, r=14, c=tuple(np.array([9.5, 9, 7.6]) * k), soft=.7)]
        q.L = L + [(tuple(p + d * .1 + (0, 0, .1)), 2.6, tuple(np.array([1.2, 1.1, .9]) * k), .15)]
        q.db = B
        q.gl.append(fx.motes(t, (0, 5.5, .7), (0, 1, 0), n=160, col=(1., .9, .75), k=1.1))
        q.sm.append(fog(26, (-.9, 6.5, .1), (.9, 11.5, 1.6), (.4, .9), (.010, .010, .011), .22, 6))
        return q.out(dict(expo=1.22))
    return f


JB = np.array([-4.1, 1.9, 1.6])                                     # верх проигрывателя


def jukebox(t, on=25.1):
    """Пластинка крутится, рычаг ложится, летят ноты. → (предметы, коробки, свет)."""
    a = max(t - on, 0)
    ph = 360 * (1.25 * max(a - .55, 0) + .55 * 1.25 * .5 * min(a / .55, 1) ** 2)
    r = np.radians(ph)
    W = [("disc", mat4(JB + (0, 0, .035), (0, 0, 1), (np.cos(r), np.sin(r), 0)))]
    # рычаг: стойка в углу, поворачивается на пластинку
    pv, an = JB + (.38, .36, .10), np.radians(kf(t, [(on, 182.), (on + .45, 214., "io")]))
    d = np.array([np.cos(an), np.sin(an), 0])
    up = kf(t, [(on, .07), (on + .45, .07), (on + .58, .012, "in")])
    lay = SS.E.B("iron_block")
    D = []
    M = np.diag([.07, .07, .14, 1.])
    M[:3, 3] = pv - (0, 0, .03)
    D.append(blood.box(M, lay, .3, .3))
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = d * .52, np.array([-d[1], d[0], 0]) * .035, (0, 0, .03), pv + d * .26 + (0, 0, .02 + up)
    D.append(blood.box(M, lay, .3, .3))
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = d * .10, np.array([-d[1], d[0], 0]) * .07, (0, 0, .06), pv + d * .53 + (0, 0, up)
    D.append(blood.box(M, SS.E.B("gray_concrete"), .3, .3))
    g = np.random.default_rng(5)
    for i in range(40):
        t0 = on + .6 + .17 * i
        b = t - t0
        if 0 <= b < 1.5:
            q, s = g.uniform(-.35, .35, 3), g.uniform(.5, .9)
            p = JB + np.array([q[0] + .16 * np.sin(3.2 * b + i), q[1], .22 + s * b])
            W.append((f"note{i % 3}", mat4(p, (.72 + q[2], -.70, 0), (.15 * np.sin(4 * b + i), 0, 1))))
        else:
            g.uniform(-.35, .35, 3), g.uniform(.5, .9)
    pulse = .5 + .5 * np.abs(np.sin(2 * np.pi * 1.9 * a)) if a > .6 else 0.
    return W, D, [((-3.85, 1.6, 2.1), 2.4, tuple(np.array([.9, .45, .8]) * pulse), .2)]


def f_juke():
    """Проигрыватель включается сам."""
    c = Cam((24.6, dict(eye=(-2.95, .95, 2.22), tgt=(-4.05, 1.86, 1.55), fov=40, ap=7)), (25.6, dict(eye=(-3.05, 1.05, 2.18), tgt=(-4.05, 1.86, 1.58), fov=38)), (26.9, dict(eye=(-3.28, 1.22, 2.12), tgt=(-4.05, 1.84, 1.66), fov=36)), hand=.8, seed=9, shake=[(25.72, .5, 2.2)])

    def f(t):
        S, sp, L = flat(t)
        q = Frame(t, S, c.at(t))
        W, D, l2 = jukebox(t)
        q.W += W
        q.db = D
        q.sp, q.L = sp, L + l2 + [((-2.8, .8, 2.6), 3., tuple(np.array([1.1, .85, .55]) * lamp(t)), .4)]
        q.gl.append(fx.motes(t, (-2.9, .9, 1.6), (-.7, .7, 0), **CR))
        return q.out(dict(expo=1.15))
    return f


def f2_startle():
    """Вздрогнула, вжалась в диван, рука ко рту."""
    mouth = dict(Ll=(-.04, .38, .82))
    g = girl([(26.4, ear(hp=2, hy=-9)), (26.86, ear(hp=2, hy=-9)), (27.02, ear(hp=-14, hy=-40, cp=-7, dip=.60), "out"), (27.5, ear(hp=-6, hy=-42, cp=-4, **mouth), "io"), (28.2, ear(hp=-10, hy=-30, cp=-4, **mouth))], 26.4, 28.2, seed=9, breath=(1.6, 2.4), shiver=1.6)
    c = Cam((26.9, dict(eye=(-.95, 1.35, .95), tgt=(-.42, -.4, .92), fov=42, ap=8)), (28., dict(eye=(-.86, 1.05, .98), tgt=(-.42, -.4, .96), fov=39)), hand=1.6, seed=11, shake=[(26.9, .5, 4)])

    def f(t):
        S, sp, L = flat(t)
        q = Frame(t, S, c.at(t)).add(g)
        q.sp, q.L = sp, L + glow_ear(g, t) + jukebox(t)[2] + [((-1.0, 1.0, 1.4), 2.2, tuple(np.array([.45, .34, .24]) * lamp(t)), .4)]
        q.gl.append(fx.motes(t, (-1.3, 1.6, .8), (.5, -1, .05), **CR))
        return q.out(dict(expo=1.12))
    return f


# ------------------------------------------------------- Хозяин в вентиляции
def crawl(out, hy, roll=74., look=(0., 0.), gap=0.):
    """Поза в трубе: out — насколько голова вышла (м), hy — где ладони по y. → (место, углы)."""
    ang = dict(pelvis=(74, 0, 0), belly=(6, 0, 0), chest=(4, 0, 0), head=(-82 + look[0], look[1], roll), thighR=(0, 0, 0), thighL=(0, 0, 0), shinR=(0, 0, 0), shinL=(0, 0, 0), footR=(0, 0, 0), footL=(0, 0, 0))
    kw = dict(yaw=0, lock=False, ang=ang)
    M = F.put(F.boss(**kw), "head", F.FACE, (3.0, 3.32 - out, 3.50))
    d = M[0, :3, 3] - F.boss(**kw)[0, :3, 3]
    kw.update(x=d[0], y=d[1], z=d[2])
    for s, x in (("R", 2.34), ("L", 3.66)):
        ang.update(F.reach(kw, s, (x, hy + gap, 3.17), tip=(0, -.86, -.5) if hy < 3.2 else (0, -1, -.06), wide=(1, 0, 0)))
    return dict(x=d[0], y=d[1], z=d[2], yaw=0.), ang


def ventboss(keys, fingers=True, lid=2, eyes=0.):
    """keys: [(t, dict(out, hy, …), вход)]. Пальцы ложатся по одному по часам FN."""
    K = []
    for k in keys:
        p, a = crawl(**k[1])
        K.append((k[0], dict(p, **a), k[2] if len(k) > 2 else "io"))

    def mod(t, a):
        for j, t0 in enumerate(FN):
            s, i = ("R", j) if j < 3 else ("L", 5 - j)
            w = 1 if s == "R" else -1
            u = 1. if not fingers else float(1 - (1 - np.clip((t - t0 + .16) / .16, 0, 1)) ** .6) if t > t0 - .16 else 0.
            k0, k1 = -.45, .38
            k_ = k0 + (k1 - k0) * u
            a[f"f{s}{i}a"], a[f"f{s}{i}b"] = np.array([7. * (i - 1) * (1 - k_), w * (14 - 74 * k_), 0]), np.array([0., w * (-14 - 70 * k_), 0])
    return Dem(0, K, lock=False, walk=False, eyes=eyes, lid=lid, idle=.35, mod=mod)


def need(M):
    """На какой угол пальцы и кисти отодвигают решётку."""
    from models import BI
    a = 0.
    for s, sg in (("R", -1), ("L", 1)):
        for n, z in (*[(f"f{s}{i}{q}", zz) for i in range(3) for q, zz in (("a", (9.6, 6.4)), ("b", (6.4, 3.0)))], ("hand" + s, (11.8, 9.))):
            for h in np.linspace(*z, 4):
                for dx in (-.9, .9):
                    q = (M[BI[n]] @ np.array([sg * 8.6 + dx, 0, h, 1.]))[:3]
                    if q[1] < 2.97 and q[2] < 3.97:
                        a = max(a, np.degrees(np.arctan2(2.97 - q[1] + .03, 4.0 - q[2])))
    return a


def g_fingers():
    """Пальцы отодвигают решётку и по одному ложатся на край; решётку вырывает."""
    b = ventboss([(27., dict(out=-1.7, hy=3.75)), (28.35, dict(out=-1.6, hy=3.62)), (29.0, dict(out=-1.45, hy=3.06), "out"), (31.6, dict(out=-1.2, hy=3.02)), (31.86, dict(out=-1.2, hy=3.10), "io"), (TEAR + .04, dict(out=-.9, hy=2.99), "in"), (33., dict(out=-.6, hy=3.02))])
    c = Cam((28., dict(eye=(1.72, .95, 2.42), tgt=(2.86, 2.98, 3.32), fov=40, ap=5)), (31.5, dict(eye=(1.98, 1.25, 2.56), tgt=(2.92, 2.98, 3.30), fov=37)), (32.7, dict(eye=(1.86, 1.0, 2.40), tgt=(2.9, 2.98, 3.18), fov=41), "out"), hand=1.1, seed=13, shake=[(TEAR, 1.2, 5)])
    a1 = need(b.M(TEAR)) + 4
    G = grille(a1)
    rb = Rigid((.035, .5, 1.), G, v=(-.35, -2.5, .9), w=(3.4, .5, -.7), t0=TEAR, dur=2.4, e=.22, mu=.4, planes=[((0, -1., 0), -2.93)], boxes=[((2.8, -1.0, 0), (4.0, .16, .9))])

    def f(t):
        S, sp, L = flat(t, haze=.03)
        q = Frame(t, S, c.at(t)).add(b)
        if t < TEAR:
            sh = sum(np.exp(-9 * (t - x)) * np.sin(80 * (t - x)) for x in FN if t >= x)
            q.W.append(("grille", grille(need(b.M(t)) + 1. * abs(sh), 0, sh)))
        else:
            q.W.append(("grille", rb.at(t)))
        q.sp, q.L = sp, L + [((1.7, 1.2, 3.0), 3.2, tuple(np.array([.62, .52, .40]) * lamp(t)), .3), ((1.5, .6, 2.2), 3.4, (.16, .20, .28), .3)]
        gl, sm = dust(t, [28.7, 29.6, 31.2, TEAR], seed=8)
        q.gl += gl + [fx.sparks(t, TEAR, (2.2, 2.95, 3.95), n=26, d=(0, -1, 0), speed=(1, 5), life=.4), fx.sparks(t, TEAR, (3.8, 2.95, 3.95), n=26, d=(0, -1, 0), speed=(1, 5), life=.4)]
        q.sm += sm
        return q.out(dict(expo=1.18))
    return f


def h_eyes():
    """В дыре открываются два белых глаза."""
    lid = lambda t: 2 if t < 33.55 else 1 if t < 33.63 else 0         # noqa: E731
    b = ventboss([(32.4, dict(out=-.35, hy=3.02, roll=80)), (33.5, dict(out=-.05, hy=3.02, roll=78)), (34.9, dict(out=.20, hy=3.02, roll=52, look=(4, 0)))], fingers=False, lid=lid, eyes=lambda t: 5.5 * ss(t, 33.55, 33.7))
    c = Cam((32.6, dict(eye=(2.52, 1.02, 2.92), tgt=(2.98, 3.1, 3.42), fov=40, ap=5, f=(3, 3.1, 3.5))), (34.9, dict(eye=(2.66, 1.42, 3.02), tgt=(3.0, 3.1, 3.46), fov=37)), hand=.9, seed=15)

    def f(t):
        S, sp, L = flat(t, haze=.03)
        S["blk"] *= .5
        q = Frame(t, S, c.at(t)).add(b)
        q.sp = [dict(sp[0], c=tuple(np.array(sp[0]["c"]) * .5)), sp[1]]
        k = float(ss(t, 33.55, 33.7))
        q.L = L + [((1.9, 1.3, 3.2), 3.0, tuple(np.array([.34, .30, .26]) * lamp(t)), .3), (tuple(b.face(t) + (0, -.35, 0)), 1.6, tuple(np.array([.5, .55, .62]) * k), .2)]
        gl, sm = dust(t, [32.5], seed=12)
        q.gl += gl
        q.sm += sm
        return q.out(dict(expo=1.2))
    return f


def i_four():
    """Через диван: в тёмном коридоре за ней зажигаются ещё три пары глаз."""
    g = girl([(34.4, ear(hp=-28, hy=24, cp=-4)), (36.1, ear(hp=-28, hy=24, cp=-4)), (36.6, ear(hp=-10, hy=2, cp=-6), "out"), (39.2, ear(hp=-12, hy=0, cp=-8, dip=.60))], 34.4, 39.2, seed=12, breath=(1.8, 2.4), shiver=1.8)
    v = ventboss([(34., dict(out=.20, hy=3.02, roll=52)), (39.5, dict(out=.30, hy=3.0, roll=40, look=(6, 6)))], fingers=False, lid=0, eyes=5.)
    on = (36.25, 37.05, 37.85)
    lid = lambda a: (lambda t: 2 if t < a else 1 if t < a + .09 else 0)       # noqa: E731
    ey = lambda a: (lambda t: 6. * float(ss(t, a, a + .12)))                  # noqa: E731
    lo = dict(pelvis=(62, 0, 0), belly=(10, 0, 0), chest=(10, 0, 0), head=(-80, 0, 0), thighR=(-120, 16, 0), shinR=(110, 0, 0), thighL=(-100, -16, 0), shinL=(100, 0, 0), armR=(-60, 10, 0), armL=(-50, -10, 0))
    mi = dict(pelvis=(16, 0, 0), belly=(10, 0, 0), chest=(14, 0, 0), head=(-38, 0, 22), thighR=(-40, 10, 0), shinR=(50, 0, 0), thighL=(-34, -10, 0), shinL=(50, 0, 0))
    D = [Dem(1, [(34., dict(x=-.35, y=4.9, yaw=-10, **lo)), (39.4, dict(x=-.35, y=4.5, yaw=-10, **lo))], lid=lid(on[0]), eyes=ey(on[0]), walk=False),
         Dem(2, [(34., dict(x=.40, y=6.7, yaw=8, **mi)), (39.4, dict(x=.40, y=6.3, yaw=8, **mi))], lid=lid(on[1]), eyes=ey(on[1]), walk=False),
         Dem(3, [(34., dict(x=-.20, y=9.0, yaw=0, head=(12, 0, 0))), (39.4, dict(x=-.20, y=8.5, yaw=0, head=(12, 0, 0)))], lid=lid(on[2]), eyes=ey(on[2]), walk=False)]
    c = Cam((34.8, dict(eye=(.95, -4.0, 2.0), tgt=(.75, 3.0, 2.02), fov=44, ap=3, f=(.2, 5, 2))), (39.1, dict(eye=(.75, -3.1, 1.95), tgt=(.62, 3.0, 2.08), fov=41)), hand=.8, seed=17)

    def f(t):
        S, sp, L = flat(t, haze=.03)
        S["blk"] *= .55
        S["emk"] *= .7
        q = Frame(t, S, c.at(t)).add(g, v, *D)
        W, d, l2 = jukebox(t)
        q.W += W
        q.db = d
        q.sp = [dict(sp[0], c=tuple(np.array(sp[0]["c"]) * .55)), sp[1]]
        q.L = [(L[0][0], L[0][1], tuple(np.array(L[0][2]) * .6), L[0][3])] + glow_ear(g, t) + [(tuple(m.face(t) + (0, -.4, 0)), 1.5, tuple(np.array([.5, .55, .62]) * float(ss(t, a, a + .12))), .2) for m, a in zip(D, on)]
        q.sm.append(fog(40, (-.9, 3.6, .1), (.9, 9., 2.4), (.4, 1.), (.006, .006, .007), .30, 9))
        return q.out(dict(expo=1.2))
    return f


def j_scream():
    """Она их увидела. Свет гаснет, крик обрывается."""
    m = dict(Ll=(-.16, .42, .98))
    g = girl([(38.8, ear(hp=-12, hy=0, cp=-8, dip=.60)), (39.75, ear(hp=-14, hy=2, cp=-9, dip=.60)), (39.95, ear(hp=-22, hy=0, cp=-14, dip=.58, **m), "out"), (41., ear(hp=-24, hy=3, cp=-15, dip=.58, **m))], 38.8, 41., seed=14, blink=False, breath=(2.2, 2.2), shiver=lambda t: 2. + 3 * ss(t, 39.8, 40))
    c = Cam((39.1, dict(eye=(-.36, 1.55, .92), tgt=(-.40, -.45, .96), fov=38, ap=9)), (39.8, dict(eye=(-.38, 1.35, .95), tgt=(-.40, -.45, .98), fov=36)), (40.5, dict(eye=(-.40, 1.02, 1.0), tgt=(-.40, -.45, 1.04), fov=36), "in"), hand=1.8, seed=19)

    def f(t):
        S, sp, L = flat(t)
        q = Frame(t, S, c.at(t)).add(g)
        q.sp, q.L = sp, L + glow_ear(g, t) + [((-.4, 1.4, 1.3), 2.4, tuple(np.array([.5, .38, .28]) * lamp(t)), .4)]
        return q.out(dict(expo=1.12, black=float(ss(t, OFF + .06, OFF + .22))))
    return f


# --------------------------------------------------------------- телефон
HP = np.array([.024, .176, .110])                                   # полуразмеры телефона
CP = (0, .176 - 4.8 * .0147, 0)                                     # его середина от точки хвата


def crane(G, S="L"):
    """Клешня: большой палец и три длинных держат вещь шириной G (м) за бока. → (углы пальцев, матрица «кисть → середина вещи»)."""
    from scipy.optimize import least_squares
    from models import BI, BOSS
    k = F.BS

    def pose(a):
        o = {}
        for i in range(3):
            o[f"fL{i}a"], o[f"fL{i}b"] = (5. * (i - 1), -a[0], 0), (0, a[1], 0)
        o["tLa"], o["tLb"] = (0, a[2], 0), (0, -a[3], 0)
        return o

    def pt(o, q, px):
        M = np.eye(4)
        for b in (q + "a", q + "b"):
            M = M @ F.about(BOSS[BI[b]][2], F.R3(*o[b]))
        return (M @ np.append(np.array(px, float), 1))[:3]
    tips = lambda o: (pt(o, "fL1", (7.82, 0, 3.7)), pt(o, "tL", (6.8, -1.4, 6.0)))        # noqa: E731

    def f(a):
        A, B = tips(pose(a))
        d = A - B
        return [(np.hypot(d[0], d[2]) * k - G) * 40, (a[0] - a[1]) * .01, (a[2] - a[3]) * .01, (a[0] - a[2]) * .02, a[0] * .002]
    a = least_squares(f, [25, 25, 18, 18], bounds=([-10, -10, -10, -10], [80, 85, 60, 70])).x
    o = pose(a)
    A, B = tips(o)
    z = np.array([A[0] - B[0], 0, A[2] - B[2]])
    z /= np.linalg.norm(z)
    y = np.array([0, 1., 0])
    m = np.eye(4)
    m[:3, 2], m[:3, 1], m[:3, 0] = z / k, y / k, np.cross(y, z) / k
    m[:3, 3] = ((A + B) / 2) * (1, 0, 1) + (0, -.2, 0)
    if S == "L":
        return o, m
    X = np.diag([-1., 1, 1, 1])
    o = {q.replace("L", "R"): (v[0], -v[1], -v[2]) for q, v in o.items()}
    m = X @ m
    m[:3, 0] *= -1
    return o, m


def grabkey(kw, S, T, G, extra=None):
    """Углы демона, чтобы кисть S держала предмет с серединой в матрице T."""
    o, m = crane(G, S)
    H = T @ np.linalg.inv(m)                                        # где должна быть кость кисти (px → мир)
    k = np.linalg.norm(H[:3, 0])
    palm = F.PALM[S][:3]
    p = (H @ np.append(palm, 1))[:3]
    kw = dict(kw)
    ang = dict(kw.get("ang") or {}, **(extra or {}))
    ang.update(o)
    kw["ang"] = ang
    s = 1 if S == "R" else -1
    ang.update(F.reach(kw, S, p, tip=-H[:3, 2] / k, wide=H[:3, 1] / k, face=H[:3, 0] / k * s, w=1.4))
    from models import BI
    e = F.boss(**kw)[BI["hand" + S]] @ m
    e[:3, :3] /= np.linalg.norm(e[:3, :3], axis=0)
    d, a = np.linalg.norm(e[:3, 3] - T[:3, 3]), np.degrees(np.arccos(np.clip((np.trace(e[:3, :3].T @ T[:3, :3]) - 1) / 2, -1, 1)))
    if d > .05 or a > 12:
        print(f"   демон: кисть мимо на {d:.2f} м, {a:.0f}°")
    return ang


REST = Rigid(HP, mat4((-.62, .34, .86), (.2, -.3, .9), (.9, .35, .1)), v=(.55, .15, -.2), w=(2.5, -3., 1.4), t0=41.05, dur=3., c=CP, e=.30, mu=.45, hz=480)


def k_phone():
    """Телефон падает экраном вверх. «Алло? Девушка? Алло!» Чёрная рука."""
    R = REST.at(44.)
    C = R @ np.block([[np.eye(3), np.array(CP)[:, None]], [np.zeros((1, 3)), 1]])
    if C[2, 0] < 0:                                                 # ось x вниз — для кисти берём вверх
        C[:3, 0] *= -1
        C[:3, 2] *= -1
    T = C.copy()
    z = C[:3, 2]
    base = dict(pelvis=(34, 0, 0), belly=(18, 0, 0), chest=(26, 0, 0), head=(-20, 0, 0), thighR=(-78, 8, 0), shinR=(84, 0, 0), footR=(-14, -8, 0), thighL=(-66, -8, 0), shinL=(92, 0, 0), footL=(-34, 8, 0), armL=(-30, -14, 0), foreL=(-40, 0, 0))
    at = dict(x=C[0, 3] + .4, y=C[1, 3] + 1.3, z=0., yaw=0.)
    kw = dict(at, ang=base)
    G = .235
    up = T.copy()
    up[:3, 3] += (.16, .20, .62)
    lift = T.copy()
    lift[:3, 3] += (.30, .45, 1.25)
    hov = grabkey(kw, "R", up, .42)
    low = grabkey(kw, "R", T, .36)
    hold = grabkey(kw, "R", T, G)
    hi = grabkey(dict(at, ang=dict(base, pelvis=(20, 0, 0), belly=(10, 0, 0), chest=(16, 0, 0))), "R", lift, G)
    far = dict(hov, armR=(-120, 20, 0))
    D = Dem(0, [(44.0, dict(at, **base, **{q: v for q, v in far.items() if q not in base})), (44.55, dict(hov), "out"), (44.85, dict(low), "io"), (45.05, dict(hold), "io"), (45.25, dict(hold)), (46.4, dict(hi), "in")], walk=False, eyes=0., lid=2, idle=.0)
    D.K = [(a, b, c, d) for a, b, c, d in D.K]
    _, m = crane(G, "R")
    from models import BI
    I = np.linalg.inv(np.block([[np.eye(3), np.array(CP)[:, None]], [np.zeros((1, 3)), 1]]))
    fl = np.diag([1., 1, 1, 1])
    c = Cam((41., dict(eye=(-1.42, 1.22, .20), tgt=(C[0, 3], C[1, 3], .08), fov=36, ap=7, f=tuple(C[:3, 3]))), (44.6, dict(eye=(-1.22, 1.05, .22), tgt=(C[0, 3], C[1, 3], .10), fov=34)), (46.3, dict(eye=(-1.24, 1.05, .20), tgt=(C[0, 3] + .1, C[1, 3] + .1, .55), fov=40), "in"), hand=.5, seed=21, shake=[(q, .25 * min(h, 3), 7) for q, h in REST.hits[:3]])
    B = []

    def ph(t):
        if t < 45.05:
            return REST.at(t)
        H = D.M(t)[BI["handR"]] @ m
        H[:3, :3] /= np.linalg.norm(H[:3, :3], axis=0)
        return P.blend4(C, H, ss(t, 45.05, 45.15)) @ fl @ I

    def f(t):
        if not B:
            B.extend(blood.pool(-.95, -.12, .30, seed=9, stretch=(1.3, .8)))
        k = 1. if t > 41.05 else 0.
        pulse = 1 + .10 * np.sin(2 * np.pi * 1.1 * t)
        S = dict(NIGHT, emk=0., blk=.02, skyc=(.012, .013, .018), gnd=(.004, .004, .005), haze=.02)
        q = Frame(t, S, c.at(t))
        if t > 43.9:
            q.add(D)
        M = ph(t)
        q.W.append(("phoneA", M))
        n = M[:3, 0] * np.sign(M[2, 0] + 1e-6)
        p = (M @ np.append(np.array(CP), 1))[:3]
        q.L = [(tuple(p + n * .20), 1.9, tuple(np.array([.42, .80, 1.15]) * k * pulse), .16)]
        q.sp = [dict(p=(2.2, -12., 5.), d=(-.15, .9, -.28), a=40, r=24, c=(20, 27, 44), soft=.5)]
        dr = []
        for i, t0 in enumerate((42.0, 43.1, 43.9)):                 # капли крови рядом
            x = np.array([(-.80, .16), (-.74, .06), (-.86, .10)][i])
            a = t - t0
            if 0 <= a < .55:
                z_ = 1.5 - 4.9 * a * a
                if z_ > 0:
                    dr.append(blood.box(np.array([[.018, 0, 0, x[0]], [0, .018, 0, x[1]], [0, 0, .05, z_], [0, 0, 0, 1.]]), blood.LAY["red", 0], .7, .3))
            if a >= .553:
                dr += blood.pool(x[0], x[1], .035 + .01 * i, seed=20 + i, px=.02)
        q.db = B + dr
        q.gl.append(fx.motes(t, (-1.3, 1.1, .3), (.8, -.8, 0), n=60, col=(.5, .8, 1.), k=.35))
        return q.out(dict(expo=1.25, black=float(1 - ss(t, 41.0, 41.2))))
    return f


def l_master():
    """Хозяин подносит телефон к лицу. «Она больше не подойдёт.» Экран трескается и гаснет."""
    base = dict(armR=(-18, 10, 0), foreR=(-14, 0, 0))
    at = dict(x=.75, y=1.6, z=0., yaw=8.)
    kw = dict(at, ang=base)
    M0 = F.boss(**kw)
    f0 = (M0[F.BI["head"]] @ np.append(np.array(F.FACE, float), 1))[:3]
    n = np.array([.12, -1., -.06])
    n /= np.linalg.norm(n)
    T = mat4(f0 + (.30, -.62, -.42), n, (-.30, 0, .95))
    T2 = mat4(f0 + (.26, -.60, -.34), n, (-.22, 0, .97))
    G = .235
    a0 = grabkey(kw, "L", T, G)
    kw2 = dict(at, ang=dict(base, head=(-16, 0, 14)))
    a1 = grabkey(kw2, "L", T2, G)
    a2 = grabkey(kw2, "L", T2, .16)
    D = Dem(0, [(45.8, dict(at, **a0)), (47., dict(a1, head=(-12, 0, 8))), (48.7, dict(a1, head=(-16, 0, 14))), (48.86, dict(a2, head=(-10, 0, 12)), "in"), (49.8, dict(a2, head=(-8, 0, 6)))], walk=False, idle=.5, eyes=lambda t: 5. * (1 - ss(t, 49.62, 49.72)), lid=lambda t: 0 if t < 49.58 else 1 if t < 49.66 else 2, talk=[(46.7, T6)])
    from models import BI
    I = np.linalg.inv(np.block([[np.eye(3), np.array(CP)[:, None]], [np.zeros((1, 3)), 1]]))
    m0, m1 = crane(G, "L")[1], crane(.16, "L")[1]
    c = Cam((46.2, dict(eye=(.62, -.62, 2.18), tgt=tuple(f0 + (.05, -.1, -.12)), fov=36, ap=6, f=tuple(f0))), (49.9, dict(eye=(.66, -.25, 2.26), tgt=tuple(f0 + (.04, -.1, -.10)), fov=33)), hand=.5, seed=23, shake=[(48.86, .5, 7)])

    def ph(t):
        u = ss(t, 48.72, 48.86)
        H = D.M(t)[BI["handL"]] @ (m0 * (1 - u) + m1 * u)
        H[:3, :3] /= np.linalg.norm(H[:3, :3], axis=0)
        return H @ I

    M1 = ph(48.88)
    r = np.random.default_rng(4)
    q0 = (M1 @ np.append(np.array(CP), 1))[:3]
    ns = 22
    sh = fx.Bodies(q0 + r.normal(size=(ns, 3)) * (.05, .02, .08), r.normal(size=(ns, 3)) * .5 + (0, -.5, .3), r.uniform(.012, .034, ns), r.normal(size=ns) * 14, 48.88, 1.2, seed=5)

    def f(t):
        S = dict(NIGHT, emk=0., blk=.0, skyc=(.010, .011, .015), gnd=(.004, .004, .005), haze=.02)
        k = 1. if t < 48.86 else (.75 if int(t * 60) % 5 else .15) if t < 49.25 else 0.
        q = Frame(t, S, c.at(t)).add(D)
        M = ph(t)
        q.W.append(("phoneA" if t < 48.86 else "phoneB" if k > .3 else "phoneC", M))
        p = (M @ np.append(np.array(CP), 1))[:3]
        q.L = [(tuple(p + (0, .16, .04)), 2.2, tuple(np.array([.55, 1.05, 1.5]) * k), .14), (tuple(p + (0, -.2, .0)), 1.1, tuple(np.array([.3, .6, .9]) * k), .14), (tuple(D.face(t) + (0, -.4, 0)), 1.4, (.10, .11, .13), .2)]
        q.sp = [dict(p=(2.2, -12., 5.), d=(-.09, .95, -.20), a=40, r=24, c=(26, 34, 54), soft=.5)]
        if t > 48.88:
            pp, R = sh.at(t)
            lay = SS.E.B("light_blue_concrete#30363c")
            for i in range(ns):
                A = np.eye(4)
                A[:3, :3] = R[i] * (sh.size[i] * np.array([1, 1, .25]))
                A[:3, 3] = pp[i]
                q.db.append(blood.box(A, lay, .9, .3))
            q.gl.append(fx.sparks(t, 48.88, q0, n=30, d=(0, -1, .2), speed=(.6, 3.5), kind="ice", life=.35))
        return q.out(dict(expo=1.3))
    return f


def title(t0=49.9, words=("ПАПКА", "667"), t1=53.2):
    """Название: буквы шрифтом игры загораются с перебоями. Рисуем в 2D."""
    def f(t, W, H):
        from titles import title as T
        return T(t - t0 - .3, W, H, words, t1 - t0 - .3)
    f.flat = True
    return f


def black():
    def f(t, W, H):
        return np.zeros((H, W, 3), "u1")
    f.flat = True
    return f


SHOTS = [("s1_00", 0., 4.45, black), ("s1_01", 4.45, 9.4, a_window), ("s1_02", 9.4, 12.6, b_girl), ("s1_03", 12.6, 15.6, c_vent), ("s1_04", 15.6, 19.6, d_girl), ("s1_05", 19.6, 24.6, e_corridor), ("s1_06", 24.6, 26.9, f_juke),
         ("s1_07", 26.9, 28., f2_startle), ("s1_08", 28., 32.6, g_fingers), ("s1_09", 32.6, 34.8, h_eyes), ("s1_10", 34.8, 39.1, i_four), ("s1_11", 39.1, 40.65, j_scream), ("s1_12", 40.65, 41., black), ("s1_13", 41., 46.2, k_phone),
         ("s1_14", 46.2, 49.9, l_master), ("s1_15", 49.9, 53.2, title)]
END = 53.2
