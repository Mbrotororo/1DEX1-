"""Персонаж из скина Minecraft: модель, риг, сгибы, лицо.

    ch = build("1DEX1", "skins/10_1dex1.png", face="10_1dex1")
    ch.rig        # арматура (кости ниже)
    ch.mesh       # меш со всеми частями

Размеры как в игре (32 px роста, игрок в масштабе 15/16: 1 px = 5,86 см).
Персонаж смотрит в -Y, правая рука на -X, Z вверх, ноги в нуле.

Кости (все смотрят вверх, оси совпадают с миром: X — вправо-влево,
поворот вокруг X — наклон вперёд/назад):
    root → cog → hips → chest → head
    chest → arm_up.R/L → arm_lo.R/L → hand.R/L (крепление оружия)
    hips  → leg_up.R/L → leg_lo.R/L
    head  → eye.R/L (зрачок), lid.R/L (веко), brow.R/L (бровь), mouth (рот)

Сгибы (PRODUCTION.md, раздел 6): рука, нога и туловище — одна коробка на
слой, бока нарезаны полосками; в полосе ±BEND_HALF px вокруг стыка вершины
делят вес между верхней и нижней костью, арматура — двойные кватернионы.
Сустав гнётся дугой, как в Mine-imator: без щелей и клиньев.
"""

import os

import bpy
import numpy as np
from mathutils import Vector

from . import paths, tex

PX = 1.0 / 16.0 * 15.0 / 16.0   # метров в одном пикселе модели игрока

# ---------------------------------------------------------------------------
# Лица: где глаза, чем закрывать веки, светятся ли глаза.
# Координаты в пикселях лица 8x8: (x, y, ширина, высота), y сверху.
# ---------------------------------------------------------------------------

FACES = {
    "default":          dict(eyes=[(1, 4, 2, 1), (5, 4, 2, 1)], mouth=(3, 6, 2)),
    # рыцари Ордена (skins/knights): глаза по пикселям каждого скина;
    # закрытые шлемы (10, 11, 12) — без глаз: не моргают
    "knight_01":        dict(eyes=[(1, 4, 1, 2), (6, 4, 1, 2)], mouth=(3, 6, 2)),
    "knight_02":        dict(eyes=[(1, 4, 2, 2), (5, 4, 2, 2)], mouth=(3, 6, 2)),
    "knight_03":        dict(eyes=[(1, 3, 2, 2), (5, 3, 2, 2)], mouth=(3, 6, 2)),
    "knight_04":        dict(eyes=[(1, 3, 2, 1), (5, 3, 2, 1)], mouth=(3, 6, 2)),
    "knight_05":        dict(eyes=[(1, 4, 2, 2), (5, 4, 2, 2)], mouth=(3, 6, 2)),
    "knight_06":        dict(eyes=[(1, 5, 2, 2), (5, 5, 2, 2)], mouth=(3, 7, 2)),
    "knight_07":        dict(eyes=[(1, 4, 2, 2), (5, 4, 2, 2)], mouth=(3, 6, 2)),
    "knight_08":        dict(eyes=[(1, 4, 2, 1), (5, 4, 2, 1)], mouth=(3, 6, 2)),
    "knight_09":        dict(eyes=[(1, 3, 2, 1), (5, 3, 2, 1)], mouth=(3, 6, 2)),
    "knight_10":        dict(eyes=[]),
    "knight_11":        dict(eyes=[]),
    "knight_12":        dict(eyes=[]),
    "commander":        dict(eyes=[(1, 4, 2, 1), (5, 4, 2, 1)], mouth=(3, 6, 2)),
    "squire":           dict(eyes=[(1, 4, 2, 1), (5, 4, 2, 1)], mouth=(3, 6, 2)),
    "king":             dict(eyes=[(1, 3, 2, 1), (5, 3, 2, 1)], mouth=(3, 6, 2)),
    "01_herobrine":     dict(eyes=[(1, 4, 2, 1), (5, 4, 2, 1)], glow=(1.0, 1.0, 1.0),
                             move=False, brows="3f2a15", mouth=(3, 6, 2)),
    "02_agent":         dict(eyes=[(1, 4, 2, 1), (5, 4, 2, 1)], mouth=(3, 6, 2)),
    "05_ten":           dict(eyes=[(1, 4, 2, 1), (5, 4, 2, 1)], glow=(1.0, 1.0, 1.0),
                             move=False, lid="000000"),
    "06_prizrak":       dict(eyes=[(1, 5, 2, 1), (5, 5, 2, 1)], glow=(0.85, 0.9, 1.0),
                             move=False),
    "09_dvoinik":       dict(eyes=[(1, 4, 2, 1), (5, 4, 2, 1)], glow=(1.0, 0.25, 0.2),
                             move=False, lid="0a0503"),
    "10_1dex1":         dict(eyes=[(1, 5, 2, 1), (5, 5, 2, 1)], lid="ca9378",
                             mouth=(3, 6, 2)),
    "11_beliy":         dict(eyes=[(1, 4, 2, 2), (5, 4, 2, 2)], lid="e3cac7", move=False,
                             mouth=(3, 6, 2)),
    "12_ser_grey":      dict(eyes=[], glow_px=[(5, 4)], glow=(1.0, 0.1, 0.05)),
    "13_zarazhenniy":   dict(eyes=[(1, 4, 2, 1), (5, 4, 2, 1)], mouth=(2, 6, 2)),
    "14_ulybka":        dict(eyes=[(1, 2, 2, 2), (5, 2, 2, 2)], glow=(1.0, 1.0, 1.0),
                             move=False, lid="000000"),
    "15_hranitelnica":  dict(eyes=[(1, 4, 2, 2), (5, 4, 2, 2)], lid="e8dcda", move=False,
                             brows="c9b2ae", mouth=(3, 6, 2)),
    # Шеф: в скине лицо белое, глаз нет — их закрывают очки (ряды 5–6 второго слоя).
    # Рисуем глаза под оправой, а очки выносим на отдельную кость «glasses»,
    # чтобы они могли сползать на нос (s1_150).
    "04_shef":          dict(eyes=[(1, 5, 2, 1), (5, 5, 2, 1)], lid="f3f3f3",
                             paint=[(1, 5, "ffffff"), (2, 5, "1c1c1c"),
                                    (5, 5, "1c1c1c"), (6, 5, "ffffff")],
                             brows="2b2b2b", mouth=(3, 7, 2), glasses=(5, 7)),
}

