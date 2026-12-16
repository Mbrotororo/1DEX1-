"""s9_080 · Вбит в портал (7 с = 168 кадров). Фаза 2 «Воздух», конец.

A (1–39): в воздухе, сбоку: Херобрин опускает раскрытую ладонь к земле — глаза
   вспыхивают. Рывок вплотную, удар ногой сверху в скрещённые руки — 1DEX1
   камнем уходит вниз из кадра.
B (40–103): сверху, глазами Херобрина: 1DEX1 падает на спине прямо в
   фиолетовую воронку, лежащую на траве. Она глотает его и с хлопком
   схлопывается: кольцо брызг и пыли. Сверху медленно опускается Херобрин.
C (104–168): снизу, с того места, где был портал: Херобрин стоит над пустой
   травой, смотрит вниз… и медленно поднимает глаза к небу. Гром.
"""

import math

from mathutils import Vector

from mcfilm import anim, character, fight, hitbox, look, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_186 as P186
from shots import s9_common as S9

F0, F1 = 1, 168
CUT_B, CUT_C = 40, 104
T_HAND = 8                   # ладонь к земле
T_GP = 12                    # воронка в земле раскрывается
T_DASH = (14, 24)            # рывок к 1DEX1
T_KICK = 28                  # удар ногой сверху
T_LAND = 96                  # Херобрин коснулся травы
T_UP = 138                   # поднимает глаза к небу
WIDE = S9.WIDE


