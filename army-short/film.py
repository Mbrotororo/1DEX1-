"""Шоты ролика: 15 секунд под трек (143,8 BPM). Время шотов — в битах.

Мир: армия смотрит на −Y, герои бегут на +Y. state() собирает кадр для engine.
"""
import numpy as np
import army as A
import rig
from rig import P, add, mix, ease, keys, run

B, T0 = 0.4172, 0.06
FPS, DUR = 60, 15.0
bt = lambda b: T0 + b * B                                        # noqa: E731
V = 6.6                                                          # скорость бега, м/с
ID = {}                                                          # имя скина → слой (заполняет render)
HX = np.array([-1.0, 1.05])                                      # 1DEX1 слева, кот справа (со спины)
CH = [24, 25]                                                    # двое из первого ряда, с кем герои столкнутся
A.WPN[CH] = ["netherite_sword", "netherite_sword"]
A.BEAR[CH] = False
_w = np.concatenate([["diamond_axe", "diamond_sword"], A.WPN])
WI = {k: np.nonzero(_w == k)[0] for k in np.unique(_w)}
GLINT = np.concatenate([[1.0, 1.0], np.zeros(A.N)])


def shake(t, a, f=9.0, s=0.0):
    return a * np.array([np.sin(t * f * 6.3 + s) + .6 * np.sin(t * f * 11.1 + 1.3 + s),
                         np.sin(t * f * 7.1 + 2 + s) * .6,
                         np.sin(t * f * 8.3 + 4 + s) + .6 * np.sin(t * f * 12.7 + s)])


def lerp(a, b, u):
    return np.array(a, float) * (1 - u) + np.array(b, float) * u


# ---------------------------------------------------------------- молния
def bolt(t, t0, x, y, h=170., seed=1):
    """Молния кубиками вдали и вспышка неба: → (частицы, яркость вспышки)."""
    d = t - t0
    if d < 0 or d > .55:
        return np.zeros((0, 8)), 0.0
    on = d < .05 or .085 < d < .16 or .2 < d < .235
    fl = np.exp(-d / .11) * (1.0 if on else .55)
    if not on:
        return np.zeros((0, 8)), fl
    r = np.random.default_rng(seed)
    pts = []

    def path(p, q, amp, sz):
        n = 7
        k = np.linspace(0, 1, n)[:, None]
        w = p * (1 - k) + q * k
        w[1:-1] += r.normal(size=(n - 2, 3)) * amp * (1, 1, .25)
        for a, b in zip(w[:-1], w[1:]):
            m = max(int(np.linalg.norm(b - a) / (sz * .55)), 2)
            j = np.linspace(0, 1, m)[:, None]
            pts.append(np.hstack([a * (1 - j) + b * j, np.full((m, 1), sz)]))
        return w
    m = path(np.array([x, y, h]), np.array([x + 9, y, 0.]), 7.5, 1.15)
    for i in (2, 3, 4):
        path(m[i], m[i] + np.array([r.choice([-1, 1]) * r.uniform(14, 26), 0, -r.uniform(18, 34)]), 3., .6)
    q = np.vstack(pts)
    return np.hstack([q, np.zeros((len(q), 3)), np.full((len(q), 1), 3.)]), fl


# ----------------------------------------------------------------- герои
def hero_idle(t):
    b = np.sin(2 * np.pi * (t / 2.6 + np.array([0, .4])))
    return P(2, x=HX, yaw=[176, 184], cp=3 + 1.3 * b, hp=1 - b, lro=[7, 6], llo=[8, 7], lrp=[-5, 6], llp=[7, -4],
             arp=[2, 6] + 1.5 * b, arb=[30, 34], aro=[13, 13], wp=[34, 20],
             alp=[4, 2] - 2 * b, alb=[24, 20], alo=[12, 12], cr=[1.5, -1.5], wy=[-10, -15])


