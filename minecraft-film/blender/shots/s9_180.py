"""s9_180 · На колени (8 с = 192 кадра). Фаза 4, у моста перед воротами.

A (1–64): сбоку, низко над досками моста. Над мостом раскрывается воронка;
   из неё спиной вперёд вылетает Херобрин, бьётся спиной о доски и кувырком
   назад докатывается к TNT, который обронил Крипер, — встаёт на колени.
B (65–128): ближе, на уровне его лица. Херобрин поднимает уцелевшую левую
   руку — над ним, за спиной, начинает крутиться маленькая слабая воронка,
   мигает. Он медленно наклоняет голову; глаза горят ровно.
C (129–192): из-за его левого плеча: вторая воронка в конце моста — 1DEX1
   ныряет из неё, кувырок вперёд по доскам, встаёт. Они смотрят друг на
   друга. 1DEX1 коротко кивает: всё, сдавайся. (Дальше — s9_183.)

Полёт и кувырки — вращением кости cog (ось — в тазу, как у anim.roll):
таз идёт по баллистике, тело крутится вокруг него без скачков.
"""

import math
import random

from mathutils import Vector

from mcfilm import anim, character, fight, look, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_160 as P
from shots import s9_common as S9

F0, F1 = 1, 192
CUT_B, CUT_C = 65, 129
T_OPEN = 2                    # воронка Херобрина над мостом
T_OUT = 14                    # таз Херобрина выходит из воронки
T_RAISE = 82                  # поднимает левую руку
T_VORTEX = 88                 # над ним раскрывается слабая воронка
T_TILT = 108                  # наклоняет голову
T_DP = 120                    # воронка 1DEX1
T_DX = 134                    # таз 1DEX1 выходит из неё
T_NOD = 178                   # кивок
UP = Vector((0.0, 0.0, 1.0))
NORTH = Vector((0.0, 1.0, 0.0))
G = S9.G_F
ov = P.ov
CAM_SEED = 180050


def spots(Z):
    """Колени Херобрина K (TNT — справа-сзади), выходы воронок."""
    K = Vector((-1.55, -45.35, Z))
    E = Vector((-1.45, -49.9, Z + 1.25))          # выход Херобрина (таз)
    P2 = Vector((-0.75, -51.6, Z + 1.3))          # выход 1DEX1 (таз)
    return K, E, P2


def cog_track(a, frames, hips, theta, drop):
    """Таз (cog) в мире hips(f), вращение cog theta(f) (градусы, + вперёд),
    опускание позы drop(f) (px) → ключи корня и вращения cog по кадрам."""
    hip_h = a.rig.data.bones["cog"].head_local.z - a.rig.data.bones["root"].head_local.z
    path = 'pose.bones["cog"].rotation_euler'
    for f in frames:
        h = hips(f)
        a.place(f, (h.x, h.y, h.z - (hip_h - drop(f) * anim.PX)), interp="LINEAR")
        a.key(path, 0, f, math.radians(theta(f)), "LINEAR", "cog")


def lerp_keys(keys):
    """Кусочно-линейная функция по ключам [(f, v), ...]."""
    def fn(f):
        if f <= keys[0][0]:
            return keys[0][1]
        for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
            if f <= f1:
                u = (f - f0) / (f1 - f0)
                return v0 + (v1 - v0) * P.smooth(u)
        return keys[-1][1]
    return fn


