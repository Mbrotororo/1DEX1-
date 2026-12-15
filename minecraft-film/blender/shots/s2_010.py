"""s2_010 · Вечер. Наказание (9,5 с = 228 кадров). Музыка «Impending Boom».

Закат. У двери башни яйца стоит Командор с ледяным копьём. 1DEX1 подходит,
голова опущена: он знает, за что. Командор молча поднимает копьё остриём
вверх, на вершину башни. 1DEX1 провожает копьё глазами до самой крыши
(камера тоже поднимается вдоль башни), потом смотрит на Командора:
серьёзно? Плечи поднимаются и падают — вздох. Он берёт фонарь со столбика у
двери и уходит в тёмный проём. Командор опускает копьё и смотрит ему вслед.

Дверь донжона: x 0..1, грань стены y = 14. Столбики x = -1 и x = 1 (y 13),
верх Z+1; на левом фонарь-блок, правый фонарь — предмет (берёт 1DEX1).
Солнце садится на востоке-северо-востоке (пресет dusk): дверь в тени,
персонажей обводит тёплый контровой свет справа.

Камеры: A — низко с юга, потом панорама вверх по башне за
копьём; B — от двери на лицо 1DEX1 (вздох, фонарь);
C — общий с юга: 1DEX1 с фонарём уходит в дверь, Командор смотрит вслед.
"""

import os

import bpy

from mcfilm import anim, character, cloth, items, look, paths, props3d, sets, sfx, world

F0, F1 = 1, 228

CMD_AT = (-0.85, 12.25)              # Командор левее двери
DEX_FROM = (1.5, 9.9)
DEX_AT = (1.6, 11.25)                # перед Командором (до столбика 1,5 м)
LANTERN_AT = (1.5, 13.25)            # на правом столбике (блок y 13..14, верх Z+1), у края
TAKE_AT = (1.85, 12.45)              # отсюда левая рука достаёт до ушка; до столбика 0,55 м —
                                     # повернуться на месте, не задев его рукой
DOOR_IN = (0.5, 16.2)

# Командор держит копьё стоймя сбоку, как стражник: предплечье в сторону,
# древко вертикально у плеча — остриё выше головы и не перед лицом
CMD_STAFF = {"arm_up.R": (15, -85, -15), "arm_lo.R": (-80, 0, 0),
             "arm_up.L": (15.5, 39, 47.9), "arm_lo.L": (-95, 0, 0), "chest": (-3, 0, 0)}
STAFF_TILT = 8                       # наклон копья в кулаке в позе CMD_STAFF
# остриём в небо: рука почти вертикально (regrip STAFF_TILT + 86)
CMD_POINT = {"arm_up.R": (-174, 0, -4), "arm_lo.R": (-2, 0, 0),
             "arm_up.L": (15.5, 39, 47.9), "arm_lo.L": (-95, 0, 0),
             "chest": (-6, 0, 0), "head": (-4, 0, 0)}
# 1DEX1: левая рука с фонарём чуть вперёд и в сторону
LANTERN_ARM = sets.LANTERN_ARM
GUILTY = {"head": (10, 0, 0), "chest": (4, 0, 0),
          "arm_up.R": (4, 0, 2), "arm_up.L": (4, 0, -2)}


def _near(cur, want):
    return cur + ((want - cur + 180.0) % 360.0 - 180.0)


