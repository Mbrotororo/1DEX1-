"""s9_170 · Пинок (≈4,2 с = 100 кадров). Фаза 4 «Возвращение».

A (1–44): сбоку. Херобрин, сгорбившись, держится за обрубок (из него — чёрный
   дым и белый свет); за его спиной раскрывается воронка. 1DEX1 в два шага
   подходит и бьёт ногой в грудь — Херобрина уносит спиной вперёд в воронку.
   На заднем плане в траве — его рука с обломком меча.
B (45–100): из-за спины 1DEX1, низко. Он оглядывается на руку в траве, потом
   на воронку — разбегается и рыбкой ныряет следом. Воронка схлопывается;
   остаются дождь и дым.

Начало — там, где кончился s9_160 (S9.D160/H160), рука в траве — S9.lying_arm.
Нога в грудь подгоняется после поз: 1DEX1 подходит ровно на столько, чтобы
стопа пришлась в грудь.
"""

import math

from mathutils import Vector

from mcfilm import anim, blood, fight, look, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_160 as P
from shots import s9_common as S9

F0, F1 = 1, 100
CUT_B = 45
T_PORTAL = 6                 # воронка за спиной Херобрина
T_GO = 10                    # 1DEX1 трогается
T_KICK = 27                  # стопа в груди
T_IN = 35                    # Херобрин в воронке
T_LOOK = (50, 60)            # 1DEX1 смотрит на руку в траве
T_RUN = 62
T_LEAP = 76                  # прыжок рыбкой
T_X = 81                     # центр масс 1DEX1 проходит воронку
UP = Vector((0.0, 0.0, 1.0))
WIDE = S9.WIDE
ov = P.ov


def geo():
    d0, h0 = S9.ground(S9.D160), S9.ground(S9.H160)
    k = (h0 - d0).xy.to_3d().normalized()          # от 1DEX1 к Херобрину
    sk = Vector((-k.y, k.x, 0.0))
    portal = h0 + k * 1.35 + UP * 1.05
    return dict(d0=d0, h0=h0, k=k, sk=sk, portal=portal,
                t_d=S9.heading(d0, h0), t_h=S9.heading(h0, d0))


