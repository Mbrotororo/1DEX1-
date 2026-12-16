"""s7_010 · Люк (8 с = 192 кадра). Музыка «Movement Proposition». Начало сцены 7.

Станция старой шахты под замком. Сверху через люк бьёт красный свет ночи.
A (1–61): общий станции: 1DEX1 падает сквозь люк прямо в переднюю вагонетку
(с яйцом в обнимку), приседает от удара; следом — Хранительница в заднюю.
B (62–131): сбоку у вагонеток: 1DEX1 оглядывается на люк (там шаги); она
поднимает посох и бьёт им в дно вагонетки — фиолетовая вспышка, «золотые»
рельсы загораются; рывок — вагонетки срываются с места.
C (132–192): низко у рельсов впереди: две вагонетки с фонарём мчатся прямо в
камеру и проносятся мимо.
"""

import math

import bpy

from mcfilm import look, minecart, particles, sfx
from shots import s5_common as S5
from shots import s6_common as S6
from shots import s7_common as S7

F0, F1 = 1, 192
T_B, T_C = 62, 132
T_DEX_FALL, T_DEX_LAND = 8, 40           # падение 1,3 с из шахты люка
T_K_FALL, T_K_LAND = 24, 56
T_UP, T_HIT = 78, 88                     # посох вверх — удар в дно
T_GO = 91                                # рывок
G = 9.8


def fall_keys(a, f0, f1, z0, z1, *, turn=180.0):
    """Свободное падение (ключ на каждом кадре) в осях вагонетки."""
    n = f1 - f0
    for k in range(n + 1):
        t = k / n
        z = z0 + (z1 - z0) * t * t            # равноускоренно
        a.place(f0 + k, (0.0, 0.0, z), turn=turn, interp="LINEAR")