def hero_run(t, power=1.06, lean=22):
    a = t * 1.72 + np.array([.10, .56])
    p = run(a, power=power, lean=lean)
    s = np.sin(2 * np.pi * a)
    p["x"], p["yaw"] = HX.copy(), np.array([180., 180.])
    # 1DEX1: топор отведён назад, «волочится» за ним; кот: меч у плеча, остриём назад
    p["arp"] = np.array([-24 - 7 * s[0], 52 + 9 * s[1]])
    p["arb"] = np.array([22 - 5 * s[0], 84 + 5 * s[1]])
    p["aro"] = np.array([22., 15.])
    p["wp"] = np.array([146 + 5 * s[0], 6.])
    p["wy"] = np.array([-8., -15.])
    p["hp"] = p["hp"] - np.array([10., 5.])                       # лицом вперёд, а не в землю
    return p


def look(mad=True, t=0.0, l=None):
    """Слои лиц героев (моргание по времени)."""
    b = A.blink(t, np.array([.13, .61]), 2.7)
    a = ID["dex_blink"] if b[0] else ID["dex"]
    c = ID["cat_blink"] if b[1] else ID[l or ("cat_mad" if mad else "cat")]
    return a, c


# ----------------------------------------------------------------- сборка
STORM = dict(sun=(1.72, 1.50, 1.24), sky=(.33, .43, .57), gnd=(.13, .12, .085), dust=(.46, .43, .38), haze=.0075, fog=.0062,
             dustk=1., wd=(5.5, 2.3), flare=0, wind=1.25, skyg=.86)


def state(t, cam, az, *, el=15., hero=None, face=None, htrail=None, hvel=0., ap=None, posf=None, avel=0., tilt=0.,
          st=None, extra=None, post=None, sp_extra=None, aover=None, chaff=True, clear=None):
    """hero — поза героев; ap — поза армии, posf(t) → (x, y) армии; avel — скорость по −Y."""
    az, el = np.radians(az), np.radians(el)
    L = np.array([np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), np.sin(el)])
    S = dict(STORM, sunyaw=az, **(st or {}))
    eye, tgt = np.array(cam["eye"], float), np.array(cam["tgt"], float)
    f = tgt - eye
    g = f[:2] / (np.hypot(*f[:2]) + 1e-6)
    r = S.pop("span", 64.)
    c = eye[:2] + g * S.pop("ahead", r * .55)
    S.setdefault("area", (float(c[0] - r), float(c[1] - r), 2 * r, 2 * r))
    fl = S.pop("flash", 0.)
    if fl:
        S["skyg"] = S["skyg"] * (1 + 1.5 * fl)
        S["sky"] = tuple(np.array(S["sky"]) * (1 + 1.9 * fl))
    if hero is None:
        hero = P(2, x=[0, 3], y=[-400, -400])
    if ap is None:
        ap = A.idle(t)
        ap["x"], ap["y"] = A.DX, A.DY + 500
        posf = None
    else:
        ap["x"], ap["y"] = posf(t)
        if aover:
            aover(ap)
    p = {k: np.concatenate([np.broadcast_to(hero[k], (2,)), ap[k]]) for k in ap}
    sol = rig.solve(p)
    a, c2 = face or look(t=t)
    tex = np.vstack([[[a, 0, 0, 0], [c2, 0, 0, 0]], A.army_tex(t, ID)])
    sa = {k: v[2:] for k, v in sol.items()}
    parts = [A.drift(t, eye, f / np.linalg.norm(f))]
    if posf is not None and avel and chaff:
        parts.append(A.chaff(posf, t, eye, vel=(0, -1), speed=avel, near=42.))
    if htrail is not None and hvel and chaff:
        parts.append(A.chaff(htrail, t, eye, vel=(0, 1), speed=hvel, rate=22., per=4, seed=40., size=(.025, .06)))
    if extra is not None:
        parts.append(extra)

    def splats():
        s = []
        if posf is not None:
            s.append(A.splats(posf, t, moving=avel > 0, vel=(0, -1), dust=.42))
        if htrail is not None:
            s.append(A.splats(htrail, t, moving=hvel > 0, vel=(0, 1), n_hist=26, dt=.09, spring=5., dust=.6))
        if clear:                                                # колосья не лезут в объектив
            s.append(np.array([[eye[0] + g[0] * q, eye[1] + g[1] * q, clear, 0, .9, 0, 0, 0] for q in (0, clear * .6)]))
        if sp_extra is not None:
            s.append(sp_extra)
        return np.vstack(s) if s else np.zeros((0, 8))
    pp = dict(expo=1.0, sat=.90, tint=(.95, 1.0, 1.065), vig=.62, bloom=.055)
    pp.update(post or {})
    return dict(t=t, set=S, L=L, cam=cam, sol=sol, tex=tex, nh=2, weapons=WI, glint=GLINT,
                flags=A.flags(sa, t, vel=(0, -avel, 0), tilt=tilt), parts=np.vstack(parts), splats=splats, post=pp)


