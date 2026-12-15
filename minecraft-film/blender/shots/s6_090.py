"""s6_090 · Крыша зала (5 с = 120 кадров). Снаружи, красная ночь.

A (1–28): общий с западного конца крыши зала: 1DEX1 после сальто летит из
окна башни, в воздухе разворачивается лицом вниз по скату и падает на
крышу — на пятую точку, яйцо прижато к груди. Пыль, грохот черепицы.
B (29–57): сбоку: съезжает по скату ногами вперёд, ногами — в стену
внешней стены. Отскок.
C (58–120): спереди-сверху: трясёт головой, разворачивается и садится
спиной к стене, колени вверх. Смотрит на яйцо — оно стучит, светится.
Выдох, полуулыбка. Потом поднимает глаза на окно башни — и они
округляются (что там — в s6_100).
"""

import math

from mcfilm import look, particles, props3d, sfx

from shots import s2_common as S2
from shots import s5_common as S5
from shots import s6_common as S6
from shots.s6_080 import F_FLIP, N_FLIP, EGG_ARM, flip_path

F0, F1 = 1, 120
T_B, T_C = 29, 58
K0 = 39                      # кадр f этого шота = кадр k полёта из s6_080 минус K0
HUG = {"arm_up.L": (-40, 0, -40), "arm_lo.L": (-80, 0, 0)}
AXE_OUT = {"arm_up.R": (-50, 0, -55), "arm_lo.R": (-25, 0, 0)}
# едет на пятой точке: ноги вперёд по скату, корпус откинут назад
SLIDE = {"chest": (-48, 0, 0), "head": (10, 0, 0),
         "leg_up.R": (-108, 0, -8), "leg_lo.R": (20, 0, 0),
         "leg_up.L": (-100, 0, 10), "leg_lo.L": (14, 0, 0), "drop": 9.08,
         **HUG, **AXE_OUT}
# сидит спиной к стене, колени вверх; топор на колене
SIT_WALL = {"chest": (6, 0, 0), "head": (0, 0, 0),
            "leg_up.R": (-138, 0, -10), "leg_lo.R": (112, 0, 0),
            "leg_up.L": (-130, 0, 12), "leg_lo.L": (100, 0, 0), "drop": 9.08,
            **HUG, "arm_up.R": (-62, 0, -14), "arm_lo.R": (-26, 0, 0)}
WINDOW = (-4.45, 27.45)      # северо-западное окно башни (снаружи)


def roof_z(Z, y):
    """Скат северной половины крыши зала (по рёбрам ступенек): y 31…38."""
    return Z + 48.5 - y


def fall_at(Z, G, k):
    """Точка полёта из s6_080 через k кадров после отрыва."""
    d, z = flip_path(G, k / N_FLIP)
    return (S6.C[0] + S6.NW_DIR[0] * d, S6.C[1] + S6.NW_DIR[1] * d, z)


