"""s8_020 · Есть кого защищать (8 с = 192 кадра).

A (1–84): Хранительница подходит, опускается на колено у скорлупы, кладёт
   ладонь дракончику на голову и мягко поворачивает его мордочкой к замку.
B (85–140): из-за головы дракончика: вдали горит замок, столбы дыма.
C (141–192): крупно мордочка: глаза разгораются, он опускает голову и тихо
   рычит — а потом оглядывается на 1DEX1.
"""

import math

from mcfilm import look, sfx
from shots import s5_common as S5
from shots import s6_common as S6
from shots import s7_out as SO
from shots import s8_common as S8
from shots.s7_080 import keeper_on_ledge

F0, F1 = 1, 192
CUT_B, CUT_C = 85, 141
T_WALK = 6
T_HAND = 64
T_TURN = (70, 100)
T_GLOW = 150
T_BACK = 176
KNEES = {"leg_up.R": (70, 0, 0), "leg_lo.R": (20, 0, 0)}
HANDS = {"arm_up.R": (-34, 0, 18), "arm_lo.R": (-26, 0, 0),
         "arm_up.L": (-34, 0, -18), "arm_lo.L": (-26, 0, 0)}
HANDS_REST = {"arm_up.R": (10, 0, 10), "arm_lo.R": (-30, 0, 0),
              "arm_up.L": (10, 0, -10), "arm_lo.L": (-30, 0, 0)}


