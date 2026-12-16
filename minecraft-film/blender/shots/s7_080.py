"""s7_080 · Тропа (9 с = 216 кадров). Музыка: тихая струнная.

A (1–76): спереди, со стороны пропасти: 1DEX1 смотрит на горящий замок.
   Хранительница подходит и кладёт ладонь ему на плечо. Он косится на её руку.
B (77–150): из-за спин, на восток: она поворачивается и посохом показывает
   на горную тропу по гребню — вниз, в туман, прочь от замка (по ней рыцари
   Легенды несли яйцо). 1DEX1 оборачивается следом.
C (151–216): близко: она снова рядом, рука на его плече, и смотрит на яйцо у
   него под рукой. Потом — на него. (Мы можем уйти, и яйцо будет цело.)
"""

import math

from mcfilm import look, sfx
from shots import s6_common as S6
from shots import s7_common as S7
from shots import s7_out as SO

F0, F1 = 1, 216
CUT_B, CUT_C = 77, 151
FL = SO.FLOOR
DEX = (43.4, 128.3)
TO_CASTLE = -20.0
K0 = (41.8, 128.6)              # где она стоит в начале (как в s7_070)
K1 = (42.72, 128.62)            # рядом, справа от него (рука на плечо)
K2 = (42.55, 128.95)            # шаг назад-в сторону: показать тропу
TO_PATH = 98.0                  # turn: лицом к тропе
# левая рука Хранительницы на правом плече 1DEX1 (она справа от него, лицом
# туда же, куда он): плечо вверх-вбок, предплечье согнуто к нему
HAND_ON = {"arm_up.L": (-38, 0, 62), "arm_lo.L": (-34, 0, 0), "chest": (2, 8, 0)}
POINT = {"arm_up.R": (-96, 0, -8), "arm_lo.R": (-4, 0, 0), "chest": (-4, 0, 0),
         "head": (-6, 0, 0)}
EGG = {**S7.EGG_LEFT, "arm_up.R": (-40, 0, -14), "arm_lo.R": (-10, 0, 0)}


def dex_on_ledge(F0, F1, *, seed=7081):
    """1DEX1 стоит у края лицом к замку: яйцо под левой рукой, топор в правой."""
    a = S7.dex(frame=F0, loc=(DEX[0], DEX[1], FL), turn=TO_CASTLE)
    S7.axe_in_hand_from_start(a, F0)
    a.pose(F0, "idle", extra={**EGG, "chest": (2, 0, 0), "head": (-8, 0, 0),
                              "arm_up.R": (-42, 0, -12), "arm_lo.R": (-22, 0, 0)})
    a.face(F0, brows="angry", mouth=0.0, lids=0.3)
    return a, EGG


