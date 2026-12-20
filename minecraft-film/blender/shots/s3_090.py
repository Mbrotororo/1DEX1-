"""s3_090 · УЛЫБКА и ДВОЙНИК (8 с = 192 кадра).

1) Темнота между деревьями. Там, где никого не было, загорается ухмылка —
   глаза и зубы. Голова чуть наклоняется. Стоп-кадр в белый. Ухмылка гаснет.
2) Херобрин у костра поднимает руку, разминает пальцы, поворачивает голову.
   Камера уходит вбок — и за его спиной в темноте стоит Двойник и повторяет
   каждое движение с опозданием на полсекунды. Стоп-кадр в оранжево-красный.
"""

import math

import bpy

from mathutils import Vector

from mcfilm import items, sfx, villains as V

from shots import s0_common as S0
from shots import s3_common as S3

F0, F1 = 1, 192
T_GRIN = 18              # загорается ухмылка
T_SMILE_FREEZE = 58
T_GONE = 84              # гаснет
T_CUT = 96
T_HAND = 104             # Херобрин поднимает руку
T_DBL_FREEZE = 166
STAFF_Z = 0.55           # посох Двойника в земле: точка хвата над землёй


def build():
    S3.camp((F0, F1))
    S3.bench()
    present = [k for k in S3.ORDER]
    cast = S3.crowd((F0, F1), present, seed=90, double=False, finish=False)
    hb = cast["herobrine"]

    # --- Улыбка между деревьями: видна только ухмылка ---
    sdx, sdy = S3.SPOTS["smile"]
    sx, sy, sz = S3.at(sdx, sdy)
    sm = V.build("smile", loc=(sx, sy, sz), turn=S3.face_fire(sdx, sdy), frame=F0)
    sm.pose(F0, "idle", extra={"head": (-4, 0, 0)})
    sm.pose(T_GRIN + 20, "idle", extra={"head": (-4, 6, 14)})
    sm.pose(T_GONE, "idle", extra={"head": (-6, 8, 22)})
    sm.finish()
    V.eyes_glow(sm.ch, T_GRIN, strength=10.0, start=0.0, dur=14)
    V.eyes_glow(sm.ch, T_GONE - 10, strength=0.0, start=10.0, dur=10)
    S0.show(sm.rig, T_GRIN - 1, T_GONE + 1)
    sfx.at(T_GRIN, "ambient/cave/cave13", pos=(sx, sy, sz), vol=0.5)

    # --- Херобрин: рука, пальцы, голова. Двойник — с опозданием 12 кадров ---
    seated = hb.seated
    hand_up = dict(seated, **{"arm_up.R": (-88, 0, -14), "arm_lo.R": (-70, 0, 0),
                               "head": (4, 0, 0)})
    hb.pose(T_HAND, "sit", extra=seated)
    hb.pose(T_HAND + 14, "sit", extra=hand_up, easing="EASE_IN_OUT")
    # разминает кисть: предплечье крутится туда-обратно
    for k, yaw in enumerate((40, -30, 35, 0)):
        hb.bone_rot("arm_lo.R", T_HAND + 20 + k * 7, (-70, yaw, 0), easing="EASE_IN_OUT")
    hb.pose(T_HAND + 52, "sit", extra=dict(hand_up, head=(2, -38, 0), chest=(14, -8, 0)),
            easing="EASE_IN_OUT")
    hb.pose(T_DBL_FREEZE - 4, "sit", extra=dict(seated, head=(2, -40, 0), chest=(14, -9, 0)),
            easing="EASE_IN_OUT")
    for a in cast.values():
        a.finish()

    ddx, ddy = S3.SPOTS["double"]
    dx, dy, dz = S3.at(ddx, ddy)
    # посох воткнут в землю рядом: рука свободна и повторяет жест Херобрина
    # (с посохом в кулаке тот проходил сквозь его голову и бёдра)
    dbl = V.build("double", loc=(dx, dy, dz), turn=180, weapon=False, frame=F0)
    dbl.pose(F0, "idle", extra={"head": (10, 0, 0), "chest": (6, 0, 0)})
    V.mirror_delay(hb, dbl, 12, F0, F1, bones=("head", "chest", "arm_up.R", "arm_lo.R"))
    staff = items.build("double_staff", obj_name="Double_staff_planted")
    staff.rotation_mode = "ZYX"
    staff.rotation_euler = (0.0, math.radians(-90), math.radians(-45))
    # слева от него: справа посох закрывал ему лицо в стоп-кадре
    sx_, sy_, sz_ = S3.at(ddx - 0.6, ddy + 0.1)
    staff.location = (sx_, sy_, sz_ + STAFF_Z)
    staff["grip_free"] = 0
    V.eyes_glow(dbl.ch, T_CUT, strength=8.0, start=2.0, dur=30)
    S3.hold_still(dbl, T_DBL_FREEZE, 14)
    dbl.finish()
    sfx.at(T_HAND + 28, "synth/heartbeat", vol=0.5, flat=True)

    # камера 1: от костра в темноту, на место Улыбки
    fx, fy = S3.FIRE
    gz = S3.GZ
    to_sm = (Vector((sx, sy, 0)) - Vector((fx, fy, 0))).normalized()
    c1 = Vector((fx, fy, 0)) + to_sm * 1.6 + Vector((-to_sm.y, to_sm.x, 0)) * 0.6
    cam1 = S3.camera("Cam1", 30)
    S3.camera_move(cam1, [
        (F0, (c1.x, c1.y, gz + 1.5), (sx, sy, sz + 1.6), 34),
        (T_SMILE_FREEZE, (c1.x + to_sm.x * 0.8, c1.y + to_sm.y * 0.8, gz + 1.55),
         (sx, sy, sz + 1.65), 52),
        (T_CUT, (c1.x + to_sm.x * 1.0, c1.y + to_sm.y * 1.0, gz + 1.55), (sx, sy, sz + 1.65), 54),
    ], ease="EASE_IN_OUT", shake=0.008, seed=90)

    # камера 2: от огня, лицом к обоим: Херобрин, вбок — открывается Двойник
    # за его плечом (с востока кадр закрывала спина Багрового)
    hx, hy, hz = S3.at(*S3.SPOTS["herobrine"])
    mid = Vector(((hx + dx) / 2, (hy + dy) / 2, 0))
    cam2 = S3.camera("Cam2", 30)
    S3.camera_move(cam2, [
        (T_CUT, (hx + 1.2, hy + 1.6, hz + 1.35), (hx - 0.2, hy - 0.3, hz + 1.1), 30),
        (T_HAND + 40, (hx + 1.7, hy + 1.45, hz + 1.4), (mid.x - 0.1, mid.y + 0.1, hz + 1.2), 30),
        (T_DBL_FREEZE, (hx + 2.0, hy + 1.3, hz + 1.45), (mid.x - 0.12, mid.y, hz + 1.32), 30),
        (F1, (hx + 2.0, hy + 1.3, hz + 1.45), (mid.x - 0.12, mid.y, hz + 1.32), 30),
    ], ease="EASE_IN_OUT", shake=0.008, seed=91)
    S3.cuts([(F0, cam1), (T_CUT, cam2)])

    # Двойник стоит в темноте спиной к огню: от камеры у костра он был чёрным
    # силуэтом с одним глазом. Лампа светила и на пепел (на прозрачные частицы
    # ограничение света не действует), поэтому он сам чуть светится —
    # тёплым, как отсвет костра (поверх скина у него чёрный слой: без
    # добавки он так и остался бы чёрным). Копии материалов — только у него
    for ob in [dbl.ch.mesh] + [o for o in bpy.data.objects
                               if o.parent == dbl.rig and o.type == "MESH"]:
        for i, m in enumerate(ob.data.materials):
            if m is None or not m.use_nodes or "eye" in m.name or "glow" in m.name:
                continue
            bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf is None or not bsdf.inputs["Base Color"].is_linked:
                continue
            g = m.copy()
            g.name = m.name + "_lit"
            nt = g.node_tree
            bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
            mul = nt.nodes.new("ShaderNodeVectorMath")
            mul.operation = "MULTIPLY_ADD"
            nt.links.new(bs.inputs["Base Color"].links[0].from_socket, mul.inputs[0])
            mul.inputs[1].default_value = (1.0, 0.62, 0.42)
            mul.inputs[2].default_value = (0.05, 0.031, 0.021)   # чёрный слой скина
            nt.links.new(mul.outputs[0], bs.inputs["Emission Color"])
            # ярче на гранях, повёрнутых от камеры: объём, а не плоская заливка
            # (экспозиция ночи высокая: 1,6 без этого давало бежевый картон)
            lw = nt.nodes.new("ShaderNodeLayerWeight")
            lw.inputs["Blend"].default_value = 0.5
            k = nt.nodes.new("ShaderNodeMath")
            k.operation = "MULTIPLY_ADD"
            nt.links.new(lw.outputs["Facing"], k.inputs[0])
            k.inputs[1].default_value = 0.30
            k.inputs[2].default_value = 0.04
            nt.links.new(k.outputs[0], bs.inputs["Emission Strength"])
            ob.data.materials[i] = g
    S3.freeze_tint(T_SMILE_FREEZE, V.COLOR["smile"], dur=12)
    S3.freeze_tint(T_DBL_FREEZE, V.COLOR["double"])
    return dict(frames=(F0, F1))