def still(D):
    return lambda s: (A.DX, A.DY + D)


def charge(D, t0, v=V):
    """Армия бежит: в момент t0 первый ряд на y = D."""
    def f(s):
        wx, wy = A.wander(s)
        return A.DX + wx, A.DY + wy + D - v * (s - t0)
    return f


def htr(y0, t0, v=V, dy=(0., 0.)):
    return lambda s: (HX, y0 + np.array(dy) + v * (s - t0))


# ================================================================== шоты
def s1(t, u):
    """Со спины: двое в пшенице, впереди — армия со знамёнами."""
    h = hero_idle(t)
    k = ease(t, bt(1.6), bt(3.2))
    h["arp"][0] += 40 * k
    h["arb"][0] += 42 * k
    h["wp"][0] -= 14 * k
    h["hy"] = np.array([-12., 10.]) * ease(t, bt(.4), bt(1.6)) * (1 - ease(t, bt(2.4), bt(3.4)))
    ex, fl = bolt(t, bt(1.55), -6., 230., seed=4)
    cam = dict(eye=lerp((-.15, -5.6, 1.02), (.12, -4.1, 1.22), u) + shake(t, .006, 1.), tgt=lerp((0, 5, 2.35), (0, 5, 2.15), u), fov=43, focus=4.6, ap=16, mx=16)
    return state(t, cam, 38, hero=h, htrail=lambda s: (HX, np.zeros(2)), ap=A.idle(t), posf=still(13.), extra=ex, clear=.7,
                 st=dict(flash=fl), face=look(False, t), post=dict(black=1 - ease(t, -.05, .38)))


def s2(m, d=1):
    """Проезд вдоль строя на стыке двух цветов."""
    xc = (5 * (m + 1) - 25) * A.SX + (m + .5 - 4.5) * A.SM

    def f(t, u):
        x = xc + d * lerp(-.45, .70, u)
        cam = dict(eye=(x - d * .9, -2.75, 1.42), tgt=(x + d * .35, .6, 1.48), fov=39, focus=3.1, ap=22, mx=18, roll=-1.5 * d)
        return state(t, cam, 205 if d > 0 else 150, ap=A.idle(t, look=-8 * d), posf=still(0.), clear=.9, st=dict(sun=(1.9, 1.66, 1.38)))
    return f


def s3(t, u):
    """Кран вверх: все пятьсот."""
    k = .55 * (1 - (1 - u) ** 2) + .45 * u
    ex, fl = bolt(t, bt(8.9), -70., 260., seed=9)
    cam = dict(eye=lerp((-1.2, -7.5, 1.9), (-8.5, -22.5, 14.5), k), tgt=lerp((0, 10, 2.6), (.5, 14, 1.2), k), fov=50, roll=1.5 * k)
    return state(t, cam, -48, hero=hero_idle(t), htrail=lambda s: (HX, np.zeros(2)), ap=A.idle(t), posf=still(14.), extra=ex, clear=.8,
                 st=dict(flash=fl, span=80., ahead=36., fog=.0036, haze=.0045, sh1=70., shc=(0, 18, 0), shwheat=False))


def s4(t, u):
    """Переглянулись, кивнули."""
    h = hero_idle(t)
    k = ease(t, bt(12), bt(12.5)) * (1 - ease(t, bt(13.3), bt(13.8)))
    h["hy"] = np.array([-40., 40.]) * k
    nod = np.sin(np.pi * np.clip((t - bt(12.65)) / (.75 * B), 0, 1))
    h["hp"] = h["hp"] + np.array([15., 13.]) * nod
    h["arp"] += np.array([8., 38.])
    h["arb"] += np.array([4., 48.])
    h["wp"] = np.array([40., 8.])
    cam = dict(eye=lerp((.5, 3.7, 1.42), (.22, 3.15, 1.48), u), tgt=(.02, 0, 1.52), fov=37, focus=3.4, ap=20, mx=16)
    return state(t, cam, 28, hero=h, htrail=lambda s: (HX, np.zeros(2)), clear=1., face=look(False, t, "cat" if k < .3 else None),
                 st=dict(sun=(1.95, 1.68, 1.36)))


