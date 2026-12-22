"""Скелет и позы сразу для всей армии (numpy, без циклов по бойцам).

Персонаж смотрит на −Y, верх +Z, его право = −X. Углы — «по-человечески»:
вперёд/наружу/сгиб — плюс. Поза — словарь поле → число или массив N.
"""
import numpy as np
from assets import PX, HIPS, CHEST, HEAD, ARM_R, ARM_L, LEG_R, LEG_L

FIELDS = dict(
    x=0, y=0, z=0, yaw=0,                    # место (м) и разворот (0 — лицом на −Y)
    pitch=0, roll=0,                         # наклон всего тела вокруг таза (вперёд +)
    cp=0, cy=0, cr=0,                        # грудь: вперёд, поворот влево, наклон влево
    hp=0, hy=0, hr=0,                        # голова: вниз +, влево +, набок
    arp=0, aro=4, art=0, arb=8,              # правая рука: вперёд, наружу, кручение, локоть
    alp=0, alo=4, alt=0, alb=8,              # левая
    lrp=0, lro=2, lrb=2,                     # правая нога: вперёд, наружу, колено
    llp=0, llo=2, llb=2,                     # левая
    wp=0, wy=-11, wr=0,                      # оружие в кулаке: 0 — поперёк предплечья, + — к концу руки; wy − — лезвие наружу
    hop=0,                                   # отрыв от земли (м)
)


def P(n, **kw):
    """Поза на n персонажей."""
    p = {k: np.full(n, float(v)) for k, v in FIELDS.items()}
    for k, v in kw.items():
        p[k] = np.broadcast_to(np.asarray(v, float), (n,)).copy()
    return p


def mix(a, b, w):
    w = np.asarray(w, float)
    return {k: a[k] * (1 - w) + b[k] * w for k in a}


def add(a, **kw):
    a = dict(a)
    for k, v in kw.items():
        a[k] = a[k] + v
    return a


def ease(t, a=0.0, b=1.0):
    x = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def keys(t, *ks):
    """Интерполяция поз: ks = (время, поза), …; плавно между соседними."""
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, p0), (t1, p1) in zip(ks[:-1], ks[1:]):
        if t <= t1:
            return mix(p0, p1, ease(t, t0, t1))
    return ks[-1][1]


def _R(ax, deg):
    r = np.radians(deg)
    c, s = np.cos(r), np.sin(r)
    n = len(r)
    m = np.zeros((n, 4, 4))
    m[:, 3, 3] = 1
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[ax]
    k = 3 - i - j
    m[:, k, k] = 1
    m[:, i, i] = c
    m[:, j, j] = c
    m[:, i, j] = -s
    m[:, j, i] = s
    return m


def _T(n, x=0, y=0, z=0):
    m = np.tile(np.eye(4), (n, 1, 1))
    m[:, 0, 3], m[:, 1, 3], m[:, 2, 3] = x, y, z
    return m


def _about(n, piv, R):
    return _T(n, *piv) @ R @ _T(n, *(-np.array(piv, float)))


