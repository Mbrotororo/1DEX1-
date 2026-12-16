"""s8_140 · Искра (8 с = 192 кадра). Конец сцены 8; дальше — «Один на один».

A (1–48): с травы, сбоку: Херобрин падает с неба и приземляется на одно
   колено, кулак в землю — волна брызг и пепла. Вдали на коленях 1DEX1.
B (49–110): Херобрин встаёт; вокруг сыплются пепел и искры. Последняя
   фиолетовая искра дракона кружит вниз — он подставляет ладонь.
C (111–150): крупно: искра в ладони — он сжимает кулак, свет бьёт сквозь
   пальцы и гаснет; глаза вспыхивают.
D (151–192): из-за плеча Херобрина: 1DEX1 поднимается с колен и берёт топор
   наизготовку. Они стоят друг против друга под дождём.
"""

import math

from mathutils import Vector

from mcfilm import anim, fight, look, particles, sfx, weather
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s7_out as SO
from shots import s8_common as S8

F0, F1 = 1, 192
CUT_B, CUT_C, CUT_D = 49, 111, 151
T_LAND = 5                   # удар о землю
T_RISE = (26, 46)
T_PALM = (72, 90)            # подставляет ладонь
T_CATCH = 100                # искра в ладони
T_CRUSH = 128                # сжал кулак
T_UP = (156, 174)            # 1DEX1 встаёт
G_F = 9.81 * 1.6 / 576.0
WIDE = {"leg_up.R": (0, 0, -12), "leg_up.L": (0, 0, 12)}


