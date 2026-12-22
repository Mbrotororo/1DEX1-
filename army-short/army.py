"""Армия на 500 бойцов, два героя, их движение, примятая пшеница, пыль и ошмётки колосьев."""
import numpy as np
import assets
import rig
from rig import P, add, mix, ease, run

NC, NR = 50, 10
N = NC * NR
_r = np.random.default_rng(2024)
COL = np.tile(np.arange(NC), NR)
ROW = np.repeat(np.arange(NR), NC)
MAT = COL // 5                                      # 10 цветов — полосами по 5 колонн
PAT = np.concatenate([_r.permutation(np.tile(np.arange(18), 3))[:50] for _ in range(10)]).reshape(10, 50)
PAT = PAT[MAT, (ROW * 5 + COL % 5)]
SKIN = _r.integers(0, 9, N)
PH = _r.random(N)
R1, R2, R3, R4 = (_r.random(N) for _ in range(4))
SX, SM = 1.62, .75                                  # шаг колонн и просвет между цветами, м
DX = (COL - (NC - 1) / 2) * SX + (MAT - 4.5) * SM + _r.uniform(-.06, .06, N)
DY = ROW * 2.3 + _r.uniform(-.13, .13, N)
BEAR = (COL % 5 == 2) & ((ROW == 1) | (ROW == 5) | (ROW == 8))     # знаменосцы: по 3 на цвет
_w = np.array(["netherite_sword"] * 9 + ["netherite_axe"] * 4 + ["diamond_sword"] * 2 + ["trident"] * 2 + ["mace"] * 1 + ["golden_sword"])
WPN = _w[_r.integers(0, len(_w), N)]
GLOW = np.array([1.0, .75, 1.15, 1.25, 1.0, 1.25, .8, 1.35, 1.2, .8])[MAT]


def h(a, b):
    """Псевдослучайное 0..1 от пары чисел (одно и то же в каждом подкадре)."""
    q = np.sin(np.asarray(a, float) * 127.1 + np.asarray(b, float) * 311.7) * 43758.5453
    return q - np.floor(q)


def blink(t, seed, period=3.4):
    """1 — глаза закрыты (раз в 2–5 секунд, 0,13 с)."""
    k = np.floor(t / period + seed)
    q = (t / period + seed - k) * period
    s = h(seed * 91.7, k) * (period - .4)
    return ((q > s) & (q < s + .13)).astype(int)


# ---------------------------------------------------------------- позы армии
def bear_arm(p):
    """Знаменосец: левая рука держит древко вертикально перед плечом."""
    b = BEAR
    p["alp"][b], p["alb"][b], p["alo"][b], p["alt"][b] = 34, 62, 16, 0
    return p


def idle(t, raise_=0.0, look=0.0):
    """Строй: дышат, переминаются, вертят головой; raise_ 0..1 — оружие вверх."""
    b = np.sin(2 * np.pi * (t / 3.1 + PH))
    s = np.sin(2 * np.pi * (t / 5.3 + R1))
    p = P(N, cp=2 + 1.2 * b, cr=1.2 * s, roll=1.0 * s, hp=1 - 1.0 * b, hy=14 * np.sin(2 * np.pi * (t / 6.1 + R2)) * R3 + look,
          lro=5, llo=5, lrp=7 * (R4 - .5), llp=-7 * (R4 - .5), cy=3 * s,
          arp=14 + 10 * R1 + 1.5 * b, arb=52 + 26 * R2, aro=9 + 4 * R3, alp=2 + 3 * b, alb=16 + 8 * R3, alo=9)
    ax = (WPN == "netherite_axe") | (WPN == "mace")
    p["arb"] = np.where(ax, 40 + 20 * R2, p["arb"])
    tr = WPN == "trident"
    p["arp"], p["arb"] = np.where(tr, 22, p["arp"]), np.where(tr, 68, p["arb"])
    if np.any(np.asarray(raise_) > 0):
        k = np.broadcast_to(raise_, (N,))
        q = add(p)
        q["arp"], q["arb"], q["aro"], q["wp"] = 158 + 8 * R1, 14 + 8 * R2, 8 + 5 * R3, 62 + 0 * R1
        q["alb"] = p["alb"] + 45
        q["alp"] = p["alp"] + 12
        q["hp"] = p["hp"] - 12
        q["cp"] = p["cp"] - 5
        p = mix(p, q, k)
    return bear_arm(p)