# ---------------------------------------------------------------------------
# Сборка меша
# ---------------------------------------------------------------------------


class _Acc:
    """Копит вершины, грани, UV, материалы и группы вершин."""

    def __init__(self):
        self.v, self.f, self.uv, self.mi, self.grp = [], [], [], [], []
        self.mats = []

    def mat(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def quad(self, pts, uvs, m, groups, outward=None):
        """pts: BL BR TR TL. groups: кость на каждую вершину (или одна на все)."""
        if isinstance(groups, str):
            groups = [groups] * 4
        pts = [Vector(p) for p in pts]
        if outward is not None:
            n = (pts[1] - pts[0]).cross(pts[3] - pts[0])
            if n.length > 1e-12 and n.dot(Vector(outward)) < 0:
                pts = [pts[0], pts[3], pts[2], pts[1]]
                uvs = [uvs[0], uvs[3], uvs[2], uvs[1]]
                groups = [groups[0], groups[3], groups[2], groups[1]]
        i = len(self.v)
        self.v.extend(tuple(p) for p in pts)
        self.f.append((i, i + 1, i + 2, i + 3))
        self.uv.extend(uvs)
        self.grp.extend(groups)
        self.mi.append(self.mat(m))


def _uv(x, y, tw=64, th=64):
    return (x / tw, 1.0 - y / th)


def _face_uvs(rect, tw, th, flip_u=False):
    """rect = (x0, y0, x1, y1) в пикселях картинки; возвращает UV для BL BR TR TL."""
    x0, y0, x1, y1 = rect
    if flip_u:
        x0, x1 = x1, x0
    return [_uv(x0, y1, tw, th), _uv(x1, y1, tw, th), _uv(x1, y0, tw, th), _uv(x0, y0, tw, th)]


def _bend_weight(z, bend):
    """Вес вершины на высоте z (px) в полосе сгиба: кость, или {кость: вес}."""
    zs, up, lo, half = bend
    t = min(1.0, max(0.0, (zs + half - z) / (2.0 * half)))
    t = t * t * (3.0 - 2.0 * t)
    if t <= 1e-6:
        return up
    if t >= 1.0 - 1e-6:
        return lo
    return {up: 1.0 - t, lo: t}


def _box(acc, m, lo, hi, tex_uv, size, bone, *, inflate=0.0, rows=None, tw=64, th=64,
         mirror=False, faces=("front", "back", "right", "left", "top", "bottom"),
         seam=None, scale=None, cut=None, inset=(0.0, 0.0), bend=None):
    """Коробка Minecraft с развёрткой как в игре.

    lo, hi  — углы коробки в px (x, y, z) до раздувания;
    tex_uv  — (u, v) угол развёртки в скине; size — (w, h, d) в px;
    rows    — (r0, r1): какие ряды боковых граней брать;
    seam    — (низ, кость_низа) для шарнирных граней под этой половиной (старый сгиб,
              остался для мобов);
    cut     — "bottom"/"top": этот край — разрез, по высоте не раздувать;
    inset   — (по X, по Y[, по Z: низ и верх]) px: насколько грани этой части утоплены
              внутрь (INSET);
    bend    — (z сгиба px, кость верха, кость низа, полуширина полосы px): одна
              коробка, бока нарезаны полосками, вершины в полосе сгиба делят вес
              между костями (сгиб как в Mine-imator, без щелей и клиньев).
    """
    u, v = tex_uv
    w, h, d = size
    ix, iy = inflate - inset[0], inflate - inset[1]
    iz = inflate - (inset[2] if len(inset) > 2 else 0.0)
    x0, y0, z0 = lo[0] - ix, lo[1] - iy, lo[2] - iz
    x1, y1, z1 = hi[0] + ix, hi[1] + iy, hi[2] + iz
    if cut == "bottom":
        z0 = lo[2]
    elif cut == "top":
        z1 = hi[2]
    r0, r1 = rows if rows else (0, h)
    S = scale or PX
    P = lambda x, y, z: (x * S, y * S, z * S)  # noqa: E731
    side_v = (v + d + r0, v + d + r1)
    rects = {
        "top": (u + d, v, u + d + w, v + d),
        "bottom": (u + d + w, v, u + d + 2 * w, v + d),
        "right": (u, side_v[0], u + d, side_v[1]),
        "front": (u + d, side_v[0], u + d + w, side_v[1]),
        "left": (u + d + w, side_v[0], u + 2 * d + w, side_v[1]),
        "back": (u + 2 * d + w, side_v[0], u + 2 * d + 2 * w, side_v[1]),
    }
    if mirror:  # зеркальная развёртка (броня на левой руке и ноге)
        rects["right"], rects["left"] = rects["left"], rects["right"]
    corners = {
        "front": ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)),
        "back": ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)),
        "right": ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)),
        "left": ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)),
        "top": ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)),
        "bottom": ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)),
    }
    outward = {"front": (0, -1, 0), "back": (0, 1, 0), "right": (-1, 0, 0),
               "left": (1, 0, 0), "top": (0, 0, 1), "bottom": (0, 0, -1)}
    if bend is not None:
        # полоски по высоте: ровно через полосу сгиба, по BEND_STEPS на половину
        zs, _, _, half = bend
        lv = {z0, z1}
        for k in range(-BEND_STEPS, BEND_STEPS + 1):
            zk = zs + half * k / BEND_STEPS
            if z0 + 1e-6 < zk < z1 - 1e-6:
                lv.add(zk)
        lv = sorted(lv)
        wt = lambda z: _bend_weight(z, bend)  # noqa: E731

        def grow(z):
            # на внутренней стороне сгиба полоски боковины складываются в одной
            # плоскости и мерцают — нижние полоски чуть дальше наружу (BEND_GROW px)
            g = wt(z)
            t = 0.0 if isinstance(g, str) and g == bend[1] else \
                1.0 if isinstance(g, str) else g[bend[2]]
            return BEND_GROW * t

        offs = {"front": (0, -1), "back": (0, 1), "right": (-1, 0), "left": (1, 0)}
        for f in faces:
            if f in ("top", "bottom"):
                zz = z1 if f == "top" else z0
                g = grow(zz)
                pts = [P(c[0] + (g if c[0] == x1 else -g), c[1] + (g if c[1] == y1 else -g),
                         c[2]) for c in corners[f]]
                acc.quad(pts, _face_uvs(rects[f], tw, th, flip_u=mirror), m, wt(zz),
                         outward[f])
                continue
            rx0, ry0, rx1, ry1 = rects[f]
            ty = lambda z: ry0 + (z1 - z) / (z1 - z0) * (ry1 - ry0)  # noqa: E731
            ox, oy = offs[f]
            for za, zb in zip(lv[:-1], lv[1:]):
                c = corners[f]
                ga, gb = grow(za), grow(zb)
                pts = [P(c[0][0] + ox * ga, c[0][1] + oy * ga, za),
                       P(c[1][0] + ox * ga, c[1][1] + oy * ga, za),
                       P(c[2][0] + ox * gb, c[2][1] + oy * gb, zb),
                       P(c[3][0] + ox * gb, c[3][1] + oy * gb, zb)]
                uvs = _face_uvs((rx0, ty(zb), rx1, ty(za)), tw, th, flip_u=mirror)
                g0, g1 = wt(za), wt(zb)
                acc.quad(pts, uvs, m, [g0, g0, g1, g1], outward[f])
        return
    for f in faces:
        pts = [P(*c) for c in corners[f]]
        acc.quad(pts, _face_uvs(rects[f], tw, th, flip_u=mirror), m, bone, outward[f])
    if seam is not None:
        # шарнирные грани: верх — кость этой половины, низ — кость нижней половины
        low_bone = seam
        rr = v + d + r1          # первый ряд нижней половины
        band = (rr + 0.35, rr + 0.65)
        for f in ("front", "back", "right", "left"):
            bl, br = corners[f][0], corners[f][1]
            pts = [P(*bl), P(*br), P(*br), P(*bl)]
            rx0, _, rx1, _ = rects[f]
            if mirror:
                rx0, rx1 = rx1, rx0
            uvs = [_uv(rx0, band[1], tw, th), _uv(rx1, band[1], tw, th),
                   _uv(rx1, band[0], tw, th), _uv(rx0, band[0], tw, th)]
            acc.quad(pts, uvs, m, [low_bone, low_bone, bone, bone])


