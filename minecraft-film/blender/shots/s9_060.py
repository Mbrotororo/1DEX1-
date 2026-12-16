"""s9_060 · Подброс (7 с = 168 кадров). Фаза 2 «Воздух».

A (1–60): сбоку: Херобрин идёт к 1DEX1, меч опущен. 1DEX1 поднимается с
   колена, кулаки вверх, бьёт — Херобрин уходит корпусом.
B (61–110): снизу, у травы: Херобрин бьёт рукоятью меча снизу в подбородок —
   1DEX1 взлетает в небо. Херобрин шагает в воронку сбоку и пропадает.
C (111–168): с земли вверх: 1DEX1 зависает в верхней точке под ливнем; над
   ним раскрывается воронка, из неё выпадает Херобрин с мечом над головой.
"""

import math

from mathutils import Vector

from mcfilm import anim, character, fight, look, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_common as S9

F0, F1 = 1, 168
CUT_B, CUT_C = 61, 111
T_UPRISE = (14, 34)          # 1DEX1 встаёт с колена
T_PUNCH = 46                 # его удар
T_UPPER = 70                 # удар рукоятью снизу
T_APEX = 104                 # верхняя точка
H_UP = 10.0                  # на сколько м подбросило
T_PORT, T_GONE = 76, 86      # Херобрин уходит в воронку
T_OUT = 124                  # выпадает сверху
WIDE = S9.WIDE