FREQ = 1.62 + .16 * (R1 - .5)                       # циклов бега в секунду


def army_run(t, power=1.0, up=None):
    """Бег армии: у части мечи над головой, у части — в мах руки."""
    a = t * FREQ + PH
    p = run(a, power=power, lean=17 + 5 * R2)
    s = np.sin(2 * np.pi * a)
    hi = (R3 < .55) if up is None else (R3 < up)
    p["arp"] = np.where(hi, 142 + 16 * R1 + 9 * s, p["arp"])
    p["arb"] = np.where(hi, 26 + 9 * s, p["arb"])
    p["aro"] = np.where(hi, 6 + 5 * R2, 10.)
    p["alo"] = np.full(N, 6.)
    p["wp"] = np.where(hi, 58 + 10 * s, 12)
    p["hr"] = 4 * (R4 - .5)
    # крик: голова чуть вскинута
    p["hp"] = p["hp"] - 4 * R4
    return bear_arm(p)


def wander(t):
    """Строй на бегу «дышит» волной: соседи сдвигаются почти вместе и не толкаются."""
    a, b = DX * .16 + DY * .35, DX * .11 - DY * .42
    return (.26 * np.sin(t * 1.35 + a) + .04 * np.sin(2 * np.pi * (t * .47 + R2)),
            .42 * np.sin(t * 1.15 + b) + .13 * np.sin(2 * np.pi * (t * .39 + R4)))


def army_tex(t, idx):
    """Слои текстур бойца: скин (с морганием), броня, свечение узора."""
    b = blink(t, PH)
    sk = idx["steve"] + SKIN * 2 + b
    return np.stack([sk, MAT * 18 + PAT, GLOW, np.zeros(N)], 1)


# ------------------------------------------------------------- следы и ошмётки
def splats(posf, t, *, moving, n_hist=13, dt=.13, r=.58, vel=None, dust=.5, spring=2.6):
    """Примятая пшеница (и пыль) за каждым: posf(t) → (x, y)."""
    out = []
    ks = range(n_hist) if moving else range(1)
    for k in ks:
        age = k * dt
        x, y = posf(t - age)
        n = len(x)
        f = np.exp(-age / spring) * (1.15 if moving else .95)
        d = np.zeros((n, 2)) if vel is None else np.broadcast_to(vel, (n, 2)) * (.85 if moving else 0)
        out.append(np.stack([x, y, np.full(n, r), np.zeros(n), np.full(n, f), d[:, 0], d[:, 1], np.zeros(n)], 1))
        if moving and dust > 0 and k % 2 == 0:
            out.append(np.stack([x, y, np.full(n, .8 + age * .9), np.ones(n), np.zeros(n), np.zeros(n), np.zeros(n),
                                 np.full(n, dust * np.exp(-age / 1.0) * (1 - np.exp(-(age + .12) * 5)))], 1))
    return np.vstack(out)