# части тела: (кость, lo, hi, uv базы, uv слоя, размер, раздувание слоя)
def _parts(slim, thin=False):
    aw = 3 if slim else 4
    if thin:
        # скелет: руки и ноги 2×12×2 (как в игре), по центру прежних костей
        return {
            "head": ("head", (-4, -4, 24), (4, 4, 32), (0, 0), (32, 0), (8, 8, 8), 0.5),
            "body": ("chest", (-4, -2, 12), (4, 2, 24), (16, 16), (16, 32), (8, 12, 4), 0.25),
            "arm.R": ("arm_up.R", (-7, -1, 12), (-5, 1, 24), (40, 16), (40, 32), (2, 12, 2), 0.25),
            "arm.L": ("arm_up.L", (5, -1, 12), (7, 1, 24), (32, 48), (48, 48), (2, 12, 2), 0.25),
            "leg.R": ("leg_up.R", (-3, -1, 0), (-1, 1, 12), (0, 16), (0, 32), (2, 12, 2), 0.25),
            "leg.L": ("leg_up.L", (1, -1, 0), (3, 1, 12), (16, 48), (0, 48), (2, 12, 2), 0.25),
        }
    return {
        "head": ("head", (-4, -4, 24), (4, 4, 32), (0, 0), (32, 0), (8, 8, 8), 0.5),
        "body": ("chest", (-4, -2, 12), (4, 2, 24), (16, 16), (16, 32), (8, 12, 4), 0.25),
        "arm.R": ("arm_up.R", (-4 - aw, -2, 12), (-4, 2, 24), (40, 16), (40, 32), (aw, 12, 4), 0.25),
        "arm.L": ("arm_up.L", (4, -2, 12), (4 + aw, 2, 24), (32, 48), (48, 48), (aw, 12, 4), 0.25),
        "leg.R": ("leg_up.R", (-4, -2, 0), (0, 2, 12), (0, 16), (0, 32), (4, 12, 4), 0.25),
        "leg.L": ("leg_up.L", (0, -2, 0), (4, 2, 12), (16, 48), (0, 48), (4, 12, 4), 0.25),
    }