def build():
    cams = {k: look.camera(f"Cam{k}", lens=30, loc=(0, 0, 0)) for k in "ABC"}
    cuts = [(F0, cams["A"]), (T_B, cams["B"]), (T_C, cams["C"])]
    view = look.view_proxy(cuts)
    env = S6.room(F0, F1, view=view, beats=(), aura_rate=0)
    Z, G = env["Z"], env["G"]
    egg, light = env["egg"], env["egg_light"]
    S5.key_visible(env["glass"], F0, False)          # окно уже разбито

    # ---- где падает: первый кадр, когда ноги ниже ската
    k_land = next(k for k in range(K0, K0 + 60)
                  if fall_at(Z, G, k)[2] <= roof_z(Z, fall_at(Z, G, k)[1]))
    T_LAND = k_land - K0
    lx, ly, _ = fall_at(Z, G, k_land)
    LAND = (lx, ly, roof_z(Z, ly))
    STOP = (lx - 0.62, 37.25, roof_z(Z, 37.25))
    SEAT = (STOP[0] - 0.05, 37.8, Z + 10.5)
    T_STOP = T_LAND + 15
    t_se = S6.hd((0, 0), (-S6.NW_DIR[0], -S6.NW_DIR[1]))       # спиной к окну, как в s6_080
    slide_turn = S6.near(t_se, S6.hd(LAND[:2], STOP[:2]))       # в воздухе: +150° влево
    turn_air = slide_turn

    # ================= 1DEX1 =================
    a = S6.dex(frame=F0, loc=fall_at(Z, G, K0 + F0), turn=t_se, axe=True)
    a.pose(F0, "tuck", extra=HUG)
    a.face(F0, brows="up", mouth=0.5, lids=0.0)
    a.free(F0, F1)
    for f in range(F0, T_LAND):
        a.place(f, fall_at(Z, G, K0 + f), interp="LINEAR")
    # в воздухе: разворот лицом вниз по скату, раскрылся, ноги вперёд
    a.place(F0 + 6, turn=t_se)
    a.place(T_LAND - 3, turn=turn_air)
    a.tilt(F0 + 6, 0, 0)
    a.tilt(T_LAND - 2, 44, 0)
    a.pose(F0 + 8, "tuck", extra=HUG)
    a.pose(T_LAND - 4, SLIDE, easing="EASE_OUT")
    a.face(T_LAND - 6, brows="up", mouth=0.7, lids=0.0)
    sfx.at(F0 + 4, "synth/whoosh", obj=a.rig, vol=0.5, pitch=0.7)
    # удар о крышу
    a.place(T_LAND, LAND, interp="LINEAR")
    a.tilt(T_LAND, 52, 0, interp="LINEAR")
    a.tilt(T_LAND + 2, 40, 0)
    a.tilt(T_LAND + 6, 50, 0)
    a.face(T_LAND, brows="angry", mouth=0.2, lids=0.6)
    a.face(T_LAND + 5, brows="up", mouth=0.45, lids=0.0)
    sfx.at(T_LAND, "synth/thud", obj=a.rig, vol=1.0)
    sfx.at(T_LAND, "dig/stone1", obj=a.rig, vol=1.0, pitch=0.85)
    sfx.at(T_LAND + 1, "dig/stone3", obj=a.rig, vol=0.8, pitch=0.7)
    particles.burst("RoofDust", (LAND[0], LAND[1], LAND[2] + 0.1), T_LAND, kind="poof",
                    count=16, speed=(0.8, 2.2), life=(10, 20), size=(0.22, 0.14),
                    gravity=-0.6, camera=view, seed=6090, radius=0.35)
    # едет по скату: быстро → медленнее (EASE_OUT)
    n = T_STOP - T_LAND
    for i in range(1, n + 1):
        t = i / n
        e = 1 - (1 - t) ** 1.7
        y = LAND[1] + (STOP[1] - LAND[1]) * e
        x = LAND[0] + (STOP[0] - LAND[0]) * e
        a.place(T_LAND + i, (x, y, roof_z(Z, y) + 0.02), interp="LINEAR")
    a.place(T_LAND + 2, turn=slide_turn)
    for i, f in enumerate(range(T_LAND + 2, T_STOP, 3)):
        sfx.at(f, f"dig/stone{1 + i % 4}", obj=a.rig, vol=0.55, pitch=0.6 + 0.05 * (i % 3))
    # ногами в стену: отскок, корпус вперёд
    sfx.at(T_STOP, "synth/thud", obj=a.rig, vol=0.7, pitch=1.1)
    sfx.at(T_STOP, "step/stone3", obj=a.rig, vol=0.9)
    a.pose(T_STOP, {**SLIDE, "chest": (-20, 0, 0), "head": (24, 0, 0),
                    "leg_lo.R": (40, 0, 0), "leg_lo.L": (36, 0, 0)}, easing="EASE_OUT")
    a.tilt(T_STOP, 50, 0)
    a.tilt(T_STOP + 3, 58, 0)
    a.tilt(T_STOP + 9, 50, 0)
    a.face(T_STOP, brows="angry", mouth=0.0, lids=0.8)
    a.face(T_STOP + 6, brows="up", mouth=0.1, lids=0.3)
    # трясёт головой
    a.pose(T_STOP + 5, {**SLIDE, "chest": (-34, 0, 0), "head": (8, 0, 0)})
    a.shake_head(T_STOP + 7, times=2, amp=16, period=6,
                 base={**SLIDE, "chest": (-34, 0, 0), "head": (8, 0, 0)})
    a.blink(T_STOP + 20)
    # разворачивается и садится спиной к стене
    T_TURN = T_C + 1
    t_seat = slide_turn + 180.0          # разворот через левое плечо: лицом к башне
    a.place(T_TURN, STOP, turn=slide_turn)
    a.place(T_TURN + 7, ((STOP[0] + SEAT[0]) / 2, 37.55, Z + 10.9), interp="BEZIER")
    a.place(T_TURN + 14, SEAT, turn=t_seat)
    a.tilt(T_TURN, 50, 0)
    a.tilt(T_TURN + 8, 18, -8)
    a.tilt(T_TURN + 14, 0, 0)
    a.pose(T_TURN + 6, {**SIT_WALL, "chest": (20, 0, 0), "head": (10, 0, 0),
                        "arm_up.R": (-20, 0, -40)})
    a.pose(T_TURN + 14, SIT_WALL, easing="EASE_OUT")
    sfx.at(T_TURN + 4, "dig/cloth2", obj=a.rig, vol=0.6)
    sfx.at(T_TURN + 13, "step/stone2", obj=a.rig, vol=0.5)
    # смотрит на яйцо: стучит. Выдох, полуулыбка
    T_EGG = T_TURN + 18
    a.pose(T_EGG, {**SIT_WALL, "head": (34, 0, 0), "chest": (12, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_EGG, brows="up", mouth=0.0, lids=0.1)
    a.blink(T_EGG + 8)
    a.face(T_EGG + 14, brows="sad", mouth=0.2, lids=0.25)
    a.pose(T_EGG + 16, {**SIT_WALL, "head": (30, 0, 4), "chest": (4, 0, 0)}, easing="EASE_IN_OUT")
    sfx.at(T_EGG + 14, "dig/cloth1", obj=a.rig, vol=0.3, pitch=0.8)
    # поднимает глаза на окно башни — и округляет их
    T_UP = T_EGG + 26
    yaw_w = (S6.hd(SEAT[:2], WINDOW) - t_seat + 180.0) % 360.0 - 180.0
    a.pose(T_UP + 8, {**SIT_WALL, "head": (-44, max(-40, min(40, yaw_w)), 0),
                      "chest": (-14, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_UP + 2, brows="up", mouth=0.0, lids=0.0)
    a.face(T_UP + 10, brows="up", mouth=0.35, lids=0.0)
    a.blink(T_UP + 1)
    a.life(T_C + 20, F1, seed=6091, amount=0.25, gaze=False)
    a.finish()
    held = S6.egg_hold(egg, a, F0, loc=EGG_ARM)
    S6.light_to_held(light, held, F0)
    beats = [6, 24, 40, T_EGG - 2, T_EGG + 10, T_UP + 4, T_UP + 16]
    props3d.egg_heartbeat(egg, light, [b for b in beats if F0 <= b <= F1], peak=10.0)

    # ================= камеры =================
    # A: с западного конца крыши: падает с башни к нам, удар о крышу
    look.camera_move(cams["A"], [
        (F0, (-25.5, 33.0, Z + 17.4), fall_at(Z, G, K0 + 4), 22),
        (T_LAND, (-25.4, 33.05, Z + 17.35), (LAND[0], LAND[1], LAND[2] + 0.8), 26),
        (T_B - 1, (-25.35, 33.1, Z + 17.3), (LAND[0] - 0.2, LAND[1] + 0.5, LAND[2] + 0.4), 28),
    ], ease="EASE_OUT", shake=0.01, seed=6092)
    # B: сбоку, низко над скатом: едет слева направо — в стену
    look.camera_move(cams["B"], [
        (T_B, (-16.6, 36.3, Z + 13.3), (LAND[0] - 0.3, 36.2, Z + 12.6), 28),
        (T_STOP, (-16.55, 36.4, Z + 13.25), (STOP[0], 37.4, Z + 11.7), 30),
        (T_C - 1, (-16.5, 36.45, Z + 13.25), (STOP[0], 37.4, Z + 11.8), 32),
    ], ease="EASE_IN_OUT", shake=0.008, seed=6093)
    # C: спереди-сверху, со ската: разворот, яйцо, взгляд вверх
    look.camera_move(cams["C"], [
        (T_C, (-12.3, 35.55, Z + 13.75), (SEAT[0], 37.6, Z + 11.3), 30),
        (T_EGG, (-12.3, 35.6, Z + 13.7), (SEAT[0], 37.65, Z + 11.25), 34),
        (F1, (-12.25, 35.5, Z + 14.0), (SEAT[0], 37.7, Z + 11.55), 38),
    ], ease="EASE_IN_OUT", shake=0.005, seed=6094)
    S2.cuts(cuts)
    return dict(frames=(F0, F1))