def build():
    info = world.build(seed=7, frames=(F0, F1))
    Z = info["castle_z"]
    sc = bpy.context.scene

    camA = look.camera("CamA", lens=24, loc=(-0.2, 8.4, Z + 0.45))
    camB = look.camera("CamB", lens=40, loc=(0.3, 12.85, Z + 1.35))
    camC = look.camera("CamC", lens=30, loc=(3.6, 5.2, Z + 2.2))

    # ================= Командор =================
    cmd = sets.knight("Commander", sets.COMMANDER_SKIN, armor=None, weapon=None)
    cape = cloth.cape(cmd, wind=0.5, seed=5)
    props = os.path.join(paths.FILM, "props")
    c = anim.Anim(cmd)
    to_dex = anim.Anim.heading(DEX_AT[0] - CMD_AT[0], DEX_AT[1] - CMD_AT[1])
    c.place(F0, (*CMD_AT, Z), turn=to_dex)
    c.pose(F0, CMD_STAFF)                                 # поза до hold(): хват по ней
    bpy.context.scene.frame_set(F0)
    tri = items.build(os.path.join(props, "ice_trident.png"), px=0.068, grip=(3.0, 13.0),
                      obj_name="IceTrident")
    items.hold(cmd, tri, "R", tilt=STAFF_TILT)

    # ================= 1DEX1 =================
    dex = character.build("1DEX1", "skins/10_1dex1.png")
    axe = items.build("diamond_axe", obj_name="Axe_back")
    items.on_back(dex, axe, "axe")
    lan = props3d.lantern("Lantern")
    props3d.hold_lantern(dex, lan, "L")
    a = anim.Anim(dex)
    a.place(F0, (*DEX_FROM, Z), turn=anim.Anim.heading(DEX_AT[0] - DEX_FROM[0],
                                                      DEX_AT[1] - DEX_FROM[1]))
    a.face(F0, brows="sad", mouth=0.0)
    f = a.walk(F0, [(*DEX_FROM, Z), (*DEX_AT, Z)], speed=1.1, ease=0.3, extra=GUILTY)
    T_STOP = f
    to_cmd = _near(a._turn, anim.Anim.heading(CMD_AT[0] - DEX_AT[0], CMD_AT[1] - DEX_AT[1]))
    a.place(T_STOP + 6, turn=to_cmd)
    a.pose(T_STOP, "idle", extra=GUILTY)
    a.pose(T_STOP + 8, "idle", extra={"head": (8, 0, 0)})

    # --- Командор поднимает копьё ---
    T_UP = T_STOP + 2
    c.pose(T_UP, CMD_STAFF)
    sfx.rustle(T_UP + 4, c.rig, metal="netherite", vol=1.5)
    sfx.at(T_UP + 10, "item/trident/return", obj=c.rig, vol=0.25, pitch=1.2)   # копьё звенит
    items.regrip(tri, T_UP, 0)
    c.pose(T_UP + 8, {**CMD_POINT, "arm_up.R": (-110, 0, -6), "arm_lo.R": (-10, 0, 0)})
    items.regrip(tri, T_UP + 8, STAFF_TILT + 32)
    c.pose(T_UP + 14, CMD_POINT, easing="EASE_OUT")
    items.regrip(tri, T_UP + 14, STAFF_TILT + 86)
    c.face(T_UP, brows="angry")
    # 1DEX1 провожает копьё глазами — до крыши
    a.pose(T_UP + 6, "idle", extra={"head": (2, 0, 0)})
    a.pose(T_UP + 16, "idle", extra={"head": (-34, 4, 0), "chest": (-6, 0, 0)},
           easing="EASE_IN_OUT")
    a.pose(T_UP + 34, "idle", extra={"head": (-46, 6, 0), "chest": (-10, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_UP + 16, brows="up", mouth=0.15)
    a.face(T_UP + 34, brows="up", mouth=0.3)

    # --- B: «серьёзно?» — взгляд на Командора, вздох ---
    T_B = T_UP + 40
    a.pose(T_B + 4, "idle", extra={"head": (-3, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_B + 4, brows="one_up", mouth=0.0)
    T_SIGH = T_B + 14
    a.pose(T_SIGH, "idle", extra={"chest": (-8, 0, 0), "head": (-8, 0, 0),
                                  "arm_up.R": (-6, 0, -12), "arm_up.L": (-6, 0, 12),
                                  "drop": -0.6}, easing="EASE_IN_OUT")
    a.face(T_SIGH, brows="sad", mouth=0.05, lids=0.2)
    sfx.at(T_SIGH + 4, "synth/whoosh", obj=a.rig, vol=0.18, pitch=0.45)       # вздох
    a.pose(T_SIGH + 14, "idle", extra={"chest": (10, 0, 0), "head": (-2, 0, 0),
                                       "arm_up.R": (6, 0, 4), "arm_up.L": (6, 0, -4),
                                       "drop": 0.4}, easing="EASE_OUT")
    a.face(T_SIGH + 6, mouth=0.35)
    a.face(T_SIGH + 16, mouth=0.0, lids=0.45)
    a.face(T_SIGH + 24, lids=0.0)
    c.pose(T_SIGH + 6, CMD_POINT)
    c.pose(T_SIGH + 12, {**CMD_POINT, "head": (6, 0, -4)})

    # --- берёт фонарь и уходит в дверь ---
    T_GO = T_SIGH + 20
    f = a.walk(T_GO, [(*DEX_AT, Z), (*TAKE_AT, Z)], speed=1.3, ease=0.25)
    north = _near(a._turn, 180.0)
    a.place(f + 4, turn=north)
    REACH = {"arm_up.L": (-100, 0, -4), "arm_lo.L": (-6, 0, 0), "chest": (6, 0, 0),
             "head": (14, 0, 0)}
    # рука к фонарю поднимается согнутой (кисть у груди), потом вытягивается:
    # прямой рукой маятником снизу — сквозь столбик
    a.pose(f + 2, {"arm_up.L": (-75, 0, -4), "arm_lo.L": (-70, 0, 0)}, reset=False)
    a.pose(f + 4, "idle", extra=REACH)
    T_TAKE = f + 7
    props3d.lantern_rest(lan, (LANTERN_AT[0], LANTERN_AT[1], Z + 1.0 + 11 / 16 *
                               props3d.LANTERN_SCALE), until=T_TAKE)
    a.pose(T_TAKE + 6, "idle", extra={**LANTERN_ARM, "arm_up.L": (-40, 0, 9)})
    a.face(T_TAKE + 2, brows=0)
    props3d.lantern_sway(lan, T_TAKE, F1 + 10, amp=9.0, period=26, seed=3)
    # Командор опускает копьё, смотрит вслед
    c.pose(T_TAKE, CMD_POINT)
    items.regrip(tri, T_TAKE, STAFF_TILT + 86)
    c.pose(T_TAKE + 10, {**CMD_POINT, "arm_up.R": (-100, 0, -6), "arm_lo.R": (-10, 0, 0)})
    items.regrip(tri, T_TAKE + 10, STAFF_TILT + 22)
    c.pose(T_TAKE + 18, CMD_STAFF, easing="EASE_OUT")
    items.regrip(tri, T_TAKE + 18, 0)
    c.face(T_TAKE + 18, brows=0)
    T_WALK = T_TAKE + 10
    # дверь и проход между столбиками — 1 блок, а он в плечах 0,94 м: идёт ровно
    # посередине (x 0,5), фонарь — перед собой (светит в проём), не сбоку
    LANTERN_DOOR = {"arm_up.L": (-30, 0, -2), "arm_lo.L": (-80, 0, 0)}
    f = a.walk(T_WALK, [(*TAKE_AT, Z), (0.5, 12.15, Z), (0.5, 13.0, Z), (*DOOR_IN, Z)],
               speed=1.25, ease=0.25, turn_rate=300, override=LANTERN_DOOR)
    T_IN = f
    door = anim.Anim.heading(0.5 - CMD_AT[0], 14.0 - CMD_AT[1])
    c.place(T_WALK + 10, turn=to_dex)
    c.place(T_WALK + 26, turn=_near(to_dex, door))
    c.pose(T_WALK + 26, {**CMD_STAFF, "head": (0, -18, 0)})
    cloth.cape_swing(cape, T_WALK + 18, 0)
    cloth.cape_swing(cape, T_WALK + 30, 10)
    cloth.cape_swing(cape, F1, 4)

    a.life(F0, F1, seed=201, amount=0.6)
    c.life(F0, F1, seed=202, amount=0.5)
    a.finish()
    c.finish()

    # ================= свет =================
    sc2 = look.setup_render(res=(1280, 720), samples=16, frame_range=(F0, F1))
    sc2.eevee.volumetric_end = 900
    DUSK = dict(elev=3, azim=300)
    look.world("dusk", strength=0.2, **DUSK)
    look.sun("dusk", **DUSK)
    look.compositor(grade="warm", bloom=0.6, vignette=0.4)
    # облака подсвечены закатом снизу
    cl = bpy.data.materials.get("MC_Clouds")
    if cl:
        b = cl.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (1.0, 0.7, 0.58, 1)
        b.inputs["Emission Color"].default_value = (1.0, 0.5, 0.38, 1)
        b.inputs["Emission Strength"].default_value = 0.85
    # небо подсвечивает теневую сторону (лица в тени не уходят в черноту)
    look.area("SkyFill", (1.0, 4.0, Z + 6.0), (0.5, 12.5, Z + 1.5), size=10.0,
              power=900.0, color=(0.75, 0.72, 0.95), shadow=False)

    # ================= камеры =================
    # A: низко с юга (копьё у Командора слева от головы, не на лице), башня уходит
    # вверх; панорама вверх за копьём
    look.camera_move(camA, [
        (F0, (-0.2, 8.4, Z + 0.45), (0.0, 12.25, Z + 1.95), 24),
        (T_UP + 10, (-0.15, 8.45, Z + 0.45), (-0.1, 12.4, Z + 2.45), 24),
        (T_UP + 40, (0.2, 8.9, Z + 0.6), (0.4, 18.0, Z + 34.0), 22),
    ], ease="EASE_IN_OUT", shake=0.015, seed=81)
    # B: от двери — лицо 1DEX1, вздох, рука к фонарю
    look.camera_move(camB, [
        (T_B, (0.3, 12.85, Z + 1.35), (1.6, 11.25, Z + 1.6), 40),
        (T_GO + 4, (0.32, 12.85, Z + 1.36), (1.62, 11.3, Z + 1.58), 42),
    ], ease="EASE_IN_OUT", shake=0.015, seed=82)
    # C: общий с юга — уходит в тёмный проём, фонарь качается
    look.camera_move(camC, [
        (T_GO + 4, (3.7, 5.3, Z + 2.2), (1.0, 12.6, Z + 1.6), 30),
        (T_WALK, (3.6, 5.2, Z + 2.2), (0.6, 13.0, Z + 2.0), 30),
        (F1, (3.2, 6.0, Z + 2.6), (0.4, 14.0, Z + 2.4), 32),
    ], ease="EASE_IN_OUT", shake=0.015, seed=83)
    for fr, cam in ((F0, camA), (T_B, camB), (T_GO + 4, camC)):
        m = sc.timeline_markers.new(f"cut_{fr}", frame=fr)
        m.camera = cam
    sc.camera = camA
    print(f"s2_010: stop={T_STOP} up={T_UP} B={T_B} sigh={T_SIGH} go={T_GO} take={T_TAKE} "
          f"walk={T_WALK} in={T_IN}")
    return dict(frames=(F0, F1))
