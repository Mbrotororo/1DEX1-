"""s9_150 · Парные порталы (2,5 с = 60 кадров). Фаза 4 «Возвращение».

A (1–19): из-за плеча Херобрина: 1DEX1 бросает топор, как в сарае; топор
   крутится в полёте. Херобрин поднимает ладонь — перед ним раскрывается
   воронка и глотает топор.
B (20–60): сбоку, широко: над Херобрином, у него за спиной, раскрывается
   ВТОРАЯ воронка — пара первой. Топор вылетает из неё и бьёт его в спину.
   Херобрин впервые краснеет от урона, глаза мигают; топор отскакивает
   вверх, кувыркаясь. 1DEX1 уже бежит — и ныряет в первую воронку.
"""

import math

from mathutils import Matrix, Quaternion, Vector

from mcfilm import anim, blood, character, fight, items, look, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_common as S9

F0, F1 = 1, 60
CUT_B = 20
T_THROW = 7                  # топор срывается с руки
T_P1 = 6                     # первая воронка (перед Херобрином)
T_IN = 14                    # топор в первой
T_P2 = 13                    # вторая — за спиной, над ним
T_OUT2 = 16                  # топор вылетает из второй
T_HIT = 20                   # в спину
T_APEX = 46                  # топор в верхней точке отскока (дальше — s9_160)
T_RUN = 18                   # 1DEX1 бежит к воронке
T_DIVE = 34                  # прыжок рыбкой
T_GONE = 40                  # весь в воронке
WIDE = S9.WIDE


def key_mw(ob, frame, mw):
    loc, rot, _sc = mw.decompose()
    ob.location = loc
    ob.rotation_quaternion = rot
    ob.keyframe_insert("location", frame=frame)
    ob.keyframe_insert("rotation_quaternion", frame=frame)


def p150():
    """Общая геометрия s9_150/s9_160: (1DEX1, Херобрин, ось от 1DEX1 к нему,
    центр первой воронки, центр второй, куда в спину)."""
    _chest, hb0, _roll, dex0 = S9.p140()
    dex0, hb0 = S9.ground(dex0), S9.ground(hb0)
    ax = (hb0 - dex0).xy.to_3d().normalized()
    p1 = hb0 - ax * 0.95 + Vector((0, 0, 1.1))
    p2 = hb0 + ax * 1.35 + Vector((0, 0, 2.55))
    back = hb0 + ax * 0.16 + Vector((0, 0, 1.45))
    return dex0, hb0, ax, p1, p2, back


