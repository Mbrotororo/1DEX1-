"""s8_120 · Удар (8 с = 192 кадра). Музыка: начало «Achilles».

A (1–60): сбоку, камера летит с драконом: Херобрин встаёт, разворачивается и
   идёт по шее дракона вперёд — руки в стороны, меч в руке, ветер, дождь.
B (61–100): дракон выгибает шею назад и щёлкает пастью — Херобрин
   отскакивает назад к основанию шеи, челюсти клацают рядом с ним. Голова
   отходит для нового броска — он прыгает вперёд, меч над головой.
C (101–140): близко: красный меч уходит в шею дракона. Фиолетовая кровь,
   дракон кричит и бьётся, шея выпрямляется, голова вверх. Херобрин
   проворачивает меч и выдёргивает.
D (141–192): с поля: 1DEX1 вскакивает, кричит без звука; над ним
   кричит дракон, сверху падают фиолетовые капли.
"""

import math

from mathutils import Vector

from mcfilm import anim, blood, dragon, fight, look, particles, sfx, weather
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s7_out as SO
from shots import s8_common as S8

F0, F1 = 1, 192
CUT_B, CUT_C, CUT_D = 61, 101, 141
T_TURN = (4, 16)             # разворот к голове
T_WALK = (16, 44)            # идёт по шее
T_SNAP = 77                  # челюсти щёлкают
T_HOPB = (68, 77)            # отскок назад: с neck2 на neck0
T_HOPF = (91, 99)            # прыжок вперёд: на neck1
T_STAB = 104                 # меч в шее
T_TWIST, T_PULL = 116, 130
FIELD = S8.FIELD
DEX = S8.DEX_KNEEL           # где 1DEX1 встал на колено в s8_110
PURPLE = S8.PURPLE
WIDE = {"leg_up.R": (0, 0, -12), "leg_up.L": (0, 0, 12)}