def build():
    env = S5.siege(F0, F1, moon_el=56.0, moon_az=0.0, alarm=0.9)
    Z, w = env["Z"], env["world"]
    sc = env["scene"]
    cams = {n: look.camera(f"Cam{n}", lens=30, loc=(0, 0, 0)) for n in "ABCD"}
    cuts = [(F0, cams["A"]), (CUT_B, cams["B"]), (CUT_C, cams["C"]), (CUT_D, cams["D"])]
    for f, cam in cuts:
        mk = sc.timeline_markers.new(f"cut_{f}", frame=f)
        mk.camera = cam
    sc.camera = cams["A"]
    view = look.view_proxy(cuts)
    SO.castle_fires(env, F0, F1, view=view, seed=14001)
    S5.smoke_columns(Z, [(0.5, -41.5, Z + 1.0), (4.6, -27.5, Z + 0.3), (31.0, 14.0, Z + 7.0)],
                     (F0, F1), seed=14002)
    particles.WIND = (1.2, 0.4, 0.0)
    weather.rain("Rain", (F0, F1), view, radius=9.0, alpha=0.55, lean=0.18, seed=14003)
    weather.rain_sound((F0, F1), vol=0.45, seed=14004)
    sfx.at(F0, "synth/wind", vol=0.3, flat=True, var=0.0, dur=8.0)

    def gz(x, y):
        return S5.ground_z(x, y)

    ph = Vector((S8.HB_LAND[0], S8.HB_LAND[1], gz(*S8.HB_LAND)))
    pd = Vector((S8.DEX_STAND[0], S8.DEX_STAND[1], gz(*S8.DEX_STAND)))
    to_d = (pd - ph).xy.to_3d().normalized()          # от Херобрина к 1DEX1
    side = Vector((-to_d.y, to_d.x, 0.0))
    turn_hb = math.degrees(math.atan2(to_d.x, -to_d.y))
    turn_dx = math.degrees(math.atan2(-to_d.x, to_d.y))

    # пепел и искры продолжают сыпаться (начались в s8_130)
    mid = ph.lerp(pd, 0.5)
    particles.fall("Ash", tuple(mid), (-70, F1 - 20), radius=14.0, z=(0.5, 16.0),
                   kind="ash", count=220, size=(0.07, 0.05), life=(80, 120), camera=view,
                   seed=14005)
    particles.fall("Sparks", tuple(mid), (-60, 120), radius=12.0, z=(1.0, 14.0),
                   kind="portal", count=60, gravity=-3.0, size=(0.05, 0.03), life=(60, 90),
                   camera=view, seed=14006)

    # ================= Херобрин =================
    # падает с неба (s8_130): последние кадры полёта, скорость ~40 м/с
    vz = -1.66
    hb = S5.villain("herobrine", frame=F0, loc=tuple(ph + Vector((0, 0, -vz * (T_LAND - F0)))),
                    turn=turn_hb)
    for f in range(F0, T_LAND + 1):
        hb.place(f, tuple(ph + Vector((0.0, 0.0, -vz * (T_LAND - f)))), turn=turn_hb,
                 interp="LINEAR")
    hb._loc = tuple(ph)
    FALLP = fight._add(anim.POSES["crouch"], {"cog": (360.0, 0.0, 0.0), "chest": (10, 0, 0),
                                              "arm_up.R": (-50, 0, -30),
                                              "arm_up.L": (-40, 0, 40), "head": (10, 0, 0)})
    hb.pose(F0, FALLP)
    # приземление героя: колено, левый кулак в землю, меч в сторону
    LAND = fight._add(anim.POSES["kneel"], {
        "cog": (360.0, 0.0, 0.0), "chest": (40, 0, 0), "head": (-30, 0, 0),
        "arm_up.L": (-20, 0, 12), "arm_lo.L": (-4, 0, 0),
        "arm_up.R": (-30, 0, -60), "arm_lo.R": (-20, 0, 0), "drop": 0.2})
    hb.pose(T_LAND, LAND, easing="EASE_IN")
    hb.pose(T_LAND + 4, fight._add(LAND, {"chest": (46, 0, 0), "head": (-36, 0, 0)}),
            easing="EASE_OUT")
    hb.pose(T_RISE[0], fight._add(LAND, {"chest": (36, 0, 0), "head": (-20, 0, 0)}),
            easing="EASE_IN_OUT")
    STANDP = fight._add(anim.POSES["stand"], {**WIDE, "cog": (360.0, 0.0, 0.0),
                                              "chest": (4, 0, 0), "head": (-4, 0, 0),
                                              "arm_up.R": (-14, 0, -20), "arm_lo.R": (-20, 0, 0),
                                              "arm_up.L": (-4, 0, 10)})
    hb.pose(T_RISE[1], STANDP, easing="EASE_IN_OUT")
    # смотрит вверх на искру, следит за ней
    hb.pose(60, fight._add(STANDP, {"head": (-40, 10, 0)}), easing="EASE_IN_OUT")
    hb.pose(T_PALM[0], fight._add(STANDP, {"head": (-30, -6, 0)}), easing="EASE_IN_OUT")
    PALM = fight._add(STANDP, {"arm_up.L": (-72, 0, 6), "arm_lo.L": (-18, 0, 0),
                               "head": (-12, 0, 0), "chest": (6, 0, 0)})
    hb.pose(T_PALM[1], PALM, easing="EASE_IN_OUT")
    hb.pose(T_CATCH, fight._add(PALM, {"head": (14, 0, 0)}), easing="EASE_IN_OUT")
    hb.pose(T_CRUSH - 6, fight._add(PALM, {"head": (20, 0, 0), "arm_lo.L": (-28, 0, 0)}),
            easing="EASE_IN_OUT")
    FIST = fight._add(STANDP, {"arm_up.L": (-64, 0, 14), "arm_lo.L": (-62, 0, 0),
                               "head": (12, 0, 0), "chest": (10, 0, 0)})
    hb.pose(T_CRUSH, FIST, easing="EASE_IN")
    for k, f in enumerate(range(T_CRUSH + 2, T_CRUSH + 14, 2)):
        hb.pose(f, fight._add(FIST, {"arm_lo.L": (-3 if k % 2 else 3, 0, 0)}))
    hb.pose(T_CRUSH + 22, fight._add(STANDP, {"head": (-4, 0, 0)}), easing="EASE_IN_OUT")
    # вызов: поднимает меч и показывает им на 1DEX1
    POINT = fight._add(STANDP, {"arm_up.R": (-86, 0, -6), "arm_lo.R": (-4, 0, 0),
                                "chest": (0, -10, 0), "head": (-2, 6, 0)})
    hb.pose(166, POINT, easing="EASE_IN_OUT")
    hb.pose(F1, fight._add(POINT, {"arm_up.R": (-84, 0, -4)}), easing="EASE_IN_OUT")
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.face(F0, brows="angry", lids=0.3, mouth=0.0)
    hb.face(T_CRUSH, brows="angry", lids=0.55, mouth=0.15)
    hb.face(T_CRUSH + 20, brows="angry", lids=0.3, mouth=0.0)
    V.eyes_glow(hb.ch, F0, strength=16.0, start=16.0, dur=1)
    V.eyes_glow(hb.ch, T_CRUSH, strength=34.0, start=16.0, dur=4)
    V.eyes_glow(hb.ch, T_CRUSH + 30, strength=20.0, start=34.0, dur=16)
    hb.life(F0, F1, seed=14007, amount=0.06, blinks=False, gaze=False)
    sfx.at(T_LAND, "damage/fallbig", obj=hb.rig, vol=1.3, pitch=0.6)
    sfx.at(T_LAND, "random/explode3", obj=hb.rig, vol=0.6, pitch=0.6)
    sfx.at(T_LAND + 1, "dig/wet_grass2", obj=hb.rig, vol=1.0, pitch=0.7)
    sfx.mark(hb.rig, T_RISE[1] - 4, "step")

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=tuple(pd), turn=turn_dx)
    S7.axe_in_hand_from_start(a, F0)
    a.place(F0, tuple(pd), turn=turn_dx)
    KNEEL = fight._add(anim.POSES["kneel"], {"chest": (18, 0, 0), "head": (-14, 0, 0),
                                             "arm_up.R": (-20, 0, -14), "arm_lo.R": (-30, 0, 0),
                                             "arm_up.L": (-10, 0, 14)})
    a.pose(F0, KNEEL)
    a.pose(T_LAND + 3, fight._add(KNEEL, {"head": (0, 0, 0), "chest": (6, 0, 0)}),
           easing="EASE_OUT")
    a.pose(T_UP[0], fight._add(KNEEL, {"head": (-4, 0, 0), "chest": (4, 0, 0)}),
           easing="EASE_IN_OUT")
    a.pose(T_UP[0] + 8, fight._add(anim.POSES["crouch"], {"chest": (20, 0, 0),
                                                          "head": (-10, 0, 0)}),
           easing="EASE_IN_OUT")
    GUARD = fight._add(anim.POSES["guard"], WIDE)
    a.pose(T_UP[1], GUARD, easing="EASE_IN_OUT")
    a.pose(F1, fight._add(GUARD, {"chest": (6, 0, 0), "head": (-4, 0, 0)}), easing="EASE_IN_OUT")
    a.place(T_UP[1], tuple(pd + to_d * -0.4), turn=turn_dx)
    sfx.mark(a.rig, T_UP[0] + 6, "step")
    sfx.mark(a.rig, T_UP[1], "step")
    a.face(F0, brows="sad", mouth=0.0, lids=0.4)
    a.face(T_LAND + 2, brows="up", mouth=0.2, lids=0.0)
    a.face(T_UP[0], brows="angry", mouth=0.0, lids=0.2)
    a.life(F0, F1, seed=14008, amount=0.1, gaze=False)
    a._loc = tuple(pd + to_d * -0.4)

    hb.finish()
    a.finish()

    # ================= удар о землю =================
    particles.dust("LandBlast", (ph.x, ph.y, ph.z + 0.05), T_LAND, count=30, radius=0.5,
                   speed=(3.0, 7.0), up=(0.3, 1.6), life=(24, 46), size=(0.2, 0.5),
                   color=(0.55, 0.58, 0.6), camera=view, seed=14010)
    particles.pebbles("LandDirt", (ph.x, ph.y, ph.z + 0.05), T_LAND,
                      textures=("dirt",), count=14, speed=(2.0, 5.0),
                      seed=14011)
    S5.jolt(cams["A"], T_LAND, amp=0.14, dur=14, seed=14012)

    # ================= последняя искра =================
    hand = {f: fight.hand_point(hb, "L", f) for f in range(56, T_CRUSH + 1)}
    spark = particles._spawn(particles._collection("FX_LastSpark"), "LastSpark", "portal",
                             view, 56, 300)
    sp0 = hand[T_CATCH] + Vector((-1.2, 0.6, 5.5))
    for f in range(56, T_CRUSH + 1):
        if f < T_CATCH:
            t = (f - 56) / (T_CATCH - 56)
            e = 1.0 - (1.0 - t) ** 1.6
            q = sp0.lerp(hand[f] + Vector((0, 0, 0.12)), e)
            q += Vector((0.45 * math.sin(f * 0.21), 0.35 * math.cos(f * 0.17), 0.0)) * (1 - e)
        else:
            q = hand[f] + Vector((0, 0, 0.12))
        s_ = 0.11 + 0.03 * math.sin(f * 0.9)
        spark.location = q
        spark.scale = (s_, s_, s_)
        spark.keyframe_insert("location", frame=f)
        spark.keyframe_insert("scale", frame=f)
    spark.scale = (0.0, 0.0, 0.0)
    spark.keyframe_insert("scale", frame=T_CRUSH + 1)
    import bpy
    lt = bpy.data.lights.new("SparkLight", "POINT")
    lt.color = (0.75, 0.3, 1.0)
    lt.shadow_soft_size = 0.05
    lob = bpy.data.objects.new("SparkLight", lt)
    sc.collection.objects.link(lob)
    lob.parent = spark
    for f, e in ((55, 0.0), (60, 25.0), (T_CATCH, 40.0), (T_CRUSH - 1, 55.0),
                 (T_CRUSH + 1, 260.0), (T_CRUSH + 10, 0.0)):
        lt.energy = e
        lt.keyframe_insert("energy", frame=f)
    sfx.at(T_CATCH, "random/orb", obj=hb.rig, vol=0.4, pitch=0.6)
    sfx.at(T_CRUSH, "random/break", obj=hb.rig, vol=0.9, pitch=0.6)
    sfx.at(T_CRUSH + 1, "random/fizz", obj=hb.rig, vol=0.6, pitch=0.7)
    hc = hand[T_CRUSH]
    particles.burst("CrushLight", tuple(hc), T_CRUSH, kind="portal", count=36,
                    speed=(0.8, 3.0), life=(10, 26), size=(0.08, 0.03), gravity=-0.5,
                    camera=view, seed=14020, radius=0.08)
    particles.burst("CrushSmoke", tuple(hc), T_CRUSH + 2, kind="aura_purple", count=8,
                    speed=(0.2, 0.6), life=(30, 50), size=(0.15, 0.35), gravity=0.0,
                    camera=view, seed=14021, radius=0.06)

    # ================= камеры =================
    up = Vector((0, 0, 1))
    # A: с травы сбоку: Херобрин справа, 1DEX1 вдали слева
    cA = ph.lerp(pd, 0.35) + side * 8.5 + up * 0.5
    look.camera_move(cams["A"], [
        (F0, tuple(cA), tuple(ph.lerp(pd, 0.35) + up * 2.2), 26),
        (CUT_B - 1, tuple(cA - side * 0.6), tuple(ph.lerp(pd, 0.3) + up * 1.0), 28),
    ], shake=0.01, seed=14041, ease="AUTO")
    # B: спереди-сбоку на Херобрина, искра падает сверху в кадр
    cB = ph + to_d * 3.2 + side * 1.2 + up * 1.2
    look.camera_move(cams["B"], [
        (CUT_B, tuple(cB), tuple(ph + up * 1.6), 34),
        (T_PALM[1], tuple(cB - to_d * 0.5), tuple(ph + up * 1.9 + to_d * 0.3), 34),
        (CUT_C - 1, tuple(cB - to_d * 0.8 + up * -0.1), tuple(hand[T_CATCH].lerp(ph + up * 1.8, 0.5)),
         36),
    ], shake=0.01, seed=14042, ease="AUTO")
    # C: крупно ладонь и лицо за ней
    hcat = hand[T_CATCH]
    face = ph + up * 1.75
    cC = hcat + to_d * 1.1 + side * 0.55 + up * -0.15
    look.camera_move(cams["C"], [
        (CUT_C, tuple(cC), tuple(hcat.lerp(face, 0.35)), 45),
        (CUT_D - 1, tuple(cC - to_d * 0.15), tuple(hcat.lerp(face, 0.45)), 48),
    ], shake=0.008, seed=14043, ease="AUTO")
    S5.jolt(cams["C"], T_CRUSH, amp=0.03, dur=8, seed=14044)
    # D: из-за плеча Херобрина на 1DEX1
    cD = ph - to_d * 1.5 + side * 0.75 + up * 1.75
    look.camera_move(cams["D"], [
        (CUT_D, tuple(cD), tuple(pd + up * 0.9), 38),
        (F1, tuple(cD + to_d * 0.3), tuple(pd + up * 1.3), 42),
    ], shake=0.01, seed=14045, ease="AUTO")
    _ = w
    return dict(frames=(F0, F1))