def s5a(t, u):
    """1DEX1 вскидывает топор (с прокрутом вокруг рукояти) — в атаку."""
    h = hero_idle(t)
    k = ease(t, bt(14.05), bt(14.7))
    h["arp"] = np.array([44 + 112 * k, 44.])
    h["arb"] = np.array([74 - 56 * k, 82.])
    h["aro"] = np.array([14 + 5 * k, 13.])
    h["wp"] = np.array([14 + 58 * k, 8.])
    h["wr"] = np.array([360 * ease(t, bt(14.05), bt(14.85)), 0])
    h["hp"] = np.array([-13. * k, 0])
    h["cp"] = np.array([3 - 7. * k, 3.])
    h["alo"][0] += 14 * k
    h["alb"][0] += 40 * k
    cam = dict(eye=lerp((-.25, 2.75, .98), (-.35, 2.35, .92), u) + shake(t, .006, 3.), tgt=lerp((-.98, 0, 1.62), (-1.0, 0, 1.95), u), fov=46, focus=2.8, ap=18, mx=16)
    return state(t, cam, 40, hero=h, htrail=lambda s: (HX, np.zeros(2)), clear=1., face=look(True, t))


def s5b(t, u):
    """Армия вскидывает оружие — дважды, на удары."""
    k = np.interp((t - T0) / B, [14.9, 15.12, 15.2, 15.36, 15.5, 15.58, 16.1], [0, 1, .97, .52, 1, 1, .9])
    cam = dict(eye=lerp((9.9, -5.4, 1.15), (9.2, -4.9, 1.2), u) + shake(t, .012, 4.), tgt=(7.5, 3, 2.35), fov=46, focus=6., ap=12, mx=12, roll=2)
    return state(t, cam, 215, ap=A.idle(t, raise_=np.clip(k - .12 * A.R4 * (k < .98), 0, 1)), posf=still(0.), clear=.9)


def s6(t, u):
    """Рывок с места."""
    tt = t - bt(16)
    k = ease(tt, .02, .30)
    r = hero_run(t, power=1.12, lean=27)
    c = hero_idle(t)                                              # присели перед рывком
    c.update(cp=np.array([24., 22.]), pitch=np.array([12., 12.]), hp=np.array([-20., -18.]), lrp=np.array([48., -30.]), lrb=np.array([62., 34.]),
             llp=np.array([-28., 50.]), llb=np.array([30., 64.]), arp=np.array([-22., 40.]), arb=np.array([26., 82.]), aro=np.array([22., 15.]),
             wp=np.array([142., 6.]), alp=np.array([28., -18.]), alb=np.array([60., 60.]))
    h = mix(c, r, k)
    ys = lambda s: 5.6 * np.clip(s - bt(16) - .02, 0, 9) ** 2 / (np.clip(s - bt(16) - .02, 0, 9) + .18)      # noqa: E731
    h["y"] = ys(t) + np.array([0, -.25])
    cam = dict(eye=lerp((.25, 6.6, .98), (.05, 7.3, 1.05), u) + shake(t, .014, 5.), tgt=lerp((0, 0, 1.35), (0, 2, 1.45), u), fov=37, focus=6 - 2.2 * u, ap=20, mx=16, roll=-2 * u)
    return state(t, cam, 34, hero=h, htrail=lambda s: (HX, ys(s) + np.array([0, -.25])), hvel=4., clear=1.0, face=look(True, t))


def s7(t, u):
    """Армия лавиной на камеру."""
    cam = dict(eye=lerp((1.2, -4.6, 1.22), (.9, -5.0, 1.12), u) + shake(t, .022, 6.), tgt=(-.6, 3, 1.72), fov=43, focus=6.2 - 3.0 * u, ap=16, mx=14, roll=2.5)
    return state(t, cam, 222, ap=A.army_run(t), posf=charge(3.7, bt(18)), avel=V, tilt=15, clear=1.0)


