"""s9_100 · За горло (7 с = 168 кадров). Фаза 3 «Дно».

A (1–49): сбоку от кратера: Херобрин на краю протягивает ладонь — перед ним
   встаёт воронка, а под 1DEX1 на дне раскрывается вторая. Он поднимает
   голову, видит свет — и проваливается сквозь дно.
B (50–103): вплотную: 1DEX1 вылетает из воронки прямо в руку Херобрина —
   тот держит его за горло на весу. 1DEX1 цепляется за запястье, ноги
   болтаются. Удар рукоятью в лицо в упор: кровь, скин — 3-й уровень.
C (104–168): широко: Херобрин швыряет его через кратер. 1DEX1 летит,
   падает на спину в мокрую траву, проезжает и замирает.
"""

import math

from mathutils import Vector

from mcfilm import anim, blood, character, fight, look, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_common as S9

F0, F1 = 1, 168
CUT_B, CUT_C = 50, 104
T_PALM = 10                  # ладонь вперёд
T_P1, T_P2 = 14, 16          # воронки: перед Херобрином / на дне под 1DEX1
T_SINK = (34, 42)            # проваливается
T_OUT = 54                   # вылетает из воронки — в руку
T_PUNCH = 84                 # удар рукоятью в лицо
T_THROW = 112                # бросок
N_FLY = 24                   # кадров полёта
WIDE = S9.WIDE