def keeper_on_ledge(F0, loc, turn):
    k = S6.keeper(frame=F0, loc=(loc[0], loc[1], FL), turn=turn)
    k.pose(F0, "idle", extra={**S6.STAFF_ACROSS, "chest": (2, 0, 0), "head": (-8, 10, 0)})
    k.face(F0, brows=0, mouth=0.0, lids=0.2)
    return k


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
    a, EGG0 = dex_on_ledge(F0, F1)
    BASE = {**EGG0, "arm_up.R": (-42, 0, -12), "arm_lo.R": (-22, 0, 0)}
    a.pose(30, "idle", extra={**BASE, "chest": (2, 0, 0), "head": (-8, 0, 0)},
           easing="EASE_IN_OUT")
    # косится на её руку на плече
    a.pose(46, "idle", extra={**BASE, "chest": (2, -6, 0), "head": (6, -40, 0)},
           easing="EASE_IN_OUT")
    a.face(46, brows=0, mouth=0.0, lids=0.25)
    a.pose(60, "idle", extra={**BASE, "chest": (2, 0, 0), "head": (-6, -4, 0)},
           easing="EASE_IN_OUT")
    a.face(62, brows="angry", mouth=0.0, lids=0.3)
    # оборачивается за посохом — на тропу (влево)
    a.pose(104, "idle", extra={**BASE, "chest": (0, 26, 0), "head": (-4, 60, 0)},
           easing="EASE_IN_OUT")
    a.face(106, brows="up", mouth=0.0, lids=0.15)
    a.blink(124)
    a.pose(140, "idle", extra={**BASE, "chest": (0, 24, 0), "head": (-2, 56, 0)},
           easing="EASE_IN_OUT")
    # снова на замок; потом на неё
    a.pose(160, "idle", extra={**BASE, "chest": (2, 0, 0), "head": (-6, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(160, brows="down", mouth=0.0, lids=0.3)
    a.pose(196, "idle", extra={**BASE, "chest": (2, -4, 0), "head": (4, -26, 0)},
           easing="EASE_IN_OUT")
    a.face(198, brows="up", mouth=0.0, lids=0.2)
    a.pose(F1, "idle", extra={**BASE, "chest": (2, -4, 0), "head": (4, -28, 0)})
    a.life(F0, F1, seed=7081, amount=0.18, gaze=False)
    a.finish()
    egg, egg_li = S7.held_egg(a, F0, loc=S7.EGG_AT_LEFT, power=10.0)

    # ================= Хранительница =================
    k = keeper_on_ledge(F0, K0, TO_CASTLE + 6)
    S = S6.STAFF_ACROSS
    f_stop = k.walk(12, [(K0[0], K0[1], FL), (K1[0], K1[1], FL)], speed=0.9, ease=0.5)
    k.place(f_stop, turn=TO_CASTLE)
    k.pose(f_stop, "idle", extra={**S, "head": (-6, 14, 0)})
    # ладонь на плечо
    k.pose(f_stop + 12, "idle", extra={**S, **HAND_ON, "head": (-2, 24, 0)},
           easing="EASE_IN_OUT")
    k.face(f_stop + 12, brows=0, mouth=0.0, lids=0.3)
    k.pose(76, "idle", extra={**S, **HAND_ON, "head": (-4, 20, 0)}, easing="EASE_IN_OUT")
    # убирает руку, шаг, поворот к тропе, посох — вперёд
    k.pose(84, "idle", extra={**S, "head": (-4, 30, 0)}, easing="EASE_IN_OUT")
    k.place(84, (K1[0], K1[1], FL), turn=TO_CASTLE)
    k.place(96, (K2[0], K2[1], FL), turn=TO_PATH)
    sfx.mark(k.rig, 90, "step", amp=0.4)
    k.pose(100, "idle", extra={**S, **POINT}, easing="EASE_OUT")
    sfx.at(100, "item/armor/equip_iron", obj=k.rig, vol=0.25, pitch=1.6)
    k.pose(138, "idle", extra={**S, **POINT, "head": (-4, -8, 0)}, easing="EASE_IN_OUT")
    # обратно к нему, рука на плечо, взгляд на яйцо
    k.pose(150, "idle", extra={**S, "head": (-6, 20, 0)}, easing="EASE_IN_OUT")
    k.place(146, (K2[0], K2[1], FL), turn=TO_PATH)
    k.place(156, (K1[0], K1[1], FL), turn=TO_CASTLE)
    sfx.mark(k.rig, 152, "step", amp=0.4)
    k.pose(166, "idle", extra={**S, **HAND_ON, "head": (14, 34, 0)}, easing="EASE_IN_OUT")
    k.face(170, brows="up", mouth=0.0, lids=0.4)                 # на яйцо
    k.pose(196, "idle", extra={**S, **HAND_ON, "head": (14, 36, 4)}, easing="EASE_IN_OUT")
    k.pose(206, "idle", extra={**S, **HAND_ON, "head": (-4, 30, 0)}, easing="EASE_IN_OUT")
    k.face(206, brows="up", mouth=0.0, lids=0.15)                # на него
    k.pose(F1, "idle", extra={**S, **HAND_ON, "head": (-4, 30, 0)})
    k.life(F0, F1, seed=7082, amount=0.2, gaze=False)
    k.finish()

    sfx.at(F0, "synth/wind", vol=0.3, flat=True, var=0.0, dur=9.5)

    # ================= камеры =================
    fx, fy = math.sin(math.radians(TO_CASTLE)), -math.cos(math.radians(TO_CASTLE))
    mid = ((DEX[0] + K1[0]) / 2, (DEX[1] + K1[1]) / 2)
    look.camera_move(cams["A"], [
        (F0, (mid[0] + fx * 3.2 - 0.6, mid[1] + fy * 3.2, FL + 1.35), (mid[0], mid[1], FL + 1.3), 30),
        (CUT_B - 1, (mid[0] + fx * 2.7 - 0.5, mid[1] + fy * 2.7, FL + 1.38), (mid[0], mid[1], FL + 1.35), 32),
    ], shake=0.005, seed=7083)
    look.camera_move(cams["B"], [
        (CUT_B, (37.4, 127.3, FL + 1.9), (66.0, 141.0, FL - 6.0), 22),
        (CUT_C - 1, (37.8, 127.4, FL + 1.85), (70.0, 143.0, FL - 9.0), 24),
    ], shake=0.005, seed=7084)
    look.camera_move(cams["C"], [
        (CUT_C, (mid[0] + fx * 2.3 + 0.35, mid[1] + fy * 2.3, FL + 1.55),
         (mid[0] + 0.1, mid[1], FL + 1.2), 30),
        (F1, (mid[0] + fx * 2.0 + 0.3, mid[1] + fy * 2.0, FL + 1.55),
         (mid[0] + 0.1, mid[1], FL + 1.25), 32),
    ], shake=0.004, seed=7085)
    _ = egg, egg_li
    SO.far_clip()
    return dict(frames=(F0, F1))