def s8(t, u):
    """Герои сбоку, камера летит рядом (1DEX1 ближе)."""
    y = V * (t - bt(20))
    dy = np.array([-.55, .95])
    h = hero_run(t)
    h["y"] = y + dy
    cam = dict(eye=np.array([-4.9, y + 1.7 - .6 * u, 1.18]) + shake(t, .012, 5.), tgt=(.2, y + .2 + .2 * u, 1.18), fov=33, focus=4.1, ap=16, mx=14, roll=1)
    return state(t, cam, -62, hero=h, htrail=htr(0, bt(20), dy=dy), hvel=V, clear=1.1, face=look(True, t), st=dict(sun=(1.95, 1.68, 1.36)))


def s9(t, u):
    """Вдоль первого ряда армии на бегу."""
    y = -V * (t - bt(22))
    cam = dict(eye=np.array([-21.3 + 1.2 * u, y - 3.0, 1.28]) + shake(t, .016, 6.), tgt=(-13.7 + 1.2 * u, y + 2.3, 1.4), fov=42, focus=5.2, ap=14, mx=14, roll=2)
    return state(t, cam, 168, ap=A.army_run(t), posf=charge(0., bt(22)), avel=V, tilt=15, clear=1.0)


def s10(t, u):
    """Сверху: двое против волны."""
    y = V * (t - bt(24))
    h = hero_run(t)
    h["y"] = y + np.array([.55, -.35])
    ex, fl = bolt(t, bt(24.35), 60., 280., seed=12)
    cam = dict(eye=lerp((-9.5, y - 9.5, 8.6), (-6.2, y - 7.6, 5.6), u) + shake(t, .02, 4.), tgt=(1.2, y + 9, 1.0), fov=54, roll=-6 + 3 * u)
    return state(t, cam, -40, hero=h, htrail=htr(0, bt(24), dy=(.55, -.35)), hvel=V, ap=A.army_run(t), posf=charge(25., bt(24)), avel=V, tilt=15,
                 extra=ex, st=dict(flash=fl, span=72., ahead=30., fog=.0040, haze=.0045, sh1=70., shc=(0, y + 20, 0), shwheat=False))


def s11(t, u):
    """Погоня за спинами: стена людей всё ближе."""
    y = V * (t - bt(26))
    h = hero_run(t, power=1.12, lean=25)
    h["y"] = y + np.array([.3, -.3])
    k = ease(u, .55, 1.)
    h["arp"] = h["arp"] * (1 - k) + np.array([138., 128.]) * k
    h["arb"] = h["arb"] * (1 - k) + np.array([46., 50.]) * k
    h["wp"] = h["wp"] * (1 - k) + np.array([34., 30.]) * k
    cam = dict(eye=np.array([.05, y - 3.5 + .5 * u, 1.62 - .25 * u]) + shake(t, .024, 6.), tgt=(0, y + 6, 1.55), fov=52, focus=4.5, ap=9, mx=10, roll=3 - 5 * u)
    return state(t, cam, 24, hero=h, htrail=htr(0, bt(26), dy=(.3, -.3)), hvel=V, ap=A.army_run(t), posf=charge(16.5, bt(26)), avel=V, tilt=15, clear=.9, face=look(True, t))


def close(i):
    """Крупно лицо героя на бегу."""
    def f(t, u):
        t0 = bt(28 + i)               # 1DEX1 — 28-й бит, кот — 29-й
        y = V * (t - t0)
        h = hero_run(t, power=1.1, lean=20)
        h["y"] = y + np.array([0., 0.])
        h["y"][1 - i] -= 1.1
        sx = (-.42, -.42)[i]
        cam = dict(eye=np.array([HX[i] + sx, y + 2.15 - .25 * u, 1.38]) + shake(t, .013, 7., i), tgt=(HX[i] + sx * .12, y + .25, 1.52), fov=36, focus=1.75, ap=17, mx=18, roll=(3, -3)[i])
        return state(t, cam, (42, -36)[i], hero=h, htrail=htr(0, t0, dy=(0, -1.1) if i == 0 else (-1.1, 0)), hvel=V, clear=1.1, face=(ID["dex"], ID["cat_mad"]),
                     st=dict(sun=(1.95, 1.68, 1.36)))
    return f


