"""s7_040 · Обвал (7 с = 168 кадров). Музыка «Movement Proposition».

Участок тоннеля с потолком из гравия на деревянных балках и столбах-заборах.
A (1–40): камера стоит в гравийном участке: потолок из гравия, столбы,
   фонари под балками; из темноты летят вагонетки.
B (41–88): с задней вагонетки назад: Маска снова бежит за ними меж столбов.
C (89–112): снизу у передней вагонетки: 1DEX1 встаёт и рубит топором
   балку над головой — щепки, балка ломается.
D (113–168): у начала гравийного участка, за спиной Маски: гравий падает
   рядами, волна обвала идёт назад по тоннелю на Маску и камеру; Маска
   тормозит, смотрит вверх, закрывается руками — её засыпает. Пыль.
"""

import math

import bpy

from mcfilm import look, minecart, particles, sfx
from shots import s5_common as S5
from shots import s6_common as S6
from shots import s7_common as S7

F0, F1 = 1, 168
V8 = 8.0
Y0 = 141.4                     # y передней вагонетки в F0 (конец s7_030)
CUT_B, CUT_C, CUT_D = 41, 89, 113
T_CHOP = 97                    # топор в балку
T_FALL = T_CHOP + 3            # гравий пошёл
FZ = minecart.FLOOR_Z
MASK_STOP = 159.5              # где Маска остановится (её засыплет)


def y1(f):
    return Y0 + V8 * (f - F0) / 24.0