def build():
    T = S7.tunnel(F0, F1)
    tr = T["track"]
    sc = bpy.context.scene
    speeds = [(F0, 0.0), (T_GO, 0.0), (T_GO + 22, 4.0), (T_GO + 52, 8.0)]
    c1, c2, s_of = S7.carts(F0, F1, speeds=speeds)
    S7.cart_sound(c1, T_GO, F1, s_of)
    sfx.at(T_GO, "minecart/inside", obj=c1, vol=0.5, dur=4.0)
    # люк: красный свет ночи сверху и пыль в луче
    look.spot("HatchMoon", (0.5, -2.0, 12.6), (0.5, -2.0, 0.0), color=(1.0, 0.22, 0.14),
              power=7000.0, angle=24.0, blend=0.6, radius=0.3)

    # высота дна вагонеток: ноги в осях вагонетки
    FZ = minecart.FLOOR_Z
    TOP_Z = 12.2                                # в шахте люка (из проулка)

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=(0.0, 0.0, TOP_Z), turn=180.0)
    S7.seat(a, c1)
    HUG = S6.EGG_TIGHT
    a.place(F0, (0.0, 0.0, TOP_Z), turn=180.0)
    a.pose(F0, "tuck", extra=HUG)
    a.free(F0, T_DEX_LAND)
    fall_keys(a, T_DEX_FALL, T_DEX_LAND, TOP_Z, FZ)
    a.pose(T_DEX_LAND - 4, "idle", extra={**HUG, "leg_up.R": (-30, 0, 0), "leg_up.L": (-30, 0, 0),
                                           "leg_lo.R": (40, 0, 0), "leg_lo.L": (40, 0, 0)})
    a.pose(T_DEX_LAND + 2, "crouch", extra={**HUG, "head": (10, 0, 0)}, easing="EASE_OUT")
    sfx.mark(a.rig, T_DEX_LAND, "fall")
    sfx.at(T_DEX_LAND, "minecart/inside", obj=c1, vol=0.5, pitch=1.4, dur=0.6)
    a.face(T_DEX_LAND, brows="angry", mouth=0.3, lids=0.3)
    a.face(T_DEX_LAND + 8, brows="up", mouth=0.1, lids=0.0)
    # перекладывает яйцо под левую руку (лицо открыто, правая свободна)
    LEFT = {**S7.EGG_LEFT, "arm_up.R": (-14, 0, -8), "arm_lo.R": (-30, 0, 0)}
    a.pose(T_DEX_LAND + 8, "crouch", extra={**HUG, "head": (4, 0, 0)}, easing="EASE_IN_OUT")
    a.pose(T_DEX_LAND + 20, "kneel", extra={**LEFT, "head": (-8, 0, 0)}, easing="EASE_IN_OUT")
    # оглядывается вверх на люк: шаги наверху
    a.pose(T_B + 6, "kneel", extra={**LEFT, "head": (-48, -20, 0), "chest": (-10, -14, 0)},
           easing="EASE_IN_OUT")
    a.face(T_B + 6, brows="up", mouth=0.2, lids=0.0)
    a.pose(T_UP, "kneel", extra={**LEFT, "head": (-30, 40, 0), "chest": (-4, 24, 0)},
           easing="EASE_IN_OUT")        # на неё: давай!
    a.face(T_UP, brows="angry", mouth=0.0)
    # рывок: откидывает назад, потом пригибается вперёд, правой за борт
    GRAB = {**S7.EGG_LEFT, "arm_up.R": (-40, 0, -22), "arm_lo.R": (-50, 0, 0)}
    a.pose(T_GO + 2, "kneel", extra={**GRAB, "chest": (-22, 0, 0), "head": (-18, 0, 0)},
           easing="EASE_OUT")
    a.face(T_GO + 2, brows="up", mouth=0.5, lids=0.0)
    a.pose(T_GO + 14, "kneel", extra={**GRAB, "chest": (18, 0, 0), "head": (-14, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(T_GO + 20, brows="angry", mouth=0.0, lids=0.15)
    a.pose(F1, "kneel", extra={**GRAB, "chest": (14, 0, 0), "head": (-10, 0, 0)})
    a.life(T_DEX_LAND + 16, F1, seed=7011, amount=0.25, gaze=False)
    a.finish()
    egg, egg_li = S7.held_egg(a, F0, loc=S7.EGG_ARM)
    S7.egg_move(egg, a, [(T_DEX_LAND + 8, S7.EGG_ARM), (T_DEX_LAND + 20, S7.EGG_AT_LEFT)])
    S7.axe_hidden_until(a, F1 + 50)          # топор ещё за спиной

    # ================= Хранительница =================
    k = S6.keeper(frame=F0, loc=(0.0, 0.0, TOP_Z), turn=180.0)
    S7.seat(k, c2)
    k.place(F0, (0.0, 0.0, TOP_Z), turn=180.0)
    k.pose(F0, "tuck", extra=S6.STAFF_ACROSS)
    k.free(F0, T_K_LAND)
    fall_keys(k, T_K_FALL, T_K_LAND, TOP_Z, FZ)
    k.pose(T_K_LAND - 4, "idle", extra={**S6.STAFF_ACROSS, "leg_up.R": (-30, 0, 0),
                                         "leg_up.L": (-30, 0, 0), "leg_lo.R": (40, 0, 0),
                                         "leg_lo.L": (40, 0, 0)})
    k.pose(T_K_LAND + 2, "crouch", extra=S6.STAFF_ACROSS, easing="EASE_OUT")
    sfx.mark(k.rig, T_K_LAND, "fall")
    sfx.at(T_K_LAND, "minecart/inside", obj=c2, vol=0.45, pitch=1.5, dur=0.5)
    k.pose(T_K_LAND + 12, "hold", extra={"chest": (6, 0, 0)}, easing="EASE_IN_OUT")
    k.face(T_K_LAND + 12, brows="angry")
    # посох вверх — удар в дно вагонетки
    k.pose(T_UP, "hold", extra=S6.STAFF_UP, easing="EASE_IN_OUT")
    k.pose(T_HIT, "hold", extra=S6.STAFF_DOWN, easing="EASE_IN")
    k.pose(T_GO + 6, "hold", extra={**S6.STAFF_DOWN, "chest": (-14, 0, 0)}, easing="EASE_OUT")
    k.pose(T_GO + 22, "crouch", extra={**S6.STAFF_ACROSS, "chest": (16, 0, 0),
                                       "head": (-18, 0, 0)}, easing="EASE_IN_OUT")
    k.pose(F1, "crouch", extra={**S6.STAFF_ACROSS, "chest": (14, 0, 0), "head": (-16, 0, 0)})
    k.life(T_K_LAND + 14, F1, seed=7012, amount=0.2, gaze=False)
    k.finish()

    # удар посохом: фиолетовая вспышка и искры, рельсы загораются
    p_hit = (0.5, -2.82 + 0.35, minecart.FLOOR_Z + 0.1)
    flash = look.point("StaffFlash", p_hit, color=(0.7, 0.3, 1.0), power=0.0, radius=0.3)
    for f, e in ((T_HIT - 1, 0.0), (T_HIT + 1, 1800.0), (T_HIT + 8, 300.0), (T_HIT + 20, 0.0)):
        flash.data.energy = e
        flash.data.keyframe_insert("energy", frame=f)
    sfx.at(T_HIT, "block/amethyst/resonate", pos=p_hit, vol=0.9, pitch=0.7)
    sfx.at(T_HIT, "random/anvil_land", pos=p_hit, vol=0.15, pitch=1.6)
    S7.powered_switch(T, T_HIT + 2)

    # ================= камеры =================
    cams = {n: look.camera(f"Cam{n}", lens=24, loc=(0, 0, 0)) for n in "ABC"}
    cuts = [(F0, cams["A"]), (T_B, cams["B"]), (T_C, cams["C"])]
    for f, cam in cuts:
        m = sc.timeline_markers.new(f"cut_{f}", frame=f)
        m.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)
    particles.burst("StaffSparks", p_hit, T_HIT, kind="portal", count=26, speed=(1.0, 3.2),
                    life=(10, 24), size=(0.12, 0.05), gravity=0.6, camera=view, seed=7013,
                    radius=0.25)
    # A: из угла станции, снизу вверх: луч люка и вагонетки
    look.camera_move(cams["A"], [
        (F0, (2.4, 2.6, 0.5), (0.5, -2.2, 4.4), 18),
        (T_DEX_LAND - 6, (2.35, 2.5, 0.55), (0.5, -2.2, 2.0), 18),
        (T_B - 1, (2.3, 2.3, 0.6), (0.5, -2.4, 1.4), 20),
    ], ease="EASE_IN_OUT", shake=0.01, seed=7014)
    # B: сбоку у вагонеток, на уровне плеч
    look.camera_move(cams["B"], [
        (T_B, (2.9, -0.2, 1.75), (0.45, -2.3, 1.25), 26),
        (T_GO, (2.9, -0.15, 1.75), (0.45, -2.3, 1.2), 26),
        (T_C - 1, (2.95, 0.4, 1.6), (0.5, 2.4, 1.0), 24),
    ], ease="EASE_IN_OUT", shake=0.012, seed=7015)
    # C: низко у рельсов впереди — проносятся мимо
    look.camera_move(cams["C"], [
        (T_C, (2.05, 21.0, 0.45), (0.5, 4.0, 1.1), 24),
        (F1, (2.05, 21.0, 0.45), (0.5, 18.0, 0.9), 24),
    ], ease="EASE_IN_OUT", shake=0.02, seed=7016)
    return dict(frames=(F0, F1))


_ = (math, S5)
