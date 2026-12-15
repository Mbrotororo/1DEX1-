"""Мобы из коробок, как в игре: курица (дальше — лошадь, дракон).

Модели переписаны из моделей Minecraft (Java): у каждой части коробка,
точка вращения (pivot) и развёртка текстуры. Координаты игры (y вниз,
перед — −z) переводятся в наши: X = x, Y = z, Z = 24 − y. Пиксель моба =
1/16 блока.

    from mcfilm import mobs
    hen = mobs.chicken("Hen1", location=(3, 2, 92), facing=30)
    mobs.walk(hen, 10, [(3, 2, 92), (8, 4, 92)], speed=1.2)
"""

import math
import os

import bpy
from mathutils import Matrix, Vector

from . import anim, paths, sfx, tex
from .character import _Acc, _box

MPX = 1.0 / 16.0

# часть: (кость, pivot игры (x, y, z), начало коробки от pivot, размер (w, h, d),
#         uv, поворот части в градусах (x, y, z), зеркальная развёртка)
CHICKEN = [
    ("head", (0, 15, -4), (-2, -6, -2), (4, 6, 3), (0, 0), (0, 0, 0), False),
    ("head", (0, 15, -4), (-2, -4, -4), (4, 2, 2), (14, 0), (0, 0, 0), False),   # клюв
    ("head", (0, 15, -4), (-1, -1.99, -3), (2, 2, 2), (14, 4), (0, 0, 0), False),  # бородка ниже головы на 0,01 px: дно не в одной плоскости
    ("body", (0, 16, 0), (-3, -4, -3), (6, 8, 6), (0, 9), (90, 0, 0), False),
    ("leg.R", (-2, 19, 1), (-1, 0, -3), (3, 5, 3), (26, 0), (0, 0, 0), False),
    ("leg.L", (1, 19, 1), (-1, 0, -3), (3, 5, 3), (26, 0), (0, 0, 0), False),
    ("wing.R", (-4, 13, 0), (0, 0, -3), (1, 4, 6), (24, 13), (0, 0, 0), False),
    ("wing.L", (4, 13, 0), (-1, 0, -3), (1, 4, 6), (24, 13), (0, 0, 0), False),
]
CHICKEN_BONES = {"body": None, "head": "body", "leg.R": "body", "leg.L": "body",
                 "wing.R": "body", "wing.L": "body"}


# Лошадь (AbstractEquineModel): тело, «шея-голова» на общем pivot с наклоном 30°,
# хвост — от тела, четыре ноги. Текстура 64×64 (horse_<масть>.png).
_HP = (0, 4, -12)               # pivot шеи и головы
HORSE = [
    ("body", (0, 11, 5), (-5, -8, -17), (10, 10, 22), (0, 32), (0, 0, 0), False),
    ("neck", _HP, (-2.05, -6, -2), (4, 12, 7), (0, 35), (30, 0, 0), False),
    ("neck", _HP, (-3, -11, -2), (6, 5, 7), (0, 13), (30, 0, 0), False),          # голова
    ("neck", _HP, (-1, -11, 5.01), (2, 16, 2), (56, 36), (30, 0, 0), False),      # грива
    ("neck", _HP, (-2, -11, -7), (4, 5, 5), (0, 25), (30, 0, 0), False),          # морда
    # уши на 0,01 px вперёд: их задняя грань не в одной плоскости с затылком
    ("neck", _HP, (0.55, -13, 3.99), (2, 3, 1), (19, 16), (30, 0, 0), False),     # ухо Л
    ("neck", _HP, (-2.55, -13, 3.99), (2, 3, 1), (19, 16), (30, 0, 0), False),    # ухо П
    ("tail", (0, 6, 7), (-1.5, 0, 0), (3, 14, 4), (42, 36), (30, 0, 0), False),
    ("leg.BL", (4, 14, 7), (-3, -1.01, -1), (4, 11, 4), (48, 21), (0, 0, 0), True),
    ("leg.BR", (-4, 14, 7), (-1, -1.01, -1), (4, 11, 4), (48, 21), (0, 0, 0), False),
    ("leg.FL", (4, 14, -10), (-3, -1.01, -1.9), (4, 11, 4), (48, 21), (0, 0, 0), True),
    ("leg.FR", (-4, 14, -10), (-1, -1.01, -1.9), (4, 11, 4), (48, 21), (0, 0, 0), False),
]
HORSE_BONES = {"body": None, "neck": "body", "tail": "body", "leg.BL": "body",
               "leg.BR": "body", "leg.FL": "body", "leg.FR": "body"}


def _to_ours(p):
    x, y, z = p
    return Vector((x, z, 24 - y))


