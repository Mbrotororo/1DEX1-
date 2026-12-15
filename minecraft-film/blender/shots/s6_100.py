"""s6_100 · Стена лоз (6,5 с = 156 кадров). Комната яйца; яйца больше нет.

A (1–27): из-за плеча Херобрина: ладонь сжимается в кулак, глаза
вспыхивают. Хранительница срывается с места и бежит к окну.
B (28–75): со стороны окна: разворачивается, бьёт посохом в пол — от стены
до стены вырастает стена лоз. Херобрин бросается следом — и упирается лицом
в листья. Сквозь листья — его белые глаза. Хранительница прыгает на
подоконник.
C (76–100): снаружи, под окном: она на миг оглядывается и прыгает в ночь —
мимо нас, вслед за 1DEX1.
D (101–156): изнутри: красный меч разрубает стену наискось, верх валится
к нам. Херобрин проходит в пролом, подходит к окну и смотрит вниз.
"""

import math

from mcfilm import look, sfx
from mcfilm import villains as V

from shots import s2_common as S2
from shots import s5_common as S5
from shots import s6_common as S6
from shots.s6_050 import LANCE_LAND, RAIL_EGG, TAKEOFF
from shots.s6_080 import _yaw

F0, F1 = 1, 156
T_B, T_C, T_D = 28, 76, 101
NW = S6.NW_DIR
LEFT = (-NW[1], NW[0])


def along(d, side=0.0):
    """Точка на оси окна: d м от центра комнаты, side м влево от оси."""
    return (S6.C[0] + NW[0] * d + LEFT[0] * side, S6.C[1] + NW[1] * d + LEFT[1] * side)


KW = along(5.0)                 # Хранительница у окна (за будущей стеной)
SILL = along(6.5)               # подоконник (верх — Z+42)
HB_WALL = (-1.6, 25.55)         # Херобрин упирается в стену
HB_WIN = along(5.25)            # Херобрин у окна в конце
WALL_P0 = S6.polar(90.3, 6.05)  # хорда поперёк окна, 4,3 м от центра
WALL_P1 = S6.polar(179.7, 6.05)


