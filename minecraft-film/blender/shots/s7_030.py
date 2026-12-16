"""s7_030 · Тень (6 с = 144 кадра). Музыка «Movement Proposition».

A (1–44): из-за плеча 1DEX1 вперёд по тоннелю: фонари проносятся мимо;
   впереди у правой стены стоит чёрная фигура в дымной ауре. 1DEX1 встаёт
   в вагонетке во весь рост, топор наготове.
B (45–80): за спиной Тени, низко: она медленно вынимает катану из-за спины,
   из темноты на неё летит свет фонаря вагонеток.
C (81–104): с вагонетки слева: 1DEX1 пригибается и рубит топором наотмашь —
   Тень разрублена пополам.
D (105–144): у стены за Тенью: вагонетки проносятся мимо камеры, две половины
   Тени падают и рассыпаются чёрным дымом.
"""

import math

import bpy

from mcfilm import anim, gore, items, look, minecart, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s6_common as S6
from shots import s7_common as S7

F0, F1 = 1, 144
V8 = 8.0
Y0 = 93.7                       # y передней вагонетки в F0 (конец s7_020)
CUT_B, CUT_C, CUT_D = 45, 81, 105
T_PUT = 18                      # кладёт яйцо в вагонетку
T_UP = 26                       # 1DEX1 встаёт
T_DRAW = 52                     # Тень вынимает катану
T_CUT = 96                      # удар
FZ = minecart.FLOOR_Z
SX = 1.95                       # Тень у правой стены (x)


def y1(f):
    return Y0 + V8 * (f - F0) / 24.0


YS = y1(T_CUT) + 0.15           # где стоит Тень