def solve(p, ground=0.0, lock=True):
    """Поза → матрицы костей. dict: M (N×7×4×4, px → мир), bend (N×4, радианы),
    W (N×4×4, метры оружия → мир)."""
    n = len(p["x"])
    base = _R("z", p["yaw"])
    S = np.diag([PX, PX, PX, 1.0])
    hips = _about(n, (0, 0, 12), _R("x", p["pitch"]) @ _R("y", p["roll"]))
    chest = hips @ _about(n, (0, 0, 15), _R("z", p["cy"]) @ _R("x", p["cp"]) @ _R("y", p["cr"]))
    head = chest @ _about(n, (0, 0, 24), _R("z", p["hy"]) @ _R("x", p["hp"]) @ _R("y", p["hr"]))
    # вперёд для руки/ноги — поворот −X; наружу: правая +Y, левая −Y
    ar = chest @ _about(n, (-5.4, 0, 22), _R("x", -p["arp"]) @ _R("y", p["aro"]) @ _R("z", p["art"]))
    al = chest @ _about(n, (5.4, 0, 22), _R("x", -p["alp"]) @ _R("y", -p["alo"]) @ _R("z", -p["alt"]))
    lr = hips @ _about(n, (-2, 0, 12), _R("x", -p["lrp"]) @ _R("y", p["lro"]))
    ll = hips @ _about(n, (2, 0, 12), _R("x", -p["llp"]) @ _R("y", -p["llo"]))
    # низ стоп (в px от таза) — чтобы стоять на земле, а не висеть
    low = None
    for M, x, b in ((lr, -2, p["lrb"]), (ll, 2, p["llb"])):
        sh = M @ _about(n, (x, 0, 6), _R("x", b))
        for y in (-2, 2):
            z = (sh @ np.array([x, y, 0, 1.0]))[:, 2]
            low = z if low is None else np.minimum(low, z)
    dz = -low * PX if lock else 0.0
    root = _T(n, p["x"], p["y"], ground + p["z"] + dz + p["hop"]) @ base @ S
    M = np.stack([root @ m for m in (hips, chest, head, ar, al, lr, ll)], 1)
    bend = np.radians(np.stack([-p["arb"], -p["alb"], p["lrb"], p["llb"]], 1))
    # оружие: кулак — центр низа предплечья; лезвие вперёд (−Y), сторона топора — вниз по руке
    hand = M[:, ARM_R] @ _about(n, (-6, 0, 18), _R("x", -p["arb"])) @ _T(n, -6, 0, 14.05)
    ax = np.zeros((n, 4, 4))
    ax[:, 0, 0] = 1                          # x предмета (толщина) = X руки
    ax[:, 1, 1] = -1                         # y предмета (лезвие) → −Y
    ax[:, 2, 2] = -1                         # z предмета (сторона топора) → −Z
    ax[:, 3, 3] = 1
    W = hand @ np.diag([1 / PX, 1 / PX, 1 / PX, 1.0]) @ _R("x", p["wp"]) @ _R("z", p["wy"]) @ ax @ _R("y", p["wr"])
    return dict(M=M, bend=bend, W=W, root=root)


# ------------------------------------------------------------------- бег
def run(phase, *, power=1.0, lean=16, n=None):
    """Бег в стиле Minecraft-анимаций: широкий мах, колено подтянуто, пружина."""
    phase = np.atleast_1d(np.asarray(phase, float))
    n = len(phase)
    a = 2 * np.pi * phase
    s, c = np.sin(a), np.cos(a)
    k = lambda q: 10 + 78 * np.clip(np.cos(q + .35), 0, 1) ** 1.3          # noqa: E731
    p = P(n)
    p["lrp"], p["llp"] = 12 + 50 * power * s, 12 - 50 * power * s
    p["lrb"], p["llb"] = k(a) * power, k(a + np.pi) * power
    p["pitch"] = np.full(n, lean * .45) + 0
    p["cp"] = lean * .55 + 3 * np.cos(2 * a)
    p["cy"] = 11 * power * s
    p["cr"] = 3 * c
    p["hp"] = -lean * .7 - 3 * np.cos(2 * a)
    p["hy"] = -9 * power * s
    p["arp"], p["alp"] = 6 - 52 * power * s, 6 + 52 * power * s
    p["arb"], p["alb"] = np.full(n, 68.) - 16 * s, np.full(n, 68.) + 16 * s
    p["aro"] = p["alo"] = np.full(n, 9.)
    p["hop"] = .13 * power * np.clip(np.cos(2 * a + .5), 0, 1)
    return p


def boxes(sol, armor=False):
    """Повёрнутые коробки частей тела (центр, оси, полуразмеры) — для проверки хитбоксов."""
    M, bend = sol["M"], sol["bend"]
    n = len(M)
    out = {}
    g = 1.0 if armor else 0.0

    def box(name, m, lo, hi):
        lo, hi = np.array(lo, float), np.array(hi, float)
        c = m @ np.append((lo + hi) / 2, 1)
        ax = m[:, :3, :3] / PX
        out[name] = (c[:, :3], ax, (hi - lo) / 2 * PX)
    box("head", M[:, HEAD], (-4 - g, -4 - g, 24), (4 + g, 4 + g, 32 + g))
    box("chest", M[:, CHEST], (-4, -2 - g, 18), (4, 2 + g, 24))
    box("hips", M[:, HIPS], (-4, -2 - g, 12), (4, 2 + g, 18))
    for nm, b, x, zp, i in (("armR", ARM_R, -6, 18, 0), ("armL", ARM_L, 6, 18, 1),
                            ("legR", LEG_R, -2, 6, 2), ("legL", LEG_L, 2, 6, 3)):
        box(nm + "_up", M[:, b], (x - 2, -2, zp), (x + 2, 2, zp + 6))
        lo = M[:, b] @ _about(n, (x, 0, zp), _R("x", np.degrees(bend[:, i])))
        box(nm + "_lo", lo, (x - 2, -2, zp - 6), (x + 2, 2, zp))
    return out
