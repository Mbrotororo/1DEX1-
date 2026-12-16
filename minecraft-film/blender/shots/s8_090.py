"""s8_090 · Гроза и портал (10 с = 240 кадров).

A (1–64): снизу на вершину башни яйца: Херобрин на южном скате конусной
   крыши, за ним шпиль и флаг. Над замком собирается гроза: молния за спиной,
   гром. Глаза вспыхивают. Он поднимает левую руку — с ладони сыплются
   фиолетовые искры (зовёт портал).
B (65–118): камера летит за драконом: 1DEX1 на спине указывает топором на
   башню — дракон идёт в атаку. Прямо перед ним в небе раскрывается огромный
   портал-воронка. Свернуть некуда: дракон ныряет в неё, вспышка.
C (119–180): над восточной частью замка: второй портал выплёвывает дракона.
   Он ревёт, не понимает, где он. Над его шеей открывается маленький портал —
   оттуда вниз падает Херобрин и садится дракону на шею, лицом к 1DEX1.
D (181–240): камера летит вместе с драконом: на переднем плане 1DEX1 с
   топором, на шее — Херобрин. Встаёт, поднимает красный меч, глаза горят.
   Молния впереди, дождь. 1DEX1 готов к бою.
"""

import math

from mathutils import Vector

from mcfilm import anim, dragon, look, particles, sfx, weather
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s7_out as SO
from shots import s8_common as S8

F0, F1 = 1, 240
CUT_B, CUT_C, CUT_D = 65, 119, 181
T_HIDE, T_SHOW = 113, 125          # дракон и 1DEX1 «в портале»
T_LAND = 156                       # Херобрин на шее
PA = (0.2, -1.0, 63.5)             # портал A (z — над Z): между драконом и башней
PB = (40.0, 30.0, 60.0)            # портал B — выход над восточной частью замка
# широкая стойка: стопы по бокам гребня шеи/спины (шипы между ними)
WIDE = {"leg_up.R": (0, 0, -12), "leg_up.L": (0, 0, 12)}