def build():
    env, cams, view = S9.setup(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=96000, thunder=(100,))
    S9.ground_axe("AxeGround")              # топор лежит, где упал (s9_050)
    AX, SD = S9.AXIS, S9.SIDE
    pd, ph = S9.P50_DEX, S9.P50_HB
    t_d = S9.heading(pd, ph)
    t_h = S9.heading(ph, pd)

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=tuple(pd), turn=t_d)
    S7.axe_in_hand_from_start(a, F0)
    S5.key_visible(a.axe_hand, F0, False)            # топор выбит (s9_050)
    a.place(F0, tuple(pd), turn=t_d)
    KNEEL = fight._add(anim.POSES["kneel"], {"chest": (24, 0, 0), "head": (-26, 0, 0),
                                             "arm_up.L": (-40, 0, 20), "arm_lo.L": (-10, 0, 0),
                                             "arm_up.R": (-30, 0, -20), "arm_lo.R": (-60, 0, 0)})
    a.pose(F0, fight._add(KNEEL, {"chest": (18, 0, 0)}))
    a.pose(T_UPRISE[0], fight._add(KNEEL, {"chest": (20, 0, 0), "head": (-20, 0, 0)}),
           easing="EASE_IN_OUT")
    a.pose(T_UPRISE[0] + 8, fight._add(anim.POSES["crouch"], {"chest": (20, 0, 0),
                                                              "head": (-16, 0, 0)}),
           easing="EASE_IN_OUT")
    fight.stance(a, T_UPRISE[1])
    sfx.mark(a.rig, T_UPRISE[0] + 6, "step")
    sfx.mark(a.rig, T_UPRISE[1] - 2, "step")
    f_hit = fight.punch(a, T_PUNCH, "cross")
    # удар рукоятью в подбородок: голова назад — взлетает
    # после своего удара левая на миг опущена к груди — защита открыта, рукоять
    # идёт снизу в открытый подбородок (у лица предплечье стояло на её пути)
    a.pose(T_UPPER - 4, "idle", extra=fight._add(fight.FISTS, {"arm_up.L": (30, 0, 18),
                                                               "arm_lo.L": (40, 0, 0)}),
           easing="EASE_IN_OUT")
    a.pose(T_UPPER, "idle", extra=fight._add(fight.FISTS, {"arm_up.L": (34, 0, 22),
                                                           "arm_lo.L": (44, 0, 0)}))
    LAUNCH = fight._add(anim.POSES["stand"], {
        "head": (-40, 0, 0), "chest": (-24, 0, 0), "arm_up.R": (-30, 0, 50),
        "arm_up.L": (-30, 0, -50), "arm_lo.R": (-20, 0, 0), "arm_lo.L": (-20, 0, 0),
        "leg_up.R": (10, 0, 0), "leg_lo.R": (30, 0, 0), "leg_up.L": (-10, 0, 0),
        "leg_lo.L": (20, 0, 0)})
    a.pose(T_UPPER + 3, LAUNCH, easing="EASE_OUT")
    # в верхней точке — переворачивается назад, раскинув руки (медленно)
    HANG = fight._add(anim.POSES["stand"], {
        "head": (-20, 0, 0), "chest": (-10, 0, 0), "arm_up.R": (-60, 0, 60),
        "arm_up.L": (-60, 0, -60), "arm_lo.R": (-30, 0, 0), "arm_lo.L": (-30, 0, 0),
        "leg_up.R": (-30, 0, 0), "leg_lo.R": (50, 0, 0), "leg_up.L": (-10, 0, 0),
        "leg_lo.L": (30, 0, 0)})
    a.pose(T_APEX - 6, HANG, easing="EASE_IN_OUT")
    a.pose(F1, fight._add(HANG, {"head": (-30, 0, 0)}), easing="EASE_IN_OUT")
    p0 = Vector(pd)
    a.place(T_UPPER, tuple(p0))
    p_top = Vector(S9.SKY)
    for k in range(1, F1 - T_UPPER + 1):
        f = T_UPPER + k
        if f <= T_APEX:
            u = k / (T_APEX - T_UPPER)
            e = 1.0 - (1.0 - u) ** 2.2
        else:
            # зависает: чуть выше и снова вниз (замедленно, как в аниме)
            e = 1.0 + 0.025 * math.sin(math.pi * (f - T_APEX) / (F1 - T_APEX))
        p = p0.lerp(p_top, min(e, 1.04))
        p.z = p0.z + H_UP * e
        a.place(f, tuple(p), interp="LINEAR")
    a.free(T_UPPER, F1)
    a.tilt(T_UPPER, 0.0, 0.0)
    a.tilt(T_APEX, -55.0, 0.0)
    a.tilt(F1, -80.0, 0.0)
    a.face(T_UPRISE[1], brows="angry", mouth=0.2, lids=0.2)
    a.face(T_UPPER + 1, brows="sad", mouth=0.6, lids=0.9)
    a.face(T_APEX, brows="angry", mouth=0.1, lids=0.4)
    a.life(F0, F1, seed=96010, amount=0.1, gaze=False)
    character.damage("1DEX1", [(F0, 1)], seed=95012)    # грязь после s9_050
    sfx.at(T_UPPER, "entity/player/attack/strong", obj=a.rig, vol=1.0)
    sfx.at(T_UPPER, "damage/hit3", obj=a.rig, vol=0.9)
    sfx.at(T_UPPER + 2, "entity/player/attack/crit", obj=a.rig, vol=0.6)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(ph), turn=t_h)
    hb.place(F0, tuple(ph), turn=t_h)
    HB_LOW = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-14, 0, -24),
                                              "arm_lo.R": (-20, 0, 0), "chest": (6, 0, 0),
                                              "head": (-4, 0, 0)})
    hb.pose(F0, HB_LOW)
    p_near = S9.ground(pd + AX * 1.05)
    f_w = hb.walk(4, [tuple(ph), tuple(p_near)], speed=2.2, hold_item=True)
    hb.pose(f_w + 2, HB_LOW, easing="EASE_IN_OUT")
    # уходит корпусом от кулака
    hb.pose(f_hit - 3, fight._add(HB_LOW, {"chest": (4, -26, 14), "head": (0, -10, 10)}),
            easing="EASE_OUT")
    hb.pose(f_hit + 6, fight._add(HB_LOW, {"chest": (6, -10, 6)}), easing="EASE_IN_OUT")
    # рукоять снизу: меч низко у бедра — и вверх, навершием в подбородок
    UP0 = fight._add(HB_LOW, {"arm_up.R": (24, 0, -10), "arm_lo.R": (-50, 0, 0),
                              "chest": (20, 10, 0), "drop": 0.8})
    # клинок назад вдоль предплечья, вперёд — навершие: снизу в подбородок,
    # рука до уровня плеча (не над головой — иначе клинок через свою голову)
    UP1 = fight._add(HB_LOW, {"arm_up.R": (-104, 0, 4), "arm_lo.R": (-34, 0, 0),
                              "chest": (-10, -14, 0), "head": (-6, 0, 0),
                              "leg_up.L": (-20, 0, 0), "drop": -0.2})
    hb.pose(T_UPPER - 5, UP0, easing="EASE_IN_OUT")
    hb.pose(T_UPPER + 1, UP1, easing="EASE_IN")
    hb.pose(T_UPPER + 8, fight._add(UP1, {"head": (-30, 0, 0)}), easing="EASE_OUT")
    hb.rig["grip_pref_R"] = [float(F0), 0.0, float(T_UPPER - 14), 0.0, float(T_UPPER - 7), -130.0,
                             float(T_UPPER + 8), -130.0, float(T_UPPER + 18), 0.0]
    # в удар — полшага вплотную (навершие достаёт до подбородка)
    p_in = S9.ground(Vector(hb._loc) - AX * 0.2)
    hb.place(T_UPPER - 5, tuple(hb._loc))
    hb.place(T_UPPER + 1, tuple(p_in))
    hb._loc = tuple(p_in)
    # шаг вбок — в воронку
    p_hb = Vector(hb._loc)
    p_side = S9.ground(p_hb - SD * 1.4)
    port1 = p_side - SD * 0.5 + Vector((0, 0, 1.1))
    hb.place(T_PORT, tuple(p_hb), turn=t_h)
    hb.place(T_GONE, tuple(p_side), turn=S9.near(S9.heading(p_hb, p_side), t_h))
    sfx.mark(hb.rig, T_PORT + 4, "step")
    S5.hide_from(hb, T_GONE)
    S5.portal("SideVortex", tuple(port1), S9.heading(port1, p_hb), T_PORT - 8,
              f_close=T_GONE + 1, radius=1.25, depth=1.5, spin=0.45, seed=96011)
    particles.burst("HbIn", tuple(port1), T_GONE, kind="portal", count=18, speed=(1.0, 3.0),
                    life=(12, 22), size=(0.1, 0.04), gravity=0.0, camera=view, seed=96012)
    # сверху: воронка над 1DEX1, Херобрин выпадает с мечом над головой
    port2 = p_top + Vector((0, 0, 3.2))
    S5.portal("SkyVortex", tuple(port2), 0.0, T_OUT - 12, radius=1.3, depth=1.6, spin=0.5,
              seed=96013, pitch=90.0)
    OVER = {"arm_up.R": (-168, 0, 14), "arm_lo.R": (-18, 0, 0), "arm_up.L": (-160, 0, -14),
            "arm_lo.L": (-24, 0, 0), "chest": (-10, 0, 0), "head": (14, 0, 0),
            "leg_up.R": (-30, 0, 0), "leg_lo.R": (50, 0, 0), "leg_up.L": (-8, 0, 0),
            "leg_lo.L": (20, 0, 0)}
    S5.show_from(hb, T_OUT)
    hb.pose(T_OUT - 1, fight._add(anim.POSES["stand"], OVER))
    q_out = port2 - Vector((0, 0, 1.6))
    hb.place(T_OUT - 1, tuple(q_out), turn=t_h)
    for k in range(F1 - T_OUT + 1):
        u = k / (F1 - T_OUT)
        hb.place(T_OUT + k, tuple(q_out - Vector((0, 0, 1.0 * u * u)) + AX * 0.2 * u),
                 interp="LINEAR")
    hb.free(T_OUT - 1, F1)
    hb.pose(F1, fight._add(anim.POSES["stand"], fight._add(OVER, {"chest": (-16, 0, 0)})),
            easing="EASE_IN_OUT")
    hb.face(F0, brows="angry", lids=0.3, mouth=0.0)
    hb.face(T_UPPER, brows="angry", lids=0.5, mouth=0.2)
    V.eyes_glow(hb.ch, F0, strength=26.0, start=26.0, dur=1)
    V.eyes_glow(hb.ch, T_OUT, strength=40.0, start=26.0, dur=4)
    hb.life(F0, T_GONE, seed=96014, amount=0.05, blinks=False, gaze=False)
    sfx.at(T_OUT, "portal/trigger", pos=tuple(port2), vol=0.5, pitch=1.4)
    sfx.at(T_GONE, "portal/travel", pos=tuple(port1), vol=0.35, pitch=1.6, dur=1.2)

    hb.finish()
    a.finish()
    S9.splash("Uprise", pd, T_UPRISE[1], count=10, seed=96020, view=view)
    # брызги при взлёте — мелкие и немного: камера B у травы в 2,6 м, крупные
    # клубы (их ещё красит свет воронки) закрывали ей сам удар
    S9.splash("Launch", pd, T_UPPER + 1, count=10, size=(0.06, 0.14), seed=96021, view=view)
    particles.dust("LaunchRing", (pd.x, pd.y, pd.z + 0.05), T_UPPER + 1, count=8, radius=0.4,
                   speed=(1.0, 2.0), up=(0.1, 0.4), life=(12, 22), size=(0.08, 0.16),
                   color=(0.55, 0.6, 0.62), camera=view, seed=96022)

    # ================= камеры (с +SIDE) =================
    mA = S9.ground(Vector(pd).lerp(ph, 0.4))
    look.camera_move(cams["A"], [
        (F0, tuple(S9.pt(mA, side=5.5, up=1.3)), tuple(mA + Vector((0, 0, 1.0))), 28),
        (CUT_B - 1, tuple(S9.pt(pd, along=1.2, side=3.6, up=1.2)),
         tuple(S9.pt(pd, along=0.5, up=1.2)), 30),
    ], shake=0.015, seed=96040, ease="AUTO")
    # B: снизу у травы, сбоку — удар и взлёт, камера задирается вслед
    cB = S9.pt(pd, along=0.6, side=2.6, up=0.35)
    look.camera_move(cams["B"], [
        (CUT_B, tuple(cB), tuple(S9.pt(pd, along=0.5, up=1.3)), 24),
        (T_UPPER + 2, tuple(cB), tuple(S9.pt(pd, along=0.4, up=1.6)), 24),
        (T_UPPER + 14, tuple(cB + Vector((0, 0, 0.1))), tuple(p0 + Vector((0, 0, 6.0))), 22),
        (CUT_C - 1, tuple(cB + Vector((0, 0, 0.15))), tuple(p_top + Vector((0, 0, 0.5))), 22),
    ], shake=0.02, seed=96041, ease="AUTO")
    S5.jolt(cams["B"], T_UPPER, amp=0.1, dur=10, seed=96042)
    # C: с земли почти вертикально вверх: 1DEX1 и воронка над ним
    cC = S9.pt(pd, along=2.5, side=3.0, up=0.6)
    look.camera_move(cams["C"], [
        (CUT_C, tuple(cC), tuple(p_top + Vector((0, 0, 1.0))), 28),
        (F1, tuple(cC + Vector((0, 0, 0.2))), tuple(p_top + Vector((0, 0, 1.6))), 30),
    ], shake=0.01, seed=96043, ease="AUTO")
    _ = env, math
    return dict(frames=(F0, F1))