def build():
    O = SO.outside(F0, F1)
    sc = O["scene"]
    cams = {n: look.camera(f"Cam{n}", lens=35, loc=(0, 0, 0)) for n in "ABC"}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_C, cams["C"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)
    SO.castle_fires(O, F0, F1, view=view)
    L = S8.Ledge()
    FL = L.FL

    # ================= 1DEX1 на коленях =================
    a = S5.dex(axe_in_hand=False, frame=F0, loc=(L.pos[0], L.pos[1], FL), turn=L.turn)
    base = {**HANDS_REST, **KNEES, "chest": (16, 0, 0), "head": (22, 0, 0)}
    a.pose(F0, "kneel", extra=base)
    a.face(F0, brows="up", mouth=0.3, lids=0.2)
    a.pose(40, "kneel", extra={**base, "head": (14, 26, 0)}, easing="EASE_IN_OUT")
    a.face(44, brows="up", mouth=0.15, lids=0.1)
    a.pose(T_TURN[0] + 6, "kneel", extra={**base, "head": (20, 6, 0)}, easing="EASE_IN_OUT")
    # дракончик смотрит на замок — и он поднимает глаза туда же
    a.pose(T_TURN[1] + 6, "kneel", extra={**base, "chest": (6, 0, 0), "head": (-4, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_TURN[1] + 8, brows="angry", mouth=0.0, lids=0.25)
    a.blink(130)
    # дракончик оглянулся на него
    a.pose(T_BACK + 4, "kneel", extra={**base, "chest": (12, 0, 0), "head": (16, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_BACK + 6, brows="up", mouth=0.0, lids=0.15)
    a.pose(F1, "kneel", extra={**base, "chest": (12, 0, 0), "head": (16, 0, 0)})
    a.life(F0, F1, seed=8201, amount=0.12, gaze=False)
    a.finish()

    # ================= скорлупа и дракончик =================
    cup, b, li = S8.cup_and_baby(L, F0)
    t0 = L.turn + 180.0                        # смотрит на 1DEX1
    t1 = L.turn + 8.0                          # на замок
    S8.baby_turn(b, F0, t0)
    S8.baby_turn(b, T_TURN[0], t0)
    S8.baby_turn(b, T_TURN[1], t1)
    P = S8.baby_pose
    S8.poses(b, [
        (F0, P(neck=-26, head=(36, 0), roll=-10)),
        (24, P(neck=-28, head=(32, 0), roll=10)),
        (48, P(neck=-24, neck_yaw=-26, head=(40, -10))),     # на Хранительницу
        (T_HAND - 2, P(neck=-10, neck_yaw=-30, head=(54, -10))),
        (T_HAND + 4, P(neck=-4, neck_yaw=-12, head=(60, 0))),  # ладонь на голове
        (T_TURN[1], P(neck=-6, head=(58, 0))),
        (T_TURN[1] + 20, P(neck=-16, head=(46, 0))),           # смотрит на огонь
        (T_GLOW - 6, P(neck=-16, head=(46, 0))),
        # глаза разгораются: опускает голову, пасть чуть приоткрыта — рычит
        (T_GLOW + 10, P(neck=8, head=(62, 0), jaw=0.25)),
        (T_BACK - 4, P(neck=8, head=(62, 0), jaw=0.2)),
        # оглядывается на 1DEX1 через плечо
        (T_BACK + 8, P(neck=-12, neck_yaw=70, head=(44, 40))),
        (F1, P(neck=-12, neck_yaw=72, head=(44, 42))),
    ])
    S8.blink(b, 30, 7.0)
    S8.blink(b, 116, 7.0)
    S8.eyes(b, T_GLOW - 2, 7.0)
    S8.eyes(b, T_GLOW + 12, 24.0)
    S8.eyes(b, F1, 28.0)
    for fr, e in ((F0, 55.0), (T_GLOW, 55.0), (T_GLOW + 14, 120.0), (F1, 150.0)):
        li.data.energy = e
        li.data.keyframe_insert("energy", frame=fr)
    sfx.at(T_HAND + 2, "mob/enderdragon/growl2", obj=cup, vol=0.18, pitch=2.5)
    sfx.at(T_GLOW + 4, "mob/enderdragon/growl3", obj=cup, vol=0.4, pitch=1.6)
    sfx.at(T_BACK + 4, "mob/enderdragon/growl1", obj=cup, vol=0.2, pitch=2.3)

    # ================= Хранительница =================
    KN = L.at(0.72, -0.62)
    k_turn = L.heading(KN, L.egg)
    k = keeper_on_ledge(F0, L.keeper, L.heading(L.keeper, L.egg))
    Sx = S6.STAFF_ACROSS
    k.pose(F0, "idle", extra={**Sx, "chest": (10, 0, 0), "head": (24, 0, 0)})
    k.face(F0, brows="up", mouth=0.2, lids=0.2)
    f = k.walk(T_WALK, [(L.keeper[0], L.keeper[1], FL), (*L.at(0.15, -1.05), FL), (KN[0], KN[1], FL)],
               speed=1.1, hold_item=True, override=Sx)
    k.place(f + 4, (KN[0], KN[1], FL), turn=k_turn)
    # посох в правой (стоит у колена), левая ладонь — дракончику на голову
    STAFF_R = {"arm_up.R": (-24, 0, 8), "arm_lo.R": (-36, 0, 0), "chest": (14, 0, 0)}
    REST_L = {"arm_up.L": (10, 0, -10), "arm_lo.L": (-30, 0, 0)}
    k.pose(f + 8, "kneel", extra={**STAFF_R, **REST_L, **KNEES, "head": (26, 0, 0)},
           easing="EASE_IN_OUT")
    HAND_ON = {"arm_up.L": (-58, 0, 6), "arm_lo.L": (-18, 0, 0)}
    k.pose(T_HAND, "kneel", extra={**STAFF_R, **HAND_ON, **KNEES, "head": (30, 0, 0)},
           easing="EASE_IN_OUT")
    k.face(T_HAND, brows=0, mouth=0.1, lids=0.35)
    # поворачивает мордочку к замку — ладонь ведёт влево
    k.pose(T_TURN[1], "kneel", extra={**STAFF_R, **HAND_ON, **KNEES, "arm_up.L": (-56, 0, 30),
                                      "chest": (14, 14, 0), "head": (20, 20, 0)},
           easing="EASE_IN_OUT")
    k.pose(T_TURN[1] + 18, "kneel", extra={**STAFF_R, **REST_L, **KNEES, "head": (6, 24, 0)},
           easing="EASE_IN_OUT")
    k.face(T_TURN[1] + 18, brows="down", mouth=0.0, lids=0.3)
    k.pose(F1, "kneel", extra={**STAFF_R, **REST_L, **KNEES, "head": (10, 12, 0)},
           easing="EASE_IN_OUT")
    k.life(F0, F1, seed=8202, amount=0.15, gaze=False)
    k.finish()
    sfx.at(F0, "synth/wind", vol=0.35, flat=True, var=0.0, dur=8.5)

    # ================= камеры =================
    E = L.egg
    # A: спереди-слева, широко: все трое
    look.camera_move(cams["A"], [
        (F0, (*L.at(2.6, 1.4, E), FL + 0.95), (*L.at(-0.25, -0.2, E), FL + 0.7), 30),
        (CUT_B - 1, (*L.at(2.3, 1.2, E), FL + 0.9), (*L.at(-0.15, -0.2, E), FL + 0.68), 32),
    ], shake=0.005, seed=8203)
    # B: из-за головы дракончика — на горящий замок
    cb0 = (*L.at(-0.44, 0.21, E), FL + 0.67)
    cb1 = (*L.at(-0.41, 0.20, E), FL + 0.66)
    look.camera_move(cams["B"], [
        (CUT_B, cb0, (0.0, 6.0, 118.0), 35),
        (CUT_C - 1, cb1, (0.0, 6.0, 119.0), 40),
    ], shake=0.003, seed=8204)
    # C: крупно мордочка со стороны замка
    look.camera_move(cams["C"], [
        (CUT_C, (*L.at(0.75, 0.15, E), FL + 0.58), (*L.at(0.0, 0.0, E), FL + 0.5), 40),
        (F1, (*L.at(0.65, 0.12, E), FL + 0.56), (*L.at(-0.05, 0.0, E), FL + 0.52), 44),
    ], shake=0.004, seed=8205)
    SO.far_clip()
    return dict(frames=(F0, F1))