def _flight(Z):
    path1 = [(F0, (-46.0, -70.0, Z + 44.0)), (25, (-34.0, -92.0, Z + 46.0)),
             (45, (-10.0, -96.0, Z + 48.0)), (65, (1.0, -64.0, Z + 54.0)),
             (85, (0.6, -36.0, Z + 59.0)), (100, (0.3, -14.0, Z + 62.0)),
             (108, (0.2, -3.0, Z + 63.3)), (118, (0.1, 12.0, Z + 64.5))]
    path2 = [(CUT_C, (49.0, 39.0, Z + 60.4)), (124, (44.2, 34.2, Z + 60.0)),
             (140, (28.0, 18.0, Z + 56.0)), (T_LAND, (14.0, 6.0, Z + 52.0)),
             (CUT_D - 1, (-6.0, -10.0, Z + 50.0)), (200, (-26.0, -20.0, Z + 50.0)),
             (220, (-44.0, -22.0, Z + 52.0)), (F1, (-60.0, -16.0, Z + 54.0))]
    return path1, path2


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
    SO.castle_fires(env, F0, F1, view=view, seed=8901)
    S5.smoke_columns(Z, [(0.5, -41.5, Z + 1.0), (4.6, -27.5, Z + 0.3), (31.0, 14.0, Z + 7.0)],
                     (F0, F1), seed=8902)
    particles.WIND = (1.2, 0.4, 0.0)          # гроза: ветер с запада

    # ================= гроза: дождь, ветер =================
    weather.rain("Rain", (F0, F1), view, radius=9.0, alpha=0.55, lean=0.18, seed=8903)
    weather.rain_sound((F0, F1), vol=0.35, seed=8904)
    sfx.at(F0, "synth/wind", vol=0.35, flat=True, var=0.0, dur=10.5)

    # ================= Херобрин на крыше башни =================
    top = S5.top_at(w, 0, 19, Z, z_max=80)
    H = Vector((0.5, 19.72, float(top)))        # на высокой половине ступеньки
    hb = S5.villain("herobrine", frame=F0, loc=tuple(H), turn=0.0)
    hb.place(F0, tuple(H), turn=0.0)
    hb.pose(F0, "hold", extra={"head": (14, 0, 0), "chest": (4, 0, 0)})
    hb.pose(14, "hold", extra={"head": (12, 4, 0), "chest": (4, 0, 0)})
    hb.pose(30, "hold", extra={"head": (-8, 14, 0), "chest": (-2, 4, 0)},
            easing="EASE_IN_OUT")
    CAST = {"arm_up.L": (-104, 0, -8), "arm_lo.L": (-12, 0, 0), "head": (-10, 6, 0),
            "chest": (-4, -6, 0)}
    hb.pose(38, "hold", extra={"head": (-8, 10, 0)}, easing="EASE_IN_OUT")
    hb.pose(46, "hold", extra=CAST, easing="EASE_OUT")
    hb.pose(60, "hold", extra={**CAST, "arm_up.L": (-110, 0, -10)})
    hb.face(F0, brows="angry", lids=0.1)
    V.eyes_glow(hb.ch, F0, strength=8.0, start=8.0, dur=1)
    V.eyes_glow(hb.ch, 23, strength=18.0, start=8.0, dur=3)
    V.eyes_glow(hb.ch, 34, strength=9.0, start=18.0, dur=8)
    sfx.at(46, "portal/trigger", obj=hb.rig, vol=0.5, pitch=1.4)

    # ================= дракон =================
    path1, path2 = _flight(Z)
    d = dragon.build("Dragon", location=path1[0][1], facing=0.0, scale=S8.YOUNG_SCALE,
                     eye_glow=16.0)
    dragon.fly(d, F0, 118, path1, period=0.9, glide=[(100, 118)], roar=[(88, 100)])
    pos = dragon.fly(d, CUT_C, F1, path2, period=0.95, glide=[(186, F1)],
                     roar=[(127, 138), (158, 168)])
    pos1 = dragon._path_fn(path1)
    sfx.at(70, "mob/enderdragon/growl1", obj=d.rig, vol=0.9)
    sfx.at(88, "mob/enderdragon/growl3", obj=d.rig, vol=1.0, pitch=1.1)
    sfx.at(127, "mob/enderdragon/growl2", obj=d.rig, vol=1.0, pitch=0.9)
    sfx.at(158, "mob/enderdragon/hit2", obj=d.rig, vol=0.9)
    for f in range(CUT_B, F1, 26):
        sfx.at(f, "mob/enderdragon/wings3", obj=d.rig, vol=0.6)

    # ================= 1DEX1 на спине =================
    seat0 = S8.seat_matrix(d, F0)
    a = S7.dex(frame=F0, loc=tuple(seat0.translation), turn=0.0)
    S7.axe_in_hand_from_start(a, F0)
    S8.ride(a, d, F0, F1, step=2)
    keep = {k: v for k, v in S8.RIDE.items() if not k.endswith(".R") or k.startswith("leg")}
    AXE = {"arm_up.R": (-40, 0, -10), "arm_lo.R": (-46, 0, 0)}
    RIDEK = {**keep, **AXE, "chest": (22, 0, 0), "head": (-10, 0, 0)}
    a.pose(F0, "kneel", extra=RIDEK)
    a.pose(66, "kneel", extra=RIDEK)
    a.pose(72, "kneel", extra={**RIDEK, "arm_up.R": (-84, 0, -6), "arm_lo.R": (-8, 0, 0),
                               "head": (-14, 0, 0)}, easing="EASE_OUT")
    a.pose(84, "kneel", extra={**RIDEK, "arm_up.R": (-80, 0, -6), "arm_lo.R": (-10, 0, 0)})
    a.pose(90, "kneel", extra={**RIDEK, "chest": (-6, 0, 0), "head": (-18, 0, 0),
                               "arm_up.R": (-64, 0, 24), "arm_lo.R": (-104, 0, 0)},
           easing="EASE_OUT")
    a.pose(102, "kneel", extra={**RIDEK, "chest": (32, 0, 0), "head": (-4, 0, 0)})
    a.pose(T_SHOW + 4, "kneel", extra={**RIDEK, "chest": (24, 0, 0), "head": (-6, 30, 0)})
    a.pose(140, "kneel", extra={**RIDEK, "head": (-8, -26, 0)}, easing="EASE_IN_OUT")
    a.pose(148, "kneel", extra={**RIDEK, "chest": (10, 0, 0), "head": (-34, 0, 0)},
           easing="EASE_IN_OUT")
    a.pose(T_LAND + 2, "kneel", extra={**RIDEK, "chest": (30, 0, 0), "head": (-10, 0, 0)},
           easing="EASE_OUT")
    # встаёт на спине: присед, ноги по бокам гребня, топор над плечом
    GUARD_D = {**WIDE, "chest": (-14, 0, 0), "head": (-14, 0, 0),
               "arm_up.R": (-120, 0, 18), "arm_lo.R": (-14, 0, 0),
               "arm_up.L": (-68, 0, -24), "arm_lo.L": (-10, 0, 0)}
    a.pose(170, "crouch", extra=GUARD_D, easing="EASE_IN_OUT")
    a.pose(206, "crouch", extra={**GUARD_D, "head": (-10, 6, 0)})
    a.pose(218, "crouch", extra={**GUARD_D, "chest": (-18, 0, 0),
                                 "arm_up.R": (-128, 0, 20)}, easing="EASE_IN_OUT")
    a.pose(F1, "crouch", extra={**GUARD_D, "chest": (-16, 4, 0)})
    a.face(F0, brows="angry", mouth=0.0, lids=0.25)
    a.face(90, brows="up", mouth=0.4, lids=0.0)
    a.face(102, brows="angry", mouth=0.0, lids=0.3)
    a.face(150, brows="up", mouth=0.3, lids=0.0)
    a.face(170, brows="angry", mouth=0.0, lids=0.2)
    a.life(F0, F1, seed=8905, amount=0.1, gaze=False)

    # ================= Херобрин падает из портала на шею =================
    m_land = S8.seat_matrix(d, T_LAND, S8.NECK_SEAT, "neck2")
    turn_land = math.degrees(m_land.to_euler("XYZ").z) + 180.0
    p1 = m_land.translation.copy()
    n_fall = 10
    T = n_fall / 24.0
    vz0 = -2.0
    dz = -vz0 * T + 0.5 * S8.G_FILM * T * T
    p0 = p1 + Vector((0.0, 0.0, dz))
    f_drop = T_LAND - n_fall
    hb.place(99, tuple(H), turn=0.0)            # до 99 стоит на крыше (виден и в B)
    hb.place(f_drop - 1, tuple(p0), turn=turn_land)
    hb.place(f_drop, tuple(p0), turn=turn_land)
    FALL = {"arm_up.R": (-150, 0, 14), "arm_lo.R": (-20, 0, 0),
            "arm_up.L": (-40, 0, 40), "arm_lo.L": (-20, 0, 0),
            "leg_up.R": (-30, 0, -8), "leg_lo.R": (40, 0, 0),
            "leg_up.L": (-10, 0, 8), "leg_lo.L": (20, 0, 0), "head": (16, 0, 0)}
    hb.pose(f_drop, "stand", extra=FALL)
    f_land = S8.leap(hb, f_drop, tuple(p0), tuple(p1), vz0=vz0)
    print(f"S8_090 drop {f_drop}→{f_land} (план {T_LAND}), dz={dz:.2f}")
    hb.pose(f_land - 2, "stand", extra={**FALL, "leg_up.R": (-50, 0, -10),
                                        "leg_lo.R": (70, 0, 0), "leg_up.L": (-40, 0, 10),
                                        "leg_lo.L": (60, 0, 0)})
    LAND = {**WIDE, "arm_up.R": (-63, 0, -26), "arm_up.L": (-70, 0, 10),
            "arm_lo.L": (-10, 0, 0), "head": (-6, 0, 0)}
    hb.pose(f_land, "crouch", extra={**LAND, "drop": 1.4, "chest": (10, 0, 0)},
            easing="EASE_OUT")
    hb.pose(f_land + 8, "crouch", extra=LAND, easing="EASE_IN_OUT")
    hb.pose(CUT_D + 4, "crouch", extra={**LAND, "head": (-14, 0, 0)})
    STAND = {**WIDE, "head": (-4, 0, 0)}
    hb.pose(196, "guard", extra=STAND, easing="EASE_IN_OUT")
    RAISE = {**STAND, "arm_up.R": (-60, 0, 6), "arm_lo.R": (52, 0, 0), "head": (-8, 0, 0)}
    hb.pose(208, "guard", extra=RAISE, easing="EASE_OUT")
    hb.pose(220, "guard", extra={**RAISE, "head": (-8, 0, 14)}, easing="EASE_IN_OUT")
    hb.pose(F1, "guard", extra={**RAISE, "head": (-6, 0, 12), "chest": (4, 0, 0)})
    S8.ride(hb, d, f_land, F1, offset=S8.NECK_SEAT, bone="neck2", yaw=180.0)
    V.eyes_glow(hb.ch, 204, strength=22.0, start=9.0, dur=4)
    V.eyes_glow(hb.ch, 216, strength=12.0, start=22.0, dur=10)
    hb.face(f_land, brows="angry", lids=0.2)
    hb.life(F0, F1, seed=8906, amount=0.06, blinks=False, gaze=False)
    hb.finish(ground=False)
    a.finish()
    S8.key_shown([hb.rig], 100, f_drop)
    S8.key_shown([d.rig, a.rig], T_HIDE, T_SHOW)
    sfx.at(f_drop, "portal/travel", obj=hb.rig, vol=0.4, pitch=1.6)
    sfx.at(f_land, "random/anvil_land", obj=hb.rig, vol=0.45, pitch=0.6)
    sfx.at(f_land + 1, "mob/enderdragon/hit1", obj=d.rig, vol=0.8)

    # ================= порталы =================
    pa = Vector((PA[0], PA[1], Z + PA[2]))
    S5.portal("PortalA", tuple(pa), 0.0, 84, f_close=T_HIDE, radius=7.5, depth=7.0, spin=0.5,
              light=30000.0, seed=8907)
    particles.burst("PortalA_big", tuple(pa), 86, kind="portal", count=90, speed=(4.0, 10.0),
                    life=(16, 30), size=(0.3, 0.1), gravity=0.0, camera=view, seed=8908)
    particles.burst("PortalA_in", tuple(pa + Vector((0, 1.5, 0))), 108, kind="portal",
                    count=120, speed=(3.0, 12.0), life=(14, 28), size=(0.35, 0.1),
                    gravity=0.0, camera=view, seed=8909)
    sfx.at(84, "portal/portal", pos=tuple(pa), vol=0.9, pitch=0.6, dur=2.0)
    sfx.at(108, "portal/travel", pos=tuple(pa), vol=1.0, pitch=0.7)
    pb = Vector((PB[0], PB[1], Z + PB[2]))
    S5.portal("PortalB", tuple(pb), -45.0, 112, f_close=142, radius=7.5, depth=7.0, spin=0.5,
              light=30000.0, seed=8910)
    particles.burst("PortalB_out", tuple(pb), T_SHOW, kind="portal", count=120,
                    speed=(3.0, 12.0), life=(14, 28), size=(0.35, 0.1), gravity=0.0,
                    camera=view, seed=8911)
    sfx.at(T_SHOW - 1, "portal/travel", pos=tuple(pb), vol=1.0, pitch=0.8)
    p2 = p0 + Vector((0.0, 0.0, 2.1))
    S5.portal("PortalH", tuple(p2), turn_land, f_drop - 12, f_close=f_drop + 6, radius=1.6,
              depth=1.4, spin=0.8, light=2500.0, seed=8912, pitch=90.0)
    particles.burst("PortalH_out", tuple(p0 + Vector((0, 0, 1.4))), f_drop, kind="portal",
                    count=40, speed=(1.0, 4.0), life=(10, 22), size=(0.18, 0.06),
                    gravity=0.0, camera=view, seed=8913)
    # вспышки входа и выхода
    for nm, p, f in (("FlashA", pa + Vector((0, 2, 0)), 110), ("FlashB", pb, T_SHOW)):
        lo = look.point(nm, tuple(p), color=(0.7, 0.3, 1.0), power=0.0, radius=3.0)
        for fr, e in ((f - 3, 0.0), (f, 3.0e5), (f + 6, 0.0)):
            lo.data.energy = e
            lo.data.keyframe_insert("energy", frame=fr)

    # искры с ладони Херобрина (зовёт портал)
    for k, f in enumerate(range(44, 63, 3)):
        hp = S5.hand_point(hb, f, "L")
        particles.burst(f"HbCast{k}", tuple(hp), f, kind="portal", count=5, speed=(0.3, 1.2),
                        life=(10, 20), size=(0.08, 0.03), gravity=0.6, camera=view,
                        seed=8920 + k)

    # ================= молнии =================
    camA0 = H + Vector((-6.5, -25.0, -8.5))
    weather.bolt("BoltA", (-14.0, 96.0, Z - 10.0), 20, height=175.0, seed=8931,
                 listener=tuple(camA0))
    weather.flash_sky(20, strength=1.5)
    weather.bolt("BoltB", (60.0, -40.0, Z - 10.0), 92, height=160.0, seed=8932,
                 listener=tuple(pos1(92)), light=2.0e6)
    weather.flash_sky(92, strength=0.8, flashes=(0, 3))
    pD = pos(210)
    weather.bolt("BoltD", (pD.x - 80.0, pD.y - 20.0, Z - 20.0), 210, height=180.0,
                 seed=8933, listener=tuple(pD))
    weather.flash_sky(210, strength=1.5)

    # ================= камеры =================
    # A: снизу на Херобрина, медленный наезд
    look.camera_move(cams["A"], [
        (F0, tuple(camA0), tuple(H + Vector((0, 0, 1.0))), 38),
        (CUT_B - 1, tuple(H + Vector((-2.4, -8.6, -1.5))), tuple(H + Vector((0, 0, 1.2))), 40),
    ], shake=0.01, seed=8941)
    S5.jolt(cams["A"], 22, amp=0.06, dur=16, seed=8942)
    # B: за драконом, потом камера отстаёт — дракон уходит в воронку
    keysB = []
    for f in range(CUT_B, 101, 5):
        p = pos1(f)
        keysB.append((f, tuple(p + Vector((-1.8, -8.0, 2.5))), tuple(p + Vector((0, 14.0, 0.8))),
                      26))
    pS = pos1(100) + Vector((-1.8, -8.0, 2.5))
    keysB.append((108, tuple(pS + Vector((0.0, 4.5, 0.15))), tuple(pa), 26))
    keysB.append((CUT_C - 1, tuple(pS + Vector((0.0, 6.0, 0.2))), tuple(pa), 24))
    look.camera_move(cams["B"], keysB, shake=0.02, seed=8943, ease="AUTO")
    S5.jolt(cams["B"], 110, amp=0.12, dur=14, seed=8944)
    # C: над крышами востока: воронка → дракон → падение Херобрина
    look.camera_move(cams["C"], [
        (CUT_C, (13.0, 22.0, Z + 59.0), tuple(pb), 30),
        (128, (13.0, 21.8, Z + 59.0), tuple(pos(128) + Vector((0, 0, 0.5))), 30),
        (140, (12.6, 20.4, Z + 58.6), tuple(pos(140) + Vector((0, 0, 1.0))), 30),
        (f_drop, (12.3, 19.2, Z + 58.0), tuple(p1 + Vector((0, 0, 1.4))), 32),
        (T_LAND, (12.1, 18.4, Z + 57.6), tuple(p1 + Vector((0, 0, 0.6))), 32),
        (168, (10.4, 15.0, Z + 56.6), tuple(pos(168) + Vector((0, 0, 1.2))), 32),
        (CUT_D - 1, (6.5, 9.5, Z + 55.2), tuple(pos(CUT_D - 1) + Vector((0, 0, 1.2))), 34),
    ], shake=0.012, seed=8945, ease="AUTO")
    S5.jolt(cams["C"], T_LAND, amp=0.1, dur=14, seed=8946)
    # D: летит вместе с драконом: из-за плеча 1DEX1 на Херобрина на шее
    keysD = []
    for f in list(range(CUT_D, F1, 2)) + [F1]:
        M = S8.seat_matrix(d, f, (0.0, 0.0, 0.0), "body")
        keysD.append((f, tuple(M @ Vector((1.9, 3.6, 2.5))), tuple(M @ Vector((0.0, -2.4, 0.7))),
                      28))
    look.camera_move(cams["D"], keysD, shake=0.015, seed=8947, ease="AUTO")
    S5.jolt(cams["D"], 210, amp=0.05, dur=10, seed=8948)
    _ = anim
    return dict(frames=(F0, F1))
