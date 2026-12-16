"""Вагонетка как в игре и езда по рельсам.

    tr = minecart.Track([(x, y, z), ...], radius=4.0)   # осевая линия пути
    cart = minecart.build("Cart1")
    s_of = minecart.ride(cart, tr, f0, f1, s0=0.0, speeds=[(f0, 0), (f0 + 30, 8)])
    minecart.ride(cart2, tr, f0, f1, s_of=lambda f: s_of(f) - minecart.GAP)
    minecart.seat(anim, cart, frame)                    # седок едет в вагонетке

Модель — ванильная minecart (10_mobs/minecart/minecart.png, 64×32): днище
20×16×2 px и четыре борта 16×8×2 px; 1 px = 1/16 м. Вагонетка смотрит
вдоль своей оси +Y, начало координат — середина днища на уровне рельса.
"""

import bisect
import math
import random

import bpy
from mathutils import Vector

from . import blocks, paths, tex

S = 1 / 16
TW, TH = 64, 32
FLOOR_Z = 3 * S           # верх днища (здесь стоят ноги седока)
WALL_TOP = 11 * S         # верх бортов
LENGTH = 20 * S
GAP = LENGTH + 0.12       # между сцепленными вагонетками (по пути)


def _material():
    m = bpy.data.materials.get("mc_minecart")
    if m:
        return m
    img = tex.image(paths.asset("10_mobs", "minecart", "minecart.png"))
    return tex.material("mc_minecart", img)


def _box(mesh, a, b, uvs, m):
    """Коробка в px вагонетки; uvs: грань -> (u0, v0, u1, v1[, поворот]) в px
    текстуры 64×32 (v сверху вниз)."""
    for f, (_, corners, _) in blocks.FACES.items():
        if f not in uvs:
            continue
        r = uvs[f]
        u0, v0, u1, v1 = r[:4]
        rot = r[4] if len(r) > 4 else 0
        pts = [((a[0] + c[0] * (b[0] - a[0])) * S, (a[1] + c[1] * (b[1] - a[1])) * S,
                (a[2] + c[2] * (b[2] - a[2])) * S) for c in corners]
        uv = [(u0 / TW, 1 - v1 / TH), (u1 / TW, 1 - v1 / TH),
              (u1 / TW, 1 - v0 / TH), (u0 / TW, 1 - v0 / TH)]
        for _ in range(rot % 4):
            uv = uv[1:] + uv[:1]
        mesh.quad(pts, uv, m)


def build(name="Minecart", collection=None):
    """Пустая вагонетка (объект-меш). Ось +Y — вперёд."""
    m = _material()
    mesh = blocks._Mesh()
    # днище: сверху (2,12)-(22,28), снизу (24,12)-(44,28); 20 вдоль Y, 16 вдоль X
    _box(mesh, (-8, -10, 1), (8, 10, 3), {
        "+z": (2, 12, 22, 28, 1), "-z": (24, 12, 44, 28, 1),
        "+x": (2, 10, 22, 12), "-x": (2, 10, 22, 12),
        "+y": (0, 12, 2, 28, 1), "-y": (22, 12, 24, 28, 1)}, m)
    wall_out = (2, 2, 18, 10)
    wall_in = (20, 2, 36, 10)
    top = (2, 0, 18, 2)
    edge = (0, 2, 2, 10)
    # борта вдоль длины (лево/право): x ±(6..8), y -8..8
    for sx in (-1, 1):
        a = (6 * sx if sx > 0 else -8, -8, 3)
        b = (8 if sx > 0 else -6, 8, 11)
        out_f, in_f = ("+x", "-x") if sx > 0 else ("-x", "+x")
        _box(mesh, a, b, {out_f: wall_out, in_f: wall_in, "+z": (2, 0, 18, 2, 1),
                          "+y": edge, "-y": edge}, m)
    # торцы: y ±(8..10), x -8..8
    for sy in (-1, 1):
        a = (-8, 8 if sy > 0 else -10, 3)
        b = (8, 10 if sy > 0 else -8, 11)
        out_f, in_f = ("+y", "-y") if sy > 0 else ("-y", "+y")
        _box(mesh, a, b, {out_f: wall_out, in_f: wall_in, "+z": top,
                          "+x": edge, "-x": edge}, m)
    ob = mesh.build(name, collection)
    ob.rotation_mode = "XYZ"
    return ob


