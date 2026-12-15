"""s6_070 · Оно выбрало (8 с = 192 кадра). Музыка стихает.

A (1–70): сверху, из-за спин: из проёма лестницы, запрыгивая на последние
ступени, поднимается 1DEX1 — топор за спиной, яйцо в обеих руках. Головы
поворачиваются к нему одна за другой. Багровый на перилах поднимает
голову и встаёт на колени. 1DEX1 осторожно проходит к северо-западному
окну, косясь на злодеев.
B (71–130): «как на росписи»: 1DEX1 в середине со светящимся яйцом,
Хранительница слева, Херобрин и Двойник справа. Яйцо бьётся ровно и
ярко — и не исчезает.
C (131–192): Хранительница крупно: медленно опускает посох. Глаза широко
открыты, рот приоткрыт: оно выбрало.
"""

import math

from mcfilm import anim, look, props3d, sets, sfx
from mcfilm import villains as V

from shots import s2_common as S2
from shots import s6_common as S6
from shots.s6_050 import HANG, LANCE_LAND, RAIL_EGG, TAKEOFF

F0, F1 = 1, 192
T_B, T_C = 71, 131
U0 = 38.3
EGG_ARM = (0.0, -0.40, 0.80)
DX_PATH = [(-1.4, 27.0), S6.DX_END]


def _tangent(u):
    a = math.radians(-90.0 + (u + 0.5) * 22.5)
    return anim.Anim.heading(-math.sin(a), math.cos(a))


def _yaw(pos, turn, target, lim=70.0):
    y = (S6.hd(pos, target) - turn + 180.0) % 360.0 - 180.0
    return max(-lim, min(lim, y))