def rush(b, x, d=1):
    """Полбита: бойцы вплотную."""
    def f(t, u):
        y = -V * (t - bt(b))
        cam = dict(eye=np.array([x - .5 * d, y - 2.75 + .35 * u, 1.3]) + shake(t, .02, 7., b), tgt=(x + .25 * d, y + 1, 1.62), fov=40, focus=2.9, ap=16, mx=16, roll=4 * d)
        return state(t, cam, 205 if d > 0 else 158, ap=A.army_run(t, up=.75), posf=charge(0., bt(b)), avel=V, tilt=15, clear=1.0, st=dict(sun=(1.9, 1.66, 1.38)))
    return f


# --- столкновение в замедлении
TH = bt(32)                                                      # «БАЦ» — на дропе
SEP = 2.24                                                       # между 1DEX1 и бойцом в момент удара
DY2 = np.array([0., -1.2])                                       # второй удар — чуть позади первого
CX = np.array([-.37, 1.69])                                      # куда по x сместились двое встречных
LEAP = .34                                                       # длительность прыжка до удара (время мира)


def slow(t):
    """Время мира в финале: 0 — момент удара; замедляется к нему и почти замирает после."""
    a, b = bt(30), TH
    if t >= b:
        return .035 * (1 - np.exp(-(t - b) * 6))
    k = (t - a) / (b - a)
    f = lambda q: .78 * q - .78 * .84 * (q ** 2.2) / 2.2         # noqa: E731  скорость .78 → .125
    return (f(k) - f(1.0)) * (b - a)


def strike(w):
    """Поза удара сверху: w 0 — замах, 1 — удар."""
    a = dict(arp=168., arb=42., wp=30.)
    b = dict(arp=112., arb=10., wp=52.)
    return {k: a[k] * (1 - w) + b[k] * w for k in a}


def leap_pose(p, i, tau, sgn):
    """Прыжок бойца i: tau — время до удара (отрицательное)."""
    j = np.clip((tau + LEAP) / LEAP, 0, 1.1)
    k = ease(j, 0, .45)
    w = strike(float(ease(j, .30, 1.0)))
    tgt = dict(pitch=6., cp=6 + 12 * j, cy=-14 + 20 * j if sgn > 0 else -12 + 18 * j, cr=0., hp=-12., hy=6 - 8 * j, hr=0., lrp=-16 - 10 * j, lrb=58 - 14 * j, llp=62 - 10 * j, llb=86 - 24 * j,
               arp=w["arp"], arb=w["arb"], wp=w["wp"], aro=5., alp=-22., alb=48., alo=34., hop=.86 * (1 - (1 - min(j, 1.0)) ** 2))
    for f, v in tgt.items():
        p[f][i] = p[f][i] * (1 - k) + v * k