def build():
    env, cams, view = S9.setup(F0, F1, "AB", [F0, CUT_B], seed=150000, crater=True, rain=0.6)
    dex0, hb0, ax, p1, p2, back = p150()
    up = Vector((0, 0, 1))
    side = Vector((-ax.y, ax.x, 0.0))
    t_d = S9.heading(dex0, hb0)
    t_h = S9.heading(hb0, dex0)
    chest_g = S9.p140()[0]

    # ================= 1DEX1: бросок, бег, нырок =================
    a = S7.dex(frame=F0, loc=tuple(dex0), turn=t_d)
    S7.axe_in_hand_from_start(a, F0)
    S5.key_visible(a.axe_hand, T_THROW, False)
    a.place(F0, tuple(dex0), turn=t_d)
    STANCE = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-30, 0, -10),
                                              "arm_lo.R": (-40, 0, 0), "chest": (8, 0, 0),
                                              "head": (-6, 0, 0),
                                              "leg_up.R": (-10, 0, 0), "leg_lo.R": (16, 0, 0)})
    WIND = fight._add(STANCE, {"arm_up.R": (-156, 0, -16), "arm_lo.R": (-50, 0, 0),
                               "arm_up.L": (-50, 0, 24), "arm_lo.L": (-20, 0, 0),
                               "chest": (-10, 18, 0), "head": (-4, -14, 0),
                               "leg_up.R": (14, 0, 0), "leg_lo.R": (20, 0, 0)})
    REL = fight._add(STANCE, {"arm_up.R": (-70, 0, -6), "arm_lo.R": (-4, 0, 0),
                              "arm_up.L": (-20, 0, 30), "arm_lo.L": (-30, 0, 0),
                              "chest": (22, -20, 0), "head": (-14, 14, 0),
                              "leg_up.L": (-30, 0, 0), "leg_lo.L": (20, 0, 0),
                              "leg_up.R": (20, 0, 0), "leg_lo.R": (10, 0, 0)})
    a.pose(F0, fight._add(WIND, {"arm_up.R": (-6, 0, 0)}))
    a.pose(T_THROW - 3, fight._add(WIND, {"arm_up.R": (-14, 0, 0), "chest": (-6, 6, 0)}),
           easing="EASE_IN_OUT")
    a.pose(T_THROW, REL, easing="EASE_IN")
    a.pose(T_THROW + 6, fight._add(REL, {"arm_up.R": (30, 0, 0), "chest": (6, 0, 0)}),
           easing="EASE_OUT")
    a.rig["grip_pref_R"] = [float(F0), 70.0, float(T_THROW), 70.0]
    sfx.at(T_THROW - 1, "entity/player/attack/sweep", obj=a.rig, vol=0.8, pitch=1.1)
    # бег к воронке и нырок рыбкой (голова вперёд)
    p_take = S9.ground(p1 - ax * 1.35)
    f_run = a.walk(T_RUN, [tuple(dex0), tuple(p_take)], speed=5.0, ease=0.15)
    f_run = min(f_run, T_DIVE - 2)
    a.place(T_DIVE - 2, tuple(p_take), turn=t_d)
    a.pose(T_DIVE - 2, fight._add(anim.POSES["crouch"], {"arm_up.R": (-40, 0, 0),
                                                         "arm_up.L": (-40, 0, 0)}),
           easing="EASE_IN")
    DIVE = fight._add(anim.POSES["stand"], {"arm_up.R": (-176, 0, 6), "arm_up.L": (-176, 0, -6),
                                            "arm_lo.R": (-4, 0, 0), "arm_lo.L": (-4, 0, 0),
                                            "head": (-30, 0, 0),
                                            "leg_up.R": (6, 0, 0), "leg_up.L": (12, 0, 0)})
    a.pose(T_DIVE + 1, DIVE, easing="EASE_OUT")
    a.free(T_DIVE - 2, F1)
    n = T_GONE - T_DIVE
    for k in range(n + 1):
        u = k / n
        # корень (ступни) — за головой на длину тела; голова — в центр воронки
        head = (p_take + Vector((0, 0, 1.0))).lerp(p1 + ax * 0.9, u)
        head.z += 0.25 * math.sin(math.pi * u)
        tilt = 20.0 + 64.0 * min(1.0, u * 1.6)
        bodyv = (ax * math.sin(math.radians(tilt)) + up * math.cos(math.radians(tilt)))
        root = head - bodyv * 1.85
        a.place(T_DIVE + k, tuple(root), turn=t_d, interp="LINEAR")
        a.tilt(T_DIVE + k, tilt, 0.0, interp="LINEAR")
    a.tilt(T_DIVE - 2, 0.0, 0.0)
    S5.hide_from(a, T_GONE)
    a.face(F0, brows="angry", mouth=0.0, lids=0.1)
    a.face(T_THROW, brows="angry", mouth=0.6, lids=0.0)
    a.face(T_HIT + 2, brows="angry", mouth=0.1, lids=0.15)
    a.life(F0, F1, seed=150010, amount=0.2, blinks=False, gaze=False)
    character.damage("1DEX1", [(F0, 3)], seed=95012)
    sfx.at(T_DIVE, "entity/player/attack/sweep", obj=a.rig, vol=0.4, pitch=0.7)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(hb0), turn=t_h)
    hb.place(F0, tuple(hb0), turn=t_h)
    HB_LOW = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-30, 0, -24),
                                              "arm_lo.R": (-20, 0, 0), "chest": (6, 0, 0),
                                              "head": (-6, 0, 0)})
    PALM = fight._add(HB_LOW, {"arm_up.L": (-90, 0, -6), "arm_lo.L": (-4, 0, 0),
                               "chest": (0, -10, 0), "head": (-4, 6, 0)})
    hb.pose(F0, HB_LOW)
    hb.pose(T_P1, PALM, easing="EASE_OUT")
    hb.pose(T_IN + 1, fight._add(PALM, {"head": (2, 14, 8)}), easing="EASE_IN_OUT")
    # удар в спину: выгнулся, шаг вперёд, руки в стороны
    HIT = fight._add(HB_LOW, {"chest": (-24, 0, 0), "head": (-30, 0, 0),
                              "arm_up.L": (-30, 0, 50), "arm_up.R": (-40, 0, -50),
                              "arm_lo.L": (-10, 0, 0), "leg_up.L": (-26, 0, 0),
                              "leg_lo.L": (30, 0, 0)})
    STAG = fight._add(HB_LOW, {"chest": (26, 0, 0), "head": (10, 0, 0),
                               "arm_up.L": (-20, 0, 24), "leg_up.L": (-30, 0, 0),
                               "leg_lo.L": (40, 0, 0), "drop": 0.3})
    hb.pose(T_HIT, HIT, easing="EASE_OUT")
    hb.place(T_HIT, tuple(hb0), turn=t_h)
    p_stag = S9.ground(hb0 - ax * 0.35)
    hb.place(T_HIT + 7, tuple(p_stag), turn=t_h - 8)
    hb.pose(T_HIT + 8, STAG, easing="EASE_OUT")
    # оборачивается: что это было? смотрит вверх-назад, на вторую воронку
    t_back = S9.near(S9.heading(p_stag, p2), t_h)
    hb.place(T_DIVE + 2, tuple(p_stag), turn=t_h - 8)
    hb.place(F1, tuple(p_stag), turn=t_h + (t_back - t_h) * 0.55)
    LOOKB = fight._add(HB_LOW, {"head": (-34, 40, 0), "chest": (-6, 24, 0)})
    hb.pose(T_DIVE + 6, LOOKB, easing="EASE_IN_OUT")
    hb.pose(F1, fight._add(LOOKB, {"head": (-40, 44, 0)}), easing="EASE_IN_OUT")
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.face(F0, brows="angry", lids=0.3, mouth=0.0)
    hb.face(T_IN, brows="one_up", lids=0.25, mouth=0.0)
    hb.face(T_HIT, brows="up", lids=0.0, mouth=0.6)
    hb.face(T_HIT + 10, brows="angry", lids=0.4, mouth=0.1)
    # глаза мигают
    for f, s_ in ((F0, 72.0), (T_HIT, 72.0), (T_HIT + 1, 0.0), (T_HIT + 3, 90.0),
                  (T_HIT + 5, 0.0), (T_HIT + 8, 80.0)):
        V.eyes_glow(hb.ch, f, strength=s_, start=s_, dur=1)
    hb.life(F0, F1, seed=150012, amount=0.05, blinks=False, gaze=False)
    blood.hurt(hb, T_HIT, dur=10, strength=0.5)
    sfx.at(T_HIT, "entity/player/attack/strong", obj=hb.rig, vol=1.0)
    sfx.at(T_HIT, "entity/player/attack/crit", obj=hb.rig, vol=0.8)
    sfx.at(T_HIT + 1, "damage/hit3", obj=hb.rig, vol=0.9, pitch=0.6)

    hb.finish()
    a.finish(ground=False)

    # ================= топор в полёте =================
    import bpy
    sc = bpy.context.scene
    sc.frame_set(T_THROW)
    m0 = a.axe_hand.matrix_world.copy()
    fly = items.build("diamond_axe", obj_name="AxeFly")
    fly.rotation_mode = "QUATERNION"
    S5.key_visible(fly, T_THROW, True)
    p0 = m0.translation.copy()
    r0 = m0.to_quaternion().to_matrix().to_4x4()
    spin_ax = ax.cross(up).normalized()
    # 1) к первой воронке
    n1 = T_IN - T_THROW
    for k in range(n1 + 1):
        u = k / n1
        p = p0.lerp(p1, u) + up * (0.25 * 4 * u * (1 - u))
        rot = Matrix.Rotation(-2 * math.pi * 1.0 * u, 4, spin_ax) @ r0
        key_mw(fly, T_THROW + k, Matrix.Translation(p) @ rot)
    # нет его между воронками
    fly.hide_render = True
    fly.keyframe_insert("hide_render", frame=T_IN + 1)
    fly.hide_viewport = True
    fly.keyframe_insert("hide_viewport", frame=T_IN + 1)
    # 2) из второй — в спину (тот же разворот, что при входе)
    d2 = (back - p2).normalized()
    spin2 = d2.cross(up).normalized()
    n2 = T_HIT - T_OUT2
    r_in = Matrix.Rotation(-2 * math.pi * 1.0, 4, spin_ax) @ r0
    for k in range(n2 + 1):
        u = k / n2
        p = p2.lerp(back, u)
        rot = Matrix.Rotation(-2 * math.pi * 0.6 * u, 4, spin2) @ r_in
        key_mw(fly, T_OUT2 + k, Matrix.Translation(p) @ rot)
    fly.hide_render = False
    fly.keyframe_insert("hide_render", frame=T_OUT2)
    fly.hide_viewport = False
    fly.keyframe_insert("hide_viewport", frame=T_OUT2)
    for fc in __import__("mcfilm.tex", fromlist=["tex"]).fcurves(fly):
        if fc.data_path.startswith("hide"):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    # 3) отскок вверх, кувыркаясь (вершина — над Херобрином, к 1DEX1)
    apex = hb0 - ax * 0.35 + up * 3.6
    g = S9.G_F
    nA = T_APEX - T_HIT
    vz = (apex.z - back.z + 0.5 * g * nA * nA) / nA
    r_hit = Matrix.Rotation(-2 * math.pi * 0.6, 4, spin2) @ r_in
    for k in range(1, nA + 1):
        u = k / nA
        p = back.lerp(apex, u)
        p.z = back.z + vz * k - 0.5 * g * k * k
        rot = Matrix.Rotation(2 * math.pi * 1.2 * u, 4, spin_ax) @ r_hit
        key_mw(fly, T_HIT + k, Matrix.Translation(p) @ rot)
    for k in range(1, F1 - T_APEX + 1):
        p = Vector(apex)
        p.z = apex.z - 0.5 * g * k * k
        p += -ax * 0.01 * k
        rot = Matrix.Rotation(2 * math.pi * (1.2 + 0.045 * k), 4, spin_ax) @ r_hit
        key_mw(fly, T_APEX + k, Matrix.Translation(p) @ rot)
    print(f"S9_150 топор: вершина отскока {tuple(round(c, 2) for c in apex)} в кадре {T_APEX}; "
          f"в кадре {F1}: {tuple(round(c, 2) for c in fly.location)}; vz {vz:.3f} м/кадр")

    # ================= воронки =================
    S5.portal("SwallowP", tuple(p1), S9.heading(p1, dex0), T_P1, f_close=T_GONE + 2, radius=0.8,
              depth=0.6, spin=0.6, seed=150013, light=700.0)
    S5.portal("PairP", tuple(p2), S9.heading(p2, hb0), T_P2, radius=0.9, depth=0.7, spin=0.6,
              seed=150014, light=900.0, pitch=48.0)
    particles.burst("AxeIn", tuple(p1), T_IN, kind="portal", count=16, speed=(0.8, 2.2),
                    life=(10, 20), size=(0.1, 0.04), gravity=0.0, camera=view, seed=150015,
                    radius=0.4)
    particles.burst("AxeOut", tuple(p2), T_OUT2, kind="portal", count=16, speed=(0.8, 2.4),
                    life=(10, 20), size=(0.1, 0.04), gravity=0.0, camera=view, seed=150016,
                    radius=0.4)
    sfx.at(T_IN, "portal/travel", pos=tuple(p1), vol=0.4, pitch=1.6, dur=0.6)
    sfx.at(T_OUT2, "portal/trigger", pos=tuple(p2), vol=0.4, pitch=1.8)
    sfx.at(T_GONE - 2, "portal/travel", pos=tuple(p1), vol=0.5, pitch=1.2, dur=0.8)
    # в спину: чёрный дым и белые искры вместо крови
    particles.burst("BackSmoke", tuple(back), T_HIT, kind="dark_smoke", count=10,
                    speed=(0.4, 1.2), life=(20, 36), size=(0.25, 0.5), gravity=-0.2,
                    camera=view, seed=150017, radius=0.12)
    particles.burst("BackLight", tuple(back), T_HIT, kind="light", count=14, speed=(1.0, 3.0),
                    life=(8, 16), size=(0.08, 0.03), gravity=0.0, camera=view, seed=150018,
                    radius=0.1)

    # ================= камеры =================
    # A: из-за правого плеча Херобрина на 1DEX1; первая воронка — на переднем плане
    cA = hb0 + ax * 2.1 - side * 0.75 + up * 1.6
    look.camera_move(cams["A"], [
        (F0, tuple(cA), tuple(dex0 + up * 1.2), 30),
        (CUT_B - 1, tuple(cA + ax * 0.2), tuple(dex0.lerp(p1, 0.5) + up * 1.1), 30),
    ], shake=0.008, seed=150040, ease="AUTO")
    # B: сбоку, широко — обе воронки, Херобрин, 1DEX1
    # (со стороны, где нет кратера)
    sB = side if (S9.ground(hb0 + side * 4) - Vector(S9.CRATER)).xy.length > \
        (S9.ground(hb0 - side * 4) - Vector(S9.CRATER)).xy.length else -side
    mid = dex0.lerp(hb0, 0.6)
    cB = S9.ground(mid + sB * 6.4) + up * 1.4
    look.camera_move(cams["B"], [
        (CUT_B, tuple(cB), tuple(mid + up * 1.6 + ax * 0.4), 24),
        (F1, tuple(cB - ax * 0.4), tuple(mid + up * 2.0 + ax * 0.2), 24),
    ], shake=0.01, seed=150041, ease="AUTO")
    S5.jolt(cams["B"], T_HIT, amp=0.06, dur=10, seed=150042)
    print(f"S9_150 1DEX1 {tuple(round(c, 2) for c in dex0)} → воронка {tuple(round(c, 2) for c in p1)}"
          f", пара {tuple(round(c, 2) for c in p2)}; Херобрин {tuple(round(c, 2) for c in hb0)}; "
          f"бег до {f_run}")
    _ = env, Quaternion, chest_g
    return dict(frames=(F0, F1))