BEND_HALF = 2.0   # px: полуширина полосы сгиба (локоть, колено, пояс)
BEND_STEPS = 4    # полосок на каждую половину полосы (дуга без изломов)
BEND_GROW = 0.04  # px: низ части на столько шире верха (складка без мерцания)

SPLIT = {  # сгиб: (ряд, кость верхней половины, кость нижней половины)
    "body": (6, "chest", "hips"),
    "arm.R": (6, "arm_up.R", "arm_lo.R"),
    "arm.L": (6, "arm_up.L", "arm_lo.L"),
    "leg.R": (6, "leg_up.R", "leg_lo.R"),
    "leg.L": (6, "leg_up.L", "leg_lo.L"),
}


# Утопленные грани (px, по X и по Y) верхней и нижней половины каждой части.
# Части, которые сгибаются друг относительно друга, при сгибе заходят друг на
# друга, а их грани, перпендикулярные оси сгиба, остаются в одной плоскости —
# мерцают (z-fighting): кивок головы — боковины головы и груди; наклон — грудь
# и живот; шаг — боковины ноги и живота; колено, локоть — половины ноги и руки;
# руки в стороны и ноги врозь — передние грани. Здесь у каждой такой пары грани
# разнесены на 1–2 мм (на глаз не видно), так что одна всегда впереди.
# Ноги стоят вплотную, и их раздутые слои (второй слой, ботинки, поножи)
# заходят друг на друга посередине: подошва и верх левой ноги утоплены на 1 мм,
# перед и зад левой — на 0,02 px (≈1,2 мм) глубже правой (было 0,01 px = 0,6 мм:
# check_textures видел NEAR — полоса посередине могла мерцать издалека).
INSET = {
    "head": ((0.0, 0.0), (0.0, 0.0)),
    "body": ((0.02, 0.0), (0.04, 0.0)),        # грудь, живот
    # верх и низ рук утоплены на 0,02 px: рука, опущенная ровно (0°), иначе
    # ложится раздутым слоем верхом в плоскость верха груди, низом — низа живота
    "arm.R": ((0.0, 0.03, 0.02), (0.02, 0.03, 0.02)),
    "arm.L": ((0.0, 0.03, 0.02), (0.02, 0.03, 0.02)),
    "leg.R": ((0.0, 0.02), (0.02, 0.02)),
    "leg.L": ((0.0, 0.04, 0.02), (0.02, 0.04, 0.02)),
}


def _add_part(acc, m, part, lo, hi, tex_uv, size, inflate, *, tw=64, th=64, mirror=False):
    name = part[0]
    w, h, d = size
    ins_up, ins_lo = INSET.get(part[1], ((0.0, 0.0), (0.0, 0.0)))
    if name in SPLIT or part[1] in SPLIT:
        key = part[1]
        split, up_bone, lo_bone = SPLIT[key]
        zs = hi[2] - split
        # одна коробка; сгиб — полоса ±BEND_HALF px вокруг стыка. Утопленность —
        # наибольшая из двух половин (половины больше не накладываются друг на друга)
        n = max(len(ins_up), len(ins_lo))
        pad = lambda t: tuple(t) + (0.0,) * (n - len(t))  # noqa: E731
        ins = tuple(max(a, b) for a, b in zip(pad(ins_up), pad(ins_lo)))
        _box(acc, m, lo, hi, tex_uv, size, up_bone, inflate=inflate, tw=tw, th=th,
             mirror=mirror, inset=ins, bend=(zs, up_bone, lo_bone, BEND_HALF))
    else:
        _box(acc, m, lo, hi, tex_uv, size, part[0], inflate=inflate, tw=tw, th=th,
             mirror=mirror)


# ---------------------------------------------------------------------------
# Скин и лицо
# ---------------------------------------------------------------------------