class Mob:
    def __init__(self, name, rig, mesh, kind):
        self.name, self.rig, self.mesh, self.kind = name, rig, mesh, kind
        self.eye_info = {}

    @property
    def pose(self):
        return self.rig.pose.bones


def _build(name, kind, parts, bones, texture, tw, th, location, facing, collection,
           scale=1.0):
    coll = collection or bpy.context.scene.collection
    img = tex.image(texture)
    m = tex.material(f"mob_{os.path.basename(texture)[:-4]}", img, alpha="CLIP",
                     roughness=0.9, specular=0.1)
    S = MPX * scale
    acc = _Acc()
    pivots = {}
    for bone, piv, org, size, uv, rot, mir in parts:
        P = _to_ours(piv)
        pivots.setdefault(bone, P)
        w, h, d = size
        lo_mc = (piv[0] + org[0], piv[1] + org[1], piv[2] + org[2])
        lo = (lo_mc[0], lo_mc[2], 24 - (lo_mc[1] + h))
        hi = (lo_mc[0] + w, lo_mc[2] + d, 24 - lo_mc[1])
        n0 = len(acc.v)
        _box(acc, m, lo, hi, uv, size, bone, tw=tw, th=th, mirror=mir, scale=S)
        if any(rot):
            R = (Matrix.Rotation(math.radians(rot[2]), 4, "Y")
                 @ Matrix.Rotation(math.radians(rot[1]), 4, "Z")
                 @ Matrix.Rotation(math.radians(rot[0]), 4, "X"))
            c = P * S
            for i in range(n0, len(acc.v)):
                acc.v[i] = tuple(c + (R @ (Vector(acc.v[i]) - c)))
    me = bpy.data.meshes.new(f"{name}_mesh")
    me.from_pydata(acc.v, [], acc.f)
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", [c for p in acc.uv for c in p])
    for mm in acc.mats:
        me.materials.append(mm)
    me.polygons.foreach_set("material_index", acc.mi)
    for p in me.polygons:
        p.use_smooth = False
    me.update()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)

    arm = bpy.data.armatures.new(f"{name}_rig")
    rig = bpy.data.objects.new(f"{name}_RIG", arm)
    coll.objects.link(rig)
    vl = bpy.context.view_layer
    vl.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for bn in bones:
        b = arm.edit_bones.new(bn)
        h = pivots.get(bn, Vector((0, 0, 12))) * S
        b.head = h
        b.tail = h + Vector((0, 0, 2 * S))
        b.roll = 0.0
    for bn, par in bones.items():
        if par:
            arm.edit_bones[bn].parent = arm.edit_bones[par]
    bpy.ops.object.mode_set(mode="OBJECT")
    groups = {}
    for i, g in enumerate(acc.grp):
        groups.setdefault(g, []).append(i)
    for g, idx in groups.items():
        ob.vertex_groups.new(name=g).add(idx, 1.0, "REPLACE")
    ob.modifiers.new("Armature", "ARMATURE").object = rig
    ob.parent = rig
    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"
    rig.location = location
    rig.rotation_euler = (0, 0, math.radians(facing))
    return Mob(name, rig, ob, kind)


def chicken(name="Chicken", variant="temperate", location=(0, 0, 0), facing=0.0,
            collection=None, baby=False):
    t = os.path.join(paths.MOBS, "chicken", f"chicken_{variant}{'_baby' if baby else ''}.png")
    return _build(name, "chicken", CHICKEN, CHICKEN_BONES, t, 64, 32, location, facing,
                  collection, scale=0.5 if baby else 1.0)


