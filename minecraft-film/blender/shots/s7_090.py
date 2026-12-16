"""s7_090 · Выбор (10 с = 240 кадров). Музыка: тихая струнная, одна нота.

A (1–96): снизу, близко: алмазный топор медленно крутится у 1DEX1 в руке,
   над ним — его лицо; он долго смотрит на горящий замок.
B (97–170): крупно лицо: замок… потом тропа (влево)… потом яйцо (вниз)…
   и снова замок. Её рука у него на плече.
C (171–240): общий из-за спин: две маленькие фигуры на краю скалы, за
   пропастью горит замок под красной луной.
"""

import math

from mcfilm import fidget, look, sfx
from shots import s6_common as S6
from shots import s7_common as S7
from shots import s7_out as SO
from shots.s7_080 import (DEX, EGG, HAND_ON, K1, TO_CASTLE, dex_on_ledge,
                          keeper_on_ledge)

F0, F1 = 1, 240
CUT_B, CUT_C = 97, 171
FL = SO.FLOOR
BASE = {**EGG, "arm_up.R": (-42, 0, -12), "arm_lo.R": (-22, 0, 0)}

if "twirl_slow" not in fidget.MOVES:
    dur, keys = fidget.MOVES["twirl"]
    fidget.MOVES["twirl_slow"] = (int(dur * 1.9), keys)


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

    # ================= 1DEX1 =================
    a, _ = dex_on_ledge(F0, F1)
    a.pose(F0, "idle", extra={**BASE, "chest": (2, -4, 0), "head": (4, -26, 0)})
    a.face(F0, brows="up", mouth=0.0, lids=0.2)
    a.pose(10, "idle", extra={**BASE, "chest": (2, 0, 0), "head": (-6, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(12, brows="down", mouth=0.0, lids=0.3)
    # (10–96 — руки и голова свободны: топор крутится, см. fidget ниже)
    a.blink(70)
    # B: замок … тропа … яйцо … замок
    a.pose(112, "idle", extra={**BASE, "chest": (2, 0, 0), "head": (-8, 2, 0)},
           easing="EASE_IN_OUT")
    a.pose(124, "idle", extra={**BASE, "chest": (0, 18, 0), "head": (-4, 52, 0)},
           easing="EASE_IN_OUT")
    a.face(124, brows="up", mouth=0.0, lids=0.15)
    a.pose(136, "idle", extra={**BASE, "chest": (0, 18, 0), "head": (-4, 50, 0)},
           easing="EASE_IN_OUT")
    a.pose(148, "idle", extra={**BASE, "chest": (8, 6, 0), "head": (32, 26, 0)},
           easing="EASE_IN_OUT")
    a.face(148, brows="up", mouth=0.0, lids=0.45)                  # яйцо
    a.blink(156)
    a.pose(160, "idle", extra={**BASE, "chest": (8, 6, 0), "head": (34, 28, 0)},
           easing="EASE_IN_OUT")
    a.pose(170, "idle", extra={**BASE, "chest": (2, 0, 0), "head": (-6, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(168, brows="angry", mouth=0.0, lids=0.3)                # замок
    a.pose(F1, "idle", extra={**BASE, "chest": (2, 0, 0), "head": (-7, 0, 0)})
    fidget.weapon_idle(a, a.axe_hand, 10, 100, side="R", seed=7090, moves=["twirl_slow"],
                       carries=(), first=(4, 6), gap=(60, 80))
    a.life(F0, F1, seed=7091, amount=0.15, gaze=False)
    a.finish()
    egg, egg_li = S7.held_egg(a, F0, loc=S7.EGG_AT_LEFT, power=10.0)
    S7.egg_glow(egg, egg_li, [(140, 2.2, 10.0), (150, 4.0, 16.0), (162, 2.6, 11.0)])

    # ================= Хранительница =================
    k = keeper_on_ledge(F0, K1, TO_CASTLE)
    S = S6.STAFF_ACROSS
    k.pose(F0, "idle", extra={**S, **HAND_ON, "head": (-4, 30, 0)})
    k.face(F0, brows="up", mouth=0.0, lids=0.15)
    k.pose(60, "idle", extra={**S, **HAND_ON, "head": (-4, 26, 0)}, easing="EASE_IN_OUT")
    k.pose(130, "idle", extra={**S, **HAND_ON, "head": (-6, 30, 0)}, easing="EASE_IN_OUT")
    k.face(150, brows=0, mouth=0.0, lids=0.3)
    k.pose(F1, "idle", extra={**S, **HAND_ON, "head": (-6, 28, 0)})
    k.life(F0, F1, seed=7092, amount=0.18, gaze=False)
    k.finish()

    sfx.at(F0, "synth/wind", vol=0.3, flat=True, var=0.0, dur=10.5)

    # ================= камеры =================
    fx, fy = math.sin(math.radians(TO_CASTLE)), -math.cos(math.radians(TO_CASTLE))
    rx, ry = fy, -fx                                   # вправо от него
    hand = (DEX[0] + rx * 0.33 + fx * 0.25, DEX[1] + ry * 0.33 + fy * 0.25)
    lx, ly = -rx, -ry                                  # влево от него
    look.camera_move(cams["A"], [
        (F0, (DEX[0] + fx * 1.35 + lx * 0.55, DEX[1] + fy * 1.35 + ly * 0.55, FL + 0.7),
         (hand[0] + lx * 0.1, hand[1] + ly * 0.1, FL + 1.15), 28),
        (CUT_B - 1, (DEX[0] + fx * 1.25 + lx * 0.5, DEX[1] + fy * 1.25 + ly * 0.5, FL + 0.72),
         (hand[0] + lx * 0.1, hand[1] + ly * 0.1, FL + 1.22), 28),
    ], shake=0.004, seed=7093)
    eye = (DEX[0], DEX[1], FL + 1.55)
    look.camera_move(cams["B"], [
        (CUT_B, (DEX[0] + fx * 2.0 + 0.45, DEX[1] + fy * 2.0, FL + 1.45), eye, 34),
        (CUT_C - 1, (DEX[0] + fx * 1.8 + 0.4, DEX[1] + fy * 1.8, FL + 1.47), eye, 36),
    ], shake=0.004, seed=7094)
    c0 = (46.8, 134.6, FL + 3.0)
    c1 = (46.2, 133.4, FL + 2.7)
    look.camera_move(cams["C"], [
        (CUT_C, c0, SO.moon_cam_target(c0, k=0.2), 26),
        (F1, c1, SO.moon_cam_target(c1, k=0.2), 30),
    ], shake=0.004, seed=7095)
    _ = egg
    SO.far_clip()
    return dict(frames=(F0, F1))
