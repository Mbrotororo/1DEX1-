"""Текстуры и меши ролика «Армия в пшенице»: скины, броня с узорами, оружие.

Оригинальные текстуры Minecraft берутся из minecraft-film/minecraft_assets
(качает tools/fetch_minecraft_assets.py), в git их не кладём.
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
MC = os.environ.get("MC_ASSETS", os.path.join(HERE, "..", "minecraft-film", "minecraft_assets"))
PX = 0.9375 / 16                       # 1 пиксель персонажа в метрах (рост 1,875 м)

# порядок — как в карусели ТикТока
MATERIALS = ["gold", "quartz", "diamond", "redstone", "copper",
             "amethyst", "netherite", "lapis", "emerald", "iron"]
PATTERNS = ["sentry", "vex", "wild", "coast", "dune", "wayfinder", "raiser", "shaper", "host",
            "ward", "silence", "tide", "snout", "rib", "eye", "spire", "bolt", "flow"]
SKINS = ["steve", "alex", "ari", "efe", "kai", "makena", "noor", "sunny", "zuri"]


def load(*p):
    return np.array(Image.open(os.path.join(MC, *p)).convert("RGBA"))


def bleed(a, it=8):
    """Цвет — в соседние прозрачные пиксели (чтобы мип-уровни не темнели по краям)."""
    a = a.astype(np.float32).copy()
    m = a[..., 3] > 127
    rgb = a[..., :3] * m[..., None]
    w = m.astype(np.float32)
    for _ in range(it):
        s = np.zeros_like(rgb)
        n = np.zeros_like(w)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            s += np.roll(rgb, (dy, dx), (0, 1))
            n += np.roll(w, (dy, dx), (0, 1))
        f = (w == 0) & (n > 0)
        rgb[f] = s[f] / n[f][:, None]
        w[f] = 1
    a[..., :3] = rgb
    return a.astype(np.uint8)


def trim(kind, pattern, mat):
    """Узор брони, раскрашенный материалом (как это делает игра: серый → палитра)."""
    t = load("06_armor_trims", "trims", "entity", kind, pattern + ".png")
    key = load("06_armor_trims", "palettes", "trim_base.png")[0, :, 0].astype(int)
    name = mat + "_darker" if mat == "netherite" else mat     # на незерите — тёмный вариант
    pal = load("06_armor_trims", "palettes", "trim", name + ".png")[0]
    idx = np.abs(t[..., 0].astype(int)[..., None] - key).argmin(-1)
    out = pal[idx].copy()
    out[..., 3] = t[..., 3]
    return out


def armor_layer(pattern, mat, base="netherite"):
    """64×64: сверху humanoid (шлем, нагрудник, ботинки), снизу humanoid_leggings.
    Второе значение — маска узора (светится и блестит сильнее)."""
    img = np.zeros((64, 64, 4), np.uint8)
    mask = np.zeros((64, 64), np.uint8)
    for k, kind in enumerate(("humanoid", "humanoid_leggings")):
        b = load("05_armor_on_body", kind, base + ".png")
        t = trim(kind, pattern, mat)
        on = t[..., 3] > 127
        b[on] = t[on]
        img[k * 32:k * 32 + 32] = b
        mask[k * 32:k * 32 + 32][on] = 255
    return bleed(img), mask


def skins():
    """Слои скинов. Возвращает (массив N×64×64×4, словарь имя → номер слоя)."""
    out, idx = [], {}

    def add(name, a):
        idx[name] = len(out)
        out.append(bleed(a))

    # --- 1DEX1: лицо ровно как на скине; моргание — веки цвета кожи (как в фильме)
    d = np.array(Image.open(os.path.join(HERE, "skins", "1dex1.png")).convert("RGBA"))
    add("dex", d)
    a = d.copy()
    for x0 in (1, 5):
        a[13, 8 + x0:8 + x0 + 2, :3] = (0xca, 0x93, 0x78)
        a[14, 8 + x0:8 + x0 + 2, :3] = (0x9a, 0x6c, 0x58)      # ресницы закрытого глаза
    add("dex_blink", a)

    # --- рыжий кот: глаза 2×2 (ряды 2–3), пиксели 0–1 и 6–7, блик сверху снаружи
    c = np.array(Image.open(os.path.join(HERE, "skins", "kotik.png")).convert("RGBA"))
    add("cat", c)
    fur = np.array([0xd4, 0x89, 0x22])

    def cat(mode):
        a = c.copy()
        for x0 in (0, 6):
            if mode == "blink":
                a[10, 8 + x0:8 + x0 + 2, :3] = fur
                a[11, 8 + x0:8 + x0 + 2, :3] = (70, 44, 14)
            elif mode == "mad":                   # прищур: верхний внутренний пиксель — веко
                a[10, 8 + (1 if x0 == 0 else 6), :3] = (96, 60, 18)
            else:
                a[10:12, 8 + x0:8 + x0 + 2, :3] = 0
                a[10, 8 + x0 + (1 if mode == "l" else 0), :3] = 255
        return a
    add("cat_blink", cat("blink"))
    add("cat_mad", cat("mad"))
    add("cat_l", cat("l"))
    add("cat_r", cat("r"))

    # --- бойцы армии: стандартные скины игры, вариант с закрытыми глазами
    for s in SKINS:
        a = load("09_default_skins", "wide", s + ".png")
        add(s, a)
        b = a.copy()
        for x0 in (1, 5):
            b[12, 8 + x0:8 + x0 + 2, :3] = (a[11, 8 + x0:8 + x0 + 2, :3] * 0.82).astype(np.uint8)
        add(s + "_blink", b)
    return np.stack(out), idx


def armors():
    """180 комплектов: слой = материал*18 + узор."""
    im, mk = zip(*[armor_layer(p, m) for m in MATERIALS for p in PATTERNS])
    return np.stack(im), np.stack(mk)


# ------------------------------------------------------------------ меш тела
# вершина: pos3 (px), nrm3, uv2 (0..1), костьA, костьB, вес B, № сгиба (−1 нет), вес сгиба, вид
HIPS, CHEST, HEAD, ARM_R, ARM_L, LEG_R, LEG_L = range(7)
VSIZE = 14


def _sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return float(t * t * (3 - 2 * t))


def _box(out, lo, hi, uv, size, *, inflate=0.0, bone=0, kind=0, mirror=False, voff=0,
         bend=None, blend=None, inset=(0, 0, 0), clip=None):
    """Коробка с развёрткой Minecraft. bend=(№, z шарнира) — плавный сгиб ±2 px,
    blend=(костьB, z0, z1) — плавный переход к другой кости (поясница)."""
    (u, v), (w, h, d) = uv, size
    v += voff
    ix, iy, iz = (inflate - s for s in inset)
    x0, y0, z0 = lo[0] - ix, lo[1] - iy, lo[2] - iz
    x1, y1, z1 = hi[0] + ix, hi[1] + iy, hi[2] + iz
    zs = [z0, z1]
    if bend:
        zs = [z0] + [bend[1] + t for t in (-2, -1.33, -.67, 0, .67, 1.33, 2)] + [z1]
    elif blend:
        zs = [z0] + list(np.linspace(blend[1], blend[2], 6)) + [z1]

    def vert(x, y, z, n, uu, vv):
        bb, bw, bi, bnw = bone, 0.0, -1, 0.0
        if bend:
            bi, bnw = bend[0], 1 - _sm(bend[1] - 2, bend[1] + 2, z)
        if blend:
            bb, bw = blend[0], _sm(blend[1], blend[2], z)
        if mirror:
            x, n = -x, (-n[0], n[1], n[2])
        out.append((x, y, z, *n, uu / 64, vv / 64, bone, bb, bw, bi, bnw, kind))

    def quad(a, b, c, e):
        for q in (a, b, c, a, c, e):
            vert(*q)
    e = 0.004                                    # чуть внутрь пикселя: без протечки соседних
    sides = [((x0, y0), (x1, y0), (0, -1, 0), u + d, w), ((x1, y0), (x1, y1), (1, 0, 0), u + d + w, d),
             ((x1, y1), (x0, y1), (0, 1, 0), u + 2 * d + w, w), ((x0, y1), (x0, y0), (-1, 0, 0), u, d)]
    for (ax, ay), (bx, by), n, us, uw in sides:
        for za, zb in zip(zs[:-1], zs[1:]):
            va, vb = (v + d + h * (z1 - z) / (z1 - z0) for z in (za, zb))
            va, vb = min(va, v + d + h - e), max(vb, v + d + e)
            quad((ax, ay, za, n, us + e, va), (bx, by, za, n, us + uw - e, va),
                 (bx, by, zb, n, us + uw - e, vb), (ax, ay, zb, n, us + e, vb))
    for z, n, us in ((z1, (0, 0, 1), u + d), (z0, (0, 0, -1), u + d + w)):
        quad((x0, y0, z, n, us + e, v + d - e), (x1, y0, z, n, us + w - e, v + d - e),
             (x1, y1, z, n, us + w - e, v + e), (x0, y1, z, n, us + e, v + e))


def body_mesh():
    """Возвращает (вершины, диапазоны): base — тело, over — второй слой, armor — броня."""
    rng = {}
    out = []

    L = dict(armR=((-8, -2, 12), (-4, 2, 24), ARM_R, 0, 18), armL=((4, -2, 12), (8, 2, 24), ARM_L, 1, 18),
             legR=((-4, -2, 0), (0, 2, 12), LEG_R, 2, 6), legL=((0, -2, 0), (4, 2, 12), LEG_L, 3, 6))
    ins = dict(armR=(.0, .03, .02), armL=(.0, .03, .02), legR=(.02, .05, .0), legL=(.02, .07, .02))
    uvb = dict(armR=(40, 16), armL=(32, 48), legR=(0, 16), legL=(16, 48))
    uvo = dict(armR=(40, 32), armL=(48, 48), legR=(0, 32), legL=(0, 48))
    BL = (CHEST, 13.5, 21)
    # тело
    s = len(out)
    _box(out, (-4, -4, 24), (4, 4, 32), (0, 0), (8, 8, 8), bone=HEAD)
    _box(out, (-4, -2, 12), (4, 2, 24), (16, 16), (8, 12, 4), bone=HIPS, blend=BL)
    for k, (lo, hi, b, bi, zp) in L.items():
        _box(out, lo, hi, uvb[k], (4, 12, 4), bone=b, bend=(bi, zp), inset=ins[k])
    rng["base"] = (s, len(out) - s)
    # второй слой скина
    s = len(out)
    _box(out, (-4, -4, 24), (4, 4, 32), (32, 0), (8, 8, 8), bone=HEAD, inflate=.5)
    _box(out, (-4, -2, 12), (4, 2, 24), (16, 32), (8, 12, 4), bone=HIPS, blend=BL, inflate=.25)
    for k, (lo, hi, b, bi, zp) in L.items():
        _box(out, lo, hi, uvo[k], (4, 12, 4), bone=b, bend=(bi, zp), inset=ins[k], inflate=.25)
    rng["over"] = (s, len(out) - s)
    # броня: humanoid (voff 0) раздута на 1, поножи (voff 32) на 0,5
    s = len(out)
    _box(out, (-4, -4, 24), (4, 4, 32), (0, 0), (8, 8, 8), bone=HEAD, inflate=1.0, kind=1)
    _box(out, (-4, -2, 12), (4, 2, 24), (16, 16), (8, 12, 4), bone=HIPS, blend=BL, inflate=1.01, kind=1)
    _box(out, (-4, -2, 12), (4, 2, 24), (16, 16), (8, 12, 4), bone=HIPS, blend=BL, inflate=.5, kind=1, voff=32)
    for k in ("armR", "legR"):
        for mir in (False, True):
            key = k[:-1] + ("L" if mir else "R")
            lo, hi, _, _, zp = L[k]
            b, bi = L[key][2], L[key][3]
            u = (40, 16) if k == "armR" else (0, 16)
            _box(out, lo, hi, u, (4, 12, 4), bone=b, bend=(bi, zp), inflate=1.0, kind=1, mirror=mir,
                 inset=ins[key])
            if k == "legR":
                _box(out, lo, hi, u, (4, 12, 4), bone=b, bend=(bi, zp), inflate=.5, kind=1, mirror=mir,
                     voff=32, inset=ins[key])
    rng["armor"] = (s, len(out) - s)
    return np.array(out, "f4"), rng


# ------------------------------------------------------------------ оружие
# имя: (файл, точка хвата в px спрайта от левого нижнего угла, масштаб)
WEAPONS = {
    "diamond_axe": ("diamond_axe", (4.0, 4.0), 1.28),
    "diamond_sword": ("diamond_sword", (3.0, 3.0), 1.12),
    "netherite_sword": ("netherite_sword", (3.0, 3.0), 1.05),
    "netherite_axe": ("netherite_axe", (4.0, 4.0), 1.1),
    "golden_sword": ("golden_sword", (3.0, 3.0), 1.05),
    "trident": ("trident", (6.0, 6.0), 1.45),
    "mace": ("mace", (3.5, 3.5), 1.1),
}
WLIST = list(WEAPONS)


def weapon_mesh(name):
    """Спрайт → объёмный предмет, как в игре. Оси: x — толщина, y — вдоль лезвия
    (от хвата к острию), z — сторона лезвия топора. Метры, начало — в кулаке."""
    f, (gx, gy), sc = WEAPONS[name]
    im = load("01_weapons", f + ".png")
    on = im[..., 3] > 127
    n = im.shape[0]
    s = 1 / np.sqrt(2)
    out = []

    def P(x, y, t):
        x, y = x - gx, y - gy
        return (t * PX * sc, (x + y) * s * PX * sc, (-x + y) * s * PX * sc)

    def N(x, y):
        return (0, (x + y) * s, (-x + y) * s)

    def quad(pts, nr, uvs):
        for i in (0, 1, 2, 0, 2, 3):
            out.append((*pts[i], *nr, *uvs[i]))
    # лицо и изнанка — по одной грани с альфа-тестом, торцы — по краям пикселей
    for t, nx in ((.5, 1), (-.5, -1)):
        quad([P(0, 0, t), P(n, 0, t), P(n, n, t), P(0, n, t)], (nx, 0, 0), [(0, 1), (1, 1), (1, 0), (0, 0)])
    for r in range(n):
        for c in range(n):
            if not on[r, c]:
                continue
            x, y = c, n - 1 - r
            uv = [((c + .5) / n, (r + .5) / n)] * 4
            for dx, dy, a, b in ((1, 0, (1, 0), (1, 1)), (-1, 0, (0, 0), (0, 1)),
                                 (0, 1, (0, 1), (1, 1)), (0, -1, (0, 0), (1, 0))):
                cc, rr = c + dx, r - dy
                if 0 <= cc < n and 0 <= rr < n and on[rr, cc]:
                    continue
                A, B = (x + a[0], y + a[1]), (x + b[0], y + b[1])
                quad([P(*A, -.5), P(*B, -.5), P(*B, .5), P(*A, .5)], N(dx, dy), uv)
    return np.array(out, "f4"), bleed(im)


# ------------------------------------------------------------------ знамёна
FLAGC = dict(gold=(222, 177, 45), quartz=(227, 224, 214), diamond=(75, 205, 196), redstone=(165, 28, 14), copper=(190, 103, 72),
             amethyst=(150, 86, 200), netherite=(92, 84, 90), lapis=(36, 72, 160), emerald=(28, 158, 62), iron=(190, 196, 198))
FLAGP = ["border", "stripe_center", "rhombus", "cross"]


def banners():
    """Чёрные знамёна с гербом цвета отряда (узоры — игровые, как у баннеров)."""
    def crop(n):
        return load("10_mobs", "banner", n + ".png")[1:41, 1:21].astype(float) / 255
    base = crop("base")
    out = []
    for i, m in enumerate(MATERIALS):
        col = np.array(FLAGC[m]) / 255
        img = base[..., :3] * np.array([.17, .165, .19])
        for pat, c in (("rhombus" if i % 2 else "circle", col), ("skull" if i % 2 else "cross", np.array([.10, .10, .115]) if i % 2 else col * .8),
                       ("triangles_bottom", col), ("border", col * .92)):
            p = crop(pat)
            a = p[..., 3:4]
            img = img * (1 - a) + p[..., :3] * c * a
        a = np.ones((40, 20, 4))
        a[..., :3] = img
        out.append((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return np.stack(out)


def flag_mesh():
    """Древко 4,35 м, перекладина и полотно 0,9×1,8 м. pos3 nrm3 uv2 cloth1."""
    out = []

    def box(lo, hi):
        lo, hi = np.array(lo), np.array(hi)
        for ax in range(3):
            for s in (0, 1):
                a, b = [k for k in range(3) if k != ax]
                P = []
                for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    q = np.zeros(3)
                    q[ax] = hi[ax] if s else lo[ax]
                    q[a], q[b] = (lo, hi)[u][a], (lo, hi)[v][b]
                    P.append(q)
                n = np.zeros(3)
                n[ax] = 2 * s - 1
                for i in (0, 1, 2, 0, 2, 3):
                    out.append((*P[i], *n, 0, 0, 0))
    box((-.03, -.03, 0), (.03, .03, 4.35))
    box((-.48, .03, 4.17), (.48, .09, 4.23))
    ny, nx, W, H = 12, 3, .9, 1.8
    for j in range(ny):
        for i in range(nx):
            c = [((i + a) / nx, (j + b) / ny) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
            for k in (0, 1, 2, 0, 2, 3):
                u, v = c[k]
                out.append(((u - .5) * W, 0, -v * H, 0, 1, 0, u, v, 1))
    return np.array(out, "f4")


if __name__ == "__main__":
    a, i = skins()
    b, m = armors()
    v, r = body_mesh()
    print(a.shape, i, b.shape, v.shape, r, {k: weapon_mesh(k)[0].shape for k in WEAPONS})
