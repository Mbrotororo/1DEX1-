"""s7_100 · Яйцо выбрало (10 с = 240 кадров). Конец сцены 7.

A (1–84): спереди, вдвоём: 1DEX1 убирает топор за спину, осторожно берёт её
   ладонь со своего плеча, опускает и отпускает. Выхватывает топор снова и
   делает шаг к краю — к замку.
B (85–160): крупно Хранительница: она смотрит на яйцо — будто спрашивает его.
   Яйцо теплеет, фиолетовые искры над ним вспыхивают ярче.
C (161–240): крупно яйцо под его рукой: стук сердца, свет — и трещина,
   вторая, третья. Свет бьёт из трещин.
"""

import math

from mcfilm import look, particles, props3d, sfx
from shots import s5_common as S5
from shots import s6_common as S6
from shots import s7_common as S7
from shots import s7_out as SO
from shots.s7_080 import (DEX, EGG, HAND_ON, K1, TO_CASTLE, dex_on_ledge,
                          keeper_on_ledge)

F0, F1 = 1, 240
CUT_B, CUT_C = 85, 161
FL = SO.FLOOR
BASE = {**EGG, "arm_up.R": (-42, 0, -12), "arm_lo.R": (-22, 0, 0)}
FREE_R = {**EGG, "arm_up.R": (0, 0, -3), "arm_lo.R": (0, 0, 0)}
T_SHEATHE = 6
T_TAKE = 26                     # его ладонь на её руке
T_DOWN = 44                     # опустил её руку
T_LET = 52                      # отпустил
T_DRAW = 56
T_STEP = 72
CRACKS = (198, 208, 216, 224)