def build():
    cams = {k: look.camera(f"Cam{k}", lens=30, loc=(0, 0, 0)) for k in "ABCD"}
    cuts = [(F0, cams["A"]), (T_B, cams["B"]), (T_C, cams["C"]), (T_D, cams["D"])]
    view = look.view_proxy(cuts)
    env = S6.room(F0, F1, view=view, beats=(), aura_rate=0, egg=False)
    Z, G = env["Z"], env["G"]
    R = Z + S2.RING
    S5.key_visible(env["glass"], F0, False)          # окно разбито
    S6.lying_item("crimson_lance", (*LANCE_LAND, G + 0.05), -60.0, obj_name="CrimsonLance_floor")

    # ================= Хранительница =================
    k0 = (-0.6, 24.75)
    k = S6.keeper(frame=F0, loc=(*k0, G), turn=S6.hd(S6.K_IN, S6.DX_END))
    LOWER = {"arm_up.R": (-6, 0, 6), "arm_lo.R": (-10, 0, 0), "chest": (2, 0, 0),
             "head": (4, 0, 0)}
    k.pose(F0, "idle", extra=LOWER)
    k.face(F0, brows="down", lids=0.1, mouth=0.0)
    k.face(4, brows="up", lids=0.0, mouth=0.2)
    T_RUN = 6
    f = k.walk(T_RUN, [(*k0, G), (-1.9, 25.3, G), (*KW, G)], speed=4.2)
    # разворот к ним — посох вверх — удар в пол
    to_hb = S6.near(k._turn, S6.hd(KW, HB_WALL))
    k.place(f + 2, turn=to_hb)
    T_SLAM = max(f + 8, 28)
    k.pose(T_SLAM - 6, "hold", extra=S6.STAFF_UP, easing="EASE_OUT")
    k.face(T_SLAM - 6, brows="angry", lids=0.0, mouth=0.4)
    k.pose(T_SLAM, "hold", extra=S6.STAFF_DOWN, easing="EASE_IN")
    sfx.at(T_SLAM, "dig/wood2", obj=k.rig, vol=1.0, pitch=0.8)
    sfx.at(T_SLAM, "synth/thud", obj=k.rig, vol=0.6, pitch=1.3)
    wall = S6.vine_wall("VineWall2", WALL_P0, WALL_P1, G - 1.5, Z + 48.0, T_SLAM + 1, dur=14,
                        seed=6100)
    k.pose(T_SLAM + 10, "hold", extra={**S6.STAFF_ACROSS, "head": (-6, 0, 0)},
           easing="EASE_IN_OUT")
    k.face(T_SLAM + 12, brows="angry", lids=0.1, mouth=0.0)
    # вплотную к листьям — его глаза. Она отступает на шаг и — к окну
    T_TURN = T_SLAM + 20
    to_win = S6.near(to_hb, S6.hd(KW, SILL))
    k.place(T_TURN, turn=to_hb)
    k.place(T_TURN + 6, turn=to_win)
    k.face(T_TURN + 2, brows="up", lids=0.0, mouth=0.1)
    f = k.hop_to(T_TURN + 8, (*SILL, Z + 42.0), height=0.35, n_air=9, crouch=3)
    k.pose(f, "crouch", extra={"head": (-10, 0, 0), **S6.STAFF_ACROSS})
    # оглянулась
    k.pose(T_C + 4, "crouch", extra={"head": (-6, 40, 0), **S6.STAFF_ACROSS},
           easing="EASE_IN_OUT")
    k.face(T_C + 4, brows="down", lids=0.15, mouth=0.0)
    k.pose(T_C + 12, "crouch", extra={"head": (-14, 0, 0), **S6.STAFF_ACROSS},
           easing="EASE_IN_OUT")
    k.face(T_C + 12, brows="angry", lids=0.0, mouth=0.0)
    # прыжок в ночь: вперёд-вниз по оси окна
    F_JUMP = T_C + 15
    N_J = 12
    k.free(F_JUMP, F1)
    k.pose(F_JUMP + 2, "idle", extra={"chest": (20, 0, 0), "head": (-20, 0, 0),
                                      "arm_up.L": (-150, 0, -10), "arm_lo.L": (-10, 0, 0),
                                      "leg_up.R": (30, 0, 0), "leg_up.L": (-20, 0, 0)})
    sfx.mark(k.rig, F_JUMP, "jump", amp=0.9)
    sfx.at(F_JUMP + 3, "synth/whoosh", obj=k.rig, vol=0.45, pitch=1.1)
    for i in range(N_J + 1):
        t = i / N_J
        d = 6.5 + 4.0 * t
        z = Z + 42.0 + 1.6 * t - 3.6 * t * t
        k.place(F_JUMP + i, (*along(d), z), interp="LINEAR")
        k.tilt(F_JUMP + i, 30 * t, 0, interp="LINEAR")
    k.place(F_JUMP + N_J + 1, (*along(12.0), Z + 30.0))
    k.life(F0, F_JUMP - 2, seed=6101, amount=0.2, gaze=False)
    k.finish()

    # ================= Херобрин =================
    ht = S6.hd(S6.H_IN, S6.DX_END)
    hb = S6.villain("herobrine", frame=F0, loc=(*S6.H_IN, G), turn=ht)
    V.eyes_glow(hb.ch, F0, strength=20.0, start=20.0, dur=1)
    hb.pose(F0, "idle", extra={**S6.PALM, "head": (10, 0, 0)})
    hb.face(F0, brows="angry", lids=0.2)
    # пустая ладонь сжимается в кулак, глаза вспыхивают
    FIST = {"arm_up.L": (-40, 0, 6), "arm_lo.L": (-30, 0, 0), "head": (-2, 0, 0)}
    hb.pose(8, "idle", extra=FIST, easing="EASE_IN")
    V.eyes_glow(hb.ch, 8, strength=40.0, start=20.0, dur=4)
    hb.face(8, brows="angry", lids=0.0)
    sfx.at(9, "dig/cloth3", obj=hb.rig, vol=0.5, pitch=0.7)
    hb.pose(14, "idle", extra={"head": (-4, _yaw(S6.H_IN, ht, KW), 0)}, easing="EASE_IN_OUT")
    # бросается к окну — и упирается в стену
    f = hb.walk(T_SLAM + 4, [(*S6.H_IN, G), (*HB_WALL, G)], speed=3.6)
    hb.pose(f, "idle", extra={"chest": (-8, 0, 0), "head": (-6, 0, 0)}, easing="EASE_OUT")
    sfx.at(f, "dig/grass3", obj=hb.rig, vol=0.7, pitch=0.7)
    hb.place(f + 1, turn=S6.near(hb._turn, S6.hd(HB_WALL, KW)))
    hb.pose(f + 10, "idle", extra={"head": (2, 0, 0)}, easing="EASE_IN_OUT")
    # меч вверх — разрубил
    T_CUT = T_D + 10
    hb.pose(T_CUT - 14, "idle", extra={"head": (-6, 0, 0)}, easing="EASE_IN_OUT")
    hb.swing(T_CUT - 6, "slash")
    S6.vine_cut(wall, T_CUT, fall_to=(NW[0] * 1.6, NW[1] * 1.6), camera=view, seed=6102)
    sfx.at(T_CUT, "entity/player/attack/sweep", obj=hb.rig, vol=1.0, pitch=0.7)
    # в пролом — к окну, смотрит вниз
    f = hb.walk(T_CUT + 12, [(*HB_WALL, G), (*HB_WIN, G)], speed=1.9)
    hb.place(f + 4, turn=S6.near(hb._turn, S6.hd(HB_WIN, SILL)))
    hb.pose(f + 4, "idle", extra={"head": (34, 0, 0), "chest": (8, 0, 0)}, easing="EASE_IN_OUT")
    hb.life(F0, F1, seed=6103, amount=0.08, gaze=False, blinks=False)
    hb.finish()

    # ================= Двойник, Жнец, Багровый =================
    db = S6.villain("double", frame=F0, loc=(*S6.D_IN, G), turn=S6.hd(S6.D_IN, S6.DX_END))
    db.pose(F0, "hold")
    # отступает, пропуская Херобрина; голову — за ним
    db.walk(T_SLAM + 2, [(*S6.D_IN, G), (-0.2, 27.2, G)], speed=1.6)
    V.mirror_delay(hb, db, 10, F0, F1, bones=("head", "arm_up.L", "arm_lo.L"))
    db.life(F0, F1, seed=6104, amount=0.15)
    db.finish()
    rt = S6.hd(S6.R_IN, S6.K_IN)
    rp = S6.villain("reaper", frame=F0, loc=(*S6.R_IN, G), turn=rt)
    rp.pose(F0, "hold", extra={"head": (0, _yaw(S6.R_IN, rt, S6.NW_IN, 80), 0)})
    rp.pose(T_SLAM + 6, "hold", extra={"head": (-6, _yaw(S6.R_IN, rt, KW, 80), 8)},
            easing="EASE_IN_OUT")
    rp.life(F0, F1, seed=6105, amount=0.25, gaze=False)
    rp.finish()
    fr2 = (RAIL_EGG[0] - TAKEOFF[0], RAIL_EGG[1] - TAKEOFF[1])
    n = math.hypot(*fr2)
    root2 = (RAIL_EGG[0] - fr2[0] / n * 0.55, RAIL_EGG[1] - fr2[1] / n * 0.55)
    cr = S6.villain("crimson", frame=F0, loc=(*root2, R), turn=S6.hd(root2, S6.DX_END),
                    weapon=False)
    cr.pose(F0, "kneel", extra={"head": (-6, 0, 0)})
    cr.face(F0, brows="up", lids=0.0, mouth=0.8)
    cr.face(T_SLAM + 4, brows="up", lids=0.0, mouth=0.3)
    cr.free(F0, F1)
    cr.life(F0, F1, seed=6106, amount=0.2, gaze=False)
    cr.finish()

    # ================= камеры =================
    # A: из-за плеча Херобрина — кулак, она бежит к окну
    look.camera_move(cams["A"], [
        (F0, (2.4, 24.35, G + 1.9), (-1.2, 25.4, G + 1.4), 30),
        (T_B - 1, (2.35, 24.4, G + 1.9), (-2.9, 26.0, G + 1.35), 28),
    ], ease="EASE_IN_OUT", shake=0.006, seed=6107)
    # B: со стороны окна: удар посохом, стена, его глаза сквозь листья, подоконник
    look.camera_move(cams["B"], [
        (T_B, (-0.95, 27.35, G + 1.5), (-2.4, 25.6, G + 1.5), 22),
        (T_TURN, (-0.95, 27.35, G + 1.5), (-2.2, 25.7, G + 1.55), 24),
        (T_C - 1, (-0.97, 27.37, G + 1.5), (-3.9, 26.9, G + 1.8), 22),
    ], ease="EASE_IN_OUT", shake=0.008, seed=6108)
    # C: снаружи, на оси окна: оглянулась — прыгает мимо нас
    out = along(12.5)
    look.camera_move(cams["C"], [
        (T_C, (out[0], out[1], G + 0.3), (*along(6.8), G + 2.0), 24),
        (F_JUMP + 4, (out[0], out[1], G + 0.3), (*along(8.6), G + 2.0), 22),
        (T_D - 1, (out[0] + 0.1, out[1] + 0.1, G + 0.25), (*along(11.0), G - 1.6), 20),
    ], ease="EASE_IN_OUT", shake=0.015, seed=6109)
    # D: изнутри: меч режет стену, верх валится к нам; он — к окну
    look.camera_move(cams["D"], [
        (T_D, (-1.6, 27.9, G + 0.9), (-1.6, 25.6, G + 1.8), 24),
        (T_CUT + 16, (-1.6, 27.9, G + 0.95), (-2.2, 25.8, G + 1.6), 24),
        (F1, (-1.55, 27.92, G + 1.0), (-3.0, 26.3, G + 1.7), 26),
    ], ease="EASE_IN_OUT", shake=0.006, seed=6110)
    S2.cuts(cuts)
    return dict(frames=(F0, F1))