def _hex(c):
    return tuple(int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _face_px(arr, x, y):
    """Пиксель лица (x, y сверху) из numpy скина (строка 0 снизу)."""
    return arr[64 - 1 - (8 + y), 8 + x]


def _prepare_skin(skin_path, name, face):
    """Скин для меша (+ сведения о зрачках) и отдельная картинка очков (или None)."""
    img = tex.image(skin_path)
    face = face or {}
    paint, glasses = face.get("paint"), face.get("glasses")
    moving = face.get("eyes") and face.get("move", True)
    arr = tex.pixels(img).copy()
    # второй слой головы поверх глаз закрывал бы веки (моргание «не видно»):
    # такие пиксели убираем — под ними в первом слое те же глаза
    hat_eye = [(8 + ey + r, 40 + ex + k) for (ex, ey, ew, eh) in face.get("eyes", [])
               for k in range(ew) for r in range(eh)
               if not glasses and arr[64 - 1 - (8 + ey + r), 40 + ex + k, 3] > 0]
    if not (paint or glasses or moving or hat_eye):
        return img, {}, None
    for (yy, xx) in hat_eye:
        arr[64 - 1 - yy, xx, 3] = 0.0
    for (x, y, c) in paint or ():                      # дорисовать пиксели лица
        arr[64 - 1 - (8 + y), 8 + x, :3] = _hex(c)
        arr[64 - 1 - (8 + y), 8 + x, 3] = 1.0
    g_img = None
    if glasses:                                        # вырезать очки из второго слоя головы
        r0, r1 = glasses
        g = np.zeros_like(arr)
        for yy in range(8 + r0, 8 + r1):
            row = 64 - 1 - yy
            g[row, 32:64] = arr[row, 32:64]
            arr[row, 32:64, 3] = 0.0
        g_img = tex.new_image(f"{name}_glasses", g)
    info = {}
    if not moving:
        return tex.new_image(f"{name}_skin", arr), info, g_img
    for i, (ex, ey, ew, eh) in enumerate(face["eyes"]):
        cols = [_face_px(arr, ex + k, ey) for k in range(ew)]
        lum = [c[:3].sum() for c in cols]
        p = int(np.argmin(lum))
        sclera = cols[int(np.argmax(lum))][:3].copy()
        pupil = cols[p][:3].copy()
        if max(lum) - min(lum) < 0.6 or len(cols) < 2:
            # глаз без белка (оба пикселя тёмные) — двигать нечего, скин не трогаем
            continue
        info[i] = dict(col=p, sclera=sclera, pupil=pupil, w=ew)
        for k in range(ew):
            for r in range(eh):
                yy = 64 - 1 - (8 + ey + r)
                arr[yy, 8 + ex + k, :3] = sclera
    return tex.new_image(f"{name}_skin", arr), info, g_img


def _face_rig(acc, face, info, skin_arr, name):
    """Зрачки, веки, брови, рот, свечение глаз — тонкие пластинки перед лицом."""
    if not face:
        return
    fz = -4.0  # плоскость лица (px, по Y)
    top = 32   # верх головы (px, по Z)

    def rect(x, y, w, h, off, m, bone):
        # x, y — пиксели лица; x=0 слева на картинке = правая сторона персонажа (-X)
        X0, X1 = -4 + x, -4 + x + w
        Z1, Z0 = top - y, top - y - h
        Y = fz - off
        pts = [(X0 * PX, Y * PX, Z0 * PX), (X1 * PX, Y * PX, Z0 * PX),
               (X1 * PX, Y * PX, Z1 * PX), (X0 * PX, Y * PX, Z1 * PX)]
        acc.quad(pts, [(0, 0), (1, 0), (1, 1), (0, 1)], m, bone, (0, -1, 0))

    sides = ["R", "L"]
    glow = face.get("glow")
    for i, (ex, ey, ew, eh) in enumerate(face.get("eyes", [])):
        side = sides[i] if i < 2 else "R"
        if glow:
            mg = tex.flat(f"{name}_glow", glow, emission=9.0)
            rect(ex, ey, ew, eh, 0.02, mg, "head")
        if i in info:
            pc = tuple(float(c) for c in info[i]["pupil"])
            mp = tex.flat(f"{name}_pupil{i}", pc)
            rect(ex + info[i]["col"], ey, 1, eh, 0.03, mp, f"eye.{side}")
        lid_col = _hex(face["lid"]) if face.get("lid") else tuple(
            float(c) for c in _face_px(skin_arr, ex, max(ey - 1, 0))[:3])
        ml = tex.flat(f"{name}_lid", lid_col)
        rect(ex - 0.02, ey - 0.02, ew + 0.04, eh + 0.04, 0.06, ml, f"lid.{side}")
        if face.get("brows"):
            mb = tex.flat(f"{name}_brow", _hex(face["brows"]))
            rect(ex, ey - 1, ew, 1, 0.08, mb, f"brow.{side}")
    for (gx, gy) in face.get("glow_px", []):
        mg = tex.flat(f"{name}_glow", glow or (1, 0.1, 0.05), emission=9.0)
        rect(gx, gy, 1, 1, 0.02, mg, "head")
    if face.get("mouth"):
        mx, my, mw = face["mouth"]
        mm = tex.flat(f"{name}_mouth", (0.12, 0.03, 0.03))
        rect(mx, my, mw, 1.5, 0.04, mm, "mouth")


# ---------------------------------------------------------------------------
# Кости
# ---------------------------------------------------------------------------

def _bones(slim, face):
    ax = 5.5 if slim else 6.0
    sz = 21.5 if slim else 22.0
    b = {  # имя: (голова в px, родитель, длина px, деформирует)
        "root": ((0, 0, 0), None, 4, False),
        "cog": ((0, 0, 15), "root", 3, False),
        "hips": ((0, 0, 12), "cog", 6, True),
        "chest": ((0, 0, 18), "hips", 6, True),
        "head": ((0, 0, 24), "chest", 8, True),
        "arm_up.R": ((-5, 0, sz), "chest", 2, True),
        "arm_lo.R": ((-ax, 0, 18), "arm_up.R", 2, True),
        "hand.R": ((-ax, 0, 13), "arm_lo.R", 1, False),
        "arm_up.L": ((5, 0, sz), "chest", 2, True),
        "arm_lo.L": ((ax, 0, 18), "arm_up.L", 2, True),
        "hand.L": ((ax, 0, 13), "arm_lo.L", 1, False),
        "leg_up.R": ((-1.9, 0, 12), "hips", 2, True),
        "leg_lo.R": ((-2, 0, 6), "leg_up.R", 2, True),
        "leg_up.L": ((1.9, 0, 12), "hips", 2, True),
        "leg_lo.L": ((2, 0, 6), "leg_up.L", 2, True),
        "mouth": ((0, -4, 26), "head", 0.5, True),
    }
    eyes = (face or {}).get("eyes", [])
    for i, (ex, ey, ew, eh) in enumerate(eyes[:2]):
        s = "RL"[i]
        cx = -4 + ex + ew / 2
        b[f"eye.{s}"] = ((cx, -4, 32 - ey - eh / 2), "head", 0.5, True)
        b[f"lid.{s}"] = ((cx, -4, 32 - ey + 0.02), "head", 0.5, True)
        b[f"brow.{s}"] = ((cx, -4, 32 - ey + 0.5), "head", 0.5, True)
    if face and face.get("mouth"):
        mx, my, mw = face["mouth"]
        b["mouth"] = ((-4 + mx + mw / 2, -4, 32 - my), "head", 0.5, True)
    if face and face.get("glasses"):
        # кость очков: Y позы — вверх/вниз по лицу (в px*PX), Z позы — от лица (-Y мира)
        b["glasses"] = ((0, 0, 32 - face["glasses"][0]), "head", 1, True)
    return b


class Character:
    def __init__(self, name, rig, mesh, slim, face):
        self.name, self.rig, self.mesh, self.slim, self.face = name, rig, mesh, slim, face

    @property
    def pose(self):
        return self.rig.pose.bones

    def socket(self, side="R"):
        return self.pose[f"hand.{side}"]


def _armor_layers(armor):
    """armor = {"helmet": "iron", "chest": "netherite", "legs": "iron", "boots": "iron"}"""
    out = []
    for slot, mat in (armor or {}).items():
        sub = "humanoid_leggings" if slot == "legs" else "humanoid"
        out.append((slot, os.path.join(paths.ARMOR, sub, f"{mat}.png")))
    return out


def build(name, skin, *, face=None, slim=None, armor=None, collection=None,
          location=(0, 0, 0), facing=0.0, thin=False):
    """Собирает персонажа. skin — путь к PNG (64x64). face — ключ FACES или dict."""
    if not os.path.isabs(skin):
        skin = os.path.join(paths.FILM, skin)
    coll = collection or bpy.context.scene.collection
    if isinstance(face, str):
        face = FACES.get(face, FACES["default"])
    elif face is None:
        face = FACES.get(os.path.basename(skin)[:-4], FACES["default"])

    src = tex.image(skin)
    src_arr = tex.pixels(src)
    if slim is None:
        a = src_arr[64 - 1 - 20]
        slim = a[54, 3] < 0.5 and a[55, 3] < 0.5
    skin_img, eye_info, glasses_img = _prepare_skin(skin, name, face)
    m_skin = tex.material(f"{name}_skin", skin_img, alpha="CLIP", roughness=0.85,
                          specular=0.2)

    acc = _Acc()
    for key, (bone, lo, hi, uv_base, uv_over, size, inf) in _parts(slim, thin).items():
        part = (bone, key)
        _add_part(acc, m_skin, part, lo, hi, uv_base, size, 0.0)
        _add_part(acc, m_skin, part, lo, hi, uv_over, size, inf)

    # броня: те же коробки, развёртка старого формата 64x32
    for slot, path in _armor_layers(armor):
        m_arm = tex.material(f"armor_{os.path.basename(os.path.dirname(path))}_"
                             f"{os.path.basename(path)[:-4]}", tex.image(path),
                             alpha="CLIP", roughness=0.45, specular=0.6)
        P = _parts(False)
        if slot == "helmet":
            _box(acc, m_arm, P["head"][1], P["head"][2], (0, 0), (8, 8, 8), "head",
                 inflate=1.0, tw=64, th=32)
        if slot == "chest":
            _add_part(acc, m_arm, ("chest", "body"), P["body"][1], P["body"][2], (16, 16),
                      (8, 12, 4), 1.0, tw=64, th=32)
            for k, mir in (("arm.R", False), ("arm.L", True)):
                lo, hi = P[k][1], P[k][2]
                _add_part(acc, m_arm, (P[k][0], k), lo, hi, (40, 16), (4, 12, 4), 1.0,
                          tw=64, th=32, mirror=mir)
        if slot == "legs":
            _add_part(acc, m_arm, ("chest", "body"), P["body"][1], P["body"][2], (16, 16),
                      (8, 12, 4), 0.5, tw=64, th=32)
            for k, mir in (("leg.R", False), ("leg.L", True)):
                _add_part(acc, m_arm, (P[k][0], k), P[k][1], P[k][2], (0, 16), (4, 12, 4),
                          0.5, tw=64, th=32, mirror=mir)
        if slot == "boots":
            for k, mir in (("leg.R", False), ("leg.L", True)):
                _add_part(acc, m_arm, (P[k][0], k), P[k][1], P[k][2], (0, 16), (4, 12, 4),
                          1.0, tw=64, th=32, mirror=mir)

    _face_rig(acc, face, eye_info, src_arr, name)
    if glasses_img is not None:
        # очки — тот же второй слой головы (раздут на 0,5 px, ряд = 1,125 px),
        # только их ряды, чуть впереди слоя, на своей кости
        r0, r1 = face["glasses"]
        m_gl = tex.material(f"{name}_glasses", glasses_img, alpha="CLIP", roughness=0.25,
                            specular=0.7)
        k = 9.0 / 8.0
        e = 4.56
        _box(acc, m_gl, (-e, -e, 32.5 - k * r1), (e, e, 32.5 - k * r0), (32, 0), (8, 8, 8),
             "glasses", rows=(r0, r1), faces=("front", "right", "left", "back"))

    # --- меш ---
    me = bpy.data.meshes.new(f"{name}_mesh")
    me.from_pydata(acc.v, [], acc.f)
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", [c for p in acc.uv for c in p])
    for m in acc.mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", acc.mi)
    me.update()
    ob = bpy.data.objects.new(f"{name}", me)
    coll.objects.link(ob)

    # --- арматура ---
    bones = _bones(slim, face)
    arm = bpy.data.armatures.new(f"{name}_rig")
    rig = bpy.data.objects.new(f"{name}_RIG", arm)
    coll.objects.link(rig)
    rig.show_in_front = True
    vl = bpy.context.view_layer
    vl.objects.active = rig
    prev_mode = rig.mode
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones
    for bn, (head, parent, length, deform) in bones.items():
        b = eb.new(bn)
        b.head = Vector(head) * PX
        b.tail = (Vector(head) + Vector((0, 0, length))) * PX
        b.roll = 0.0
        b.use_deform = deform
    for bn, (head, parent, length, deform) in bones.items():
        if parent:
            eb[bn].parent = eb[parent]
            eb[bn].use_connect = False
    bpy.ops.object.mode_set(mode=prev_mode if prev_mode != "EDIT" else "OBJECT")

    # группы вершин
    groups = {}
    for i, g in enumerate(acc.grp):
        for bn, wv in (g.items() if isinstance(g, dict) else ((g, 1.0),)):
            groups.setdefault(bn, {}).setdefault(round(wv, 6), []).append(i)
    for g, by_w in groups.items():
        vg = ob.vertex_groups.new(name=g)
        for wv, idx in by_w.items():
            vg.add(idx, wv, "REPLACE")
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = rig
    # сгиб: двойные кватернионы — полоса сгиба поворачивается дугой вокруг сустава,
    # а не сплющивается (у вершин с одной костью разницы нет)
    mod.use_deform_preserve_volume = True
    ob.parent = rig
    for p in me.polygons:
        p.use_smooth = False

    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"
    # предплечье: сначала поворот вокруг своей оси (Y — кисть с оружием
    # поворачивается вместе с ним), потом сгиб локтя (X). Пока Y и Z нули,
    # это то же самое, что XYZ, — все позы без поворота предплечья не меняются
    for s in ("R", "L"):
        rig.pose.bones[f"arm_lo.{s}"].rotation_mode = "YXZ"
    for s in ("R", "L"):
        for nm in (f"lid.{s}",):
            if nm in rig.pose.bones:
                rig.pose.bones[nm].scale = (1, 0.001, 1)  # веки открыты
    if "mouth" in rig.pose.bones:
        rig.pose.bones["mouth"].scale = (1, 0.001, 1)    # рот закрыт

    rig.location = location
    rig.rotation_euler = (0, 0, facing)
    ch = Character(name, rig, ob, slim, face)
    ch.eye_info = eye_info
    ch.armor = dict(armor or {})
    # металл брони — для звуков (шорох при смехе, повороте)
    rig["armor_metal"] = (armor or {}).get("chest") or (armor or {}).get("helmet") or ""
    return ch


def tongue(ch, collection=None):
    """Язык (показать язык): розовый брусок под ртом, на кости головы.
    Создавать сразу после build() — персонаж ещё в позе покоя. Спрятан;
    показывать show_tongue(ob, f0, f1)."""
    from . import items
    face = ch.face or {}
    mx, my, mw = face.get("mouth") or (3, 6, 2)
    cx = (-4 + mx + mw / 2) * PX
    cz = (32 - my - 0.4) * PX
    w, h, d = 1.6 * PX / 2, 0.9 * PX / 2, 1.6 * PX / 2
    vs = [(x, y, z) for x in (-w, w) for y in (-d, d) for z in (-h, h)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(f"{ch.name}_tongue")
    me.from_pydata(vs, [], fs)
    me.materials.append(tex.flat("tongue", (0.86, 0.36, 0.42), roughness=0.5))
    ob = bpy.data.objects.new(f"{ch.name}_tongue", me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    # передняя грань лица (со вторым слоем) — на -4,5 px; язык торчит на ~1,2 px
    items.attach(ob, ch.rig, "head", (cx, -5.0 * PX, cz))
    ob.hide_render = True
    ob.keyframe_insert("hide_render", frame=0)
    return ob


def show_tongue(ob, f0, f1):
    for f, hide in ((f0, False), (f1, True)):
        ob.hide_render = hide
        ob.keyframe_insert("hide_render", frame=f)


# ------------------------------------------------------------------ раны по ходу боя
# области развёртки скина 64×64 (x0, y0, x1, y1), y — сверху, как в редакторе
_LEGS = [(0, 16, 16, 32), (16, 48, 32, 64)]
_BODY = [(16, 16, 40, 32)]
_ARMS = [(40, 16, 56, 32), (32, 48, 48, 64)]
_BODY_FRONT = (20, 20, 28, 32)
_ARM_R_FRONT = (44, 20, 48, 32)
_FACE = (8, 8, 16, 16)


def _damage_arr(base, level, seed):
    """Скин с ранами уровня level (1 — грязь, 2 — + царапины и кровь,
    3 — + порванное худи, синяк). Прозрачность не меняется."""
    import random
    rnd = random.Random(seed + 101 * level)
    arr = base.copy()
    H = arr.shape[0]

    def px(x, y):
        return arr[H - 1 - y, x]

    def opaque(x, y):
        return px(x, y)[3] > 0.5

    def paint(x, y, rgb, k=1.0):
        p = px(x, y)
        if p[3] > 0.5:
            p[:3] = p[:3] * (1 - k) + np.array(rgb) * k

    mud = (0.27, 0.21, 0.14)
    blood = (0.42, 0.03, 0.03)
    dark_blood = (0.25, 0.02, 0.02)
    dirt_frac = {1: 0.10, 2: 0.17, 3: 0.24}[level]
    for (x0, y0, x1, y1) in _LEGS + _BODY + _ARMS:
        for y in range(y0, y1):
            # грязь гуще книзу (брызги с травы)
            w = 0.5 + (y - y0) / max(1, y1 - y0)
            for x in range(x0, x1):
                if rnd.random() < dirt_frac * w:
                    paint(x, y, mud, rnd.uniform(0.35, 0.75))
    if level >= 2:
        fx0, fy0 = _FACE[:2]
        for (x, y) in ((1, 5), (2, 6), (6, 2), (7, 3)):           # царапины на щеке и лбу
            paint(fx0 + x, fy0 + y, blood, 0.85)
        for _ in range(4 if level == 2 else 9):                     # потёки крови
            x = rnd.randrange(_BODY_FRONT[0], _BODY_FRONT[2])
            y = rnd.randrange(_BODY_FRONT[1], _BODY_FRONT[3] - 3)
            for k in range(rnd.randint(2, 4)):
                paint(x, y + k, blood if k < 2 else dark_blood, 0.8)
        for _ in range(2 if level == 2 else 5):
            x = rnd.randrange(_ARM_R_FRONT[0], _ARM_R_FRONT[2])
            y = rnd.randrange(_ARM_R_FRONT[1], _ARM_R_FRONT[3] - 2)
            paint(x, y, blood, 0.8)
            paint(x, y + 1, dark_blood, 0.7)
    if level >= 3:
        fx0, fy0 = _FACE[:2]
        for (x, y) in ((5, 3), (6, 3), (5, 4)):                     # синяк у глаза
            paint(fx0 + x, fy0 + y, (0.30, 0.16, 0.30), 0.45)
        for (x, y) in ((3, 7), (4, 7)):                             # кровь у рта
            paint(fx0 + x, fy0 + y, blood, 0.8)
        skin = np.array((0.87, 0.67, 0.54))                         # тон кожи
        x0, y0, x1, y1 = _BODY[0]
        for _ in range(7):                                          # дыры в худи
            cx, cy = rnd.randrange(x0 + 1, x1 - 1), rnd.randrange(y0 + 1, y1 - 1)
            for dx in (-1, 0, 1):
                for dy in (-1, 0):
                    if rnd.random() < 0.7 and opaque(cx + dx, cy + dy):
                        paint(cx + dx, cy + dy, skin, 1.0)
            paint(cx, cy + 1, dark_blood, 0.7)
    return arr


def damage(name, keys, *, seed=0):
    """Раны на скине персонажа name по ходу боя: keys = [(кадр, уровень 0–3), ...].
    Каждый уровень — своя картинка (из исходного скина); переключение мгновенное."""
    m = bpy.data.materials.get(f"{name}_skin")
    if m is None:
        return
    nt = m.node_tree
    base = next(n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image is not None)
    arr0 = tex.pixels(base.image).copy()
    vec = base.inputs["Vector"].links[0].from_socket if base.inputs["Vector"].is_linked else None
    targets = [l.to_socket for l in base.outputs["Color"].links]
    lvl = nt.nodes.new("ShaderNodeValue")
    lvl.name = "DamageLevel"
    col = base.outputs["Color"]
    for L in (1, 2, 3):
        img = tex.new_image(f"{name}_skin_dmg{L}", _damage_arr(arr0, L, seed))
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img
        t.interpolation = "Closest"
        t.extension = base.extension
        if vec is not None:
            nt.links.new(vec, t.inputs["Vector"])
        ge = nt.nodes.new("ShaderNodeMath")
        ge.operation = "GREATER_THAN"
        nt.links.new(lvl.outputs[0], ge.inputs[0])
        ge.inputs[1].default_value = L - 0.5
        mix = nt.nodes.new("ShaderNodeMixRGB")
        nt.links.new(ge.outputs[0], mix.inputs[0])
        nt.links.new(col, mix.inputs[1])
        nt.links.new(t.outputs["Color"], mix.inputs[2])
        col = mix.outputs[0]
    for s in targets:
        nt.links.new(col, s)
    sock = lvl.outputs[0]
    for f, L in sorted(keys):
        sock.default_value = float(L)
        sock.keyframe_insert("default_value", frame=f)
    for fc in tex.fcurves(nt):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