def _curl():
    """Шея выгнута назад: голова сбоку (слева от дракона) у основания шеи,
    морда к всаднику (замер в Blender: челюсти справа от него на высоте бедра).
    Углы звеньев абсолютные, как в игре."""
    r = math.radians
    neck = [(0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (r(-15.0), 0.0, 0.0),
            (r(-70.0), r(70.0), 0.0), (r(-50.0), r(150.0), 0.0)]
    return {"neck": neck, "head": (r(-5.0), r(230.0), 0.0)}


def _rear(f):
    """После удара: шея и голова вверх, голова мотается (крик)."""
    r = math.radians
    neck = [(0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (r(-10.0), 0.0, 0.0),
            (r(-35.0), r(6.0 * math.sin(f * 0.7)), 0.0),
            (r(-55.0), r(10.0 * math.sin(f * 0.7 - 0.5)), 0.0)]
    return {"neck": neck, "head": (r(-75.0), r(14.0 * math.sin(f * 0.9 - 1.0)), 0.0)}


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
    SO.castle_fires(env, F0, F1, view=view, seed=12001)
    S5.smoke_columns(Z, [(0.5, -41.5, Z + 1.0), (4.6, -27.5, Z + 0.3), (31.0, 14.0, Z + 7.0)],
                     (F0, F1), seed=12002)
    particles.WIND = (1.2, 0.4, 0.0)
    weather.rain("Rain", (F0, F1), view, radius=9.0, alpha=0.55, lean=0.18, seed=12003)
    weather.rain_sound((F0, F1), vol=0.4, seed=12004)
    sfx.at(F0, "synth/wind", vol=0.45, flat=True, var=0.0, dur=6.0)

    def gz(x, y):
        return S5.ground_z(x, y)

    fx, fy = FIELD
    g0 = gz(fx, fy)
    H = g0 + 44.0

    # ================= дракон: дуга над долиной и снова над полем =================
    path = [(F0, (fx - 36.0, fy + 6.0, gz(fx - 36, fy + 6) + 40.0)),
            (50, (fx - 58.0, fy + 2.0, H + 2.0)), (100, (fx - 48.0, fy - 16.0, H + 2.0)),
            (150, (fx - 28.0, fy - 24.0, H)), (F1, (fx - 8.0, fy - 16.0, H - 1.0))]
    d = dragon.build("Dragon", location=path[0][1], facing=-80.0, scale=S8.YOUNG_SCALE,
                     eye_glow=16.0)

    def extra(f):
        # выгнул шею — щёлкнул — отвёл голову; после удара — шея вверх, крик
        if 60 <= f <= 94:
            t = min((f - 60) / 12.0, (94 - f) / 8.0, 1.0)
            return (t * t * (3 - 2 * t), _curl())
        if T_STAB <= f <= T_STAB + 34:
            t = min((f - T_STAB) / 4.0, (T_STAB + 34 - f) / 12.0, 1.0)
            return (t * t * (3 - 2 * t), _rear(f))
        return None

    pos = dragon.fly(d, F0, F1, path, period=0.9, glide=[(F0, 56), (150, F1)],
                     roar=[(64, T_SNAP - 6), (T_STAB, T_STAB + 22), (160, 176)], extra=extra)
    sfx.at(64, "mob/enderdragon/growl4", obj=d.rig, vol=1.0)
    sfx.at(T_SNAP, "mob/enderdragon/hit1", obj=d.rig, vol=0.7, pitch=1.3)
    sfx.at(T_STAB, "mob/enderdragon/hit3", obj=d.rig, vol=1.2, pitch=0.9)
    sfx.at(T_STAB + 2, "mob/enderdragon/growl3", obj=d.rig, vol=1.2, pitch=0.8)
    sfx.at(160, "mob/enderdragon/growl1", obj=d.rig, vol=1.1, pitch=0.75)
    for f in range(60, F1, 24):
        sfx.at(f, "mob/enderdragon/wings1", obj=d.rig, vol=0.6)

    def M(f, off=(0.0, 0.0, 0.0), bone="body"):
        return S8.seat_matrix(d, f, off, bone)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(M(F0, S8.BACK_FRONT).translation),
                    turn=0.0)
    HB_GRIP = fight._add(anim.POSES["crouch"], {
        **WIDE, "chest": (30, 0, 0), "head": (-40, 0, 0),
        "leg_up.R": (-14, 0, 0), "leg_lo.R": (20, 0, 0),
        "leg_up.L": (-14, 0, 0), "leg_lo.L": (20, 0, 0),
        "arm_up.L": (-20, 0, 8), "arm_lo.L": (-30, 0, 0),
        "arm_up.R": (-40, 0, -20), "arm_lo.R": (-30, 0, 0), "drop": 0.5})
    BAL = fight._add(anim.POSES["stand"], {
        **WIDE, "chest": (8, 0, 0), "head": (-6, 0, 0),
        "arm_up.R": (-20, 0, -50), "arm_lo.R": (-20, 0, 0),
        "arm_up.L": (-10, 0, 60), "arm_lo.L": (-10, 0, 0)})
    hb.pose(F0, HB_GRIP)
    hb.pose(10, fight._add(BAL, {"chest": (18, 0, 0), "drop": 0.2}), easing="EASE_IN_OUT")
    hb.pose(T_TURN[1], BAL, easing="EASE_IN_OUT")
    # шаги по шее вниз-вперёд: ноги по очереди, руки ловят равновесие
    for k, f in enumerate(range(T_WALK[0] + 3, T_WALK[1], 7)):
        s_ = 1 if k % 2 else -1
        hb.pose(f, fight._add(BAL, {"leg_up.R": (-22 * s_, 0, 0), "leg_up.L": (22 * s_, 0, 0),
                                    "leg_lo.R": (14, 0, 0), "leg_lo.L": (14, 0, 0),
                                    "chest": (4, 0, 6 * s_), "arm_up.R": (0, 0, -8 * s_)}),
                easing="EASE_IN_OUT")
        sfx.at(f, f"step/stone{1 + k % 4}", obj=hb.rig, vol=0.4, pitch=0.7)
    hb.pose(T_WALK[1] + 4, BAL, easing="EASE_IN_OUT")
    # голова дракона заходит слева: смотрит на неё, меч наготове
    READY = fight._add(anim.POSES["guard"], {**WIDE, "head": (-8, 30, 0), "chest": (6, 14, 0)})
    hb.pose(60, fight._add(BAL, {"head": (-10, 24, 0)}), easing="EASE_IN_OUT")
    hb.pose(T_HOPB[0] - 2, fight._add(READY, {"drop": 0.4, "chest": (14, 0, 0)}),
            easing="EASE_IN_OUT")
    # отскок назад: группируется, руки вверх (меч над пастью), отклоняется влево
    HOP = fight._add(anim.POSES["tuck"], {"arm_up.R": (-150, 0, 10), "arm_lo.R": (-20, 0, 0),
                                          "arm_up.L": (-40, 0, 50), "head": (0, 40, 0)})
    hb.pose(T_HOPB[0] + 3, HOP, easing="EASE_OUT")
    LEAN = fight._add(anim.POSES["crouch"], {
        **WIDE, "chest": (10, 0, 24), "head": (-6, 36, 0), "drop": 0.3,
        "arm_up.R": (-160, 0, 16), "arm_lo.R": (-20, 0, 0),
        "arm_up.L": (-30, 0, 60), "arm_lo.L": (-20, 0, 0)})
    hb.pose(T_HOPB[1], LEAN, easing="EASE_IN")
    hb.pose(T_SNAP + 6, fight._add(LEAN, {"chest": (6, 0, 18)}), easing="EASE_IN_OUT")
    sfx.at(T_HOPB[1], "step/stone2", obj=hb.rig, vol=0.6, pitch=0.6)
    # голова отходит — он поднимает меч двумя руками и прыгает вперёд
    UP2 = fight._add(anim.POSES["two_hand_up"], WIDE)
    hb.pose(T_HOPF[0] - 2, fight._add(UP2, {"leg_up.R": (-30, 0, 0), "leg_lo.R": (40, 0, 0),
                                            "leg_up.L": (-30, 0, 0), "leg_lo.L": (40, 0, 0),
                                            "drop": 0.5}), easing="EASE_IN_OUT")
    hb.pose(T_HOPF[0] + 4, fight._add(UP2, {"leg_up.R": (-50, 0, 0), "leg_lo.R": (70, 0, 0),
                                            "leg_up.L": (-20, 0, 0), "leg_lo.L": (50, 0, 0)}),
            easing="EASE_OUT")
    hb.pose(T_HOPF[1], fight._add(UP2, {"drop": 0.4, "chest": (-10, 0, 0)}), easing="EASE_IN")
    hb.pose(T_STAB - 3, fight._add(UP2, {"chest": (-14, 0, 0), "head": (-6, 0, 0)}),
            easing="EASE_IN_OUT")
    sfx.at(T_HOPF[1], "step/stone3", obj=hb.rig, vol=0.6, pitch=0.6)
    # удар вниз: клинок продолжает руки (хват 100°), уходит в шею перед ногами
    STAB = fight._add(anim.POSES["two_hand_down"], {
        **WIDE, "chest": (14, 0, 0), "arm_up.R": (-6, 0, 0), "arm_up.L": (-6, 0, 0),
        "leg_up.R": (-20, 0, 0), "leg_lo.R": (40, 0, 0), "leg_up.L": (-20, 0, 0),
        "leg_lo.L": (40, 0, 0), "drop": 1.0})
    hb.pose(T_STAB, STAB, easing="EASE_IN")
    hb.pose(T_STAB + 3, fight._add(STAB, {"chest": (4, 0, 0), "drop": 0.3}))
    hb.pose(T_TWIST, fight._add(STAB, {"chest": (0, 20, 0), "head": (-10, -10, 0)}),
            easing="EASE_IN_OUT")
    hb.pose(T_PULL - 2, fight._add(STAB, {"chest": (6, -10, 0)}), easing="EASE_IN_OUT")
    hb.pose(T_PULL + 4, fight._add(UP2, {"arm_up.R": (60, 0, 0), "arm_up.L": (60, 0, 0),
                                         "chest": (10, 0, 0)}), easing="EASE_OUT")
    hb.pose(CUT_D + 10, fight._add(BAL, {"arm_up.R": (-30, 0, 20), "head": (10, 0, 0)}),
            easing="EASE_IN_OUT")
    hb.pose(F1, fight._add(BAL, {"arm_up.R": (-30, 0, 20), "head": (16, 0, 0)}))
    pref = []
    for fr, ang in ((T_STAB - 6, 0.0), (T_STAB - 1, 100.0), (T_PULL, 100.0), (T_PULL + 6, 0.0)):
        pref += [float(fr), float(ang)]
    hb.rig["grip_pref_R"] = pref
    hb.face(F0, brows="angry", lids=0.3, mouth=0.0)
    hb.face(T_STAB, brows="angry", lids=0.5, mouth=0.2)
    V.eyes_glow(hb.ch, F0, strength=14.0, start=14.0, dur=1)
    V.eyes_glow(hb.ch, T_STAB, strength=26.0, start=14.0, dur=3)
    V.eyes_glow(hb.ch, T_PULL + 6, strength=16.0, start=26.0, dur=12)
    hb.life(F0, F1, seed=12006, amount=0.05, blinks=False, gaze=False)
    sfx.at(T_STAB, "entity/player/attack/crit", obj=hb.rig, vol=1.0)
    sfx.at(T_STAB, "damage/hit3", obj=hb.rig, vol=1.0, pitch=0.7)
    sfx.at(T_PULL, "entity/player/attack/sweep", obj=hb.rig, vol=0.7, pitch=0.7)

    def hb_yaw(f):
        # с s8_110 лицом к хвосту (180) — разворачивается к голове
        t = min(1.0, max(0.0, (f - T_TURN[0]) / (T_TURN[1] - T_TURN[0])))
        return 180.0 * (1.0 - t * t * (3 - 2 * t))

    NS = S8.NECK_SEAT
    S8.ride_path(hb, d, [
        (F0, S8.BACK_FRONT, "body"), (T_WALK[0], S8.BACK_FRONT, "body"),
        (T_WALK[1], NS, "neck2"), (T_HOPB[0], NS, "neck2"),
        (T_HOPB[1], NS, "neck0", 0.8), (T_HOPF[0], NS, "neck0"),
        (T_HOPF[1], NS, "neck1", 0.7), (F1, NS, "neck1")], yaw=hb_yaw)

    # ================= 1DEX1 на поле =================
    gd = gz(*DEX)
    a = S7.dex(frame=F0, loc=(DEX[0], DEX[1], gd), turn=-30.0)
    S7.axe_in_hand_from_start(a, F0)
    LOOKUP = fight._add(anim.POSES["kneel"], {"chest": (-6, 0, 0), "head": (-40, 0, 0),
                                              "arm_up.R": (-24, 0, -10), "arm_lo.R": (-30, 0, 0)})
    a.pose(F0, LOOKUP)

    def turn_to(pt, frm):
        dv = Vector(pt) - Vector(frm)
        return math.degrees(math.atan2(dv.x, -dv.y))

    tA = turn_to(pos(CUT_D), (DEX[0], DEX[1], gd))
    a.place(F0, (DEX[0], DEX[1], gd), turn=tA)
    a.pose(CUT_D + 4, LOOKUP)
    a.pose(CUT_D + 12, fight._add(anim.POSES["stand"], {"head": (-44, 0, 0), "chest": (-10, 0, 0),
                                                        "arm_up.R": (-20, 0, -14)}),
           easing="EASE_IN_OUT")
    SHOUT = fight._add(anim.POSES["stand"], {"head": (-50, 0, 0), "chest": (-16, 0, 0),
                                             "arm_up.R": (-40, 0, -40), "arm_lo.R": (-30, 0, 0),
                                             "arm_up.L": (-50, 0, 50), "arm_lo.L": (-40, 0, 0),
                                             "leg_up.R": (-10, 0, 0), "leg_up.L": (8, 0, 0)})
    p1 = Vector((DEX[0], DEX[1], gd)) + (pos(170) - Vector((DEX[0], DEX[1], gd))).xy.to_3d() \
        .normalized() * 1.6
    p1.z = gz(p1.x, p1.y)
    a.place(CUT_D + 14, (DEX[0], DEX[1], gd), turn=turn_to(pos(160), (DEX[0], DEX[1], gd)))
    a.place(CUT_D + 24, tuple(p1), turn=turn_to(pos(170), p1))
    sfx.mark(a.rig, CUT_D + 17, "step")
    sfx.mark(a.rig, CUT_D + 22, "step")
    a.pose(CUT_D + 26, SHOUT, easing="EASE_OUT")
    a.pose(F1, fight._add(SHOUT, {"head": (-4, 0, 0)}), easing="EASE_IN_OUT")
    a.face(F0, brows="up", mouth=0.1, lids=0.1)
    a.face(CUT_D + 26, brows="sad", mouth=1.0, lids=0.0)
    a.face(F1, brows="sad", mouth=0.8, lids=0.2)
    a.life(F0, F1, seed=12007, amount=0.1, gaze=False)
    a._loc = tuple(p1)
    print(f"S8_120 1DEX1 шагнул в ({p1.x:.2f}, {p1.y:.2f}), поворот {turn_to(pos(170), p1):.1f}")

    hb.finish(ground=False)
    a.finish()

    # ================= кровь =================
    # рана — на верху шеи под руками (там, где клинок входит), дальше едет с костью
    f_w = T_STAB + 2
    hp = (fight.hand_point(hb, "R", f_w) + fight.hand_point(hb, "L", f_w)) * 0.5
    bone_w = "neck2"
    m_w = M(f_w, (0.0, 0.0, 0.0), bone_w)
    loc_w = m_w.inverted() @ hp
    top = 5.0 * dragon.MPX * d.scale
    print(f"S8_120 руки над верхом шеи {loc_w.z - top:.2f} м, вдоль кости {loc_w.y:.2f} м, "
          f"вбок {loc_w.x:.2f} м")
    loc_w = Vector((loc_w.x * 0.3, loc_w.y, top))

    def wound(f):
        return M(f, (0.0, 0.0, 0.0), bone_w) @ loc_w

    vel = (pos(T_STAB + 1) - pos(T_STAB - 1)) * 12.0
    for k, (f, n, sp) in enumerate(((T_STAB + 1, 40, (2.5, 6.0)), (T_TWIST, 22, (1.5, 4.0)),
                                    (T_PULL, 34, (2.0, 5.5)))):
        blood.spurt(f"DragonBlood{k}", tuple(wound(f)), f, (0.2, 0.3, 1.0), count=n,
                    speed=sp, spread=55.0, size=(0.05, 0.11), life=3.4, seed=12010 + k,
                    palette=PURPLE, stains=True, inherit=tuple(vel))
    blood.drip("DragonDrip", wound, T_STAB + 4, F1, every=(2, 5), seed=12020, palette=PURPLE,
               size=(0.04, 0.07))
    particles.burst("StabFlash", tuple(wound(T_STAB)), T_STAB, kind="portal", count=30,
                    speed=(1.0, 4.0), life=(10, 24), size=(0.12, 0.05), gravity=-1.0,
                    camera=view, seed=12030)

    # ================= камеры =================
    def ride_keys(f0, f1, cam_local, aim_local, lens, step=2):
        out = []
        for f in list(range(f0, f1, step)) + [f1]:
            m = M(f)
            t = (f - f0) / max(1, f1 - f0)
            cl = Vector(cam_local[0]).lerp(Vector(cam_local[1]), t)
            al = Vector(aim_local[0]).lerp(Vector(aim_local[1]), t)
            out.append((f, tuple(m @ cl), tuple(m @ al), lens))
        return out

    look.camera_move(cams["A"], ride_keys(F0, CUT_B - 1, ((5.0, 0.2, 1.8), (4.6, -1.6, 1.7)),
                                          ((0.0, -0.8, 0.9), (0.0, -2.4, 0.4)), 30),
                     shake=0.02, seed=12041, ease="AUTO")
    look.camera_move(cams["B"], ride_keys(CUT_B, CUT_C - 1, ((7.5, -1.0, 2.6), (7.0, -2.0, 2.4)),
                                          ((0.8, -2.6, 0.6), (0.4, -2.6, 0.7)), 28),
                     shake=0.025, seed=12042, ease="AUTO")
    look.camera_move(cams["C"], ride_keys(CUT_C, CUT_D - 1, ((2.6, -4.4, 1.2), (2.9, -4.6, 1.0)),
                                          ((0.0, -2.6, 0.4), (0.0, -2.7, 0.8)), 32),
                     shake=0.03, seed=12043, ease="AUTO")
    S5.jolt(cams["C"], T_STAB, amp=0.12, dur=16, seed=12044)
    # D: за спиной 1DEX1, низко, вверх на дракона
    pd0 = Vector((DEX[0], DEX[1], gd))
    back = (pd0 - pos(CUT_D)).xy.to_3d().normalized()
    # высота камеры — от земли под ней (к северу ступенька в блок), смотрит по
    # биссектрисе «голова — дракон», объектив — чтобы влезли оба
    keysD = []
    for f in (CUT_D, 160, 172, 182, F1):
        cD = pd0 + back * (3.2 + 0.6 * (f - CUT_D) / (F1 - CUT_D)) + \
            Vector((-back.y, back.x, 0.0)) * 0.9
        cD.z = gz(cD.x, cD.y) + 0.8
        hd = pd0 + Vector((0, 0, 1.3 if f > CUT_D + 12 else 1.0))
        u1 = (hd - cD).normalized()
        u2 = (pos(f) - cD).normalized()
        lensD = max(16.0, min(30.0, 10.125 / math.tan((u1.angle(u2) + 0.4) / 2.0)))
        keysD.append((f, tuple(cD), tuple(cD + (u1 + u2).normalized() * 6.0), lensD))
    look.camera_move(cams["D"], keysD, shake=0.015, seed=12045, ease="AUTO")
    _ = w
    return dict(frames=(F0, F1))