def build():
    import bpy
    sc = bpy.context.scene
    env, cams, view = S9.setup(F0, F1, "AB", [F0, CUT_B], seed=170000, crater=True, rain=0.6)
    g = geo()
    d0, h0, k, sk, pc = g["d0"], g["h0"], g["k"], g["sk"], g["portal"]
    t_d, t_h = g["t_d"], g["t_h"]

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(h0), turn=S9.H160_TURN)
    hb.place(F0, tuple(h0), turn=S9.H160_TURN)
    HB_LOW = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-30, 0, -24),
                                              "arm_lo.R": (-20, 0, 0), "chest": (6, 0, 0),
                                              "head": (-6, 0, 0)})
    STUMP = ov(HB_LOW, {"arm_up.R": (-50, 0, 20), "arm_lo.R": (0, 0, 0),
                        "arm_up.L": (-58, 0, -40), "arm_lo.L": (-50, 0, 0),
                        "chest": (26, 0, 0), "head": (28, 10, 0), "drop": 0.6})
    GLARE = ov(STUMP, {"head": (2, 0, 0), "chest": (14, 0, 0)})
    # выпрямился, левая ладонь назад — открывает воронку за спиной
    OPEN = ov(HB_LOW, {"arm_up.R": (-30, 0, 10), "arm_lo.R": (0, 0, 0),
                       "arm_up.L": (36, 0, 24), "arm_lo.L": (-8, 0, 0),
                       "chest": (4, 0, 0), "head": (-6, 0, 0)})
    HIT = ov(HB_LOW, {"chest": (-34, 0, 0), "head": (-24, 0, 0), "hips": (10, 0, 0),
                      "arm_up.R": (-70, 0, 10), "arm_lo.R": (0, 0, 0),
                      "arm_up.L": (-80, 0, 20), "arm_lo.L": (-20, 0, 0),
                      "leg_up.R": (-40, 0, -8), "leg_lo.R": (30, 0, 0),
                      "leg_up.L": (-30, 0, 8), "leg_lo.L": (20, 0, 0)})
    FLY = ov(HIT, {"chest": (-22, 0, 0), "head": (-10, 0, 0),
                   "arm_up.R": (-110, 0, 30), "arm_up.L": (-120, 0, 30),
                   "leg_up.R": (-34, 0, -10), "leg_lo.R": (56, 0, 0),
                   "leg_up.L": (-26, 0, 10), "leg_lo.L": (48, 0, 0)})
    hb.pose(F0, GLARE)
    hb.pose(T_PORTAL - 2, fight._add(GLARE, {"head": (-6, 0, 0)}), easing="EASE_IN_OUT")
    hb.pose(T_PORTAL + 6, OPEN, easing="EASE_IN_OUT")
    hb.place(T_PORTAL + 6, tuple(h0), turn=t_h)
    hb.pose(T_KICK - 2, fight._add(OPEN, {"chest": (6, 0, 0), "head": (4, 0, 0)}),
            easing="EASE_IN_OUT")
    hb.place(T_KICK, tuple(h0), turn=t_h)
    hb.pose(T_KICK + 1, HIT, easing="EASE_OUT")
    hb.pose(T_KICK + 5, FLY, easing="EASE_IN_OUT")
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.face(F0, brows="angry", lids=0.3, mouth=0.0)
    hb.face(T_PORTAL + 4, brows="angry", lids=0.0, mouth=0.4)
    hb.face(T_KICK, brows="up", lids=0.0, mouth=1.0)
    for f, s_ in ((F0, 120.0), (T_PORTAL + 4, 160.0), (T_KICK, 160.0), (T_KICK + 1, 0.0),
                  (T_KICK + 3, 140.0)):
        V.eyes_glow(hb.ch, f, strength=s_, start=s_, dur=1)
    hb.life(F0, F1, seed=170012, amount=0.05, blinks=False, gaze=False)

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=tuple(d0), turn=S9.D160_TURN)
    S7.axe_in_hand_from_start(a, F0)
    a.place(F0, tuple(d0), turn=S9.D160_TURN)
    STANCE = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-30, 0, -10),
                                              "arm_lo.R": (-40, 0, 0), "chest": (8, 0, 0),
                                              "head": (-6, 0, 0),
                                              "leg_up.R": (-10, 0, 0), "leg_lo.R": (16, 0, 0)})
    START = fight._add(STANCE, {"chest": (10, 0, 0), "head": (-2, -6, 0)})
    CHAMBER = ov(STANCE, {"leg_up.R": (-100, 0, -4), "leg_lo.R": (110, 0, 0),
                          "leg_up.L": (0, 0, 6), "leg_lo.L": (14, 0, 0),
                          "chest": (-4, 0, 0), "head": (6, 0, 0),
                          "arm_up.L": (-30, 0, 40), "arm_lo.L": (-30, 0, 0),
                          # топор отведён назад-в сторону: не задевает руку Херобрина
                          "arm_up.R": (15, 0, -30), "arm_lo.R": (-30, 0, 0)})
    KICK = ov(CHAMBER, {"leg_up.R": (-118, 0, -4), "leg_lo.R": (4, 0, 0),
                        "leg_lo.L": (10, 0, 0), "chest": (-22, 0, 0), "head": (16, 0, 0),
                        "arm_up.R": (25, 0, -50), "arm_up.L": (-20, 0, 50)})
    p_kick0 = S9.ground(h0 - k * 1.05)           # подгоним после поз
    a.pose(F0, START)
    f_w = a.walk(T_GO, [tuple(d0), tuple(p_kick0)], speed=3.0, ease=0.2)
    f_w = min(f_w, T_KICK - 6)
    a.place(T_KICK - 6, tuple(p_kick0), turn=t_d)
    a.pose(T_KICK - 6, STANCE, easing="EASE_IN_OUT")
    a.pose(T_KICK - 3, CHAMBER, easing="EASE_OUT")
    a.place(T_KICK - 4, tuple(p_kick0), turn=t_d)       # ключи подшага (см. d_kick)
    a.place(T_KICK, tuple(p_kick0), turn=t_d)
    a.pose(T_KICK, KICK, easing="EASE_IN")
    a.pose(T_KICK + 1, KICK, easing="EASE_OUT")
    a.pose(T_KICK + 3, CHAMBER, easing="EASE_IN_OUT")
    a.pose(T_KICK + 10, STANCE, easing="EASE_IN_OUT")
    a.place(T_KICK + 11, tuple(p_kick0), turn=t_d)
    # смотрит на руку в траве — и обратно на воронку
    arm_at = S9.FOREARM_REST.translation
    t_arm = S9.near(S9.heading(p_kick0, arm_at), t_d)
    a.pose(T_LOOK[0], fight._add(STANCE, {"head": (14, 0, 0), "chest": (4, 0, 0)}),
           easing="EASE_IN_OUT")
    a.place(T_LOOK[0], tuple(p_kick0), turn=(t_d + t_arm) / 2)
    a.pose(T_LOOK[1] - 3, fight._add(STANCE, {"head": (16, 0, 0), "chest": (6, 0, 0)}),
           easing="EASE_IN_OUT")
    a.place(T_LOOK[1], tuple(p_kick0), turn=t_d)
    # разбег и прыжок рыбкой в воронку (как в s9_150)
    G = S9.G_F
    n_leap = T_X - T_LEAP
    vh = 0.24
    h_com = 0.95
    # толчок с травы: центр масс на высоте присевшего, вертикальная скорость —
    # чтобы за n_leap кадров попасть в центр воронки (раньше ноги в земле)
    com0 = pc - k * (vh * n_leap)
    p_take = S9.ground(com0 - k * 0.15)
    com0.z = p_take.z + 0.9
    vz = (pc.z - com0.z + 0.5 * G * n_leap * n_leap) / n_leap
    f_run = a.walk(T_RUN, [tuple(p_kick0), tuple(p_take)], speed=5.0, ease=0.15)
    f_run = min(f_run, T_LEAP - 2)
    a.place(T_LEAP - 2, tuple(p_take), turn=t_d)
    a.pose(T_LEAP - 2, fight._add(anim.POSES["crouch"], {"arm_up.R": (-50, 0, 0),
                                                         "arm_up.L": (-50, 0, 0)}),
           easing="EASE_IN")
    DIVE = fight._add(anim.POSES["stand"], {"arm_up.R": (-176, 0, 6), "arm_up.L": (-176, 0, -6),
                                            "arm_lo.R": (-4, 0, 0), "arm_lo.L": (-4, 0, 0),
                                            "head": (-30, 0, 0),
                                            "leg_up.R": (6, 0, 0), "leg_up.L": (12, 0, 0)})
    a.pose(T_LEAP + 1, DIVE, easing="EASE_OUT")
    a.free(T_LEAP - 2, F1)
    for kk in range(0, F1 - T_LEAP + 1):
        com = com0 + k * (vh * kk) + UP * (vz * kk - 0.5 * G * kk * kk)
        tilt_v = 90.0 - math.degrees(math.atan2(vz - G * kk, vh))
        tilt = 20.0 + (tilt_v - 20.0) * min(1.0, kk / 2.5)
        bodyv = k * math.sin(math.radians(tilt)) + UP * math.cos(math.radians(tilt))
        a.place(T_LEAP + kk, tuple(com - bodyv * h_com), turn=t_d, interp="LINEAR")
        a.tilt(T_LEAP + kk, tilt, 0.0, interp="LINEAR")
    a.tilt(T_LEAP - 2, 0.0, 0.0)
    S5.hide_from(a, T_X + 3)
    a.rig["grip_pref_R"] = [float(F0 - 1), 70.0, float(F1 + 1), 70.0]
    a.face(F0, brows="angry", mouth=0.0, lids=0.2)
    a.face(T_KICK - 2, brows="angry", mouth=0.7, lids=0.0)
    a.face(T_KICK + 8, brows="angry", mouth=0.0, lids=0.15)
    a.face(T_LOOK[0], brows="angry", mouth=0.0, lids=0.3)
    a.face(T_RUN, brows="angry", mouth=0.3, lids=0.0)
    a.life(F0, F1, seed=170010, amount=0.2, blinks=True, gaze=False)
    from mcfilm import character
    character.damage("1DEX1", [(F0, 3)], seed=95012)

    # ---- Херобрин без руки: обрубок, рука с обломком в траве ----
    gone = S9.lying_arm(hb, F0 - 2)
    stump = gone["stump"]

    hb.finish()
    a.finish()

    # ---- нога — в грудь: 1DEX1 подходит ровно на нужное расстояние ----
    sc.frame_set(T_KICK)
    rig = hb.rig
    ch = rig.matrix_world @ rig.pose.bones["chest"].matrix
    c_mid = ch @ Vector((0.0, 0.08, 0.0))         # низ груди: прямой ногой выше не достать
    face = -k
    C = c_mid + face * 0.12
    # носок стопы: точка покоя (низ голени, перед) через деформ-матрицу кости —
    # хвост кости здесь у колена, не у стопы
    lb = a.rig.data.bones["leg_lo.R"]
    toe_rest = Vector((a.rig.data.bones["leg_up.R"].head_local.x, -0.10, 0.05))
    toe_m = lb.matrix_local.inverted()

    def toe():
        return a.rig.matrix_world @ (a.rig.pose.bones["leg_lo.R"].matrix @ toe_m @ toe_rest)
    foot = toe()
    dk = Vector(((C - foot).x, (C - foot).y, 0.0))

    back = Vector((k.x, k.y, 0.0)) * 0.3       # подходит на 30 см дальше и подшагивает с ударом

    def d_kick(f):
        if f <= T_GO:
            return Vector()
        if f <= T_KICK - 6:
            return (dk - back) * P.smooth((f - T_GO) / (T_KICK - 6 - T_GO))
        if f <= T_KICK - 4:
            return dk - back
        if f <= T_KICK:
            return dk - back * (1.0 - P.smooth((f - (T_KICK - 4)) / 4.0))
        if f < T_RUN:
            return dk
        # разбег — от новой точки к точке толчка (без скольжения в начале)
        return dk * (1.0 - P.smooth((f - T_RUN) / float(T_LEAP - 2 - T_RUN)))
    P.shift_root(a, d_kick)

    # ---- нога не сквозь него: углы бедра и голени на кадре удара (носок в
    # грудь, голень над тазом — колено выше стопы), коробки как у check_bodies ----
    import bpy
    from mcfilm import hitbox
    from shots import s9_186 as P186
    P186._BODIES["bl"] = hitbox.boxes(hitbox.bodies())
    PBa = a.rig.pose.bones
    legs_a = ("leg_up.R", "leg_lo.R")
    sc.frame_set(T_KICK)
    u0 = PBa["leg_up.R"].rotation_euler.copy()
    l0 = PBa["leg_lo.R"].rotation_euler.copy()
    SOLE = (-0.117, 0.0, 0.0)                 # середина подошвы правой ноги (покой)

    def sole():
        return P186.wpt(a, "leg_lo.R", SOLE)
    C_s = c_mid + face * 0.13                  # перед торса (полглубины груди + зазор)
    # для каждой пары углов 1DEX1 подходит (сдвиг по траве) так, чтобы носок
    # пришёлся в грудь; цена — промах по высоте и глубина ноги в нём
    best = None
    loc0 = a.rig.location.copy()
    for ux in range(-140, -59, 5):
        for uz in range(-30, 11, 10):
            for lx in range(0, 101, 10):
                a.rig.location = loc0
                PBa["leg_up.R"].rotation_euler = (math.radians(ux), u0[1], math.radians(uz))
                PBa["leg_lo.R"].rotation_euler = (math.radians(lx), l0[1], l0[2])
                bpy.context.view_layer.update()
                t_ = sole()
                dxy = Vector(((C_s - t_).x, (C_s - t_).y, 0.0))
                a.rig.location = loc0 + dxy
                bpy.context.view_layer.update()
                dep = P186.depth(a, legs_a, hb)
                # подошва — на перед торса, не ниже низа груди на 25 см
                c = (max(0.0, (C_s.z - 0.25) - t_.z) + 0.3 * max(0.0, C_s.z - t_.z)
                     + 20.0 * max(0.0, dep - 0.008) + 0.3 * dxy.length)
                if best is None or c < best[0]:
                    best = (c, ux, uz, lx, dep, dxy.copy(), C.z - t_.z)
    a.rig.location = loc0
    PBa["leg_up.R"].rotation_euler = u0
    PBa["leg_lo.R"].rotation_euler = l0
    d_ex = best[5]

    def d_extra(f):
        if f <= T_GO:
            return Vector()
        if f <= T_KICK - 6:
            return d_ex * P.smooth((f - T_GO) / (T_KICK - 6 - T_GO))
        if f < T_RUN:
            return d_ex
        return d_ex * (1.0 - P.smooth((f - T_RUN) / float(T_LEAP - 2 - T_RUN)))
    P.shift_root(a, d_extra)
    for f in (T_KICK, T_KICK + 1):
        a.bone_rot("leg_up.R", f, (best[1], math.degrees(u0[1]), best[2]))
        a.bone_rot("leg_lo.R", f, (best[3], math.degrees(l0[1]), math.degrees(l0[2])))
    for fc in a._fc.values():
        fc.update()
    print(f"S9_170 нога: бедро ({best[1]}, {best[2]}), голень {best[3]}, в нём {best[4] * 100:.1f} см; "
          f"подшагнул ещё на {d_ex.length:.2f} м, по высоте {best[6]:+.3f}")
    # в разбеге и толчке — ступни на траве
    up_r = a.lift_contact(T_RUN, T_LEAP + 1, smooth=1)
    print(f"S9_170 разбег: ступни на траве, подъём до {up_r * 100:.1f} см")
    sc.frame_set(T_KICK)
    foot = sole()
    print(f"S9_170 нога в грудь: сдвиг {dk.length:.2f} м, подошва от низа груди по высоте "
          f"{foot.z - C_s.z:+.3f} м, от переда торса {(foot - C_s).xy.length:.3f} м; между корнями "
          f"{(S9.root(a, T_KICK) - S9.root(hb, T_KICK)).xy.length:.2f} м")

    # ---- Херобрина уносит в воронку ----
    sc.frame_set(T_KICK)
    r0 = S9.root(hb, T_KICK)
    com_a = r0 + UP * 1.0
    n_fly = T_IN - T_KICK
    for kk in range(1, n_fly + 4):
        u = min(1.0, kk / n_fly)
        com = com_a.lerp(pc, u) + UP * (0.25 * 4 * u * (1 - u))
        tl = -55.0 * P.smooth(kk / 6.0)
        th = math.radians(tl)
        bodyv = (-k) * math.sin(th) + UP * math.cos(th)
        hb.place(T_KICK + kk, tuple(com + k * 0.35 * max(0, kk - n_fly) / 3 - bodyv * 1.0),
                 turn=t_h, interp="LINEAR")
        hb.tilt(T_KICK + kk, tl, 0.0, interp="LINEAR")
    hb.tilt(T_KICK, 0.0, 0.0)
    hb.free(T_KICK + 1, F1)
    for fc in hb._fc.values():
        fc.update()
    S5.hide_from(hb, T_IN + 2)
    blood.hurt(hb, T_KICK, dur=8, strength=0.4)
    sfx.at(T_KICK, "entity/player/attack/knockback1", obj=hb.rig, vol=1.0)
    sfx.at(T_KICK, "entity/player/attack/strong", obj=hb.rig, vol=0.8, pitch=0.8)
    sfx.at(T_KICK + 1, "damage/hit2", obj=hb.rig, vol=0.9, pitch=0.6)
    sfx.at(T_IN, "portal/travel", pos=tuple(pc), vol=0.6, pitch=0.9, dur=1.0)
    sfx.at(T_X, "portal/travel", pos=tuple(pc), vol=0.6, pitch=1.2, dur=1.0)
    sfx.at(T_LEAP, "entity/player/attack/sweep", obj=a.rig, vol=0.4, pitch=0.7)
    particles.burst("KickDust", tuple(C), T_KICK, kind="dust", count=10, speed=(0.6, 1.6),
                    life=(12, 24), size=(0.12, 0.3), gravity=-0.5, camera=view, seed=170020,
                    radius=0.1)
    particles.burst("HbIn", tuple(pc), T_IN, kind="portal", count=20, speed=(0.8, 2.4),
                    life=(10, 22), size=(0.1, 0.04), gravity=0.0, camera=view, seed=170021,
                    radius=0.5)
    particles.burst("DexIn", tuple(pc), T_X, kind="portal", count=24, speed=(0.8, 2.6),
                    life=(10, 22), size=(0.1, 0.04), gravity=0.0, camera=view, seed=170022,
                    radius=0.5)

    # ---- воронка за спиной Херобрина ----
    # ---- в воронку: тело сжимается к её центру — за плоскость не дальше
    # 0,35 м (там раструб, дальше — кратер), к кадру, когда прячется, — в точку ----
    import numpy as np
    n_p = Vector(((pc - d0).x, (pc - d0).y, 0.0)).normalized()
    bxs = hitbox.boxes(hitbox.bodies())

    def swallow(actor, f0, f_hide, lead=0.35):
        mine = [b for b in bxs if b[0] is actor.rig]
        f_in, out = None, {}
        for f in range(f0, f_hide + 1):
            sc.frame_set(f)
            d = -1e9
            for _rn, _part, inv, lo, hi in hitbox.frame_parts(mine):
                m = np.linalg.inv(inv)
                for cx in (lo[0], hi[0]):
                    for cy in (lo[1], hi[1]):
                        for cz in (lo[2], hi[2]):
                            q = Vector((m @ np.array((cx, cy, cz, 1.0)))[:3])
                            d = max(d, (q - pc).dot(n_p))
            if f_in is None and d > lead:
                f_in = f - 1
            if f_in is None:
                continue
            s_lin = max(0.0, 1.0 - (f - f_in) / float(f_hide - f_in))
            out[f] = max(0.02, min(s_lin, lead / d if d > lead else 1.0))
        for f, s_ in sorted(out.items()):
            sc.frame_set(f)
            loc = Vector(actor.rig.location)
            actor.rig.location = pc + (loc - pc) * s_
            actor.rig.keyframe_insert("location", frame=f)
            actor.rig.scale = (s_, s_, s_)
            actor.rig.keyframe_insert("scale", frame=f)
        if f_in is not None:
            actor.rig.scale = (1.0, 1.0, 1.0)
            actor.rig.keyframe_insert("scale", frame=f_in)
        return f_in, out
    for who, actor, f0, fh in (("Херобрин", hb, T_KICK, T_IN + 2), ("1DEX1", a, T_LEAP, T_X + 3)):
        f_in, out = swallow(actor, f0, fh)
        print(f"S9_170 {who} в воронку: с кадра {f_in}, масштаб "
              + " ".join(f"{f}:{v:.2f}" for f, v in sorted(out.items())))

    S5.portal("BackP", tuple(pc), S9.heading(pc, d0), T_PORTAL, f_close=T_X + 2, radius=1.05,
              depth=0.9, spin=0.6, seed=170013, light=900.0)

    # ---- обрубок дымит ----
    for kk, gg in enumerate(range(F0, T_IN + 2, 3)):
        sc.frame_set(gg)
        sp = stump.matrix_world.translation.copy()
        particles.burst(f"StumpSm{kk}", tuple(sp), gg, kind="dark_smoke", count=2,
                        speed=(0.2, 0.6), life=(18, 30), size=(0.12, 0.32), gravity=-0.8,
                        camera=view, seed=170040 + kk, radius=0.04)
        if kk % 2 == 0:
            particles.burst(f"StumpLt{kk}", tuple(sp), gg, kind="light", count=3,
                            speed=(0.3, 1.0), life=(6, 12), size=(0.06, 0.02), gravity=0.0,
                            camera=view, seed=170080 + kk, radius=0.03)

    # ================= камеры =================
    sc.frame_set(T_KICK)
    pk = S9.root(a, T_KICK)
    mid = pk.lerp(h0, 0.5)
    # A: сбоку (рука в траве — на заднем плане)
    arm_side = sk if (Vector(arm_at) - h0).dot(sk) > 0 else -sk
    cA = S9.ground(mid - arm_side * 4.6 - k * 0.6) + UP * 1.2
    look.camera_move(cams["A"], [
        (F0, tuple(cA), tuple(mid + UP * 1.1 + k * 0.3), 28),
        (CUT_B - 1, tuple(cA + k * 0.5), tuple(mid + UP * 1.2 + k * 0.7), 28),
    ], shake=0.008, seed=170050, ease="AUTO")
    S5.jolt(cams["A"], T_KICK, amp=0.05, dur=8, seed=170051)
    # B: низко из-за спины 1DEX1 — воронка впереди
    cB = S9.ground(pk - k * 4.0 + arm_side * 1.8) + UP * 1.15
    tB = pk.lerp(pc, 0.6) + UP * 0.2
    look.camera_move(cams["B"], [
        (CUT_B, tuple(cB), tuple(tB), 28),
        (T_RUN, tuple(cB + k * 0.3), tuple(tB), 28),
        (F1, tuple(cB + k * 1.6 + UP * 0.1), tuple(pc - UP * 0.1), 28),
    ], shake=0.01, seed=170052, ease="AUTO")
    print(f"S9_170 1DEX1 {tuple(round(c, 2) for c in d0)} → удар с "
          f"{tuple(round(c, 2) for c in pk)}; воронка {tuple(round(c, 2) for c in pc)}; "
          f"прыжок с {tuple(round(c, 2) for c in p_take)} (добежал к {f_run})")
    _ = (env, f_w)
    return dict(frames=(F0, F1))