def build():
    env, cams, view = S9.setup(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=100000, crater=True,
                               thunder=(30,))
    S9.ground_axe("AxeGround")              # топор лежит, где упал (s9_050)
    cr = Vector(S9.CRATER)
    rim = Vector(S9.RIM)
    fwd = (cr - rim).xy.to_3d().normalized()          # Херобрин смотрит в кратер
    left = Vector((-fwd.y, fwd.x, 0.0))               # его левая рука
    floor_c = Vector((cr.x, cr.y, cr.z - 2.0))
    t_h = S9.heading(rim, cr)
    to_hb = -fwd

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=tuple(cr + to_hb * 0.9), turn=S9.heading(cr, rim))
    S7.axe_in_hand_from_start(a, F0)
    S5.key_visible(a.axe_hand, F0, False)
    a.free(F0, F1)
    # лежит на дне, как в конце s9_090
    SPLAT = fight._add(anim.POSES["stand"], {
        "head": (-10, 0, 0), "arm_up.R": (-20, 0, 70), "arm_lo.R": (-10, 0, 0),
        "arm_up.L": (-24, 0, -64), "arm_lo.L": (-16, 0, 0),
        "leg_up.R": (-14, 0, -14), "leg_lo.R": (10, 0, 0),
        "leg_up.L": (-6, 0, 18), "leg_lo.L": (6, 0, 0)})
    LIE = fight._add(SPLAT, {"head": (4, -20, 0), "arm_up.R": (10, 0, -48),
                             "arm_up.L": (8, 0, 10), "leg_up.R": (-20, 0, 0),
                             "leg_lo.R": (30, 0, 0)})
    LIE_HEAD = fight._add(LIE, {"head": (14, -10, 0), "arm_up.L": (-46, 0, 30),
                                "arm_lo.L": (-96, 0, 0)})
    a.pose(F0, LIE_HEAD)
    # свет под ним: поднимает голову, руками — в землю
    a.pose(T_P2 + 8, fight._add(LIE, {"head": (36, 10, 0), "chest": (12, 0, 0),
                                      "arm_up.R": (20, 0, -40), "arm_up.L": (20, 0, 40)}),
           easing="EASE_IN_OUT")
    a.pose(T_SINK[0], fight._add(LIE, {"head": (30, -6, 0), "chest": (16, 0, 0),
                                       "arm_up.R": (-40, 0, 60), "arm_up.L": (-50, 0, -60)}),
           easing="EASE_IN_OUT")
    z_floor = floor_c.z + 0.14
    p_bed = Vector((cr.x, cr.y, z_floor)) + to_hb * 0.9
    t_bed = S9.heading(cr, rim)
    a.place(F0, tuple(p_bed), turn=t_bed + 4.0)
    a.tilt(F0, -90.0, 0.0)
    a.place(T_SINK[0], tuple(p_bed), turn=t_bed + 4.0)
    a.place(T_SINK[1], tuple(p_bed - Vector((0, 0, 1.2))), turn=t_bed + 4.0, interp="LINEAR")
    S5.hide_from(a, T_SINK[1])
    # из воронки — в руку: стоит лицом к Херобрину, ноги над краем кратера
    p_hold = S9.throat_hold()
    S5.show_from(a, T_OUT)
    t_d = S9.heading(p_hold, rim)
    a.place(T_OUT - 1, tuple(p_hold + fwd * 0.5 + Vector((0, 0, 0.1))), turn=t_d)
    a.tilt(T_OUT - 1, 0.0, 0.0)
    a.place(T_OUT + 3, tuple(p_hold), turn=t_d)
    # болтается: чуть покачивается вперёд-назад
    for f in range(T_OUT + 6, T_THROW, 6):
        s = math.sin(0.4 * (f - T_OUT))
        a.place(f, tuple(p_hold + fwd * 0.03 * s + Vector((0, 0, 0.015 * s))), turn=t_d + 3 * s)
    HANG = fight._add(anim.POSES["stand"], {
        "head": (-24, 0, 0), "chest": (-4, 0, 0),
        "arm_up.R": (-110, 0, -24), "arm_lo.R": (-70, 0, 0),
        "arm_up.L": (-110, 0, 24), "arm_lo.L": (-70, 0, 0),
        "leg_up.R": (-10, 0, 0), "leg_lo.R": (24, 0, 0), "leg_up.L": (8, 0, 0),
        "leg_lo.L": (14, 0, 0)})
    KICK1 = fight._add(HANG, {"leg_up.R": (-26, 0, 0), "leg_lo.R": (40, 0, 0),
                              "leg_up.L": (16, 0, 0), "leg_lo.L": (6, 0, 0)})
    KICK2 = fight._add(HANG, {"leg_up.R": (14, 0, 0), "leg_lo.R": (10, 0, 0),
                              "leg_up.L": (-24, 0, 0), "leg_lo.L": (36, 0, 0)})
    a.pose(T_OUT, fight._add(HANG, {"head": (-10, 0, 0), "arm_up.R": (60, 0, 0),
                                    "arm_up.L": (60, 0, 0)}))
    a.pose(T_OUT + 4, HANG, easing="EASE_OUT")
    for k, f in enumerate(range(T_OUT + 9, T_PUNCH - 2, 7)):
        a.pose(f, KICK1 if k % 2 == 0 else KICK2, easing="EASE_IN_OUT")
    # удар в лицо: голова назад, руки слабеют
    a.pose(T_PUNCH, KICK2)
    a.pose(T_PUNCH + 2, fight._add(HANG, fight._add(fight.REACT["head"],
                                                    {"head": (-26, 22, 0)})), easing="EASE_OUT")
    LIMP = fight._add(HANG, {"head": (18, 12, 0), "arm_up.R": (70, 0, 10),
                             "arm_up.L": (60, 0, -10), "arm_lo.R": (40, 0, 0),
                             "arm_lo.L": (40, 0, 0), "leg_up.R": (6, 0, 0)})
    a.pose(T_PUNCH + 12, LIMP, easing="EASE_IN_OUT")
    a.pose(T_THROW - 6, fight._add(LIMP, {"head": (6, 6, 0)}), easing="EASE_IN_OUT")
    # бросок: летит спиной вперёд, кувырок назад и плашмя на спину
    p_rel = Vector(p_hold)
    land, rest, tdir = S9.lie_spot(p_rel)
    t_fly = S9.heading(rest, p_rel)          # лицом к Херобрину
    z_land = land.z + 0.14
    vz = (z_land - p_rel.z + 0.5 * S9.G_F * N_FLY * N_FLY) / N_FLY
    a.place(T_THROW, tuple(p_rel), turn=t_d)
    for k in range(1, N_FLY + 1):
        u = k / N_FLY
        p = p_rel.lerp(Vector((land.x, land.y, 0.0)), u)
        p.z = p_rel.z + vz * k - 0.5 * S9.G_F * k * k
        a.place(T_THROW + k, tuple(p), turn=t_d + (S9.near(t_fly, t_d) - t_d) * min(1.0, u * 2),
                interp="LINEAR")
    t_land = T_THROW + N_FLY
    a.tilt(T_THROW, 0.0, 0.0)
    a.tilt(T_THROW + 8, -70.0, 0.0)
    a.tilt(t_land - 2, -96.0, 0.0)
    a.tilt(t_land + 3, -90.0, 0.0)
    rest_p = Vector((rest.x, rest.y, rest.z + 0.14))
    a.place(t_land + 3, tuple(Vector((land.x, land.y, z_land)).lerp(rest_p, 0.55) +
                              Vector((0, 0, 0.12))), turn=t_fly)
    a.place(t_land + 12, tuple(rest_p), turn=t_fly)
    FLY = fight._add(anim.POSES["stand"], {
        "head": (20, 0, 0), "chest": (16, 0, 0), "arm_up.R": (-120, 0, 30),
        "arm_lo.R": (-30, 0, 0), "arm_up.L": (-110, 0, -30), "arm_lo.L": (-30, 0, 0),
        "leg_up.R": (-60, 0, 0), "leg_lo.R": (50, 0, 0), "leg_up.L": (-40, 0, 0),
        "leg_lo.L": (40, 0, 0)})
    a.pose(T_THROW + 4, FLY, easing="EASE_OUT")
    a.pose(t_land, fight._add(FLY, {"arm_up.R": (60, 0, 20), "arm_up.L": (60, 0, -20)}),
           easing="EASE_IN_OUT")
    a.pose(t_land + 2, SPLAT, easing="EASE_OUT")
    a.pose(t_land + 16, LIE, easing="EASE_IN_OUT")
    a.pose(F1, fight._add(LIE, {"head": (6, 18, 0)}), easing="EASE_IN_OUT")
    a.face(F0, brows="sad", mouth=0.2, lids=0.55)
    a.face(T_P2 + 8, brows="up", mouth=0.5, lids=0.0)
    a.face(T_OUT + 2, brows="sad", mouth=0.9, lids=0.3)
    a.face(T_PUNCH + 1, brows="sad", mouth=0.6, lids=1.0)
    a.face(T_PUNCH + 14, brows="sad", mouth=0.3, lids=0.75)
    a.face(t_land + 1, brows="sad", mouth=0.8, lids=1.0)
    a.face(F1, brows="sad", mouth=0.2, lids=0.7)
    a.life(F0, F1, seed=100010, amount=0.15, gaze=False)
    character.damage("1DEX1", [(F0, 2), (T_PUNCH + 1, 3)], seed=95012)
    sfx.at(T_OUT + 3, "damage/hit2", obj=a.rig, vol=0.8, pitch=0.9)
    sfx.at(t_land, "damage/fallbig", obj=a.rig, vol=1.0)
    sfx.at(t_land + 3, "dig/wet_grass", obj=a.rig, vol=1.0, pitch=0.8)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(rim), turn=t_h)
    hb.place(F0, tuple(rim), turn=t_h)
    HB_LOW = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-14, 0, -24),
                                              "arm_lo.R": (-20, 0, 0), "chest": (6, 0, 0),
                                              "head": (-4, 0, 0)})
    hb.pose(F0, fight._add(HB_LOW, {"head": (40, 4, 0), "chest": (16, 0, 0)}))
    PALM = fight._add(HB_LOW, {"arm_up.L": (-96, 0, -4), "arm_lo.L": (-4, 0, 0),
                               "head": (24, 0, 0), "chest": (8, 0, 0)})
    hb.pose(T_PALM, PALM, easing="EASE_OUT")
    hb.pose(T_SINK[1], fight._add(PALM, {"head": (6, 0, 0)}), easing="EASE_IN_OUT")
    # держит за горло, приподнимая
    GRIP = fight._add(HB_LOW, {"arm_up.L": (-104, 0, -4), "arm_lo.L": (-6, 0, 0),
                               "head": (-6, 0, 0), "chest": (-4, 0, 0)})
    hb.pose(T_OUT + 3, GRIP, easing="EASE_OUT")
    hb.pose(T_PUNCH - 12, GRIP, easing="EASE_IN_OUT")
    # удар рукоятью: правая назад — и в лицо (клинок назад, навершием вперёд)
    COCK = fight._add(GRIP, {"arm_up.R": (-60, 0, -40), "arm_lo.R": (-110, 0, 0),
                             "chest": (0, 24, 0), "head": (0, -10, 0)})
    STRIKE = fight._add(GRIP, {"arm_up.R": (-112, 0, 14), "arm_lo.R": (-14, 0, 0),
                               "chest": (8, -20, 0), "head": (6, 8, 0)})
    hb.pose(T_PUNCH - 6, COCK, easing="EASE_IN_OUT")
    hb.pose(T_PUNCH, STRIKE, easing="EASE_IN")
    hb.pose(T_PUNCH + 10, fight._add(GRIP, {"chest": (4, -6, 0)}), easing="EASE_IN_OUT")
    hb.rig["grip_pref_R"] = [float(F0), 0.0, float(T_PUNCH - 8), -150.0, float(T_PUNCH + 14),
                             -150.0, float(T_PUNCH + 22), 0.0]
    # бросок: рука назад-вниз, корпус разворот — и вверх-вперёд
    HEAVE0 = fight._add(HB_LOW, {"arm_up.L": (-40, 0, -30), "arm_lo.L": (-20, 0, 0),
                                 "chest": (10, 30, 0), "head": (6, -10, 0), "drop": 0.5})
    HEAVE1 = fight._add(HB_LOW, {"arm_up.L": (-150, 0, 20), "arm_lo.L": (-6, 0, 0),
                                 "chest": (-12, -30, 0), "head": (-14, 10, 0)})
    hb.pose(T_THROW - 7, HEAVE0, easing="EASE_IN_OUT")
    hb.pose(T_THROW, HEAVE1, easing="EASE_IN")
    hb.pose(T_THROW + 14, fight._add(HB_LOW, {"head": (-4, 0, 0)}), easing="EASE_IN_OUT")
    hb.pose(F1, fight._add(HB_LOW, {"head": (2, 6, 0)}), easing="EASE_IN_OUT")
    hb.face(F0, brows="angry", lids=0.35, mouth=0.0)
    hb.face(T_OUT + 4, brows="angry", lids=0.15, mouth=0.0)
    V.eyes_glow(hb.ch, F0, strength=40.0, start=40.0, dur=1)
    V.eyes_glow(hb.ch, T_PALM, strength=56.0, start=40.0, dur=4)
    hb.life(F0, F1, seed=100012, amount=0.05, blinks=False, gaze=False)
    sfx.at(T_PUNCH, "entity/player/attack/strong", obj=hb.rig, vol=1.0)
    sfx.at(T_PUNCH, "damage/hit3", obj=a.rig, vol=1.0)
    sfx.at(T_PUNCH + 1, "entity/player/attack/crit", obj=a.rig, vol=0.7)
    sfx.at(T_THROW - 2, "entity/player/attack/sweep", obj=hb.rig, vol=0.6, pitch=0.6)

    hb.finish()
    a.finish(ground=False)

    # кисть Херобрина — на горле (после finish)
    def throat(f):
        sc_ = __import__("bpy").context.scene
        sc_.frame_set(f)
        rig = a.rig
        nb = rig.pose.bones["head"]
        p_neck = rig.matrix_world @ nb.head
        return p_neck + Vector((0, 0, 0.04)) + to_hb * 0.12
    frames = list(range(T_OUT + 2, T_THROW + 1))
    miss = fight.reach(hb, "L", frames, throat)
    print(f"S9_100 кисть Херобрина у горла: промах {miss:.3f} м")
    # руки 1DEX1 — на его запястье
    def wrist(f, k):
        sc_ = __import__("bpy").context.scene
        sc_.frame_set(f)
        rig = hb.rig
        p_lo = rig.matrix_world @ rig.pose.bones["arm_lo.L"].head
        p_hd = rig.matrix_world @ rig.pose.bones["hand.L"].head
        return p_lo.lerp(p_hd, 0.55 + 0.25 * k) + Vector((0, 0, -0.05))
    m1 = fight.reach(a, "R", list(range(T_OUT + 6, T_PUNCH + 1)), lambda f: wrist(f, 0))
    m2 = fight.reach(a, "L", list(range(T_OUT + 8, T_PUNCH + 1)), lambda f: wrist(f, 1))
    print(f"S9_100 руки 1DEX1 на запястье: промах {m1:.3f} / {m2:.3f} м")

    # ================= воронки =================
    p1 = rim + fwd * 1.3 + Vector((0, 0, 1.15))
    S5.portal("HandVortex", tuple(p1), S9.heading(p1, rim), T_P1, f_close=T_OUT + 8,
              radius=0.95, depth=1.0, spin=0.5, seed=100013, light=700.0)
    p2 = Vector((cr.x, cr.y, floor_c.z + 0.03))
    S5.portal("FloorVortex", tuple(p2), 0.0, T_P2, f_close=T_SINK[1] + 1, radius=1.25,
              depth=0.0, spin=0.6, seed=100014, pitch=-90.0, light=900.0)
    particles.burst("DexThrough", tuple(p1 - fwd * 0.1), T_OUT, kind="portal", count=20,
                    speed=(1.0, 3.0), life=(12, 22), size=(0.1, 0.04), gravity=0.0,
                    camera=view, seed=100015, radius=0.5)
    sfx.at(T_OUT, "portal/travel", pos=tuple(p1), vol=0.4, pitch=1.4, dur=1.0)
    # кровь из носа и губ — от удара
    face_p = Vector(S9.root(a, T_PUNCH + 1)) + Vector((0, 0, 1.68)) + to_hb * 0.16
    blood.spurt("PunchBlood", tuple(face_p), T_PUNCH + 1,
                direction=tuple(fwd * 0.7 + Vector((0, 0, 0.5))), count=16, speed=(1.5, 3.5),
                spread=34.0, seed=100016)
    blood.hurt(a, T_PUNCH + 1)
    # приземление: брызги, пыль, борозда
    S9.splash("LandSplash", land, t_land + 1, count=30, size=(0.14, 0.32), seed=100017,
              view=view)
    particles.dust("LandDust", (land.x, land.y, land.z + 0.05), t_land + 1, count=16,
                   radius=0.5, speed=(1.5, 3.5), up=(0.1, 0.5), life=(24, 40),
                   size=(0.25, 0.45), color=(0.5, 0.55, 0.58), camera=view, seed=100018)
    S9.splash("SlideSplash", rest, t_land + 9, count=14, seed=100019, view=view)
    print(f"S9_100 1DEX1 лёг в {tuple(round(v, 2) for v in rest)} (летел {N_FLY} кадров), "
          f"топор в {tuple(round(v, 2) for v in S9.AXE_REST)}")

    # ================= камеры =================
    # A: сбоку от кратера, низко на краю: Херобрин и дно в одном кадре
    cA = S9.ground(cr + left * 5.2 + to_hb * 1.2) + Vector((0, 0, 1.3))
    look.camera_move(cams["A"], [
        (F0, tuple(cA), tuple(cr.lerp(rim, 0.45) + Vector((0, 0, -0.2))), 24),
        (CUT_B - 1, tuple(cA + (cr - cA).normalized() * 0.5), tuple(cr.lerp(rim, 0.4)), 24),
    ], shake=0.012, seed=100040, ease="AUTO")
    # B: вплотную, сбоку-сзади от 1DEX1 — его затылок, рука на горле, лицо Херобрина
    mid = rim.lerp(p_hold, 0.5)
    cB = mid - left * 1.9 + fwd * 0.9 + Vector((0, 0, 1.55 - (mid.z - rim.z)))
    look.camera_move(cams["B"], [
        (CUT_B, tuple(cB), tuple(mid + Vector((0, 0, 1.6))), 30),
        (CUT_C - 1, tuple(cB + (mid - cB).normalized() * 0.3), tuple(mid + Vector((0, 0, 1.65))),
         32),
    ], shake=0.015, seed=100041, ease="AUTO")
    S5.jolt(cams["B"], T_PUNCH, amp=0.08, dur=10, seed=100042)
    # C: широко с той стороны, куда он летит: дуга над кратером и падение
    cC = S9.ground(rest + tdir * 4.0 - Vector((-tdir.y, tdir.x, 0.0)) * 4.5) + Vector((0, 0, 1.3))
    look.camera_move(cams["C"], [
        (CUT_C, tuple(cC), tuple(rim.lerp(rest, 0.45) + Vector((0, 0, 1.4))), 22),
        (t_land, tuple(cC), tuple(rim.lerp(rest, 0.75) + Vector((0, 0, 0.6))), 24),
        (F1, tuple(cC + (rest - cC).normalized() * 0.6), tuple(rest.lerp(rim, 0.2) +
                                                               Vector((0, 0, 0.5))), 26),
    ], shake=0.012, seed=100043, ease="AUTO")
    S5.jolt(cams["C"], t_land, amp=0.06, dur=10, seed=100044)
    _ = env
    return dict(frames=(F0, F1))