def chaff(posf, t, eye, *, rate=9., per=2, life=.95, near=70., vel=(0, -1), speed=6., seed=0, size=(.035, .085), dirt=.25):
    """Кусочки колосьев и земли из-под ног: баллистика с сопротивлением, как частицы блоков."""
    out = []
    i0 = int(np.floor(t * rate))
    for k in range(int(life * rate) + 1):
        i = i0 - k
        te = i / rate
        age = t - te
        if age < 0 or age > life:
            continue
        x, y = posf(te)
        m = np.hypot(x - eye[0], y - eye[1]) < near
        ids = np.nonzero(m)[0]
        for j in range(per):
            a, b, c, d, e, f = (h(ids * 3.17 + j * 17.3 + seed + q * 5.1, i * 1.37 + q) for q in range(6))
            v0 = np.stack([(a - .5) * 3.2 + vel[0] * speed * .35, (b - .5) * 2.4 + vel[1] * speed * .35, 1.6 + 2.6 * c], 1)
            drag = (1 - np.exp(-1.7 * age)) / 1.7
            pos = np.stack([x[m] + (d - .5) * .5, y[m] + (e - .5) * .5, .35 + .45 * f], 1) + v0 * drag
            pos[:, 2] -= 4.9 * age * age * .8
            pos[:, 0] += .9 * age * age
            sz = size[0] + (size[1] - size[0]) * h(ids + j, i + 9.)
            sz = sz * np.clip((life - age) / .25, 0, 1) * np.clip(np.linalg.norm(pos - np.asarray(eye), axis=1) - .9, 0, 1)
            kind = (h(ids + j * 7, i + 3.3) < dirt).astype(float)
            uv0 = np.where(kind > 0, h(ids, i) * .75, .12 + .5 * a)
            uv1 = np.where(kind > 0, h(ids, i + 1.) * .75, .08 + .45 * b)
            rot = age * (a - .5) * 16 + b * 6
            ok = (pos[:, 2] > .02) & (sz > .004)
            out.append(np.stack([pos[:, 0], pos[:, 1], pos[:, 2], sz, uv0, uv1, rot, kind], 1)[ok])
    return np.vstack(out) if out else np.zeros((0, 8))


def drift(t, eye, fwd, n=180, seed=0, box=16.):
    """Летящие по ветру соломинки и пыльца перед камерой."""
    i = np.arange(n)
    c = np.array([eye[0] + fwd[0] * box * .5, eye[1] + fwd[1] * box * .5])
    v = 2.6 + 2.2 * h(i, 5.)
    x = h(i, 1. + seed) * box + v * t * .92 + .3 * np.sin(t * 2.1 + i)
    y = h(i, 2. + seed) * box + v * t * .38 + .3 * np.cos(t * 1.7 + i * 1.3)
    x = (x - c[0] + box / 2) % box + c[0] - box / 2
    y = (y - c[1] + box / 2) % box + c[1] - box / 2
    z = .7 + 2.8 * h(i, 3.) + .22 * np.sin(t * 1.3 + i * 2.1)
    s = (.012 + .022 * h(i, 4.)) * np.clip(np.sqrt((x - eye[0]) ** 2 + (y - eye[1]) ** 2 + (z - eye[2]) ** 2) - 1.2, 0, 1)
    return np.stack([x, y, z, s, .15 + .5 * h(i, 6.), .1 + .4 * h(i, 7.), t * (3 + 5 * h(i, 8.)) + i, np.zeros(n)], 1)


def flags(sol, t, vel=(0, 0, 0), tilt=0.):
    """Знамёна в левом кулаке знаменосцев. tilt — наклон древка вперёд, градусы."""
    ids = np.nonzero(BEAR)[0]
    M = sol["M"][ids, rig.ARM_L]
    n = len(ids)
    el = M @ rig._about(n, (6, 0, 18), rig._R("x", np.degrees(sol["bend"][ids, 1])))
    f = (el @ np.array([6, 0, 13.2, 1.0]))[:, :3]
    a = np.radians(tilt + 2.5 * np.sin(t * 2.2 + PH[ids] * 6.28))
    k = np.stack([.03 * np.sin(t * 1.7 + R1[ids] * 6), -np.sin(a), np.cos(a)], 1)
    k /= np.linalg.norm(k, axis=1, keepdims=True)
    b = f - k * 1.15
    return np.hstack([b, MAT[ids][:, None], k, np.zeros((n, 1)), np.broadcast_to(np.array(vel, float), (n, 3)), PH[ids][:, None] * 6.28])
