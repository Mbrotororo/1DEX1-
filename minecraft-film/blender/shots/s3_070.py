"""s3_070 · БАГРОВЫЙ (8 с = 192 кадра).

Багровый раскручивает красное копьё над головой — свист — и резким выпадом
останавливает остриё в сантиметре от носа Агента. Агент даже не моргает,
только переводит глаза на остриё. Стоп-кадр в красный.
"""

import math

import bpy
from mathutils import Vector

from mcfilm import look, sfx, villains as V
from mcfilm.fidget import _key_item

from shots import s3_common as S3

F0, F1 = 1, 192
T_SPIN = (24, 84)
T_THRUST = 96
T_FREEZE = 122


def build():
    S3.camp((F0, F1))
    S3.bench()
    present = ["creeper", "reaper", "infected", "shadow", "ghost"]
    cast = S3.crowd((F0, F1), present, seed=70)

    # Агент у карты: не моргает, смотрит на остриё
    adx, ady = S3.SPOTS["agent"]
    ax, ay, az = S3.at(adx, ady)
    ag = V.build("agent", loc=(ax, ay, az), turn=90, frame=F0)
    ag.pose(F0, "idle", extra={"head": (18, 0, 0), "chest": (8, 0, 0)})
    ag.pose(T_THRUST - 2, "idle", extra={"head": (18, 0, 0), "chest": (8, 0, 0)})
    ag.pose(T_THRUST + 10, "idle", extra={"head": (6, -6, 0), "chest": (4, 0, 0)})
    ag.look(T_THRUST + 14, -1)
    ag.look(T_FREEZE - 4, 0)
    ag.life(F0, T_FREEZE - 2, seed=71, amount=0.2, blinks=False, gaze=False)
    S3.hold_still(ag, T_FREEZE, 14)
    ag.finish()

    cdx, cdy = S3.SPOTS["crimson"]
    cx, cy, cz = S3.at(cdx, cdy)
    head = Vector((ax, ay, az + 1.62))
    to_ag = Vector((ax - cx, ay - cy, 0)).normalized()
    turn_ag = math.degrees(math.atan2(to_ag.x, -to_ag.y))
    cr = V.build("crimson", loc=(cx, cy, cz), turn=S3.face_fire(cdx, cdy), frame=F0)
    lance = cr.weapon
    lance["grip_free"] = 0                    # хват ведём сами (раскрутка)
    cr.pose(F0, "hold")
    # рука вверх и в сторону — копьё крутится над головой наклонным кругом:
    # круг поднимается над головой и опускается вправо, мимо Агента. Рука
    # прямо вверх не годится — она коротка, круг шёл бы сквозь голову (поза и
    # наклон копья — перебором: ни голова, ни Агент, ни земля не задеты)
    up = {"arm_up.R": (-150, 0, 65), "arm_lo.R": (-6, 0, 0), "head": (-14, 0, 0),
          "arm_up.L": (-20, 0, 20), "arm_lo.L": (-30, 0, 0)}
    cr.pose(T_SPIN[0] - 10, "hold", extra={"head": (-6, 0, 0)})
    cr.pose(T_SPIN[0], up, easing="EASE_OUT")
    cr.pose(T_SPIN[1], up)
    # крутит, повернувшись к Агенту: Агент справа от него, а наклонённый
    # круг копья опускается вправо — лицом к Агенту круг уходит в сторону
    cr.place(T_SPIN[0] - 12, turn=S3.face_fire(cdx, cdy))
    cr.place(T_SPIN[0], turn=turn_ag)
    # выпад: шаг вперёд, рука вперёд, копьё горизонтально к носу Агента
    lunge = {"chest": (10, -10, 0), "head": (-4, 8, 0),
             # Багровый стоит на блок выше Агента: рука чуть вниз — остриё у носа
             "arm_up.R": (-44, 0, -6), "arm_lo.R": (-2, 0, 0),
             "arm_up.L": (-40, 0, 40), "arm_lo.L": (-20, 0, 0),
             "leg_up.R": (-36, 0, 0), "leg_lo.R": (34, 0, 0),
             "leg_up.L": (22, 0, 0), "leg_lo.L": (8, 0, 0), "drop": 1.2}
    cr.pose(T_THRUST - 8, dict(up, **{"arm_up.R": (-120, 0, 40)}), easing="EASE_IN")
    cr.pose(T_THRUST, lunge, easing="EASE_OUT")
    cr.pose(T_FREEZE - 2, lunge)
    S3.hold_still(cr, T_FREEZE, 14)
    cr.life(F0, T_SPIN[0] - 12, seed=72, amount=0.3, blinks=False, gaze=False)
    cr.finish()

    # копьё: раскрутка вокруг предплечья (6 оборотов, разгон и торможение),
    # потом — вдоль руки, остриё к носу
    tilt = float(lance.get("grip_tilt", 40.0))
    _key_item(lance, T_SPIN[0] - 10, 0.0)
    spin_pre = tilt + 5.0
    _key_item(lance, T_SPIN[0], 0.0, axis=(0.0, 1.0, 0.0), pre=spin_pre)
    n = T_SPIN[1] - T_SPIN[0]
    total = 6 * 360.0
    for i in range(1, n + 1):
        u = i / n
        ease = u * u * (3 - 2 * u)
        _key_item(lance, T_SPIN[0] + i, total * ease, axis=(0.0, 1.0, 0.0), pre=spin_pre)
        if i % 8 == 0:
            sfx.at(T_SPIN[0] + i, "synth/whoosh", obj=cr.rig, vol=0.45, pitch=1.2)
    _key_item(lance, T_THRUST - 8, total, axis=(0.0, 1.0, 0.0), pre=tilt + 40)
    # копьё длиннее, чем от кулака до лица Агента: прямо вперёд — остриё в
    # голове. Поэтому оно повёрнуто в кулаке на 35° в сторону, остриё у самого
    # лица, не в нём (перебор: рука −44°, копьё +50°, вбок 35°)
    _key_item(lance, T_THRUST, 35.0, axis=(0.0, 0.0, 1.0), pre=tilt + 50)
    _key_item(lance, T_FREEZE + 14, 35.0, axis=(0.0, 0.0, 1.0), pre=tilt + 50)
    sfx.at(T_THRUST - 2, "item/spear/lunge", obj=cr.rig, vol=0.6)
    sfx.at(T_THRUST, "synth/whoosh", obj=cr.rig, vol=0.9, pitch=0.8)

    # камера: сбоку от линии Багровый — Агент; профили, остриё у носа
    mid = (Vector((cx, cy, cz)) + Vector((ax, ay, az))) / 2
    perp = Vector((to_ag.y, -to_ag.x, 0))
    cam = S3.camera("Cam", 30)
    both = Vector((mid.x, mid.y, head.z)) - to_ag * 0.28     # середина пары, ближе к Багровому
    c0 = mid + perp * 3.4
    S3.camera_move(cam, [
        (F0, tuple(c0 + Vector((0, 0, 1.6)) - to_ag * 0.8), (cx, cy, cz + 1.9), 26),
        (T_SPIN[1], tuple(c0 + Vector((0, 0, 1.7)) - to_ag * 0.4), (cx, cy, cz + 2.0), 26),
        # стоп-кадр — оба профиля: Багровый (его представляют) и Агент. Раньше
        # камера стояла в 1,9 м у лица Агента, Багровый был за краем кадра
        (T_THRUST, tuple(both + perp * 3.0 + Vector((0, 0, 0.60))),
         tuple(both + Vector((0, 0, 0.48))), 30),
        (T_FREEZE, tuple(both + perp * 2.75 + Vector((0, 0, 0.55))),
         tuple(both + Vector((0, 0, 0.48))), 30),
        (F1, tuple(both + perp * 2.75 + Vector((0, 0, 0.55))),
         tuple(both + Vector((0, 0, 0.48))), 30),
    ], ease="EASE_IN_OUT", shake=0.01, seed=70)
    # огонь у Багрового за спиной — из камеры он чёрный силуэт. Мягкий
    # красноватый свет со стороны камеры, чтобы было видно, кто это. Светит
    # только на него и копьё. Пепел прозрачный, на него ограничение света не
    # действует, поэтому лампа стоит в глубине кадра, между ними: пепел у
    # объектива остаётся перед ней, повёрнут к ней изнанкой и не светится
    ld = bpy.data.lights.new("CrimsonFill", "AREA")
    ld.energy, ld.color, ld.size = 26.0, (1.0, 0.50, 0.44), 1.0
    lo = bpy.data.objects.new("CrimsonFill", ld)
    bpy.context.scene.collection.objects.link(lo)
    only = bpy.data.collections.new("CrimsonFillOnly")
    for ob in bpy.data.objects:
        if ob.type == "MESH" and (ob.parent == cr.rig or ob == lance):
            only.objects.link(ob)
    lo.light_linking.receiver_collection = only
    lo.location = both + perp * 1.15 + to_ag * 0.75 + Vector((0, 0, 1.75))
    lo.rotation_euler = (Vector((cx, cy, cz + 1.2)) - lo.location).to_track_quat("-Z", "Y").to_euler()
    S3.freeze_tint(T_FREEZE, V.COLOR["crimson"])
    _ = cast
    return dict(frames=(F0, F1))