def build():
    T = S7.tunnel(F0, F1, station=False)
    sc = bpy.context.scene
    s0 = Y0 - S7.ROUTE[0][1]
    c1, c2, s_of = S7.carts(F0, F1, speeds=[(F0, V8), (F1, V8)], s0=s0)
    S7.cart_sound(c1, F0, F1, s_of)
    S7.powered_switch(T, F0)

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=(0.0, 0.0, FZ), turn=180.0)
    S7.seat(a, c1)
    S7.axe_in_hand_from_start(a, F0)
    a.place(F0, (0.0, 0.0, FZ), turn=180.0)
    EGG = dict(S7.EGG_LEFT)
    FREE = {"arm_up.L": (-30, 0, 12), "arm_lo.L": (-60, 0, 0)}
    READY = {**EGG, "arm_up.R": (-40, 0, -14), "arm_lo.R": (-10, 0, 0)}
    a.pose(F0, "kneel", extra={**READY, "chest": (-2, -30, 0), "head": (-8, -60, 0)})
    a.face(F0, brows="angry", mouth=0.0, lids=0.1)
    a.pose(10, "kneel", extra={**READY, "chest": (6, 0, 0), "head": (-6, 0, 0)},
           easing="EASE_IN_OUT")
    a.face(12, brows="angry", mouth=0.0, lids=0.35)        # прищур: впереди кто-то
    # кладёт яйцо на дно вагонетки
    a.pose(T_PUT, "kneel", extra={**READY, "chest": (34, 0, 0), "head": (-30, 0, 0),
                                  "arm_up.L": (-40, 0, 10), "arm_lo.L": (-30, 0, 0)},
           easing="EASE_IN_OUT")
    a.pose(T_UP, "kneel", extra={**READY, **FREE, "chest": (16, 0, 0), "head": (-10, 0, 0)},
           easing="EASE_IN_OUT")
    # встаёт во весь рост
    a.pose(T_UP + 10, "idle", extra={**READY, **FREE, "chest": (6, 0, 0), "head": (-6, 0, 0),
                                     "leg_up.R": (-10, 0, 0), "leg_up.L": (8, 0, 0)},
           easing="EASE_IN_OUT")
    sfx.mark(a.rig, T_UP + 10, "step", amp=0.5)
    STAND = {**FREE, "arm_up.R": (-34, 0, -10), "arm_lo.R": (-40, 0, 0), "chest": (6, 0, 0),
             "leg_up.R": (-12, 0, 0), "leg_up.L": (10, 0, 0), "leg_lo.R": (14, 0, 0),
             "leg_lo.L": (10, 0, 0)}
    a.pose(60, "idle", extra=STAND, easing="EASE_IN_OUT")
    a.face(64, brows="angry", mouth=0.0, lids=0.2)
    EGG = FREE
    # поворот к правой стене и низкая стойка
    a.place(70, (0.0, 0.0, FZ), turn=180.0)
    a.place(T_CUT - 8, (0.0, 0.0, FZ), turn=128.0)
    LOW = dict(anim.POSES["crouch"])
    LOW.update(EGG)
    LOW["chest"] = (22, 0, 0)
    LOW["drop"] = 1.4
    a.pose(T_CUT - 8, LOW, extra={"arm_up.R": (-50, -30, 50), "arm_lo.R": (-20, 0, 0),
                                  "head": (-14, 0, 0)}, easing="EASE_IN_OUT")
    a.face(T_CUT - 6, brows="angry", mouth=0.45, lids=0.0)
    a.swing(T_CUT - 5, "slash", base=LOW)
    a.place(T_CUT + 8, (0.0, 0.0, FZ), turn=150.0)
    a.pose(T_CUT + 16, LOW, extra={"arm_up.R": (-40, 30, -30), "arm_lo.R": (-20, 0, 0),
                                   "head": (-10, -30, 0), "chest": (14, -20, 0)},
           easing="EASE_OUT")
    a.place(T_CUT + 30, (0.0, 0.0, FZ), turn=180.0)
    a.pose(T_CUT + 34, "kneel", extra={**READY, "chest": (-4, -34, 0), "head": (-8, -60, 0)},
           easing="EASE_IN_OUT")
    a.face(T_CUT + 34, brows="angry", mouth=0.0, lids=0.2)
    a.pose(F1, "kneel", extra={**READY, "chest": (4, -20, 0), "head": (-6, -30, 0)})
    a.life(F0, F1, seed=7031, amount=0.2, gaze=False)
    a.finish()
    egg, egg_li = S7.held_egg(a, F0, loc=S7.EGG_AT_LEFT)
    S7.egg_move(egg, a, [(8, S7.EGG_AT_LEFT), (T_PUT, S7.EGG_LOW)])
    S7.egg_put_down(a, egg, egg_li, c1, T_PUT + 1)

    # ================= Хранительница =================
    k = S6.keeper(frame=F0, loc=(0.0, 0.0, FZ), turn=180.0)
    S7.seat(k, c2)
    k.place(F0, (0.0, 0.0, FZ), turn=180.0)
    CR = {**S6.STAFF_ACROSS, "chest": (14, 0, 0), "head": (-16, 0, 0)}
    k.pose(F0, "crouch", extra={**S6.STAFF_ACROSS, "chest": (2, -34, 0), "head": (-6, -62, 0)})
    k.pose(20, "crouch", extra=CR, easing="EASE_IN_OUT")
    k.pose(70, "crouch", extra={**S6.STAFF_ACROSS, "chest": (6, 0, 0), "head": (-10, 0, 0)},
           easing="EASE_IN_OUT")
    k.face(70, brows="angry")
    k.pose(T_CUT, "crouch", extra={**S6.STAFF_ACROSS, "chest": (24, 0, 0), "head": (0, 0, 0)},
           easing="EASE_IN")           # пригнулась
    k.pose(T_CUT + 14, "crouch", extra={**S6.STAFF_ACROSS, "chest": (6, -30, 0),
                                        "head": (-6, -66, 0)}, easing="EASE_IN_OUT")
    k.pose(F1, "crouch", extra={**S6.STAFF_ACROSS, "chest": (4, -20, 0), "head": (-6, -40, 0)})
    k.life(F0, F1, seed=7032, amount=0.2, gaze=False)
    k.finish()

    # ================= Тень =================
    sh = V.build("shadow", "Shadow", loc=(SX, YS, 0.0), turn=0.0, frame=F0, aura=False)
    sh.aura = V.aura_fx(sh.ch, "shadow", frames=(F0 - 40, T_CUT + 14))
    for o in sh.aura["shells"]:
        o["aura"] = 1
    kat = items.build("shadow_katana", obj_name="Shadow_katana_hand")
    sh.pose(F0, "idle")
    sc.frame_set(F0)
    items.hold(sh.ch, kat, "R", tilt=10)
    S5.key_visible(kat, T_DRAW + 5, True)
    S5.key_visible(sh.weapon, T_DRAW + 5, False)
    sh.pose(F0, "idle", extra={"head": (10, 0, 0), "chest": (6, 0, 0)})
    sh.pose(30, "idle", extra={"head": (4, 0, 0)})
    sh.pose(44, "idle", extra={"head": (-4, 0, 0)}, easing="EASE_IN_OUT")   # поднял голову
    sh.blink(48)
    reach = {"arm_up.R": (-172, 0, -18), "arm_lo.R": (-70, 0, 0), "head": (-4, 10, 0),
             "chest": (-4, -10, 0)}
    sh.pose(T_DRAW, "idle", extra=reach, easing="EASE_OUT")
    sh.pose(T_DRAW + 10, "idle", extra={"arm_up.R": (-130, 0, 30), "arm_lo.R": (-20, 0, 0)},
            easing="EASE_IN_OUT")
    sfx.at(T_DRAW + 6, "item/armor/equip_iron", obj=sh.rig, vol=0.7, pitch=0.8)
    sfx.at(T_DRAW + 8, "entity/player/attack/sweep", obj=sh.rig, vol=0.5, pitch=0.7)
    # стойка: катана двумя руками у плеча, клинок назад-вверх
    GUARD = {"chest": (8, -16, 0), "head": (-2, 14, 0),
             "arm_up.R": (-70, 0, 40), "arm_lo.R": (-80, 0, 0),
             "arm_up.L": (-80, 0, -30), "arm_lo.L": (-70, 0, 0),
             "leg_up.R": (14, 0, 0), "leg_up.L": (-20, 0, 0), "leg_lo.L": (20, 0, 0),
             "leg_lo.R": (10, 0, 0), "drop": 0.8}
    sh.pose(T_DRAW + 20, "idle", extra=GUARD, easing="EASE_IN_OUT")
    sh.pose(T_CUT - 6, "idle", extra=GUARD)
    sh.pose(T_CUT - 1, "idle", extra={**GUARD, "arm_up.R": (-150, 0, 20),
                                      "arm_up.L": (-150, 0, -10)}, easing="EASE_OUT")
    sh.life(F0, T_CUT - 8, seed=7033, amount=0.25, gaze=False)
    sh.finish()

    # разрублена пополам: верх улетает по ходу вагонеток, ноги падают
    cut = gore.sever(sh.ch, "chest", T_CUT, push=(0.6, 3.4, 1.4), spin=7.0, seed=7034,
                     floor=0.0, spray=False)
    S5.key_visible(kat, T_CUT + 14, False)
    legs_fall = (T_CUT, T_CUT + 10)
    sh.free(*legs_fall)
    sh.tilt(T_CUT + 2, x=0.0)
    sh.tilt(T_CUT + 12, x=84.0, interp="LINEAR")              # ноги валятся вперёд
    sh.place(T_CUT + 12, (SX, YS, 0.1))
    sfx.at(T_CUT, "entity/player/attack/strong", pos=(SX, YS, 0.9), vol=1.0)
    sfx.at(T_CUT, "mob/endermen/portal", pos=(SX, YS, 0.9), vol=0.6, pitch=0.6)
    sfx.at(T_CUT + 14, "random/fizz", pos=(SX, YS, 0.5), vol=0.8, pitch=0.6)
    sc.frame_set(T_CUT + 14)
    piece_at = tuple(cut["piece"].matrix_world.translation)
    S5.hide_from(sh, T_CUT + 14)
    S5.key_visible(cut["piece"], T_CUT + 14, False)
    S5.key_visible(cut["piece"], T_CUT, True)

    # ================= камеры =================
    cams = {n: look.camera(f"Cam{n}", lens=24, loc=(0, 0, 0)) for n in "ABCD"}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_C, cams["C"]), (CUT_D, cams["D"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)

    def rig_cam(key, cart, keys, shake):
        tgt = look.camera_move(cams[key], keys, ease="EASE_IN_OUT", shake=shake,
                               seed=7040 + ord(key))
        if cart is not None:
            S7.on_cart(cams[key], cart)
            S7.on_cart(tgt, cart)

    # A: из-за левого плеча 1DEX1 вперёд
    rig_cam("A", c1, [
        (F0, (0.55, -0.6, 1.75), (0.2, 14.0, 0.7), 28),
        (T_UP, (0.6, -0.65, 1.8), (0.3, 14.0, 0.8), 28),
        (CUT_B - 1, (0.65, -0.75, 2.25), (0.6, 12.0, 1.0), 30),
    ], 0.012)
    # B: за спиной Тени, низко (камера стоит, вагонетки летят на неё)
    rig_cam("B", None, [
        (CUT_B, (2.6, YS + 4.6, 0.4), (-0.4, YS - 8.0, 1.25), 22),
        (CUT_C - 1, (2.55, YS + 4.4, 0.45), (-0.2, YS - 8.0, 1.2), 22),
    ], 0.006)
    # C: с вагонетки слева на 1DEX1 и правую стену
    rig_cam("C", c1, [
        (CUT_C, (-1.35, 1.5, 1.2), (1.1, -0.1, 0.95), 22),
        (CUT_D - 1, (-1.35, 1.2, 1.15), (1.0, -0.7, 0.9), 22),
    ], 0.018)
    # D: у правой стены впереди: вагонетки мимо, половины Тени в дым
    rig_cam("D", None, [
        (CUT_D, (2.5, YS + 4.2, 0.75), (1.2, YS + 0.4, 0.6), 24),
        (F1, (2.5, YS + 4.0, 0.8), (1.5, YS + 0.6, 0.5), 26),
    ], 0.008)

    # чёрный дым: на срезе и когда половины рассыпаются
    cut_pt = (SX, YS, 0.75)
    particles.burst("ShadowCut", cut_pt, T_CUT, kind="aura_black", count=24, speed=(0.6, 2.4),
                    life=(14, 28), size=(0.35, 0.1), gravity=-0.6, camera=view, seed=7035,
                    radius=0.3)
    particles.burst("ShadowDust1", (SX, YS + 0.3, 0.3), T_CUT + 13, kind="aura_black",
                    count=20, speed=(0.4, 1.6), life=(18, 32), size=(0.4, 0.12), gravity=-0.8,
                    camera=view, seed=7036, radius=0.5)
    particles.burst("ShadowDust2", piece_at, T_CUT + 13, kind="aura_black", count=20,
                    speed=(0.4, 1.6), life=(18, 32), size=(0.4, 0.12), gravity=-0.8,
                    camera=view, seed=7037, radius=0.5)
    particles.smoke("ShadowLinger", (SX, YS + 0.8, 0.2), frames=(T_CUT + 14, F1),
                    kind="aura_black", rate=2.5, life=(20, 32), size=(0.2, 0.45), camera=view,
                    seed=7038)
    _ = math
    return dict(frames=(F0, F1))
