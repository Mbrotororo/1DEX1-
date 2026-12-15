"""s3_120 · МЕЧ И ВИДЕНИЕ (12 с = 288 кадров).

Херобрин вынимает из земли красный двуручный меч — лезвие загорается.
Проводит левой рукой над костром: синий огонь поднимается стеной, и в нём,
как в окне, видение (синие полупрозрачные силуэты): яйцо в чьих-то руках
трескается, дракончик открывает глаза и склоняет голову; камера
поднимается от рук к лицу — у того, кто держит яйцо, белые глаза.
Херобрин сжимает кулак — видение гаснет, огонь падает в костёр.
"""

import math

import bpy
from mathutils import Vector

from mcfilm import blocks, dragon, particles, props3d, sfx, villains as V

from shots import s3_common as S3
from shots.s3_010 import planted_sword

F0, F1 = 1, 288
T_GRAB = 14
T_PULL = 30
T_IGNITE = 40
T_HAND = 62              # рука над огнём
T_WALL = 84              # огонь встаёт стеной
T_CUT_V = 108            # склейка: видение
T_CRACK = 146
T_EYES = 166
T_BOW = 180
T_FACE = 196             # камера к лицу
T_WHITE = 212            # белые глаза
T_CUT_B = 222            # обратно на Херобрина
T_FIST = 230
T_DOWN = 236             # огонь падает


def fire_wall(name, center, facing, width=5, height=3):
    """Стена синего огня: кресты огня душ в ряд и в высоту; растёт из земли."""
    mesh = blocks._Mesh()
    m = blocks.block_material("soul_fire_0", alpha="CLIP", emission=4.0,
                              key="mc_soul_fire_wall")
    for i in range(width):
        for k in range(height):
            blocks._cross(mesh, (i - width / 2.0, -0.5, float(k)), m)
    ob = mesh.build(name)
    ob.location = center
    ob.rotation_euler = (0, 0, math.radians(facing))
    ob.visible_shadow = False
    return ob