def build():
    env, cams, view = S9.setup(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=98000, thunder=(150,))
    S9.ground_axe("AxeGround")              # топор лежит, где упал (s9_050)
    AX, SD = S9.AXIS, S9.SIDE
    sky = Vector(S9.SKY)
    # откуда продолжаем s9_070: 1DEX1 отброшен назад, Херобрин чуть дальше и выше
    pd0 = sky - AX * 1.7
    ph0 = sky + AX * 3.3 + Vector((0, 0, 0.7))
    t_d = S9.heading(pd0, ph0)
    t_h = S9.heading(ph0, pd0)
    # воронка в траве: под тем местом, куда он упадёт спиной (голова — к −AX)
    root_end_h = pd0 - AX * 0.4
    gp = Vector(S9.GPORT)                  # = земля под root_end_h − AX·0,9, +0,32
    hb_land = Vector(S9.HB80)

    def drift(base, f, seed, amp=0.2):
        return base + Vector((amp * math.sin(0.07 * f + seed), amp * math.cos(0.05 * f + 2 * seed),
                              0.6 * amp * math.sin(0.09 * f + 3 * seed)))

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=tuple(pd0), turn=t_d)
    S7.axe_in_hand_from_start(a, F0)
    S5.key_visible(a.axe_hand, F0, False)
    AIR = fight._add(fight.FISTS, {"leg_up.R": (-34, 0, 0), "leg_lo.R": (56, 0, 0),
                                   "leg_up.L": (-12, 0, 0), "leg_lo.L": (30, 0, 0), "drop": 0.0})
    a.pose(F0, "idle", extra=AIR)
    for f in range(F0, T_KICK + 1, 4):
        a.place(f, tuple(drift(pd0, f, 1.0, amp=0.12 * (1 - f / T_KICK))), turn=t_d)
    a.place(T_KICK, tuple(pd0), turn=t_d)
    # видит рывок — руки крест-накрест над головой
    a.pose(T_DASH[0] + 2, "idle", extra=fight._add(AIR, {"head": (-16, 0, 0)}), easing="EASE_IN_OUT")
    fight.block(a, T_KICK - 3, dur=4, base=AIR)
    # падение: на спине, руки и ноги тянутся вверх; «киношная» гравитация + толчок
    FALL = fight._add(anim.POSES["stand"], {
        "head": (24, 0, 0), "chest": (14, 0, 0),
        "arm_up.R": (-120, 0, 34), "arm_lo.R": (-30, 0, 0),
        "arm_up.L": (-104, 0, -40), "arm_lo.L": (-40, 0, 0),
        "leg_up.R": (-56, 0, 0), "leg_lo.R": (40, 0, 0),
        "leg_up.L": (-24, 0, 0), "leg_lo.L": (30, 0, 0)})
    a.pose(T_KICK + 4, FALL, easing="EASE_OUT")
    a.pose(T_KICK + 16, fight._add(FALL, {"arm_up.R": (-20, 0, 10), "arm_up.L": (-26, 0, -6),
                                          "head": (10, 0, 0)}), easing="EASE_IN_OUT")
    v0 = 0.12
    t_in = None
    n = 0
    while True:
        n += 1
        drop = v0 * n + 0.5 * S9.G_F * n * n
        z = pd0.z - drop
        if z <= gp.z + 0.14:
            t_in = T_KICK + n
            break
    N = t_in - T_KICK
    for k in range(0, N + 1):
        u = k / N
        p = pd0.lerp(root_end_h, u * u)
        p.z = max(gp.z + 0.14, pd0.z - (v0 * k + 0.5 * S9.G_F * k * k))
        a.place(T_KICK + k, tuple(p), turn=t_d, interp="LINEAR")
    a.tilt(T_KICK, 0.0, 0.0)
    a.tilt(T_KICK + 9, -84.0, 0.0)
    a.tilt(t_in, -90.0, 0.0)
    a.free(F0, F1)
    S5.hide_from(a, t_in)
    a.face(F0, brows="angry", mouth=0.2, lids=0.3)
    a.face(T_KICK + 1, brows="sad", mouth=0.7, lids=0.8)
    a.face(T_KICK + 10, brows="up", mouth=0.4, lids=0.0)
    a.life(F0, t_in, seed=98010, amount=0.1, gaze=False)
    character.damage("1DEX1", [(F0, 1), (T_KICK + 1, 2)], seed=95012)
    sfx.at(T_KICK, "entity/player/attack/strong", obj=a.rig, vol=1.0)
    sfx.at(T_KICK, "entity/player/attack/knockback", obj=a.rig, vol=0.9)
    sfx.at(T_KICK + 1, "damage/hit2", obj=a.rig, vol=0.9)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(ph0), turn=t_h)
    HB_AIR = fight._add(anim.POSES["stand"], {
        "arm_up.R": (-52, 0, -12), "arm_lo.R": (-56, 0, 0), "arm_up.L": (-24, 0, 20),
        "arm_lo.L": (-40, 0, 0), "chest": (10, 8, 0), "head": (-8, -6, 0),
        "leg_up.R": (-30, 0, 0), "leg_lo.R": (50, 0, 0), "leg_up.L": (-8, 0, 0),
        "leg_lo.L": (24, 0, 0)})
    hb.pose(F0, HB_AIR)
    # ладонь вниз, к земле: «откройся»
    PALM = fight._add(HB_AIR, {"arm_up.L": (-40, 0, -6), "arm_lo.L": (-6, 0, 0),
                               "head": (14, -4, 0), "chest": (16, 0, 0)})
    hb.pose(T_HAND, PALM, easing="EASE_OUT")
    hb.pose(T_DASH[0], fight._add(PALM, {"chest": (24, 0, 0), "head": (-6, 0, 0)}),
            easing="EASE_IN_OUT")
    # рывок: нога вверх — и сверху вниз, в скрещённые руки
    p_over = pd0 + AX * 0.75 + Vector((0, 0, 1.0))
    for f in range(F0, T_DASH[0] + 1, 4):
        hb.place(f, tuple(drift(ph0, f, 2.0, amp=0.1)), turn=t_h)
    hb.place(T_DASH[0], tuple(ph0), turn=t_h)
    hb.place(T_DASH[1], tuple(p_over), turn=t_h)
    LIFT = fight._add(HB_AIR, {"leg_up.R": (-150, 0, 0), "leg_lo.R": (-4, 0, 0),
                               "leg_up.L": (16, 0, 0), "leg_lo.L": (40, 0, 0),
                               "chest": (-14, 0, 0), "head": (16, 0, 0),
                               "arm_up.L": (-70, 0, 30), "arm_lo.L": (-20, 0, 0)})
    STOMP = fight._add(HB_AIR, {"leg_up.R": (-40, 0, 0), "leg_lo.R": (0, 0, 0),
                                "leg_up.L": (20, 0, 0), "leg_lo.L": (50, 0, 0),
                                "chest": (24, 0, 0), "head": (30, 0, 0),
                                "arm_up.L": (-50, 0, 40), "arm_lo.L": (-30, 0, 0)})
    hb.pose(T_DASH[1] - 2, LIFT, easing="EASE_OUT")
    hb.pose(T_KICK, STOMP, easing="EASE_IN")
    hb.pose(T_KICK + 6, fight._add(STOMP, {"leg_up.R": (14, 0, 0), "head": (6, 0, 0)}),
            easing="EASE_OUT")
    hb.pose(T_KICK + 20, fight._add(HB_AIR, {"head": (30, 0, 0), "chest": (14, 0, 0)}),
            easing="EASE_IN_OUT")
    hb.tilt(T_DASH[1] - 2, 0.0, 0.0)
    hb.tilt(T_KICK, 18.0, 0.0)
    hb.tilt(T_KICK + 14, 0.0, 0.0)
    # отдача — чуть вверх; висит, смотрит вниз; потом медленно опускается рядом
    hb.place(T_KICK + 6, tuple(p_over + Vector((0, 0, 0.35)) + AX * 0.15), turn=t_h)
    hang = p_over + Vector((0, 0, 0.3)) + AX * 0.2
    for f in range(T_KICK + 10, 52, 4):
        hb.place(f, tuple(drift(hang, f, 2.0, amp=0.06)), turn=t_h)
    t_land = S9.heading(hb_land, gp)
    p_hang = Vector(drift(hang, 52, 2.0, amp=0.06))
    for f in range(52, T_LAND + 1, 2):
        u = (f - 52) / (T_LAND - 52)
        e = u * u * (3 - 2 * u)
        p = p_hang.lerp(hb_land, e)
        # по высоте — быстрее в начале, мягко в конце
        p.z =hb_land.z + (p_hang.z - hb_land.z) * (1 - e) ** 1.25
        hb.place(f, tuple(p), turn=t_h + (S9.near(t_land, t_h) - t_h) * e, interp="LINEAR")
    hb.free(F0, T_LAND - 1)
    HB_LOW = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-14, 0, -24),
                                              "arm_lo.R": (-20, 0, 0), "chest": (6, 0, 0),
                                              "head": (-4, 0, 0)})
    DESC = fight._add(HB_LOW, {"leg_up.R": (-16, 0, 0), "leg_lo.R": (24, 0, 0),
                               "leg_up.L": (-6, 0, 0), "leg_lo.L": (14, 0, 0),
                               "head": (26, 0, 0), "arm_up.L": (-10, 0, 24)})
    hb.pose(66, DESC, easing="EASE_IN_OUT")
    hb.pose(T_LAND - 2, fight._add(DESC, {"leg_up.R": (-4, 0, 0), "leg_lo.R": (6, 0, 0)}),
            easing="EASE_IN_OUT")
    hb.pose(T_LAND + 3, fight._add(HB_LOW, {"drop": 0.35, "head": (24, 0, 0), "chest": (14, 0, 0)}),
            easing="EASE_OUT")
    LOOKDN = fight._add(HB_LOW, {"head": (30, 0, 0), "chest": (10, 0, 0)})
    hb.pose(T_LAND + 14, LOOKDN, easing="EASE_IN_OUT")
    hb.pose(T_UP - 8, fight._add(LOOKDN, {"head": (-2, 6, 0)}), easing="EASE_IN_OUT")
    # медленно поднимает глаза к небу: «ещё не всё»
    hb.pose(T_UP + 14, fight._add(HB_LOW, {"head": (-38, 4, 0), "chest": (-6, 0, 0)}),
            easing="EASE_IN_OUT")
    hb.pose(F1, fight._add(HB_LOW, {"head": (-42, 2, 0), "chest": (-8, 0, 0)}),
            easing="EASE_IN_OUT")
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.face(F0, brows="angry", lids=0.3, mouth=0.0)
    hb.face(T_HAND, brows="angry", lids=0.1, mouth=0.0)
    hb.face(T_LAND + 10, brows="angry", lids=0.45, mouth=0.0)
    hb.face(T_UP + 6, brows="angry", lids=0.15, mouth=0.0)
    V.eyes_glow(hb.ch, F0, strength=30.0, start=30.0, dur=1)
    V.eyes_glow(hb.ch, T_HAND, strength=52.0, start=30.0, dur=4)
    V.eyes_glow(hb.ch, T_UP + 8, strength=48.0, start=30.0, dur=8)
    hb.life(F0, F1, seed=98012, amount=0.05, blinks=False, gaze=False)
    sfx.at(T_DASH[0], "entity/player/attack/sweep", obj=hb.rig, vol=0.6, pitch=0.7)
    sfx.mark(hb.rig, T_LAND, "step")
    sfx.mark(hb.rig, T_LAND + 2, "step")

    hb.finish()
    a.finish(ground=False)

    # стопа — на скрещённые предплечья, а не сквозь них в голову: Херобрина
    # приподнять на глубину входа (подлёт и удар), после удара сдвиг сходит
    import bpy
    sc = bpy.context.scene
    P186._BODIES["bl"] = hitbox.boxes(hitbox.bodies())
    legs = ("leg_lo.R", "leg_up.R", "leg_lo.L", "leg_up.L")
    lift = 0.0
    for _ in range(6):
        o = 0.0
        for f in range(T_DASH[1] - 4, T_KICK + 5):
            sc.frame_set(f)
            o = max(o, P186.depth(hb, legs, a))
        if o <= 0.008:
            break
        P186.shift_from(hb, Vector((0.0, 0.0, o + 0.006)), T_DASH[0], T_DASH[1] - 4,
                        back=(T_KICK + 6, T_KICK + 14))
        lift += o + 0.006

    # ================= воронка в траве =================
    S5.portal("GroundVortex", tuple(gp), 0.0, T_GP, f_close=t_in + 1, radius=1.7, depth=0.26,
              spin=0.6, seed=98013, pitch=-90.0, light=1200.0)
    particles.burst("Swallow", tuple(gp + Vector((0, 0, 0.1))), t_in, kind="portal", count=30,
                    speed=(1.5, 4.0), life=(14, 26), size=(0.12, 0.05), gravity=0.0,
                    camera=view, seed=98014, radius=0.8)
    f_snap = t_in + 9
    S9.splash("Snap", gp, f_snap, count=34, size=(0.14, 0.34), seed=98015, view=view)
    particles.dust("SnapRing", (gp.x, gp.y, gp.z - 0.3), f_snap, count=26, radius=1.0,
                   speed=(3.0, 6.0), up=(0.1, 0.4), life=(22, 40), size=(0.25, 0.5),
                   color=(0.55, 0.5, 0.62), camera=view, seed=98016)
    particles.dust("LandDust", (hb_land.x, hb_land.y, hb_land.z + 0.05), T_LAND, count=12,
                   radius=0.3, speed=(1.0, 2.4), up=(0.05, 0.3), life=(18, 32),
                   size=(0.18, 0.34), color=(0.55, 0.6, 0.62), camera=view, seed=98017)
    S9.splash("Land", hb_land, T_LAND, count=12, seed=98018, view=view)
    sfx.at(t_in, "portal/travel", pos=tuple(gp), vol=0.5, pitch=0.7, dur=1.4)
    sfx.at(f_snap, "damage/fallbig", pos=tuple(gp), vol=0.9, pitch=0.6)
    sfx.at(f_snap, "portal/trigger", pos=tuple(gp), vol=0.4, pitch=2.0)

    # ================= камеры (с +SIDE) =================
    mid0 = pd0.lerp(ph0, 0.5)
    look.camera_move(cams["A"], [
        (F0, tuple(mid0 + SD * 7.0 + Vector((0, 0, -0.4))), tuple(mid0 + Vector((0, 0, 0.8))), 30),
        (T_KICK, tuple(mid0 + SD * 6.0 - AX * 1.2 + Vector((0, 0, -0.3))),
         tuple(pd0 + AX * 0.5 + Vector((0, 0, 1.0))), 32),
        (CUT_B - 1, tuple(mid0 + SD * 5.8 - AX * 1.4 + Vector((0, 0, -0.6))),
         tuple(pd0 + AX * 0.4 + Vector((0, 0, -0.2))), 32),
    ], shake=0.03, seed=98040, ease="AUTO")
    S5.jolt(cams["A"], T_KICK, amp=0.12, dur=12, seed=98041)
    print(f"S9_080 Херобрин приподнят на {lift:.3f} м, вход ног после {o:.3f} м")
    # B: сверху, чуть сбоку — падает от нас прямо в воронку
    cB0 = pd0 + SD * 1.6 + AX * 0.2 + Vector((0, 0, 2.0))
    # Херобрин спускается почти вертикально над gp + AX*2 — камера уходит на −AX,
    # чтобы он не пролетал впритык к объективу
    cB1 = gp + SD * 1.2 - AX * 0.8 + Vector((0, 0, 5.4))
    cB2 = gp + SD * 1.6 - AX * 1.7 + Vector((0, 0, 4.2))
    look.camera_move(cams["B"], [
        (CUT_B, tuple(cB0), tuple(gp + Vector((0, 0, 0.6))), 30),
        (t_in, tuple(cB1), tuple(gp), 26),
        (CUT_C - 1, tuple(cB2), tuple(gp.lerp(hb_land, 0.45)), 24),
    ], shake=0.02, seed=98042, ease="AUTO")
    S5.jolt(cams["B"], f_snap, amp=0.1, dur=12, seed=98043)
    # C: снизу, с места портала, Херобрин на фоне грозового неба
    cC = S9.ground(gp - (hb_land - gp).normalized() * 0.3 + SD * 0.25) + Vector((0, 0, 0.3))
    look.camera_move(cams["C"], [
        (CUT_C, tuple(cC), tuple(hb_land + Vector((0, 0, 1.0))), 20),
        (T_UP, tuple(cC + Vector((0, 0, 0.05))), tuple(hb_land + Vector((0, 0, 1.15))), 22),
        (F1, tuple(cC + Vector((0, 0, 0.08))), tuple(hb_land + Vector((0, 0, 1.35))), 23),
    ], shake=0.01, seed=98044, ease="AUTO")
    print(f"S9_080 воронка в траве {tuple(round(v, 2) for v in gp)}; 1DEX1 проваливается "
          f"в кадр {t_in}; Херобрин сел в {tuple(round(v, 2) for v in hb_land)}")
    _ = env
    return dict(frames=(F0, F1))
