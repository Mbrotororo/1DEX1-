"""Сцена 8 «Дракон»: общие куски — дракончик, позы дракона без полёта
(сидит, тянет шею, крылья сложены), рост, всадник на спине."""

import math

import bpy
from mathutils import Vector

from mcfilm import dragon

NN, NT = dragon.N_NECK, dragon.N_TAIL

# крылья: сложены вдоль тела / раскрыты в стороны (поворот игры: x, y, z)
WINGS = {
    "fold": ((0.0, 1.25, 0.35), -1.6),
    "half": ((0.0, 0.55, 0.15), -0.9),
    "open": ((0.0, 0.0, 0.1), -0.1),
    "up":   ((0.0, 0.1, 0.85), -0.4),
}
# ноги: стоит / сидит / в полёте (как в игре)
LEGS = {
    "stand": dict(frontleg=0.0, frontlegtip=0.0, frontfoot=0.0,
                  rearleg=0.0, rearlegtip=0.0, rearfoot=0.0),
    "sit":   dict(frontleg=-0.2, frontlegtip=0.2, frontfoot=0.0,
                  rearleg=-0.9, rearlegtip=1.6, rearfoot=-0.7),
    "fly":   dict(frontleg=1.3, frontlegtip=-0.5, frontfoot=0.75,
                  rearleg=1.0, rearlegtip=0.5, rearfoot=0.75),
}


def dstate(*, neck=0.0, neck_yaw=0.0, head=(0.0, 0.0), roll=0.0, jaw=0.0, wings="fold",
           tail_curl=0.0, tail_lift=0.0, legs="stand", wing_l=None, neck_base=0.0):
    """Поза дракона без полёта. Углы в градусах:
    neck — наклон всей шеи (− вверх, + вниз), neck_yaw — поворот шеи (+ влево),
    neck_base — наклон уже у основания шеи (шея «лебедем»: сразу вверх),
    head — (наклон, поворот) головы сверх шеи, roll — наклон головы набок,
    tail_curl — изгиб хвоста вбок (по всей длине), tail_lift — + вниз, − вверх."""
    st = dragon.rest_state(0.25)
    r = math.radians
    st["neck"] = [(r(neck_base + neck * (i + 1) / NN), r(neck_yaw) * (i + 1) / NN, 0.0)
                  for i in range(NN)]
    st["head"] = (r(neck_base + neck + head[0]), r(neck_yaw + head[1]), r(roll))
    st["jaw"] = jaw
    st["bob"] = 0.0
    st["bank"] = 0.0
    w, wt = WINGS[wings] if isinstance(wings, str) else wings
    st["wing"], st["wingtip"] = w, wt
    if wing_l is not None:
        wl, wtl = WINGS[wing_l] if isinstance(wing_l, str) else wing_l
        st["wing.L"], st["wingtip.L"] = wl, wtl
    st.update(LEGS[legs] if isinstance(legs, str) else legs)
    st["tail"] = [(r(tail_lift) * (k + 1) / NT, r(tail_curl) * (k + 1) / NT, 0.0)
                  for k in range(NT)]
    return st


def key(d, frame, st, *, loc=None, turn=None, interp="BEZIER"):
    """Ключ позы (кватернионы костей) + место/курс рига."""
    dragon.hold_state(d, frame, st, loc=loc, turn=turn)


def poses(d, keys):
    """keys = [(кадр, dstate(...)), ...] — по ключу на кадр."""
    for f, st in keys:
        key(d, f, st)


def eyes(d, frame, glow):
    dragon.eyes(d, frame, glow)


def blink(d, frame, glow=8.0):
    for f, g in ((frame - 1, glow), (frame, 0.0), (frame + 3, 0.0), (frame + 4, glow)):
        dragon.eyes(d, f, g)


def nose(d, frame):
    """Кончик морды дракона в мире на кадре frame."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    rig = d.rig
    pb = rig.pose.bones["head"]
    # морда — 24 px вперёд от шарнира головы (по −Y кости в наших осях)
    tip = pb.matrix @ Vector((0.0, -26.0 * dragon.MPX * d.scale, 0.0))
    return rig.matrix_world @ tip


def bone_world(d, bone, frame, offset=(0.0, 0.0, 0.0)):
    sc = bpy.context.scene
    sc.frame_set(frame)
    pb = d.rig.pose.bones[bone]
    off = Vector(offset) * dragon.MPX * d.scale
    return d.rig.matrix_world @ (pb.matrix @ off)


# ------------------------------------------------------------------ скорлупа
def egg_cup(name, *, scale=0.62, seed=0, collection=None):
    """Нижняя половина яйца дракона после вылупления: стенки толщиной 1,5 px,
    рваный край (зубцы), дно. Начало — середина низа (как у props3d.dragon_egg)."""
    import random
    from mcfilm import blocks, props3d
    rnd = random.Random(seed)
    m = props3d._egg_material()
    mesh = blocks._Mesh()
    o = (-0.5, -0.5, 0.0)

    def box(a, b):
        blocks._box_px(mesh, o, a, b, props3d._uv_box(a, b), m)

    box((3, 3, 0), (13, 13, 1))
    box((2, 2, 1), (14, 14, 3))
    t = 1.5
    lo, hi, z0, z1 = 1, 15, 3, 8
    box((lo, lo, z0), (lo + t, hi, z1))
    box((hi - t, lo, z0), (hi, hi, z1))
    box((lo + t, lo, z0), (hi - t, lo + t, z1))
    box((lo + t, hi - t, z0), (hi - t, hi, z1))
    # зубцы рваного края
    for side in range(4):
        x = lo
        while x < hi - 1:
            w = rnd.uniform(1.2, 2.6)
            h = rnd.choice((0.0, 0.0, 1.0, 1.5, 2.5, 3.0))
            if h > 0:
                x1 = min(hi, x + w)
                if side == 0:
                    a, b = (x, lo, z1), (x1, lo + t, z1 + h)
                elif side == 1:
                    a, b = (x, hi - t, z1), (x1, hi, z1 + h)
                elif side == 2:
                    a, b = (lo, x, z1), (lo + t, x1, z1 + h)
                else:
                    a, b = (hi - t, x, z1), (hi, x1, z1 + h)
                box(a, b)
            x += w
    ob = mesh.build(name, collection)
    ob.scale = (scale,) * 3
    return ob


def baby(name="BabyDragon", *, loc=(0, 0, 0), turn=0.0, scale=0.055, eye_glow=0.0):
    d = dragon.build(name, location=loc, facing=turn, scale=scale, eye_glow=eye_glow)
    return d