def build():
    O = SO.outside(F0, F1)
    sc = O["scene"]
    cams = {n: look.camera(f"Cam{n}", lens=30, loc=(0, 0, 0)) for n in "ABC"}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_C, cams["C"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)
    SO.castle_fires(O, F0, F1, view=view)
    fx, fy = math.sin(math.radians(TO_CASTLE)), -math.cos(math.radians(TO_CASTLE))
    rx, ry = fy, -fx
    DEX2 = (DEX[0] + fx * 0.45, DEX[1] + fy * 0.45)

    # ================= 1DEX1 =================
    a, _ = dex_on_ledge(F0, F1)
    a.pose(F0, "idle", extra={**BASE, "chest": (2, 0, 0), "head": (-7, 0, 0)})
    a.face(F0, brows="angry", mouth=0.0, lids=0.3)
    # топор — за спину (правая рука свободна)
    f = S5.sheathe_axe(a, T_SHEATHE, base="idle", extra={**EGG, "head": (-6, -10, 0)})
    a.pose(f, "idle", extra={**FREE_R, "head": (2, -30, 0)}, easing="EASE_IN_OUT")
    # правая ладонь — на её руку у себя на плече
    TAKE = {**EGG, "arm_up.R": (-128, 0, 34), "arm_lo.R": (-96, 0, 0), "head": (6, -36, 0),
            "chest": (2, -8, 0)}
    a.pose(T_TAKE, "idle", extra=TAKE, easing="EASE_IN_OUT")
    a.face(T_TAKE, brows="up", mouth=0.0, lids=0.35)
    a.pose(T_TAKE + 8, "idle", extra=TAKE)
    # опускает её руку между ними
    DOWN = {**EGG, "arm_up.R": (-40, 0, 20), "arm_lo.R": (-40, 0, 0), "head": (14, -40, 0),
            "chest": (2, -10, 0)}
    a.pose(T_DOWN, "idle", extra=DOWN, easing="EASE_IN_OUT")
    a.pose(T_LET, "idle", extra={**FREE_R, "head": (4, -34, 0)}, easing="EASE_IN_OUT")
    a.face(T_LET, brows=0, mouth=0.0, lids=0.3)
    # снова топор в руку — и шаг к замку
    f = S7.draw_axe_at(a, T_DRAW, base="idle", extra={**EGG, "head": (-6, 0, 0)}, settle=12)
    a.face(T_DRAW + 4, brows="angry", mouth=0.0, lids=0.25)
    a.pose(T_STEP, "idle", extra={**BASE, "chest": (4, 0, 0), "head": (-8, 0, 0)},
           easing="EASE_IN_OUT")
    a.place(T_STEP, (DEX[0], DEX[1], FL))
    a.place(T_STEP + 10, (DEX2[0], DEX2[1], FL))
    a.pose(T_STEP + 5, "idle", extra={**BASE, "leg_up.R": (-26, 0, 0), "leg_lo.R": (20, 0, 0),
                                      "leg_up.L": (12, 0, 0), "chest": (6, 0, 0)},
           easing="EASE_IN_OUT")
    a.pose(T_STEP + 10, "idle", extra={**BASE, "chest": (4, 0, 0), "head": (-8, 0, 0)},
           easing="EASE_IN_OUT")
    sfx.mark(a.rig, T_STEP + 5, "step", amp=0.7)
    sfx.mark(a.rig, T_STEP + 10, "step", amp=0.6)
    # смотрит на яйцо: оно теплеет
    a.pose(150, "idle", extra={**BASE, "chest": (8, 4, 0), "head": (30, 24, 0)},
           easing="EASE_IN_OUT")
    a.face(150, brows="up", mouth=0.0, lids=0.4)
    a.pose(200, "idle", extra={**BASE, "chest": (6, 4, 0), "head": (34, 26, 0)},
           easing="EASE_IN_OUT")
    a.face(202, brows="up", mouth=0.3, lids=0.0)
    a.pose(F1, "idle", extra={**BASE, "chest": (-2, 4, 0), "head": (28, 26, 0)})
    a.life(F0, F1, seed=7101, amount=0.15, gaze=False)
    a.finish()
    egg, egg_li = S7.held_egg(a, F0, loc=S7.EGG_AT_LEFT, power=10.0)

    # ================= Хранительница =================
    k = keeper_on_ledge(F0, K1, TO_CASTLE)
    S = S6.STAFF_ACROSS
    k.pose(F0, "idle", extra={**S, **HAND_ON, "head": (-6, 28, 0)})
    k.face(F0, brows=0, mouth=0.0, lids=0.3)
    k.pose(T_TAKE, "idle", extra={**S, **HAND_ON, "head": (4, 34, 0)}, easing="EASE_IN_OUT")
    k.face(T_TAKE + 4, brows="up", mouth=0.0, lids=0.2)
    k.pose(T_DOWN, "idle", extra={**S, "arm_up.L": (-30, 0, 30), "arm_lo.L": (-30, 0, 0),
                                  "head": (10, 32, 0)}, easing="EASE_IN_OUT")
    k.pose(T_LET + 10, "idle", extra={**S, "head": (6, 26, 0)}, easing="EASE_IN_OUT")
    # смотрит на яйцо — спрашивает его
    k.pose(104, "idle", extra={**S, "chest": (8, 8, 0), "head": (24, 40, 6)},
           easing="EASE_IN_OUT")
    k.face(104, brows="one_up", mouth=0.0, lids=0.3)
    k.blink(126)
    k.pose(150, "idle", extra={**S, "chest": (8, 8, 0), "head": (24, 42, 10)},
           easing="EASE_IN_OUT")
    k.face(160, brows="up", mouth=0.2, lids=0.0)                 # яйцо отвечает
    k.pose(F1, "idle", extra={**S, "chest": (6, 8, 0), "head": (20, 40, 6)})
    k.life(F0, F1, seed=7102, amount=0.18, gaze=False)
    k.finish()

    # ================= яйцо: теплеет, искры, сердце, трещины =================
    S7.egg_glow(egg, egg_li, [(F0, 2.2, 10.0), (110, 2.4, 11.0), (150, 5.0, 26.0),
                              (190, 7.0, 40.0)])
    props3d.egg_heartbeat(egg, egg_li, [172, 184, 194], base=7.0, peak=14.0,
                          light_base=40.0, light_peak=80.0)
    S7.egg_glow(egg, egg_li, [(CRACKS[0], 9.0, 60.0), (CRACKS[-1] + 2, 16.0, 150.0),
                              (F1, 18.0, 170.0)])
    S7.egg_cracks(egg, CRACKS, seed=7103)
    for i, fr in enumerate(range(112, F1, 7)):
        sc.frame_set(fr)
        p = egg.matrix_world.translation
        particles.burst(f"EggSparks{i}", (p.x, p.y, p.z + 0.35), fr, kind="portal",
                        count=4 + i // 3, speed=(0.3, 0.9), life=(14, 26), size=(0.07, 0.03),
                        gravity=1.2, camera=view, seed=7104 + i, radius=0.25)
    for fr in CRACKS:
        sc.frame_set(fr)
        p = egg.matrix_world.translation
        particles.burst(f"CrackFlash{fr}", (p.x, p.y, p.z + 0.25), fr, kind="light",
                        count=6, speed=(0.6, 1.6), life=(6, 12), size=(0.1, 0.03),
                        gravity=0.0, camera=view, seed=fr, radius=0.15)
    for f in (172, 184, 194):
        sfx.at(f, "synth/thud", obj=egg, vol=0.5, pitch=0.6)
    sfx.at(F0, "synth/wind", vol=0.3, flat=True, var=0.0, dur=10.5)

    # ================= камеры =================
    mid = ((DEX[0] + K1[0]) / 2, (DEX[1] + K1[1]) / 2)
    look.camera_move(cams["A"], [
        (F0, (mid[0] + fx * 2.6 - 0.2, mid[1] + fy * 2.6, FL + 1.5), (mid[0], mid[1], FL + 1.3), 30),
        (CUT_B - 1, (mid[0] + fx * 2.9 + 0.1, mid[1] + fy * 2.9, FL + 1.5),
         (mid[0] + fx * 0.3, mid[1] + fy * 0.3, FL + 1.3), 28),
    ], shake=0.005, seed=7105)
    keye = (K1[0], K1[1], FL + 1.55)
    look.camera_move(cams["B"], [
        (CUT_B, (K1[0] + fx * 2.2 - rx * 0.7, K1[1] + fy * 2.2 - ry * 0.7, FL + 1.45), keye, 35),
        (CUT_C - 1, (K1[0] + fx * 2.0 - rx * 0.65, K1[1] + fy * 2.0 - ry * 0.65, FL + 1.45), keye, 37),
    ], shake=0.004, seed=7106)
    sc.frame_set(190)
    ep = egg.matrix_world.translation.copy()
    lx, ly = -rx, -ry                                  # влево от него
    look.camera_move(cams["C"], [
        (CUT_C, (ep.x + fx * 1.25 + lx * 0.75, ep.y + fy * 1.25 + ly * 0.75, ep.z + 0.4),
         (ep.x - lx * 0.12, ep.y - ly * 0.12, ep.z + 0.22), 35),
        (F1, (ep.x + fx * 1.0 + lx * 0.6, ep.y + fy * 1.0 + ly * 0.6, ep.z + 0.36),
         (ep.x - lx * 0.1, ep.y - ly * 0.1, ep.z + 0.2), 38),
    ], shake=0.006, seed=7107)
    _ = egg_li
    SO.far_clip()
    return dict(frames=(F0, F1))
