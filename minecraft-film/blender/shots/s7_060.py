"""s7_060 · Обрыв (7 с = 168 кадров). Музыка «Movement Proposition» (снова).

A (1–46): снаружи, ночь: из устья тоннеля в скале с грохотом и искрами
   вылетают две вагонетки. Красная луна заливает скалу.
B (47–69): из-за плеча 1DEX1: рельсы впереди обрываются над пропастью, за
   ней — замок под луной. Он оборачивается на Хранительницу, хватает яйцо.
C (70–99): сбоку, у края: оба прыгают из вагонеток на траву и кувыркаются;
   пустые вагонетки за их спинами срываются с обрыва.
D (100–168): из-за спин героев: вагонетки кувыркаются вниз и тонут в
   тумане долины; далеко внизу — глухой удар. Герои поднимаются и смотрят
   на замок.
"""

import math

import bpy

from mcfilm import look, particles, sfx
from shots import s5_common as S5
from shots import s6_common as S6
from shots import s7_common as S7
from shots import s7_out as SO

F0, F1 = 1, 168
V8 = 8.0
Y0 = 157.0                      # y Cart1 в F0 (в глубине тоннеля)
CUT_B, CUT_C, CUT_D = 47, 70, 100
T_SEE = 50                      # видит обрыв
T_GRAB = 66                     # яйцо в руке
T_JUMP = 70                     # оба прыгают (отрыв — T_JUMP + 3)
N_AIR = 10
X = SO.AXIS_X
FL = SO.FLOOR
PEEK_A = (43.3, 127.8, SO.FLOOR)   # 1DEX1 у самого края
PEEK_K = (41.9, 128.1, SO.FLOOR)   # Хранительница рядом