# ------------------------------------------------------------------ путь
class Track:
    """Осевая линия пути по точкам (середины клеток рельсов, z — уровень
    рельса). Углы скругляются дугами радиуса radius (или меньше, если отрезки
    коротки). pos(s), tangent(s) по длине пути s (м)."""

    def __init__(self, pts, radius=3.0, step=0.05):
        pts = [Vector(p) for p in pts]
        dense = [pts[0]]
        for i in range(1, len(pts) - 1):
            p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
            d0, d1 = (p1 - p0), (p2 - p1)
            l0, l1 = d0.length, d1.length
            if l0 < 1e-6 or l1 < 1e-6:
                continue
            d0n, d1n = d0 / l0, d1 / l1
            cosang = max(-1.0, min(1.0, d0n.dot(d1n)))
            ang = math.acos(cosang)
            if ang < 1e-3:
                dense.append(p1)
                continue
            t = min(radius * math.tan(ang / 2), l0 / 2, l1 / 2)
            a, b = p1 - d0n * t, p1 + d1n * t
            dense.append(a)
            n = max(2, int(ang / 0.05))
            for k in range(1, n):
                u = k / n
                # квадратичная Безье a → p1 → b (близко к дуге, гладко)
                q = (1 - u) ** 2 * a + 2 * (1 - u) * u * p1 + u * u * b
                dense.append(q)
            dense.append(b)
        dense.append(pts[-1])
        # равномерно по длине
        out = [dense[0]]
        acc = [0.0]
        for p in dense[1:]:
            d = (p - out[-1]).length
            if d < 1e-6:
                continue
            out.append(p)
            acc.append(acc[-1] + d)
        self.pts, self.acc = out, acc
        self.length = acc[-1]

    def pos(self, s):
        s = max(0.0, min(self.length, s))
        i = max(1, bisect.bisect_left(self.acc, s))
        i = min(i, len(self.acc) - 1)
        s0, s1 = self.acc[i - 1], self.acc[i]
        t = 0.0 if s1 == s0 else (s - s0) / (s1 - s0)
        return self.pts[i - 1].lerp(self.pts[i], t)

    def tangent(self, s, h=0.25):
        a, b = self.pos(s - h), self.pos(s + h)
        d = b - a
        return d.normalized() if d.length > 1e-6 else Vector((0, 1, 0))

    def nearest(self, p):
        """Ближайшее s к точке p (по плотной линии)."""
        p = Vector(p)
        best, bs = 1e18, 0.0
        for q, s in zip(self.pts, self.acc):
            d = (q - p).length_squared
            if d < best:
                best, bs = d, s
        return bs


def integrate(speeds, f0, f1, s0=0.0, fps=24):
    """speeds = [(кадр, м/с), ...] (линейно между ключами) → функция s(f)."""
    speeds = sorted(speeds)

    def v(f):
        if f <= speeds[0][0]:
            return speeds[0][1]
        for (fa, va), (fb, vb) in zip(speeds, speeds[1:]):
            if fa <= f <= fb:
                return va + (vb - va) * (f - fa) / max(fb - fa, 1e-6)
        return speeds[-1][1]
    table = {f0: s0}
    s = s0
    for f in range(f0, f1 + 1):
        table[f] = s
        s += (v(f) + v(f + 1)) / 2 / fps

    def s_of(f):
        fi = int(math.floor(f))
        a = table.get(fi, table[f0] if fi < f0 else table[f1])
        b = table.get(fi + 1, a)
        return a + (b - a) * (f - fi)
    s_of.v = v
    return s_of


def ride(cart, track, f0, f1, *, s0=0.0, speeds=None, s_of=None, bounce=0.012,
         rock=1.2, seed=0, fps=24):
    """Ключи вагонетки на каждом кадре: по пути, носом по касательной,
    с наклоном на подъёмах и лёгкой тряской на стыках. Возвращает s_of."""
    if s_of is None:
        s_of = integrate(speeds or [(f0, 0.0)], f0, f1, s0, fps)
    rng = random.Random(seed)
    ph = [rng.uniform(0, 6.28) for _ in range(3)]
    prev_yaw = None
    for f in range(f0, f1 + 1):
        s = s_of(f)
        p = track.pos(s)
        t = track.tangent(s)
        yaw = math.atan2(-t.x, t.y)
        if prev_yaw is not None:      # без скачка через ±180°
            yaw = prev_yaw + ((yaw - prev_yaw + math.pi) % (2 * math.pi) - math.pi)
        prev_yaw = yaw
        horiz = math.hypot(t.x, t.y)
        pitch = math.atan2(t.z, horiz)
        v = (s_of(f + 1) - s_of(f)) * fps
        k = min(1.0, abs(v) / 6.0)          # тряска растёт со скоростью
        dz = bounce * k * (math.sin(f * 1.9 + ph[0]) * 0.6 + math.sin(f * 4.3 + ph[1]) * 0.4)
        roll = math.radians(rock) * k * math.sin(f * 0.9 + ph[2])
        cart.location = (p.x, p.y, p.z + dz)
        cart.rotation_euler = (pitch, roll, yaw)
        cart.keyframe_insert("location", frame=f)
        cart.keyframe_insert("rotation_euler", frame=f)
    for fc in tex.fcurves(cart):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    return s_of


def seat(a, cart):
    """Седок a (anim.Anim) едет в вагонетке: риг — ребёнок вагонетки;
    дальше a.place(…) — в осях вагонетки (ноги на днище — z = FLOOR_Z)."""
    rig = a.rig
    rig.parent = cart
    rig.matrix_parent_inverse.identity()


def sparks_points(track, s_of, f0, f1):
    """Где искрят колёса (для частиц): точки пути под вагонеткой."""
    return [(f, tuple(track.pos(s_of(f)))) for f in range(f0, f1 + 1)]