def walk(mob, frame, pts, speed=1.0, *, peck=False, flap=False):
    """Курица бежит по ломаной: ноги как в игре (cos(шаг·0,6662)·1,4), голова
    кивает в такт, крылья хлопают при flap. Возвращает кадр конца."""
    a = anim.Anim(mob)
    pts = [tuple(p) for p in pts]
    total = sum(math.dist(p[:2], q[:2]) for p, q in zip(pts, pts[1:]))
    n = max(2, round(total / speed * anim.FPS))
    seg = list(zip(pts, pts[1:]))
    lens = [math.dist(p[:2], q[:2]) for p, q in seg]
    turn = math.degrees(mob.rig.rotation_euler[2])
    last_fall = 0
    for k in range(n + 1):
        s = total * k / n
        acc = 0.0
        for (p, q), L in zip(seg, lens):
            if s <= acc + L or (p, q) == seg[-1]:
                u = 0 if L == 0 else min(max((s - acc) / L, 0), 1)
                pos = tuple(p[i] + (q[i] - p[i]) * u for i in range(3))
                want = anim.Anim.heading(q[0] - p[0], q[1] - p[1])
                break
            acc += L
        d = (want - turn + 180) % 360 - 180
        turn += max(-30, min(30, d))
        f = frame + k
        a.place(f, pos, turn, interp="LINEAR")
        limb = s / (1.0 / 16 * 4)            # шаг ноги ~ 4 px
        amt = min(1.0, k / 4, (n - k) / 4)
        j = math.floor(limb * 0.6662 / math.pi)
        if j > last_fall:                    # лапа встала
            sfx.mark(mob.rig, f, "step", sound="mob/chicken/step", vol=0.16)
            last_fall = j
        sw = math.degrees(math.cos(limb * 0.6662) * 1.4 * amt * 0.6)
        a.bone_rot("leg.R", f, (sw, 0, 0))
        a.bone_rot("leg.L", f, (-sw, 0, 0))
        a.bone_rot("head", f, (6 * amt * math.sin(limb * 0.6662 * 2), 0, 0))
        if flap:
            fl = 35 + 35 * math.sin(k * 1.9)
            a.bone_rot("wing.R", f, (0, 0, -fl))     # правое крыло наружу = минус
            a.bone_rot("wing.L", f, (0, 0, fl))
    a.bone_rot("leg.R", frame + n + 3, (0, 0, 0))
    a.bone_rot("leg.L", frame + n + 3, (0, 0, 0))
    a.bone_rot("wing.R", frame + n + 3, (0, 0, 0))
    a.bone_rot("wing.L", frame + n + 3, (0, 0, 0))
    a.finish()
    return frame + n


def horse(name="Horse", coat="brown", location=(0, 0, 0), facing=0.0, collection=None):
    """Лошадь Minecraft. coat: white creamy chestnut brown black gray darkbrown."""
    t = os.path.join(paths.MOBS, "horse", f"horse_{coat}.png")
    return _build(name, "horse", HORSE, HORSE_BONES, t, 64, 64, location, facing, collection)


def horse_walk(mob, frame, pts, speed=1.2, *, turn_rate=90.0):
    """Лошадь идёт (или скачет при speed > 4) по ломаной: ноги диагональными
    парами, как в игре; голова кивает, хвост покачивается. Возвращает кадр конца."""
    a = anim.Anim(mob)
    pts = [tuple(p) for p in pts]
    seg = list(zip(pts, pts[1:]))
    lens = [math.dist(p[:2], q[:2]) for p, q in seg]
    total = sum(lens)
    n = max(2, round(total / speed * anim.FPS))
    turn = math.degrees(mob.rig.rotation_euler[2])
    gallop = speed > 4.0
    last_fall = 0
    for k in range(n + 1):
        s = total * k / n
        acc = 0.0
        for (p, q), L in zip(seg, lens):
            if s <= acc + L or (p, q) == seg[-1]:
                u = 0 if L == 0 else min(max((s - acc) / L, 0), 1)
                pos = tuple(p[i] + (q[i] - p[i]) * u for i in range(3))
                want = anim.Anim.heading(q[0] - p[0], q[1] - p[1])
                break
            acc += L
        d = (want - turn + 180) % 360 - 180
        turn += max(-turn_rate / anim.FPS, min(turn_rate / anim.FPS, d))
        f = frame + k
        a.place(f, pos, turn, interp="LINEAR")
        limb = s / (MPX * 9)                  # шаг ноги ~ 9 px
        amt = min(1.0, k / 5, (n - k) / 5)
        j = math.floor(limb * 0.6662 / math.pi)
        if j > last_fall:                     # пара копыт встала
            sfx.mark(mob.rig, f, "step", sound="mob/horse/gallop" if gallop else
                     "mob/horse/soft", vol=0.5 if gallop else 0.3)
            last_fall = j
        sw = math.degrees(math.cos(limb * 0.6662) * (1.1 if gallop else 0.8) * amt * 0.6)
        a.bone_rot("leg.FR", f, (sw, 0, 0))
        a.bone_rot("leg.BL", f, (sw, 0, 0))
        a.bone_rot("leg.FL", f, (-sw, 0, 0))
        a.bone_rot("leg.BR", f, (-sw, 0, 0))
        a.bone_rot("neck", f, ((8 if gallop else 4) * amt * math.sin(limb * 0.6662 * 2), 0, 0))
        a.bone_rot("tail", f, (-10 * amt, 0, 8 * math.sin(k * 0.35)))
    for b in ("leg.FR", "leg.FL", "leg.BR", "leg.BL", "neck", "tail"):
        a.bone_rot(b, frame + n + 4, (0, 0, 0))
    a.finish()
    return frame + n