def build():
    import bpy
    sc = bpy.context.scene
    env, cams, view = S9.setup(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=180000, rain=0.55)
    Z = env["Z"]
    K, E, P2 = spots(Z)
    rnd = random.Random(180)

    # TNT, который обронил Крипер (s5_040), — на краю моста
    tnt = S5.tnt_block("TNT_dropped", S5.DROP_CELL, Z)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(E - UP * 0.9), turn=0.0)
    gone = S9.lying_arm(hb, F0 - 2)                 # обрубок; рука осталась в поле
    stump = gone["stump"]
    STAND = anim.POSES["stand"]
    FLY = ov(STAND, {"chest": (-22, 0, 0), "head": (-10, 0, 0),
                     "arm_up.R": (-110, 0, 30), "arm_up.L": (-120, 0, -30),
                     "arm_lo.L": (-20, 0, 0),
                     "leg_up.R": (-60, 0, -10), "leg_lo.R": (40, 0, 0),
                     "leg_up.L": (-50, 0, 10), "leg_lo.L": (30, 0, 0)})
    KNEEL = ov(STAND, {"leg_up.R": (-4, 0, -3), "leg_lo.R": (90, 0, 0),
                       "leg_up.L": (-4, 0, 3), "leg_lo.L": (90, 0, 0),
                       "chest": (10, 0, 0), "head": (6, 0, 0),
                       "arm_up.R": (-10, 0, -14), "arm_lo.R": (0, 0, 0),
                       "arm_up.L": (-12, 0, 12), "arm_lo.L": (-16, 0, 0), "drop": 3.8})
    BREATHE = ov(KNEEL, {"chest": (14, 0, 0), "head": (10, 0, 0)})
    RAISE = ov(KNEEL, {"arm_up.L": (-150, 0, -28), "arm_lo.L": (-6, 0, 0),
                       "chest": (2, 0, 0), "head": (-4, 0, 0)})
    TILT = ov(RAISE, {"head": (-6, 0, 16), "chest": (0, 0, 0)})
    hb.pose(F0, FLY)

    n_air = 13                                      # полёт до касания спиной
    T_LAND = T_OUT + n_air
    T_KNEEL = T_LAND + 14
    vh, vz = 0.22, 0.03
    land = E + NORTH * (vh * n_air)
    land.z = Z + 0.28

    def hb_hips(f):
        if f <= T_LAND:
            n = f - T_OUT
            p = E + NORTH * (vh * n)
            p.z = max(Z + 0.28, E.z + vz * n - 0.5 * G * n * n)
            return p
        u = (f - T_LAND) / (T_KNEEL - T_LAND)
        s_ = 1.0 - (1.0 - u) ** 1.7                  # кувырок тормозит
        p = land.lerp(Vector((K.x, K.y, 0.0)), s_)
        th = -90.0 - 270.0 * u
        # таз: на спине 0,28; на плечах (ноги над головой) 0,42; на коленях 0,50
        # (голени лежат на досках: опускание 3,8 px)
        p.z = Z + 0.28 + 0.14 * math.sin(math.radians(-(th + 90.0)) * 0.67) ** 2 * (1 - u) \
            + 0.216 * P.smooth(u)
        return p

    hb_theta = lerp_keys([(T_OUT, -50.0), (T_LAND, -90.0), (T_KNEEL, -360.0)])
    hb_drop = lerp_keys([(T_LAND, 0.0), (T_LAND + 2, 6.0), (T_KNEEL - 1, 6.0), (T_KNEEL, 3.8)])
    cog_track(hb, range(T_OUT - 2, T_KNEEL + 1), hb_hips, hb_theta, hb_drop)
    hb.key('pose.bones["cog"].rotation_euler', 0, T_KNEEL + 1, 0.0, "CONSTANT", "cog")
    hb.key('pose.bones["cog"].rotation_euler', 0, T_KNEEL, math.radians(-360.0), "CONSTANT",
           "cog")
    hb.free(F0, T_KNEEL)
    S5.show_from(hb, T_OUT - 1, respect_hidden=True)
    hb.pose(T_LAND - 2, FLY)
    hb.pose(T_LAND + 2, "tuck", extra={"drop": 6})
    hb.pose(T_KNEEL - 3, "tuck", extra={"drop": 6})
    hb.pose(T_KNEEL, KNEEL, easing="EASE_OUT")
    hb.place(T_KNEEL + 1, (K.x, K.y, K.z), turn=0.0)
    for k, f in enumerate(range(T_KNEEL + 4, T_RAISE - 4, 9)):
        hb.pose(f, BREATHE if k % 2 == 0 else KNEEL, easing="EASE_IN_OUT")
    hb.pose(T_RAISE, RAISE, easing="EASE_IN_OUT")
    hb.pose(T_TILT, ov(RAISE, {"head": (-4, 0, 6)}), easing="EASE_IN_OUT")
    hb.pose(T_TILT + 10, TILT, easing="EASE_IN_OUT")
    # воронка уже крутится сама — рука опускается к склейке C (иначе из-за
    # его плеча она закрывает 1DEX1)
    LOWER = ov(TILT, {"arm_up.L": (-30, 0, 18), "arm_lo.L": (-20, 0, 0)})
    hb.pose(CUT_C - 4, LOWER, easing="EASE_IN_OUT")
    hb.pose(F1, ov(LOWER, {"head": (-6, 4, 18)}), easing="EASE_IN_OUT")
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.face(F0, brows="up", lids=0.0, mouth=0.8)
    hb.face(T_KNEEL + 2, brows="angry", lids=0.2, mouth=0.3)
    hb.face(T_RAISE, brows="angry", lids=0.1, mouth=0.0)
    for f in (F0, T_KNEEL, T_RAISE, T_TILT, F1):
        V.eyes_glow(hb.ch, f, strength=150.0, start=150.0, dur=1)
    hb.life(T_KNEEL + 2, F1, seed=180012, amount=0.06, blinks=False, gaze=False)

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=tuple(P2 - UP * 0.9), turn=180.0)
    S7.axe_in_hand_from_start(a, F0)
    character.damage("1DEX1", [(F0, 3)], seed=95012)
    DIVE = ov(anim.POSES["stand"], {"arm_up.R": (-150, 0, 20), "arm_up.L": (-160, 0, -10),
                                     "arm_lo.R": (-20, 0, 0), "arm_lo.L": (-10, 0, 0),
                                     "head": (-30, 0, 0),
                                     "leg_up.R": (6, 0, 0), "leg_up.L": (12, 0, 0)})
    STANCE = fight._add(anim.POSES["stand"], {**S9.WIDE, "arm_up.R": (-20, 0, -12),
                                              "arm_lo.R": (-30, 0, 0), "chest": (6, 0, 0)})
    n_air2 = 12
    T_TD = T_DX + n_air2                             # руки на досках
    T_UP = T_TD + 13                                 # кувырок кончился, присел
    vh2, vz2 = 0.2, 0.05
    td = P2 + NORTH * (vh2 * n_air2)
    td.z = Z + 0.5
    D = Vector((td.x - 0.1, td.y + 1.05, Z))

    def dx_hips(f):
        if f <= T_TD:
            n = f - T_DX
            p = P2 + NORTH * (vh2 * n)
            p.z = max(Z + 0.5, P2.z + vz2 * n - 0.5 * G * n * n)
            return p
        u = (f - T_TD) / (T_UP - T_TD)
        p = td.lerp(Vector((D.x, D.y, 0.0)), 1.0 - (1.0 - u) ** 1.5)
        p.z = Z + 0.5 - 0.08 * math.sin(math.pi * u)
        return p

    dx_theta = lerp_keys([(T_DX, 50.0), (T_TD, 100.0), (T_UP, 360.0)])
    dx_drop = lerp_keys([(T_TD - 1, 0.0), (T_TD + 2, 6.0), (T_UP - 2, 6.0), (T_UP, 2.3)])
    cog_track(a, range(T_DX - 2, T_UP + 1), dx_hips, dx_theta, dx_drop)
    a.key('pose.bones["cog"].rotation_euler', 0, T_UP + 1, 0.0, "CONSTANT", "cog")
    a.key('pose.bones["cog"].rotation_euler', 0, T_UP, math.radians(360.0), "CONSTANT", "cog")
    a.free(F0, T_UP)
    S5.show_from(a, T_DX - 1, respect_hidden=True)
    a.pose(T_DX - 2, DIVE)
    a.pose(T_TD - 1, DIVE)
    a.pose(T_TD + 2, "tuck", extra={"drop": 6})
    a.pose(T_UP - 2, "tuck", extra={"drop": 6})
    a.pose(T_UP, "crouch", easing="EASE_OUT")
    a.place(T_UP + 1, (D.x, D.y, D.z), turn=180.0)
    a.pose(T_UP + 8, STANCE, easing="EASE_IN_OUT")
    a.place(T_UP + 8, (D.x, D.y, D.z), turn=180.0)
    a.pose(T_NOD - 2, fight._add(STANCE, {"head": (-2, 0, 0)}), easing="EASE_IN_OUT")
    a.pose(T_NOD + 3, fight._add(STANCE, {"head": (20, 0, 0), "chest": (8, 0, 0)}),
           easing="EASE_OUT")
    a.pose(T_NOD + 9, fight._add(STANCE, {"head": (0, 0, 0)}), easing="EASE_IN_OUT")
    a.rig["grip_pref_R"] = [float(F0 - 1), 70.0, float(F1 + 1), 70.0]
    a.face(F0, brows="angry", mouth=0.3, lids=0.0)
    a.face(T_UP + 8, brows="angry", mouth=0.0, lids=0.25)
    a.face(T_NOD, brows="angry", mouth=0.0, lids=0.35)
    a.life(T_UP + 8, F1, seed=180010, amount=0.2, blinks=True, gaze=False)

    hb.finish()
    a.finish()
    # кувырки по доскам: тело катится по ним, а не сквозь (на плечах таз
    # выше — голова и плечи на досках)
    up_h = max(hb.lift_contact(T_OUT, T_LAND - 1, smooth=0),
               hb.lift_contact(T_LAND, T_KNEEL + 2, snap=True))
    up_a = max(a.lift_contact(T_DX, T_TD - 1, smooth=0),
               a.lift_contact(T_TD, T_UP + 2, snap=True))
    print(f"S9_180 кувырки по доскам: Херобрин выше до {up_h:.2f} м, 1DEX1 до {up_a:.2f} м")

    # ================= воронки =================
    S5.portal("HbExitP", tuple(E + NORTH * -0.2), 180.0, T_OPEN, f_close=T_OUT + 12,
              radius=1.0, depth=0.9, spin=0.6, seed=180013, light=900.0)
    S5.portal("DexExitP", tuple(P2 + NORTH * -0.2), 180.0, T_DP, f_close=T_DX + 12,
              radius=1.0, depth=0.9, spin=0.6, seed=180014, light=900.0)
    vc = Vector((K.x + 0.12, K.y + 0.95, Z + 1.75))   # над ним, за спиной (выше TNT)
    S5.portal("WeakP", tuple(vc), 0.0, T_VORTEX, radius=0.5, depth=0.5, spin=0.25,
              seed=180015, light=0.0, sound=False)
    fl = look.point("WeakP_flicker", tuple(vc + Vector((0, -0.3, 0))), color=(0.6, 0.25, 1.0),
                    power=0.0, radius=0.3)
    fl.data.keyframe_insert("energy", frame=T_VORTEX)
    for f in range(T_VORTEX + 2, F1 + 1, 2):
        fl.data.energy = 60.0 + 120.0 * rnd.random() * min(1.0, (f - T_VORTEX) / 16.0)
        fl.data.keyframe_insert("energy", frame=f)
    sfx.at(T_VORTEX, "portal/trigger", pos=tuple(vc), vol=0.25, pitch=1.4, dur=4.0)

    # ================= удары, пыль, звук =================
    for nm, p, f, sd in (("HbOut", E, T_OUT, 180020), ("DexOut", P2, T_DX, 180021)):
        particles.burst(nm, tuple(p), f, kind="portal", count=22, speed=(0.8, 2.4),
                        life=(10, 22), size=(0.1, 0.04), gravity=0.0, camera=view, seed=sd,
                        radius=0.5)
        sfx.at(f, "portal/travel", pos=tuple(p), vol=0.6, pitch=1.2, dur=1.0)
    S9.splash("HbLand", Vector((land.x, land.y, Z)), T_LAND, count=16, seed=180022, view=view)
    particles.dust("HbLandDust", (land.x, land.y, Z + 0.02), T_LAND, count=10, radius=0.4,
                   speed=(0.5, 1.3), seed=180023)
    sfx.at(T_LAND, "damage/hit2", obj=hb.rig, vol=0.9, pitch=0.6)
    sfx.at(T_LAND, "step/wood1", obj=hb.rig, vol=0.9, pitch=0.7)
    sfx.at(T_KNEEL, "step/wood3", obj=hb.rig, vol=0.7, pitch=0.8)
    S9.splash("DexLand", Vector((td.x, td.y, Z)), T_TD, count=14, seed=180024, view=view)
    sfx.at(T_TD, "step/wood2", obj=a.rig, vol=0.8)
    sfx.at(T_UP, "step/wood4", obj=a.rig, vol=0.7)

    # обрубок дымит
    for kk, gg in enumerate(range(T_OUT, F1, 4)):
        sc.frame_set(gg)
        sp = stump.matrix_world.translation.copy()
        particles.burst(f"StumpSm{kk}", tuple(sp), gg, kind="dark_smoke", count=2,
                        speed=(0.2, 0.5), life=(18, 30), size=(0.12, 0.3), gravity=-0.8,
                        camera=view, seed=180040 + kk, radius=0.04)

    # ================= камеры =================
    # A: сбоку с востока, низко над досками — весь полёт и кувырок
    look.camera_move(cams["A"], [
        (F0, (3.4, -47.6, Z + 0.95), (-1.4, -47.6, Z + 1.0), 24),
        (CUT_B - 1, (3.1, -46.6, Z + 0.85), (-1.5, -45.7, Z + 0.8), 26),
    ], shake=0.008, seed=CAM_SEED, ease="AUTO")
    S5.jolt(cams["A"], T_LAND, amp=0.04, dur=6, seed=CAM_SEED + 1)
    # B: лицо Херобрина спереди-слева, воронка над ним
    fB = K + Vector((0.0, 0.0, 1.05))
    look.camera_move(cams["B"], [
        (CUT_B, tuple(K + Vector((1.1, -2.5, 1.05))), tuple(fB + Vector((0, 0.2, 0.15))), 32),
        (CUT_C - 1, tuple(K + Vector((0.9, -2.1, 1.1))), tuple(fB + Vector((0, 0.3, 0.3))), 34),
    ], shake=0.006, seed=CAM_SEED + 2, ease="AUTO")
    # C: из-за его левого плеча — 1DEX1 вылетает и встаёт
    look.camera_move(cams["C"], [
        (CUT_C, tuple(K + Vector((0.85, 1.25, 1.3))), tuple(D + Vector((0, -0.8, 1.0))), 28),
        (F1, tuple(K + Vector((0.75, 1.05, 1.25))), tuple(D + Vector((0, 0, 1.15))), 30),
    ], shake=0.006, seed=CAM_SEED + 3, ease="AUTO")
    print(f"S9_180 колени {tuple(round(c, 2) for c in K)}, TNT {S5.DROP_AT}, "
          f"1DEX1 встал {tuple(round(c, 2) for c in D)} (до Херобрина "
          f"{(D - K).xy.length:.2f} м), касания: Херобрин {T_LAND}, 1DEX1 {T_TD}")
    _ = tnt
    return dict(frames=(F0, F1))
