"""s4_060 · Колокол (6 с = 144 кадра).

Белый, не отводя глаз от леса, хватает подошедшего 1DEX1 за плечо и резко
показывает на колокол. 1DEX1 бежит по стене, подпрыгивает и бьёт в
колокол — звон над замком.

Камеры: A — с дорожки с востока: Белый в бойнице в профиль, рука
показывает прямо в камеру; B — от колокола навстречу: 1DEX1 бежит, удар.
"""

import math

from mcfilm import anim, look, props3d, sfx

from shots import s4_common as S4
from shots.s4_050 import CRENEL

F0, F1 = 1, 144
T_GRAB = 14
T_POINT = 30
T_RUN = 46
T_CUT = 50


def build():
    env = S4.night(F0, F1)
    Z = env["Z"]
    top = Z + S4.WALK
    body, _br = S4.bell(Z)

    fdx, fdy = S4.FOREST[0] - CRENEL[0], S4.FOREST[1] - CRENEL[1]
    to_forest = anim.Anim.heading(fdx, fdy)
    to_forest = 180.0 + (((to_forest - 180.0) + 180) % 360 - 180)

    # --- Белый в бойнице, лицом к лесу ---
    w = S4.white(Z)
    w.place(F0, (CRENEL[0], CRENEL[1], top), turn=to_forest)
    w.pose(F0, "idle", extra={"head": (8, -4, 0), "chest": (4, 0, 0)})
    w.face(F0, brows="angry")
    w.lids(F0, 0.42)
    # 1DEX1 справа-сзади (запад): правой — за его плечо; левой — на колокол
    # (восток у Белого слева). Глаза — на лесу: голова против корпуса.
    grab = {"arm_up.R": (-32, 0, -58), "arm_lo.R": (-34, 0, 0), "head": (8, -4, 0)}
    w.pose(T_GRAB, "idle", extra=grab, easing="EASE_OUT")
    point = dict(grab, **{"chest": (0, -22, 0), "head": (8, 18, 0),
                          "arm_up.L": (-64, 0, 70), "arm_lo.L": (-2, 0, 0)})
    w.pose(T_POINT, "idle", extra=point, easing="EASE_OUT")
    w.pose(T_POINT + 4, "idle", extra=dict(point, **{"arm_up.L": (-60, 0, 70)}))
    w.pose(T_RUN + 10, "idle", extra={"head": (8, -4, 0), "chest": (4, 0, 0)},
           easing="EASE_IN_OUT")
    w.pose(F1, "idle", extra={"head": (10, -6, 0), "chest": (6, 0, 0)})
    w.life(F0, F1, seed=460, amount=0.2, blinks=False, gaze=False)
    w.finish()
    sfx.at(T_GRAB, "step/cloth1", obj=w.rig, vol=0.5)

    # --- 1DEX1: подошёл слева-сзади, его хватают за плечо; бежит к колоколу ---
    fwd = (math.sin(math.radians(to_forest)), -math.cos(math.radians(to_forest)))
    right = (-math.cos(math.radians(to_forest)), -math.sin(math.radians(to_forest)))
    p0 = (CRENEL[0] + right[0] * 0.75 - fwd[0] * 0.55,
          CRENEL[1] + right[1] * 0.75 - fwd[1] * 0.55, top)
    d = S4.dex(Z, pie=False)
    d.place(F0, p0, turn=to_forest - 20)
    d.pose(F0, "idle", extra={"head": (-6, 0, 0)})
    d.face(F0, brows="up", mouth=0.1)
    d.pose(T_GRAB + 2, "idle", extra={"head": (-4, 28, 0), "chest": (0, 8, 0)},
           easing="EASE_OUT")                           # вздрогнул: на руку Белого
    d.face(T_GRAB + 2, brows="up", mouth=0.4)
    d.pose(T_POINT + 6, "idle", extra={"head": (-2, -60, 0), "chest": (0, -16, 0)},
           easing="EASE_OUT")                           # туда, куда показали (восток)
    d.face(T_POINT + 8, brows="angry", mouth=0.0)
    run_to = (S4.BELL[0] - 0.62, -34.55, top)
    d.place(T_RUN - 4, turn=d._turn)
    t = d.walk(T_RUN, [p0, (p0[0] + 0.7, -34.35, top), (36.4, -34.35, top), run_to],
               speed=5.2, ease=0.15,
               turn_rate=900)
    # прыжок и удар ладонью по колоколу
    d.place(t, turn=90.0)
    windup = {"arm_up.R": (-120, 0, -30), "arm_lo.R": (-70, 0, 0), "chest": (-6, 0, 0),
              "head": (-20, 0, 0)}
    d.pose(t, "crouch", extra=windup, easing="EASE_OUT")
    T_HIT = t + 9
    hit = {"arm_up.R": (-158, 0, -8), "arm_lo.R": (-8, 0, 0), "chest": (-10, 0, 0),
           "head": (-24, 0, 0), "arm_up.L": (-20, 0, 20)}
    d.place(t + 2, run_to)
    d.place(T_HIT, (run_to[0], run_to[1], top + 0.35))
    d.pose(T_HIT, "idle", extra=hit, easing="EASE_OUT")
    d.place(T_HIT + 8, run_to)
    d.pose(T_HIT + 9, "crouch", extra={"arm_up.R": (-60, 0, -20), "head": (-26, 0, 0)})
    d.pose(T_HIT + 20, "idle", extra={"head": (-20, 0, 0)}, easing="EASE_IN_OUT")
    d.face(T_HIT, brows="angry", mouth=0.6)
    sfx.mark(d.rig, t + 2, "jump", amp=0.6)
    sfx.mark(d.rig, T_HIT + 8, "land", amp=0.6)
    d.life(F0, F1, seed=461, amount=0.25, blinks=True, gaze=False)
    d.finish()
    props3d.bell_ring(body, T_HIT, swings=5, amp=38.0, period=12)

    # --- камеры ---
    camA = S4.camera("CamA", 35)
    look.camera_move(camA, [
        (F0, (37.2, -34.3, top + 1.55), (CRENEL[0] - 0.2, CRENEL[1] + 0.3, top + 1.45), 35),
        (T_CUT, (37.0, -34.35, top + 1.6), (CRENEL[0] - 0.1, CRENEL[1] + 0.3, top + 1.5), 38),
    ], ease="EASE_IN_OUT", shake=0.01, seed=460)
    # за 1DEX1 с края дорожки: он бежит от нас к колоколу, прыжок, удар —
    # колокол раскачивается на фоне башни (у самого колокола камере тесно)
    camB = S4.camera("CamB", 32)
    look.camera_move(camB, [
        (T_CUT, (34.3, -33.3, top + 1.25), (38.8, -34.5, top + 1.6), 32),
        (T_HIT, (35.3, -33.3, top + 1.4), (39.2, -34.5, top + 2.05), 34),
        (F1, (35.5, -33.3, top + 1.45), (39.2, -34.5, top + 1.9), 34),
    ], ease="EASE_IN_OUT", shake=0.015, seed=461)
    S4.cuts([(F0, camA), (T_CUT, camB)])
    return dict(frames=(F0, F1))
