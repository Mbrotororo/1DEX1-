"""s9_070 · Небо (8 с = 192 кадра). Фаза 2 «Воздух».

A (1–90): издалека, горизонт завален: две маленькие фигурки дерутся в
   воздухе под ливнем — меч, нырок, удар ногой в блок, укол мимо, кулак в
   лицо Херобрину, удар сверху в блок — 1DEX1 отбрасывает.
B (91–150): ближе: Херобрин рубит наотмашь — 1DEX1 делает сальто назад,
   клинок проходит под ним, и на выходе из сальто он бьёт ногой в лицо.
C (151–192): молния за ними: на миг видны только силуэты. Расходятся.
"""

import math

from mathutils import Vector

from mcfilm import anim, character, fight, hitbox, look, sfx, weather
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_186 as P186
from shots import s9_common as S9

F0, F1 = 1, 192
CUT_B, CUT_C = 91, 151
T_FLIP = 98                  # сальто назад
T_FACE = 111                 # нога в лицо
T_BOLT = 156
WIDE = S9.WIDE


def build():
    env, cams, view = S9.setup(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=97000, rain=0.5)
    AX, SD = S9.AXIS, S9.SIDE
    sky = Vector(S9.SKY)
    # в воздухе: 1DEX1 у верхней точки, Херобрин рядом и чуть выше
    pd0 = sky.copy()
    ph0 = sky + AX * 1.5 + Vector((0, 0, 0.3))
    t_d = S9.heading(pd0, ph0)
    t_h = S9.heading(ph0, pd0)

    def drift(base, f, seed, amp=0.25):
        return base + Vector((amp * math.sin(0.07 * f + seed), amp * math.cos(0.05 * f + 2 * seed),
                              0.6 * amp * math.sin(0.09 * f + 3 * seed)))

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=tuple(pd0), turn=t_d)
    S7.axe_in_hand_from_start(a, F0)
    S5.key_visible(a.axe_hand, F0, False)
    a.free(F0, F1)
    AIR = fight._add(fight.FISTS, {"leg_up.R": (-34, 0, 0), "leg_lo.R": (56, 0, 0),
                                   "leg_up.L": (-12, 0, 0), "leg_lo.L": (30, 0, 0), "drop": 0.0})
    a.pose(F0, "idle", extra=AIR)
    a.place(F0, tuple(pd0), turn=t_d)
    # путь: дрейф; после блока (75) — отброшен на 1 м назад
    knock = 75
    path_d = {}
    for f in range(F0, F1 + 1, 4):
        b = pd0 - AX * (1.0 if f > knock + 6 else 1.0 * max(0.0, (f - knock) / 6.0) if f > knock else 0.0)
        path_d[f] = drift(b, f, 1.0)
    # нырок под меч (12), удар ногой (26), уход корпусом (42), кулак (54), блок (75)
    a.pose(16, "idle", extra=fight._add(AIR, {"chest": (44, 0, 0), "head": (20, 0, 0)}),
           easing="EASE_OUT")
    a.pose(22, "idle", extra=AIR, easing="EASE_IN_OUT")
    fight.punch(a, 26, "kick", base=AIR)
    a.pose(45, "idle", extra=fight._add(AIR, {"chest": (6, 40, 0), "head": (0, -20, 0)}),
           easing="EASE_OUT")
    a.pose(50, "idle", extra=AIR, easing="EASE_IN_OUT")
    f_p = fight.punch(a, 54, "cross", base=AIR)
    fight.block(a, knock, base=AIR)
    a.tilt(knock, 0.0, 0.0)
    a.tilt(knock + 8, -24.0, 10.0)
    a.tilt(knock + 22, 0.0, 0.0)
    # сальто назад над клинком — и нога в лицо на выходе
    path = 'pose.bones["cog"].rotation_euler'
    a.key(path, 0, T_FLIP, 0.0, "BEZIER", "cog")
    a.key(path, 0, T_FACE - 1, math.radians(-330.0), "BEZIER", "cog")
    a.key(path, 0, T_FACE + 4, math.radians(-360.0), "BEZIER", "cog")
    a.key(path, 0, T_FACE + 5, 0.0, "CONSTANT", "cog")
    a.pose(T_FLIP + 3, "tuck", extra={"drop": 0.0})
    FLIPKICK = fight._add(AIR, {"leg_up.R": (-118, 0, 0), "leg_lo.R": (-6, 0, 0),
                                "leg_up.L": (10, 0, 0), "leg_lo.L": (60, 0, 0),
                                "chest": (-18, 0, 0), "arm_up.R": (20, 0, 40),
                                "arm_up.L": (20, 0, -40)})
    a.pose(T_FACE - 2, FLIPKICK, easing="EASE_OUT")
    a.pose(T_FACE + 12, "idle", extra=AIR, easing="EASE_IN_OUT")
    for f in [k for k in path_d if T_FLIP <= k <= T_FACE + 6 or k >= T_BOLT]:
        del path_d[f]
    for f in range(T_FLIP, T_FACE + 6, 2):
        u = (f - T_FLIP) / (T_FACE + 6 - T_FLIP)
        path_d[f] = drift(pd0 - AX * 1.0, f, 1.0) + Vector((0, 0, 1.1 * math.sin(math.pi * u)))
    # после молнии — отлетает дальше
    for f in range(T_BOLT, F1 + 1, 4):
        path_d[f] = drift(pd0 - AX * (1.0 + 0.02 * (f - T_BOLT)), f, 1.0)
    for f in sorted(path_d):
        a.place(f, tuple(path_d[f]), turn=t_d)
    a.face(F0, brows="angry", mouth=0.2, lids=0.2)
    a.face(T_FACE, brows="angry", mouth=0.6, lids=0.3)
    a.life(F0, F1, seed=97010, amount=0.1, gaze=False)
    character.damage("1DEX1", [(F0, 1)], seed=95012)    # грязь после s9_050
    sfx.at(T_FLIP + 2, "entity/player/attack/sweep", obj=a.rig, vol=0.4, pitch=1.1)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(ph0), turn=t_h)
    hb.free(F0, F1)
    HB_AIR = fight._add(anim.POSES["stand"], {
        "arm_up.R": (-52, 0, -12), "arm_lo.R": (-56, 0, 0), "arm_up.L": (-24, 0, 20),
        "arm_lo.L": (-40, 0, 0), "chest": (10, 8, 0), "head": (-8, -6, 0),
        "leg_up.R": (-30, 0, 0), "leg_lo.R": (50, 0, 0), "leg_up.L": (-8, 0, 0),
        "leg_lo.L": (24, 0, 0)})
    hb.pose(F0, HB_AIR)
    hb.swing(10, "slash", base=HB_AIR, speed=1.3)
    hb.pose(28, fight._add(HB_AIR, {"arm_up.L": (-80, 0, 20), "arm_lo.L": (-100, 0, 0),
                                    "chest": (-8, 0, 0)}), easing="EASE_OUT")
    hb.pose(36, HB_AIR, easing="EASE_IN_OUT")
    hb.swing(40, "thrust", base=HB_AIR, speed=1.2)
    fight.hit(hb, f_p, "head", side="R", power=1.0, back=0.0, base=HB_AIR, seed=97011)
    hb.swing(68, "chop", base=HB_AIR, speed=1.3)
    hb.pose(88, HB_AIR, easing="EASE_IN_OUT")
    hb.swing(T_FLIP - 2, "slash", base=HB_AIR, speed=0.95)
    # нога в лицо: голова назад, его крутит и отбрасывает
    hb.pose(T_FACE, HB_AIR)
    hb.pose(T_FACE + 3, fight._add(HB_AIR, fight.REACT["chin"]), easing="EASE_OUT")
    hb.pose(T_FACE + 30, HB_AIR, easing="EASE_IN_OUT")
    hb.tilt(T_FACE, 0.0, 0.0)
    hb.tilt(T_FACE + 6, -40.0, 0.0)
    hb.tilt(T_FACE + 30, 0.0, 0.0)
    path_h = {}
    for f in range(F0, F1 + 1, 4):
        k = 0.0 if f <= T_FACE else min(1.0, (f - T_FACE) / 10.0)
        path_h[f] = drift(ph0 + AX * (1.8 * k) + Vector((0, 0, 0.4 * k)), f, 2.0)
    # выпад со взмахом: подлетает вплотную — тут его и встречает нога
    for f in [k for k in path_h if T_FLIP - 12 <= k < T_FACE + 12]:
        del path_h[f]
    for f in list(range(T_FLIP - 12, T_FACE, 3)) + [T_FACE]:
        u = min(1.0, max(0.0, (f - (T_FLIP - 12)) / 12.0))
        path_h[f] = drift(ph0 - AX * (1.2 * u * u * (3 - 2 * u)), f, 2.0, amp=0.1)
    for f in range(T_FACE + 3, T_FACE + 12, 3):
        k = (f - T_FACE) / 10.0
        path_h[f] = drift(ph0 - AX * 1.2 + AX * (3.0 * min(1.0, k)) + Vector((0, 0, 0.4 * k)),
                          f, 2.0)
    for f in sorted(path_h):
        hb.place(f, tuple(path_h[f]), turn=t_h)
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.face(F0, brows="angry", lids=0.3, mouth=0.0)
    hb.face(T_FACE + 2, brows="angry", lids=0.8, mouth=0.3)
    hb.face(T_FACE + 30, brows="angry", lids=0.3, mouth=0.0)
    V.eyes_glow(hb.ch, F0, strength=30.0, start=30.0, dur=1)
    V.eyes_glow(hb.ch, T_BOLT + 4, strength=46.0, start=30.0, dur=6)
    hb.life(F0, F1, seed=97012, amount=0.05, blinks=False, gaze=False)
    sfx.at(T_FACE, "entity/player/attack/crit", obj=hb.rig, vol=1.0)
    sfx.at(T_FACE, "damage/hit1", obj=hb.rig, vol=0.9)

    hb.finish(ground=False)
    a.finish(ground=False)

    # взмах наотмашь в начале сальто: предплечье Херобрина шло сквозь руку
    # 1DEX1 — Херобрина на эти кадры чуть отвести (к ноге в лицо — обратно)
    import bpy
    sc = bpy.context.scene
    P186._BODIES["bl"] = hitbox.boxes(hitbox.bodies())
    every = tuple(hb.rig.pose.bones.keys())
    away = 0.0
    for _ in range(5):
        o = 0.0
        for f in range(T_FLIP - 6, T_FLIP + 8):
            sc.frame_set(f)
            o = max(o, P186.depth(hb, every, a))
        if o <= 0.008:
            break
        P186.shift_from(hb, AX * (o + 0.006), T_FLIP - 10, T_FLIP - 4,
                        back=(T_FLIP + 8, T_FACE - 2))
        away += o + 0.006
    print(f"S9_070 Херобрин отведён на {away:.3f} м у сальто, вход после {o:.3f} м")
    # на трёх четвертях сальто голова 1DEX1 смотрит вперёд — в голову
    # подлетающего Херобрина: 1DEX1 на эти кадры чуть дальше, к ноге в лицо — обратно
    every_a = tuple(a.rig.pose.bones.keys())
    back_d = 0.0
    for _ in range(6):
        o2 = 0.0
        for f in range(T_FLIP + 4, T_FACE - 1):
            sc.frame_set(f)
            o2 = max(o2, P186.depth(a, every_a, hb))
        if o2 <= 0.008:
            break
        P186.shift_from(a, -AX * (o2 + 0.01), T_FLIP + 1, T_FLIP + 5,
                        back=(T_FACE - 3, T_FACE))
        back_d += o2 + 0.01
    print(f"S9_070 1DEX1 в сальто дальше на {back_d:.3f} м, вход после {o2:.3f} м")

    # сталь мимо — искры там, где клинок задел топор нет: только кулаки и нога;
    # блок (75) — клинок о предплечья: искр нет, глухой удар
    sfx.at(knock + 1, "entity/player/attack/knockback", obj=a.rig, vol=0.8)
    for k, f in enumerate((30, T_FACE)):
        S9.clash(f"AirHit{k}", Vector(S9.root(hb, f)) + Vector((0, 0, 1.5)), f, seed=97020 + k,
                 view=view, flash=0.3)
    # молния за ними — силуэты
    bolt_p = sky - SD * 60.0 + AX * 10.0
    bolt_p.z = S9.gz(bolt_p.x, bolt_p.y)
    weather.bolt("SkyBolt", tuple(bolt_p), T_BOLT, height=160.0, seed=97030,
                 listener=tuple(sky))
    weather.flash_sky(T_BOLT, strength=6.0)

    # ================= камеры (с +SIDE) =================
    mid0 = pd0.lerp(ph0, 0.5)
    cA = mid0 + SD * 30.0 - AX * 4.0 + Vector((0, 0, -3.0))
    tA = look.camera_move(cams["A"], [
        (F0, tuple(cA), tuple(mid0), 70),
        (CUT_B - 1, tuple(cA + AX * 2.0), tuple(mid0 - AX * 0.4), 66),
    ], shake=0.04, seed=97040, ease="AUTO")
    S9.dutch(cams["A"], tA, 14.0, mid0 - cA)
    # прицел — на середину тел (а не на ступни): сальто поднимается на 1,1 м
    up_b = Vector((0, 0, 1.3))
    look.camera_move(cams["B"], [
        (CUT_B, tuple(mid0 + SD * 5.5 - AX * 0.6 + Vector((0, 0, -0.8))),
         tuple(mid0 - AX * 0.4 + up_b), 30),
        (CUT_C - 1, tuple(mid0 + SD * 5.0 + Vector((0, 0, -0.6))), tuple(mid0 + AX * 0.4 + up_b), 30),
    ], shake=0.03, seed=97041, ease="AUTO")
    S5.jolt(cams["B"], T_FACE, amp=0.1, dur=10, seed=97042)
    # C: с той стороны, против вспышки — силуэты
    cC = mid0 + SD * 9.0 + Vector((0, 0, -1.5))
    tC = look.camera_move(cams["C"], [
        (CUT_C, tuple(cC), tuple(mid0 + Vector((0, 0, 0.5))), 34),
        (F1, tuple(cC + AX * 1.0), tuple(mid0 + Vector((0, 0, 0.6))), 32),
    ], shake=0.03, seed=97043, ease="AUTO")
    S9.dutch(cams["C"], tC, -8.0, mid0 - cC)
    _ = env
    return dict(frames=(F0, F1))