def build():
    cams = {k: look.camera(f"Cam{k}", lens=30, loc=(0, 0, 0)) for k in "ABC"}
    cuts = [(F0, cams["A"]), (T_B, cams["B"]), (T_C, cams["C"])]
    view = look.view_proxy(cuts)
    env = S6.room(F0, F1, view=view, beats=(), aura_rate=0)
    Z, G = env["Z"], env["G"]
    R = Z + S2.RING
    egg, light = env["egg"], env["egg_light"]
    S6.lying_item("crimson_lance", (*LANCE_LAND, G + 0.05), -60.0, obj_name="CrimsonLance_floor")

    # ================= 1DEX1 =================
    a = S6.dex(frame=F0, loc=sets.keep_point(U0, Z), turn=_tangent(U0), axe=False)  # топор за спиной
    a.pose(F0, "hold", extra=S6.EGG_HUG)
    a.face(F0, brows="down", mouth=0.0)
    f = sets.keep_climb(a, F0 + 2, U0, 39.3, Z, speed=2.2, extra=S6.EGG_HUG)
    f = a.hop_to(f + 1, (*S2.ARRIVE, G), height=0.35, n_air=8, crouch=3, extra=S6.EGG_HUG)
    T_UP = f
    # видит всех — брови вверх, глаза бегают
    a.pose(T_UP + 2, "hold", extra={**S6.EGG_HUG, "head": (-4, 30, 0)}, easing="EASE_IN_OUT")
    a.face(T_UP + 2, brows="up", mouth=0.1, lids=0.0)
    a.look(T_UP + 4, 1)
    a.pose(T_UP + 10, "hold", extra={**S6.EGG_HUG, "head": (-2, -26, 0)}, easing="EASE_IN_OUT")
    a.look(T_UP + 11, -1)
    a.look(T_UP + 16, 0)
    f_end = a.walk(T_UP + 14, [(*S2.ARRIVE, G), (*DX_PATH[0], G), (*DX_PATH[1], G)],
                   speed=1.5, extra=S6.EGG_HUG, override=dict(S6.EGG_HUG))
    to_all = S6.near(a._turn, S6.hd(S6.DX_END, (1.2, 25.0)))
    a.place(f_end + 2, turn=a._turn)
    a.place(f_end + 12, turn=to_all)
    a.pose(f_end + 12, "hold", extra={**S6.EGG_HUG, "head": (6, 0, 0)}, easing="EASE_IN_OUT")
    a.face(f_end + 8, brows="up", mouth=0.05, lids=0.0)
    a.blink(f_end + 20)
    a.pose(F1 - 20, "hold", extra={**S6.EGG_HUG, "head": (14, 0, 0)}, easing="EASE_IN_OUT")
    a.face(F1 - 20, brows="up", mouth=0.0, lids=0.1)
    a.life(F0, F1, seed=6070, amount=0.3, gaze=False)
    a.finish()
    held = S6.egg_hold(egg, a, F0, loc=EGG_ARM)
    S6.light_to_held(light, held, F0)
    beats = S6.beats_every(F0 + 6, F1 + 10, gap=16.0, accel=1.0)
    props3d.egg_heartbeat(egg, light, beats, peak=10.0)

    # ================= Хранительница =================
    k_t0 = S6.near(S6.hd(S6.K_IN, S6.H_IN), S6.hd(S6.K_IN, RAIL_EGG) + 20.0)
    k = S6.keeper(frame=F0, loc=(*S6.K_IN, G), turn=k_t0)
    k.pose(F0, "hold", extra={"head": (2, 22, 8)})
    k.face(F0, brows="up", lids=0.3, mouth=0.12)
    to_ar = S6.near(k_t0, S6.hd(S6.K_IN, S2.ARRIVE))
    k.place(T_UP - 6, turn=k_t0)
    k.place(T_UP + 8, turn=to_ar)
    k.pose(T_UP + 8, "hold", extra={"head": (-4, 0, 0)}, easing="EASE_IN_OUT")
    k.face(T_UP - 2, brows="up", lids=0.0, mouth=0.0)
    to_dx = S6.near(to_ar, S6.hd(S6.K_IN, S6.DX_END))
    k.place(T_UP + 30, turn=to_ar)
    k.place(f_end + 4, turn=to_dx)
    k.pose(f_end + 4, "hold", extra={"head": (2, 0, 0)}, easing="EASE_IN_OUT")
    # медленно опускает посох; глаза широко, рот приоткрыт
    LOWER = {"arm_up.R": (-6, 0, 6), "arm_lo.R": (-10, 0, 0), "chest": (2, 0, 0),
             "head": (4, 0, 0)}
    k.pose(T_C + 8, "hold", extra={"head": (2, 0, 0)})
    k.pose(T_C + 40, "idle", extra=LOWER, easing="EASE_IN_OUT")
    k.face(T_C + 14, brows="up", lids=0.0, mouth=0.15)
    k.face(T_C + 34, brows="up", lids=0.0, mouth=0.4)
    k.blink(T_C + 50, closed=4)
    k.life(F0, F1, seed=6071, amount=0.15, gaze=False, blinks=False)
    k.finish()
    if k.staff is not None:
        sfx.at(T_C + 40, "dig/wood2", obj=k.rig, vol=0.25, pitch=0.8)

    # ================= Херобрин, Двойник =================
    ht = S6.hd(S6.H_IN, S6.K_IN)
    hb = S6.villain("herobrine", frame=F0, loc=(*S6.H_IN, G), turn=ht)
    V.eyes_glow(hb.ch, F0, strength=12.0, start=12.0, dur=1)
    base = {"head": (24, 10, 0)}
    hb.pose(F0, "idle", extra=base)
    hb.face(F0, brows="angry", lids=1.0)
    # открывает глаза на звук шагов, поворачивается к 1DEX1
    hb.face(T_UP - 10, brows="angry", lids=1.0)
    hb.face(T_UP - 2, brows="angry", lids=0.0)
    V.eyes_glow(hb.ch, T_UP - 2, strength=20.0, start=12.0, dur=6)
    hb.pose(T_UP + 4, "idle", extra={"head": (0, _yaw(S6.H_IN, ht, S2.ARRIVE), 0)},
            easing="EASE_IN_OUT")
    h_t1 = S6.near(ht, S6.hd(S6.H_IN, S6.DX_END))
    hb.place(T_UP + 20, turn=ht)
    hb.place(f_end + 6, turn=h_t1)
    hb.pose(f_end + 6, "idle", extra={"head": (4, 0, 0)}, easing="EASE_IN_OUT")
    hb.pose(F1, "idle", extra={"head": (2, 0, 0)}, easing="EASE_IN_OUT")
    hb.life(F0, F1, seed=6072, amount=0.1, gaze=False, blinks=False)
    hb.finish()
    db = S6.villain("double", frame=F0, loc=(*S6.D_IN, G), turn=S6.hd(S6.D_IN, S6.K_IN))
    db.pose(F0, "hold")
    d_t1 = S6.near(db._turn, S6.hd(S6.D_IN, S6.DX_END))
    db.place(f_end - 10, turn=db._turn)
    db.place(f_end + 18, turn=d_t1)
    V.mirror_delay(hb, db, 10, F0, F1, bones=("head",))
    db.life(F0, F1, seed=6073, amount=0.2)
    db.finish()

    # ================= Жнец =================
    rt = S6.hd(S6.R_IN, S6.K_IN)
    rp = S6.villain("reaper", frame=F0, loc=(*S6.R_IN, G), turn=rt)
    rp.pose(F0, "hold", extra={"head": (12, _yaw(S6.R_IN, rt, RAIL_EGG, 80), 18)})
    rp.pose(T_UP + 6, "hold", extra={"head": (6, _yaw(S6.R_IN, rt, S2.ARRIVE, 80), 0)},
            easing="EASE_IN_OUT")
    rp.pose(f_end, "hold", extra={"head": (6, _yaw(S6.R_IN, rt, S6.DX_END, 80), 10)},
            easing="EASE_IN_OUT")
    rp.life(F0, F1, seed=6074, amount=0.25, gaze=False)
    rp.finish()

    # ================= Багровый: на перилах =================
    fr2 = (RAIL_EGG[0] - TAKEOFF[0], RAIL_EGG[1] - TAKEOFF[1])
    n = math.hypot(*fr2)
    fr2 = (fr2[0] / n, fr2[1] / n)
    root2 = (RAIL_EGG[0] - fr2[0] * 0.55, RAIL_EGG[1] - fr2[1] * 0.55)
    c_t0 = S6.hd(TAKEOFF, RAIL_EGG)
    cr = S6.villain("crimson", frame=F0, loc=(*root2, R + 0.15), turn=c_t0, weapon=False)
    cr.tilt(F0, 90, 0)
    cr.pose(F0, HANG)
    cr.face(F0, brows="sad", lids=0.3, mouth=0.1)
    T_CR = T_UP + 6
    cr.pose(T_CR, {**HANG, "head": (10, 0, 0)}, easing="EASE_IN_OUT")
    cr.tilt(T_CR, 90, 0)
    cr.place(T_CR, (*root2, R + 0.15))
    # отжался — и на колени, лицом к 1DEX1
    PUSH = {"arm_up.R": (-90, 0, 14), "arm_lo.R": (0, 0, 0), "arm_up.L": (-90, 0, -14),
            "arm_lo.L": (0, 0, 0), "head": (-30, 0, 0), "chest": (-10, 0, 0)}
    cr.pose(T_CR + 6, PUSH, easing="EASE_IN_OUT")
    cr.tilt(T_CR + 8, 70, 0)
    cr.place(T_CR + 8, (*root2, R + 0.2))
    cr.tilt(T_CR + 16, 0, 0)
    cr.place(T_CR + 16, (*root2, R))
    c_t1 = S6.near(c_t0, S6.hd(root2, S6.DX_END))
    cr.pose(T_CR + 16, "kneel", easing="EASE_OUT")
    cr.place(T_CR + 18, turn=c_t0)
    cr.place(f_end + 6, turn=c_t1)
    cr.pose(f_end + 6, "kneel", extra={"head": (-6, 0, 0)}, easing="EASE_IN_OUT")
    cr.face(T_CR + 12, brows="up", lids=0.0, mouth=0.55)
    cr.free(F0, F1)
    cr.life(F0, F1, seed=6075, amount=0.2, gaze=False)
    cr.finish()

    # ================= камеры =================
    # A: сверху из-за спин (юго-запад): проём лестницы, 1DEX1 поднимается
    look.camera_move(cams["A"], [
        (F0, (-1.6, 22.2, G + 2.9), (1.4, 27.2, G + 0.2), 26),
        (T_UP, (-1.6, 22.25, G + 2.85), (0.3, 27.2, G + 0.7), 26),
        (T_B - 1, (-1.55, 22.4, G + 2.8), (-1.0, 26.6, G + 1.0), 28),
    ], ease="EASE_IN_OUT", shake=0.006, seed=6076)
    # B: «как на росписи»: с востока, над перилами — он в середине
    look.camera_move(cams["B"], [
        # выше голов, «как на росписи»: Хранительница слева, Херобрин справа
        (T_B, (2.95, 24.95, G + 2.05), (-1.5, 25.25, G + 1.15), 22),
        (T_C - 1, (2.85, 24.95, G + 2.0), (-1.7, 25.0, G + 1.25), 24),
    ], ease="EASE_IN_OUT", shake=0.003, seed=6077)
    # C: Хранительница крупно
    look.camera_move(cams["C"], [
        (T_C, (-1.68, 23.2, G + 1.6), (0.45, 24.3, G + 1.55), 32),
        (F1, (-1.6, 23.25, G + 1.58), (0.45, 24.3, G + 1.5), 34),
    ], ease="EASE_IN_OUT", shake=0.003, seed=6078)
    S2.cuts(cuts)
    return dict(frames=(F0, F1))