def s13(t, u):
    """Прыжок в замедлении, удар, вспышка, темнота."""
    tau = slow(t)
    ts = TH + tau
    h = hero_run(ts, power=1.1, lean=22)
    yh = lambda s: -SEP / 2 + V * np.minimum(s - TH, 0) + DY2                # noqa: E731
    h["y"] = yh(ts)
    ya = lambda s: SEP / 2 - V * np.minimum(s - TH, 0)                                       # noqa: E731
    for i in (0, 1):
        leap_pose(h, i, tau, 1)
    P0 = charge(SEP / 2 + 2.05, TH)

    def posf(s):
        x, y = P0(np.minimum(s, TH))
        x, y = x.copy(), y.copy()
        for q, c in enumerate(CH):
            x[c], y[c] = CX[q], ya(s) + DY2[q]
        return x, y

    def over(p):
        for c in CH:
            leap_pose(p, c, tau, -1)
        p["hop"][CH] *= .96
    d = t - TH                                                    # после удара
    hit = np.array([-.69, .08, 2.19])                             # где встретились лезвия
    ex, sp, post = None, None, dict(white=0., black=0.)
    if d > 0:
        n = 420
        i = np.arange(n)
        r = np.random.default_rng(7)
        v = r.normal(size=(n, 3))
        v = v / np.linalg.norm(v, axis=1, keepdims=True) * r.uniform(2.5, 15, (n, 1))
        dr = (1 - np.exp(-5. * d)) / 5.
        c2 = np.where((i % 2)[:, None] == 0, hit, np.array([1.38, DY2[1], 1.97]))
        q = c2 + v * dr
        q[:, 2] -= 4.9 * d * d
        ex = np.hstack([q, np.full((n, 1), .028) * np.clip(1.25 - d / .55, 0, 1)[None] if np.ndim(d) else np.full((n, 1), .028 * max(1.25 - d / .55, 0)),
                        np.zeros((n, 2)), (i * 1.7)[:, None], np.full((n, 1), 2.)])
        R = 13. * (1 - np.exp(-d * 4.2)) + .4                    # кольцо, кладущее пшеницу
        a = np.linspace(0, 2 * np.pi, 72, endpoint=False)
        z = np.zeros(72)
        ring = lambda rr, f: np.stack([rr * np.cos(a) + .35, rr * np.sin(a), z + .9 + .10 * rr, z, z + f, np.cos(a), np.sin(a), z], 1)       # noqa: E731
        dst = lambda rr, f: np.stack([rr * np.cos(a) + .35, rr * np.sin(a), z + 1. + .12 * rr, z + 1, z, z, z, z + f], 1)                  # noqa: E731
        sp = np.vstack([ring(R, .9), ring(R * .66, .8), ring(R * .33, .7), dst(R, .26), dst(R * .75, .16)])
        post = dict(white=float(np.clip(1.0 - d / .15, 0, 1) ** 1.6) * .95, black=float(ease(d, .20, .62)), bloom=.055 + .10 * np.exp(-d * 6))
    pu = 1 - np.exp(-max(d, 0) * 9)
    ey = lerp((-8.8, -1.7, 1.2), (-6.0, -.80, 1.36), ease(u, 0, 1)) + np.array([.6, 0, .05]) * pu
    cam = dict(eye=ey + shake(t, .006 + (.075 * np.exp(-d * 6) if d > 0 else 0), 6.), tgt=lerp((0, -.75, 1.62), (0, .02, 1.72), ease(u, 0, 1)) + shake(t + 1, .05 * np.exp(-d * 6) if d > 0 else 0, 7.),
               fov=38, focus=float(np.hypot(ey[0] + .9, 0)), ap=13, mx=12, roll=2.5 * u)
    return state(ts, cam, -84, el=15., hero=h, htrail=lambda s: (HX, yh(s)), hvel=V, ap=A.army_run(ts, up=.7), posf=posf, avel=V, tilt=15,
                 aover=over, clear=1.2, face=look(True, 5.), extra=ex, sp_extra=sp, post=post, st=dict(sun=(1.95, 1.68, 1.36)))


SHOTS = [("s1", 0, 4, s1), ("s2a", 4, 5, s2(0)), ("s2b", 5, 6, s2(2, -1)), ("s2c", 6, 7, s2(4)), ("s2d", 7, 8, s2(7, -1)),
         ("s3", 8, 12, s3), ("s4", 12, 14, s4), ("s5a", 14, 15, s5a), ("s5b", 15, 16, s5b), ("s6", 16, 18, s6), ("s7", 18, 20, s7),
         ("s8", 20, 22, s8), ("s9", 22, 24, s9), ("s10", 24, 26, s10), ("s11", 26, 28, s11),
         ("c1", 28, 28.5, close(0)), ("r1", 28.5, 29, rush(28.5, 27.6)), ("c2", 29, 29.5, close(1)), ("r2", 29.5, 30, rush(29.5, -21.4, -1)),
         ("s13", 30, 32, s13), ("end", 32, 99, None)]
NAMES = {s[0]: s for s in SHOTS}


def shot_at(t):
    """Номер шота на время t (кадры до первого бита — тоже первый шот)."""
    k = 0
    for i, s in enumerate(SHOTS):
        if t >= bt(s[1]) - 1e-6 and i:
            k = i
    return k


def make(k):
    """Функция времени для шота k (подкадры не перескакивают через склейку)."""
    n, b0, b1, f = SHOTS[k]
    if n == "end":
        return lambda t: s13(t, 1.0)
    a, b = bt(b0), bt(b1)
    if n == "s1":
        a = 0.

    def g(t):
        s = f(t, float(np.clip((t - a) / (b - a), 0, 1)))
        if n != "s1":                                             # толчок камеры на склейке — в бит
            s["cam"]["fov"] *= 1 - .055 * np.exp(-max(t - a, 0) * 15)
        return s
    return g