def build():
    O = SO.outside(F0, F1)
    sc = O["scene"]
    tr = O["track"]
    c1, c2, s_of, edges = SO.carts(F0, F1, tr, y0=Y0, speeds=[(F0, V8), (F1, V8)])
    S7.cart_sound(c1, F0, 90, s_of)
    sfx.at(30, "minecart/base", obj=c1, vol=1.0, pitch=1.15, dur=2.0)
    egg_c, egg_cl = S7.egg_in_cart(c1, F0, power=12.0)

    def sf2(f):
        return s_of(f) - S7.CART_GAP

    f_lift = T_JUMP + 2

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=SO.rider_pos(s_of(F0), tr), turn=0.0)
    S7.axe_in_hand_from_start(a, F0)
    SO.ride_rider(a, tr, s_of, F0, f_lift)
    FREE = {"arm_up.L": (-30, 0, 12), "arm_lo.L": (-60, 0, 0)}
    READY = {"arm_up.R": (-40, 0, -14), "arm_lo.R": (-10, 0, 0)}
    a.pose(F0, "kneel", extra={**READY, **FREE, "chest": (-6, 22, 0), "head": (-8, 50, 0)})
    a.face(F0, brows="down", mouth=0.0, lids=0.1)
    # вылетели наружу: ветер, свет луны — смотрит вперёд
    a.pose(34, "kneel", extra={**READY, **FREE, "chest": (4, 0, 0), "head": (-6, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(36, brows=0, mouth=0.0, lids=0.2)
    # видит обрыв: глаза на пол-лица, привстал
    a.pose(T_SEE + 2, "kneel", extra={**READY, **FREE, "chest": (-10, 0, 0), "head": (2, 0, 0)},
           easing="EASE_OUT")
    a.face(T_SEE + 1, brows="up", mouth=0.5, lids=0.0)
    for side in "RL":
        a.bone_scale(f"eye.{side}", T_SEE, (1, 1, 1))
        a.bone_scale(f"eye.{side}", T_SEE + 2, (0.6, 0.6, 0.6))
        a.bone_scale(f"eye.{side}", T_JUMP + 6, (0.6, 0.6, 0.6))
        a.bone_scale(f"eye.{side}", T_JUMP + 12, (1, 1, 1))
    # оборачивается к Хранительнице: «прыгай!»
    a.pose(58, "kneel", extra={**READY, **FREE, "chest": (-4, -30, 0), "head": (-6, -70, 0)},
           easing="EASE_IN_OUT")
    a.face(58, brows="angry", mouth=0.7, lids=0.0)
    # хватает яйцо со дна
    a.pose(T_GRAB - 1, "kneel", extra={**READY, "chest": (34, 0, 0), "head": (-30, 0, 0),
                                       "arm_up.L": (-40, 0, 10), "arm_lo.L": (-30, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_GRAB, brows="angry", mouth=0.2, lids=0.0)
    EGG = {**S7.EGG_LEFT, **READY}
    a.pose(T_JUMP, "kneel", extra={**EGG, "chest": (14, 0, 0), "head": (-8, 0, 0)},
           easing="EASE_IN_OUT")
    # прыжок вбок-вперёд (по инерции) на траву, разворот в полёте, кувырок
    a._loc = SO.rider_pos(s_of(f_lift), tr)
    land = (X + 2.9, a._loc[1] - V8 * N_AIR / 24.0, FL)
    roll_turn = 62.0
    S5.side_hop(a, T_JUMP, land, height=0.75, n_air=N_AIR, extra=EGG)
    a.place(f_lift, turn=0.0)
    a.place(f_lift + N_AIR, turn=roll_turn)
    a.face(f_lift + 2, brows="angry", mouth=0.8, lids=0.0)
    f_roll = f_lift + N_AIR + 1
    end = a.roll(f_roll, dist=2.0, dur=14)
    a.face(f_roll + 14, brows="up", mouth=0.3, lids=0.0)
    # на коленях у края: смотрит, как падают вагонетки
    a.pose(end, "kneel", extra={**EGG, "chest": (22, -10, 0), "head": (16, -16, 0)},
           easing="EASE_IN_OUT")
    a.place(end, turn=roll_turn)
    # подполз к самому краю и смотрит вниз, в пропасть
    a.pose(end + 10, "kneel", extra={**EGG, "chest": (34, 0, 0), "head": (34, 0, 0)},
           easing="EASE_IN_OUT")
    a.place(end + 10, PEEK_A, turn=-8.0)
    a.face(end + 12, brows="up", mouth=0.2, lids=0.0)
    a.blink(134)
    a.pose(140, "kneel", extra={**EGG, "chest": (38, 0, 0), "head": (40, 0, 4)},
           easing="EASE_IN_OUT")
    # выдохнул; поднимает взгляд — туда, где замок
    a.face(152, brows="down", mouth=0.0, lids=0.2)
    a.pose(160, "kneel", extra={**EGG, "chest": (20, -12, 0), "head": (-6, -20, 0)},
           easing="EASE_IN_OUT")
    a.pose(F1, "kneel", extra={**EGG, "chest": (18, -12, 0), "head": (-8, -22, 0)})
    a.life(F0, F1, seed=7061, amount=0.15, gaze=False)
    a.finish()
    egg, egg_li = S7.egg_pick_up(a, egg_c, egg_cl, c1, T_GRAB, loc=S7.EGG_LOW)
    S7.egg_move(egg, a, [(T_GRAB, S7.EGG_LOW), (T_JUMP, S7.EGG_AT_LEFT)])

    # ================= Хранительница =================
    k = S6.keeper(frame=F0, loc=SO.rider_pos(sf2(F0), tr), turn=0.0)
    SO.ride_rider(k, tr, sf2, F0, f_lift)
    k.pose(F0, "crouch", extra={**S6.STAFF_ACROSS, "chest": (8, 0, 0), "head": (-6, 0, 0)})
    k.face(F0, brows=0, lids=0.3)
    k.pose(T_SEE + 4, "crouch", extra={**S6.STAFF_ACROSS, "chest": (-6, 0, 0), "head": (0, 0, 0)},
           easing="EASE_OUT")
    k.face(T_SEE + 4, brows="up", mouth=0.4, lids=0.0)
    k.pose(62, "crouch", extra={**S6.STAFF_ACROSS, "chest": (6, 0, 0), "head": (-4, 0, 0)},
           easing="EASE_IN_OUT")
    k.face(62, brows="angry", mouth=0.0, lids=0.0)       # кивнула: прыгаем
    k._loc = SO.rider_pos(sf2(f_lift), tr)
    kland = (X + 2.5, k._loc[1] - V8 * N_AIR / 24.0, FL)
    S5.side_hop(k, T_JUMP, kland, height=0.7, n_air=N_AIR, extra=S6.STAFF_ACROSS)
    k.place(f_lift, turn=0.0)
    k.place(f_lift + N_AIR, turn=roll_turn - 8)
    kend = k.roll(f_roll + 1, dist=1.8, dur=14)
    k.pose(kend, "crouch", extra={**S6.STAFF_ACROSS, "chest": (16, -6, 0),
                                   "head": (20, -10, 0)}, easing="EASE_IN_OUT")
    k.place(kend, turn=roll_turn - 8)
    k.pose(kend + 12, "crouch", extra={**S6.STAFF_ACROSS, "chest": (30, 0, 0),
                                        "head": (30, 0, 0)}, easing="EASE_IN_OUT")
    k.place(kend + 12, PEEK_K, turn=6.0)
    k.face(kend + 12, brows="up", mouth=0.2, lids=0.1)
    k.pose(150, "crouch", extra={**S6.STAFF_ACROSS, "chest": (24, 8, 0), "head": (6, 30, 0)},
           easing="EASE_IN_OUT")                     # смотрит на него
    k.face(150, brows=0, mouth=0.0, lids=0.25)
    k.pose(F1, "crouch", extra={**S6.STAFF_ACROSS, "chest": (24, 8, 0), "head": (6, 32, 0)})
    k.life(F0, F1, seed=7062, amount=0.2, gaze=False)
    k.finish()

    # ================= камеры =================
    cams = {n: look.camera(f"Cam{n}", lens=24, loc=(0, 0, 0)) for n in "ABCD"}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_C, cams["C"]), (CUT_D, cams["D"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)

    # искры у края, когда колёса срываются; искры из-под колёс в устье
    for cart, seed in ((c1, 7063), (c2, 7064)):
        fe = edges[cart.name]
        if fe is not None:
            SO.edge_sparks(f"Edge_{cart.name}", X, int(round(fe)), camera=view, seed=seed)
    for i, f in enumerate(range(28, 44, 2)):
        y = tr.pos(s_of(f)).y
        particles.burst(f"MouthSparks_{i}", (X + 0.45, y, FL + 0.08), f, kind="spark", count=3,
                        speed=(1.0, 3.0), life=(4, 9), size=(0.05, 0.02), gravity=-6.0,
                        camera=view, seed=7065 + i, radius=0.1)
    # далеко внизу: удар и обломки в тумане
    sfx.at(162, "random/explode2", pos=(X, 100.0, 20.0), vol=0.25, pitch=0.7, reach=4.0)
    sfx.at(164, "dig/wood", pos=(X, 100.0, 20.0), vol=0.25, pitch=0.8, reach=4.0)
    sfx.at(F0, "synth/wind", vol=0.35, flat=True, var=0.0, dur=7.5)

    # A: с площадки на устье: вагонетки вылетают из темноты
    look.camera_move(cams["A"], [
        (F0, (44.2, 133.5, FL + 0.7), (X, 147.0, FL + 1.6), 30),
        (CUT_B - 1, (44.0, 134.0, FL + 0.6), (X, 142.5, FL + 1.0), 30),
    ], shake=0.01, seed=7066)
    # B: из-за плеча 1DEX1 вперёд: рельсы обрываются, за пропастью — замок
    tgtB = look.camera_move(cams["B"], [
        (CUT_B, (-1.15, -1.35, 2.05), (20.0, 40.0, 116.0), 24),
        (CUT_C - 1, (-1.1, -1.2, 1.95), (20.0, 40.0, 116.0), 26),
    ], shake=0.015, seed=7067)
    S7.on_cart(cams["B"], c1)
    _ = tgtB
    # C: сбоку у края (над пропастью): прыжок и кувырок к камере
    look.camera_move(cams["C"], [
        (CUT_C, (46.6, 127.4, FL + 0.9), (40.2, 131.2, FL + 0.5), 22),
        (CUT_D - 1, (46.8, 127.2, FL + 0.85), (41.5, 130.0, FL + 0.4), 22),
    ], shake=0.006, seed=7068)
    # D: из-за спин: вагонетки падают в туман; потом — на замок и луну
    # D: над пропастью, чуть ниже края: вагонетки пролетают мимо и тонут внизу,
    #    потом камера поднимается к героям, заглянувшим за край
    camD = (42.3, 124.3, FL - 1.0)
    look.camera_move(cams["D"], [
        (CUT_D, camD, (39.6, 125.2, FL - 1.0), 22),
        (118, (42.3, 124.3, FL - 1.1), (39.5, 117.0, FL - 12.0), 22),
        (138, (42.35, 124.35, FL - 1.2), (39.5, 112.0, FL - 30.0), 24),
        (160, (42.5, 124.6, FL - 1.0), (42.7, 127.7, FL + 0.9), 24),
        (F1, (42.55, 124.7, FL - 0.95), (42.8, 127.8, FL + 0.95), 24),
    ], shake=0.01, seed=7069)
    _ = math, bpy
    SO.far_clip()
    return dict(frames=(F0, F1))