def build():
    T = S7.tunnel(F0, F1, station=False, gravel_drop=True)
    info = T["info"]
    sc = bpy.context.scene
    s0 = Y0 - S7.ROUTE[0][1]
    c1, c2, s_of = S7.carts(F0, F1, speeds=[(F0, V8), (F1, V8)], s0=s0)
    S7.cart_sound(c1, F0, F1, s_of)
    S7.powered_switch(T, F0)
    S7.egg_in_cart(c1, F0)

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=(0.0, 0.0, FZ), turn=180.0)
    S7.seat(a, c1)
    S7.axe_in_hand_from_start(a, F0)
    a.place(F0, (0.0, 0.0, FZ), turn=180.0)
    FREE = {"arm_up.L": (-30, 0, 12), "arm_lo.L": (-60, 0, 0)}
    READY = {**FREE, "arm_up.R": (-40, 0, -14), "arm_lo.R": (-10, 0, 0)}
    a.pose(F0, "kneel", extra={**READY, "chest": (-4, -30, 0), "head": (-8, -60, 0)})
    a.face(F0, brows="angry", mouth=0.0, lids=0.1)
    a.pose(30, "kneel", extra={**READY, "chest": (-6, -34, 0), "head": (-10, -64, 0)},
           easing="EASE_IN_OUT")
    # смотрит вверх на гравий, потом вперёд — на балку: придумал
    a.pose(54, "kneel", extra={**READY, "chest": (-10, 0, 0), "head": (-46, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(56, brows="up", mouth=0.1, lids=0.0)
    a.pose(70, "kneel", extra={**READY, "chest": (4, 0, 0), "head": (-24, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(72, brows="angry", mouth=0.0, lids=0.2)
    # встаёт, замах снизу и удар вверх в балку (подпрыгнул в вагонетке)
    a.pose(84, "idle", extra={**FREE, "arm_up.R": (-30, 0, -10), "arm_lo.R": (-40, 0, 0),
                              "chest": (6, 0, 0), "head": (-30, 0, 0)}, easing="EASE_IN_OUT")
    sfx.mark(a.rig, 84, "step", amp=0.5)
    a.pose(T_CHOP - 5, "idle", extra={**FREE, "arm_up.R": (40, 0, -16), "arm_lo.R": (-20, 0, 0),
                                      "chest": (14, 10, 0), "head": (-36, 0, 0),
                                      "leg_up.R": (-20, 0, 0), "leg_lo.R": (30, 0, 0),
                                      "leg_up.L": (-20, 0, 0), "leg_lo.L": (30, 0, 0),
                                      "drop": 1.2}, easing="EASE_IN_OUT")
    a.face(T_CHOP - 5, brows="angry", mouth=0.5, lids=0.0)
    a.pose(T_CHOP, "idle", extra={**FREE, "arm_up.R": (-168, 0, -6), "arm_lo.R": (-6, 0, 0),
                                  "chest": (-10, -6, 0), "head": (-40, 0, 0)}, easing="EASE_OUT")
    a.place(T_CHOP - 4, (0.0, 0.0, FZ), turn=180.0)
    a.place(T_CHOP, (0.0, 0.0, FZ + 0.22), turn=180.0)
    a.place(T_CHOP + 6, (0.0, 0.0, FZ), turn=180.0)
    sfx.at(T_CHOP - 3, "entity/player/attack/sweep", obj=a.rig, vol=0.8, pitch=0.9)
    a.free(T_CHOP - 3, T_CHOP + 5)
    a.pose(T_CHOP + 6, "crouch", extra={**FREE, "arm_up.R": (-60, 0, -14), "arm_lo.R": (-40, 0, 0),
                                        "head": (-10, 0, 0)}, easing="EASE_OUT")
    sfx.mark(a.rig, T_CHOP + 6, "land", amp=0.6)
    a.pose(T_CHOP + 20, "kneel", extra={**READY, "chest": (-4, -34, 0), "head": (-10, -64, 0)},
           easing="EASE_IN_OUT")
    a.face(T_CHOP + 20, brows="up", mouth=0.2, lids=0.0)
    a.pose(F1, "kneel", extra={**READY, "chest": (-4, -36, 0), "head": (-8, -66, 0)})
    a.face(F1 - 20, brows="angry", mouth=0.0, lids=0.1)
    a.life(F0, F1, seed=7041, amount=0.2, gaze=False)
    a.finish()

    # ================= Хранительница =================
    k = S6.keeper(frame=F0, loc=(0.0, 0.0, FZ), turn=180.0)
    S7.seat(k, c2)
    k.place(F0, (0.0, 0.0, FZ), turn=180.0)
    BACK = {**S6.STAFF_ACROSS, "chest": (2, -34, 0), "head": (-6, -62, 0)}
    k.pose(F0, "crouch", extra=BACK)
    k.pose(60, "crouch", extra={**BACK, "head": (-4, -70, 0)}, easing="EASE_IN_OUT")
    k.face(60, brows="angry")
    k.pose(T_FALL + 2, "crouch", extra={**S6.STAFF_ACROSS, "chest": (30, 0, 0), "head": (14, 0, 0),
                                        "arm_up.L": (-150, 0, -20), "arm_lo.L": (-60, 0, 0)},
           easing="EASE_OUT")                         # пригнулась, рука над головой
    k.face(T_FALL + 2, brows="up", mouth=0.3, lids=0.4)
    k.pose(T_FALL + 26, "crouch", extra=BACK, easing="EASE_IN_OUT")
    k.face(T_FALL + 26, brows="up", mouth=0.1, lids=0.0)
    k.pose(F1, "crouch", extra={**BACK, "head": (-6, -66, 0)})
    k.life(F0, F1, seed=7042, amount=0.2, gaze=False)
    k.finish()

    # ================= камеры =================
    cams = {n: look.camera(f"Cam{n}", lens=24, loc=(0, 0, 0)) for n in "ABCD"}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_C, cams["C"]), (CUT_D, cams["D"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)

    # ================= обвал =================
    S7.beam_break(info, T_CHOP, seed=7043, camera=view)
    landed = S7.gravel_collapse(info, T_FALL, seed=7044, camera=view, frames=(F0, F1))
    particles.burst("ChopSparks", (0.5, S7.CHOP_Y + 0.2, 3.1), T_CHOP, kind="chip", count=14,
                    speed=(1.5, 3.0), life=(8, 16), size=(0.1, 0.05), gravity=-9.0,
                    camera=view, seed=7045, radius=0.3)
    # песок сыплется с потолка ещё до удара (страшный потолок)
    for i, yy in enumerate((156.5, 160.5, 165.5, 171.5)):
        particles.smoke(f"GravelTrickle{i}", (0.2 + 0.6 * (i % 2), yy, 3.9), frames=(F0, T_FALL),
                        kind="chip", rate=4.0, life=(12, 18), rise=-4.0, drift=(0.0, 0.0),
                        size=(0.07, 0.05), spread=0.3, camera=view, seed=7046 + i)

    # ================= Маска =================
    m = S5.villain("mask", frame=F0, loc=(0.5, 131.0, 0.0), turn=180.0, name="Mask")
    m.place(F0, (0.5, 131.0, 0.0), turn=180.0)
    end = m.walk(F0, [(0.5, 131.0, 0.0), (0.5, MASK_STOP, 0.0)], speed=7.0, ease=0.45,
                 hold_item=True)
    rows = [y for y in landed if abs(y + 0.5 - MASK_STOP) < 0.6]
    y_row = rows[0] if rows else int(MASK_STOP)
    n_fall = round(math.sqrt(2 * S7.TOP / 16.0) * 24)
    f_row = landed[y_row] - n_fall                  # ряд над ней пошёл вниз
    T_BURY = f_row + round(math.sqrt(2 * (S7.TOP - 1.9) / 16.0) * 24)
    m.pose(end + 2, "idle", extra={"chest": (10, 0, 0), "head": (6, 0, 0)}, easing="EASE_OUT")
    m.pose(f_row - 6, "idle", extra={"chest": (-10, 0, 0), "head": (-50, 0, 0)},
           easing="EASE_IN_OUT")               # смотрит вверх
    m.pose(T_BURY - 3, "crouch", extra={"head": (-10, 0, 0),
                                        "arm_up.R": (-160, 0, 30), "arm_lo.R": (-60, 0, 0),
                                        "arm_up.L": (-160, 0, -30), "arm_lo.L": (-60, 0, 0)},
           easing="EASE_OUT")                   # закрылась руками
    m.finish()
    S5.hide_from(m, T_BURY)
    sfx.at(T_BURY, "mob/zombie/hurt2", obj=m.rig, vol=0.5, pitch=1.4)

    def rig_cam(key, cart, keys, shake):
        tgt = look.camera_move(cams[key], keys, ease="EASE_IN_OUT", shake=shake,
                               seed=7050 + ord(key))
        if cart is not None:
            S7.on_cart(cams[key], cart)
            S7.on_cart(tgt, cart)

    # A: стоит в гравийном участке, вагонетки летят на камеру
    rig_cam("A", None, [
        (F0, (1.9, 169.0, 2.3), (0.2, 152.0, 1.6), 24),
        (CUT_B - 1, (1.85, 168.6, 2.1), (0.3, 152.0, 1.2), 24),
    ], 0.006)
    # B: с задней вагонетки назад, над Хранительницей
    rig_cam("B", c2, [
        (CUT_B, (0.75, 0.6, 1.95), (0.2, -10.0, 0.8), 26),
        (CUT_C - 1, (0.7, 0.55, 1.9), (0.3, -10.0, 0.9), 26),
    ], 0.012)
    # C: снизу впереди-справа: удар в балку
    rig_cam("C", c1, [
        (CUT_C, (0.95, 1.7, 0.85), (0.25, 0.0, 2.3), 20),
        (CUT_D - 1, (0.95, 1.6, 0.8), (0.2, -0.8, 2.8), 20),
    ], 0.018)
    # D: назад, широко: волна обвала и Маска
    rig_cam("D", None, [
        (CUT_D, (1.55, 146.6, 1.35), (0.5, 168.0, 1.5), 30),
        (F1, (1.6, 146.3, 1.25), (0.5, 162.0, 1.1), 32),
    ], 0.01)
    return dict(frames=(F0, F1))