def build():
    out = S3.camp((F0, F1))
    S3.bench()
    planted = planted_sword()
    cast = S3.crowd((F0, F1), list(S3.ORDER), seed=120, herobrine=False, double=True,
                    look_at=(T_WALL, (S3.FIRE[0], S3.FIRE[1], S3.GZ + 1.5)))
    fx, fy = S3.FIRE
    gz = S3.GZ

    # --- Херобрин у меча (меч справа от него), лицом к огню (на север) ---
    sw = S3.SWORD
    hpos = S3.at(sw[0] - 0.8, sw[1] + 0.2)
    hb = V.build("herobrine", loc=hpos, turn=180.0, frame=F0)
    held = hb.weapon
    held["grip_free"] = 1
    hb.pose(F0, "idle", extra={"head": (16, 0, 0)})
    grab = {"chest": (22, 0, -8), "head": (24, 0, 0), "arm_up.R": (-34, 0, -22),
            "arm_lo.R": (-12, 0, 0)}
    hb.pose(T_GRAB, "idle", extra=grab, easing="EASE_IN_OUT")
    hb.pose(T_PULL - 2, "idle", extra=dict(grab, chest=(18, 0, -6)))
    # рывок вверх: меч над плечом, остриём в небо
    hb.pose(T_PULL + 6, "hold", extra={"chest": (-4, 0, 0), "head": (-10, 0, 0),
                                       "arm_up.R": (-150, 0, -10), "arm_lo.R": (-20, 0, 0)},
            easing="EASE_OUT")
    hb.pose(T_IGNITE + 14, "hold", extra={"arm_up.R": (-142, 0, -10), "arm_lo.R": (-24, 0, 0),
                                          "head": (-14, 0, 0)})
    # меч к земле, левая рука — над огнём ладонью вниз, проводит слева направо
    hb.pose(T_HAND - 4, "hold", easing="EASE_IN_OUT")
    over = {"chest": (10, 0, 0), "arm_up.L": (-78, 0, -24), "arm_lo.L": (-6, 0, 0),
            "head": (8, 0, 0)}
    hb.pose(T_HAND + 8, "hold", extra=over, easing="EASE_IN_OUT")
    hb.pose(T_WALL, "hold", extra=dict(over, **{"arm_up.L": (-82, 0, 22), "chest": (10, -12, 0)}),
            easing="EASE_IN_OUT")
    hb.pose(T_FIST - 6, "hold", extra=dict(over, **{"arm_up.L": (-84, 0, 6),
                                                   "arm_lo.L": (-10, 0, 0)}))
    # кулак: предплечье сгибается, рука опускается
    hb.pose(T_FIST, "hold", extra=dict(over, **{"arm_up.L": (-70, 0, 6),
                                               "arm_lo.L": (-48, 0, 0), "head": (2, 0, 0)}),
            easing="EASE_IN")
    hb.pose(F1, "hold", extra={"arm_up.L": (-20, 0, 4), "arm_lo.L": (-30, 0, 0),
                               "head": (4, 0, 0)}, easing="EASE_IN_OUT")
    hb.life(F0, T_GRAB - 2, seed=121, amount=0.3, blinks=False, gaze=False)
    hb.finish()
    sfx.at(T_PULL, "synth/whoosh", obj=hb.rig, vol=0.8, pitch=0.7)
    sfx.at(T_IGNITE, "fire/ignite", obj=hb.rig, vol=1.0, pitch=0.8)
    sfx.at(T_FIST, "synth/thud", vol=0.8, pitch=0.6, flat=True)

    # меч: воткнутый до рывка, дальше — в руке; лезвие разгорается
    for ob, shown in ((planted, (1, T_PULL - 1)), (held, (T_PULL, F1 + 1))):
        for fr, hid in ((shown[0] - 1, True), (shown[0], False), (shown[1], False),
                        (shown[1] + 1, True)):
            if fr < 0:
                continue
            ob.hide_render = hid
            ob.keyframe_insert("hide_render", frame=fr)
    m = held.data.materials[0].copy()
    m.name = "HB_sword_burning"
    held.data.materials[0] = m
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    img = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
    if bsdf is not None:
        if img is not None:
            nt.links.new(img.outputs["Color"], bsdf.inputs["Emission Color"])
        s = bsdf.inputs["Emission Strength"]
        for fr, v in ((T_IGNITE - 1, 0.0), (T_IGNITE + 10, 3.0), (F1, 2.6)):
            s.default_value = v
            s.keyframe_insert("default_value", frame=fr)
    view = particles.auto_view()
    hand = S3.bone_track(hb, "hand.R", T_IGNITE, T_IGNITE)[T_IGNITE]
    particles.burst("SwordFire", tuple(hand + Vector((0, 0, 0.7))), T_IGNITE, kind="spark",
                    count=26, speed=(0.6, 2.0), life=(10, 22), camera=view, seed=12,
                    radius=0.5)

    # --- стена синего огня за костром (от Херобрина) ---
    wall_c = (fx, fy + 0.6, gz)
    wall = fire_wall("FireWall", wall_c, 0.0)
    for fr, sz in ((T_WALL - 1, 0.001), (T_WALL + 12, 1.0), (T_DOWN, 1.0), (T_DOWN + 12, 0.001)):
        wall.scale = (1.0, 1.0, sz)
        wall.keyframe_insert("scale", frame=fr)
    sfx.at(T_WALL, "fire/fire", pos=wall_c, vol=1.0, pitch=0.7, dur=6.0)
    sfx.at(T_WALL, "synth/whoosh", vol=0.9, pitch=0.6, flat=True)
    flame = bpy.data.objects.get("SoulFire_L")
    if flame is not None:
        e = flame.data.energy
        for fr, v in ((T_WALL - 1, e), (T_WALL + 12, e * 3.0), (T_DOWN, e * 3.0),
                      (T_DOWN + 12, e)):
            flame.data.energy = v
            flame.data.keyframe_insert("energy", frame=fr)

    # --- видение: синие силуэты за стеной огня ---
    vpos = (fx, fy + 1.5, gz)
    vis = V.build("herobrine", name="VisionHB", loc=vpos, turn=0.0, weapon=False, frame=F0)
    hold_egg = {"arm_up.R": (-62, 0, 14), "arm_lo.R": (-34, 0, 0),
                "arm_up.L": (-62, 0, -14), "arm_lo.L": (-34, 0, 0), "head": (24, 0, 0)}
    vis.pose(F0, "idle", extra=hold_egg)
    vis.pose(T_FACE, "idle", extra=hold_egg)
    vis.pose(T_WHITE, "idle", extra=dict(hold_egg, head=(4, 0, 0)), easing="EASE_IN_OUT")
    vis.finish()
    V.eyes_glow(vis.ch, T_WHITE - 4, strength=16.0, start=0.0, dur=8)
    sfx.at(T_WHITE, "mob/endermen/stare", pos=vpos, vol=0.4, pitch=0.6)
    # яйцо в ладонях (перед грудью), трескается — в ладонях дракончик
    egg_at = (vpos[0], vpos[1] - 0.42, vpos[2] + 1.0)
    egg = props3d.dragon_egg("VisionEgg", egg_at, scale=0.42)
    baby = dragon.build("BabyDragon", location=(egg_at[0], egg_at[1], egg_at[2] - 0.02),
                        facing=0.0, scale=0.055, eye_glow=0.0)
    vobs = [o for o in bpy.data.objects if o.parent == vis.rig and o.type == "MESH"]
    socks = V.spectral(vobs + [vis.ch.mesh, egg, baby.mesh])
    eye_copy = bpy.data.materials.get(baby.eye_mat.name + "_vision")
    if eye_copy is not None:
        baby.eye_mat = eye_copy
    for ob, shown in ((egg, (1, T_CRACK - 1)), (baby.mesh, (T_CRACK, F1 + 1))):
        for fr, hid in ((shown[0] - 1, True), (shown[0], False), (shown[1], False),
                        (shown[1] + 1, True)):
            if fr < 0:
                continue
            ob.hide_render = hid
            ob.keyframe_insert("hide_render", frame=fr)
    particles.burst("EggCrack", egg_at, T_CRACK, kind="portal", count=22, speed=(0.4, 1.4),
                    life=(10, 20), camera=view, seed=13, radius=0.15)
    sfx.at(T_CRACK, "random/break", pos=egg_at, vol=0.8, pitch=1.3)
    # дракончик: появляется из скорлупы (растёт), открывает глаза, кланяется
    r = baby.rig
    for fr, sc in ((T_CRACK, 0.4), (T_CRACK + 8, 1.0)):
        r.scale = (sc, sc, sc)
        r.keyframe_insert("scale", frame=fr)
    dragon.eyes(baby, T_EYES - 1, 0.0)
    dragon.eyes(baby, T_EYES + 4, 8.0)
    sfx.at(T_EYES + 2, "mob/enderdragon/growl1", pos=egg_at, vol=0.35, pitch=2.0)
    r.rotation_mode = "XYZ"
    for fr, bow in ((T_BOW, 0.0), (T_BOW + 10, 28.0), (T_FACE, 28.0)):
        r.rotation_euler = (math.radians(bow), 0, 0)
        r.keyframe_insert("rotation_euler", frame=fr)
    # видение проявляется со стеной и гаснет с кулаком
    V.fade(socks, T_WALL + 4, T_WALL + 18, 0.0, 0.6)
    V.fade(socks, T_FIST, T_FIST + 10, 0.6, 0.0)
    for s in socks:
        s.default_value = 0.0
        s.keyframe_insert("default_value", frame=F0)

    # --- камеры ---
    # 1: спереди-сбоку снизу: рывок меча, лезвие загорается
    cam1 = S3.camera("Cam1", 28)
    S3.camera_move(cam1, [
        (F0, (hpos[0] + 1.6, hpos[1] + 2.2, hpos[2] + 0.9), (hpos[0] + 0.5, hpos[1], hpos[2] + 0.8), 28),
        (T_IGNITE, (hpos[0] + 1.5, hpos[1] + 2.0, hpos[2] + 0.8), (hpos[0] + 0.3, hpos[1], hpos[2] + 1.9), 26),
        (T_HAND - 4, (hpos[0] + 1.4, hpos[1] + 1.9, hpos[2] + 0.9), (hpos[0], hpos[1], hpos[2] + 1.6), 28),
    ], ease="EASE_IN_OUT", shake=0.01, seed=120)
    # 2: за плечом Херобрина: рука над огнём, огонь встаёт стеной
    cam2 = S3.camera("Cam2", 26)
    S3.camera_move(cam2, [
        (T_HAND - 4, (hpos[0] - 0.9, hpos[1] - 1.6, hpos[2] + 1.85), (fx, fy + 0.6, gz + 1.0), 26),
        (T_CUT_V, (hpos[0] - 0.7, hpos[1] - 1.2, hpos[2] + 1.8), (fx, fy + 0.8, gz + 1.5), 30),
        (T_CUT_B, (hpos[0] - 0.8, hpos[1] - 1.3, hpos[2] + 1.8), (fx, fy + 0.8, gz + 1.4), 30),
        (F1, (hpos[0] - 1.1, hpos[1] - 1.9, hpos[2] + 1.9), (fx, fy + 0.4, gz + 1.0), 26),
    ], ease="EASE_IN_OUT", shake=0.01, seed=121)
    # 3: сквозь огонь — ладони с яйцом, дракончик; вверх к лицу
    cam3 = S3.camera("Cam3", 40)
    S3.camera_move(cam3, [
        (T_CUT_V, (egg_at[0] + 0.35, egg_at[1] - 1.9, egg_at[2] + 0.1), egg_at, 40),
        (T_BOW + 10, (egg_at[0] + 0.25, egg_at[1] - 1.5, egg_at[2] + 0.05), egg_at, 46),
        (T_WHITE, (egg_at[0] + 0.15, egg_at[1] - 1.5, vpos[2] + 1.65),
         (vpos[0], vpos[1], vpos[2] + 1.62), 44),
        (T_CUT_B, (egg_at[0] + 0.12, egg_at[1] - 1.35, vpos[2] + 1.66),
         (vpos[0], vpos[1], vpos[2] + 1.62), 48),
    ], ease="EASE_IN_OUT", shake=0.006, seed=122)
    S3.cuts([(F0, cam1), (T_HAND - 4, cam2), (T_CUT_V, cam3), (T_CUT_B, cam2)])
    _ = cast, out
    return dict(frames=(F0, F1))
