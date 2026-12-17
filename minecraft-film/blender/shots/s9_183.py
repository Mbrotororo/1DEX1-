"""s9_183 · Честный бой (≈5,7 с = 136 кадров). Фаза 4, мост перед воротами.

A (1–48): спереди-снизу, со стороны TNT: Херобрин на коленях. Глаза
   вспыхивают, бьёт молния — слабая воронка за ним мигает и схлопывается. Он
   встаёт: на одно колено, потом в стойку — левый кулак у подбородка, справа
   дымящийся обрубок.
B (49–112): из-за его левого плеча: 1DEX1 смотрит на обрубок, потом на свой
   топор — и отбрасывает его в сторону: топор кувыркается и ложится на доски
   (физика). У соперника одна рука и нет оружия. Разминает шею, кулаки вверх.
C (113–136): сбоку, широко: глаза Херобрина разгораются, он с рёвом
   срывается с места. Склейка на бегу — дальше s9_186 «Кулаки».

В s9_050 Херобрин уже вырывал у него топор — здесь 1DEX1 бросает его сам;
подберёт в s9_190.
Начало — там, где кончился s9_180 (Херобрин на коленях в K, 1DEX1 в D).
"""

import math
import random

from mathutils import Quaternion, Vector

from mcfilm import anim, character, fight, look, particles, physics, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_160 as P
from shots import s9_180 as P180
from shots import s9_common as S9

F0, F1 = 1, 136
CUT_B, CUT_C = 49, 113
T_FLARE = 8                   # глаза, молния; воронка схлопывается
T_KNEE = 22                   # на одно колено
T_STAND = 36                  # в стойке
T_LOOK1 = 58                  # 1DEX1 смотрит на обрубок
T_LOOK2 = 70                  # на топор
T_TOSS = 86                   # топор уходит из руки на доски
T_FISTS = 100                 # кулаки вверх
T_NECK = (104, 111)           # разминает шею
T_ROAR = 116                  # Херобрин ревёт
T_RUN = 126                   # срывается с места
UP = Vector((0.0, 0.0, 1.0))
ov = P.ov
CAM_SEED = 183050

# 1DEX1 встал в s9_180: td = P2 + 2,4 м на север, D = td + (−0,1; 1,05)
D_XY = (-0.85, -48.15)


# где топор лёг на доски (физика в этом шоте, замер в кадре F1) — для s9_186/s9_190
AXE_DECK_MW = (-0.7134, 0.7008, -0.0, 1.6475, 0.7008, 0.7134, 0.0004, -47.8361,
               0.0003, 0.0002, -1.0, 92.0375, 0.0, 0.0, 0.0, 1.0)


def deck_axe(name="AxeDeck"):
    """Топор 1DEX1 лежит на досках моста, как упал в s9_183."""
    from mathutils import Matrix
    from mcfilm import items
    ob = items.build("diamond_axe", obj_name=name)
    ob.matrix_world = Matrix([AXE_DECK_MW[i * 4:(i + 1) * 4] for i in range(4)])
    return ob


def spots(Z):
    """K — колени Херобрина (s9_180), D — где стоит 1DEX1."""
    K, _E, _P2 = P180.spots(Z)
    return K, Vector((D_XY[0], D_XY[1], Z))


# ---------------------------------------------------------------- позы
STAND = anim.POSES["stand"]
STUMP_ARM = {"arm_up.R": (-16, 0, 12), "arm_lo.R": (0, 0, 0)}   # обрубок висит


def one_arm(base):
    """Поза без правой руки: обрубок висит чуть вперёд-наружу."""
    return ov(base, STUMP_ARM)


# Херобрин на коленях (как в конце s9_180: LOWER, голова набок)
KNEEL = ov(STAND, {"leg_up.R": (-4, 0, -3), "leg_lo.R": (90, 0, 0),
                   "leg_up.L": (-4, 0, 3), "leg_lo.L": (90, 0, 0),
                   "chest": (0, 0, 0), "head": (-6, 4, 18),
                   "arm_up.R": (-10, 0, -14), "arm_lo.R": (0, 0, 0),
                   "arm_up.L": (-30, 0, 18), "arm_lo.L": (-20, 0, 0), "drop": 3.8})
# левая стопа вперёд, правое колено на досках
ONE_KNEE = one_arm(ov(STAND, {"leg_up.L": (-65, 0, 4), "leg_lo.L": (65, 0, 0),
                              "leg_up.R": (12, 0, -3), "leg_lo.R": (78, 0, 0),
                              "chest": (16, 0, 0), "head": (-12, 0, 0),
                              "arm_up.L": (-24, 0, 22), "arm_lo.L": (-40, 0, 0),
                              "drop": 3.8}))
# одна рука: левый кулак у подбородка, левый бок вперёд (как FISTS)
HB_G = one_arm(fight._add(fight.FISTS, {"chest": (4, 0, 0), "head": (-2, 0, 0)}))
HB_ROAR = fight._add(HB_G, {"head": (-22, 0, 0), "chest": (-10, 0, 0),
                            "arm_up.L": (10, 0, -6)})
HB_RUN = {"arm_up.L": (-18, 0, -16), "arm_lo.L": (-104, 0, 0), **STUMP_ARM}


def build():
    import bpy
    sc = bpy.context.scene
    env, cams, view = S9.setup(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=183000, rain=0.55,
                               thunder=(T_FLARE,))
    Z = env["Z"]
    K, D = spots(Z)
    rnd = random.Random(183)
    to_d = (D - K).xy.to_3d().normalized()          # от Херобрина к 1DEX1
    t_h = S9.heading(K, D)

    tnt = S5.tnt_block("TNT_dropped", S5.DROP_CELL, Z)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(K), turn=0.0)
    hb.place(F0, tuple(K), turn=0.0)
    gone = S9.lying_arm(hb, F0 - 2)
    stump = gone["stump"]
    hb.pose(F0, KNEEL)
    hb.pose(T_FLARE - 1, fight._add(KNEEL, {"head": (2, 0, 0)}), easing="EASE_IN_OUT")
    # вспышка: голова вскинута, корпус выпрямился
    hb.pose(T_FLARE + 4, ov(KNEEL, {"head": (-16, 0, 0), "chest": (-4, 0, 0),
                                     "arm_up.L": (-20, 0, 24)}), easing="EASE_OUT")
    hb.pose(T_KNEE, ONE_KNEE, easing="EASE_IN_OUT")
    hb.pose(T_KNEE + 5, fight._add(ONE_KNEE, {"chest": (6, 0, 0)}), easing="EASE_IN")
    hb.pose(T_STAND, HB_G, easing="EASE_OUT")
    hb.place(T_STAND, tuple(K), turn=0.0)
    hb.place(T_STAND + 8, tuple(K), turn=t_h)       # доворот точно на 1DEX1
    for k, f in enumerate(range(T_STAND + 8, T_ROAR - 4, 10)):
        hb.pose(f, fight._add(HB_G, {"chest": (3 if k % 2 == 0 else 0, 0, 0)}),
                easing="EASE_IN_OUT")
    hb.pose(T_ROAR, HB_ROAR, easing="EASE_OUT")
    hb.pose(T_RUN - 1, fight._add(HB_G, {"chest": (10, 0, 0), "drop": 0.6}),
            easing="EASE_IN_OUT")
    run_to = D - to_d * 1.3
    hb.walk(T_RUN, [tuple(K), tuple(run_to)], speed=5.0, ease=0.25, override=HB_RUN)
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.face(F0, brows="angry", lids=0.1, mouth=0.0)
    hb.face(T_FLARE, brows="angry", lids=0.0, mouth=0.5)
    hb.face(T_STAND, brows="angry", lids=0.15, mouth=0.0)
    hb.face(T_ROAR, brows="angry", lids=0.0, mouth=1.0)
    hb.face(T_RUN + 4, brows="angry", lids=0.0, mouth=0.4)
    for f, s_, s0, du in ((F0, 150.0, 150.0, 1), (T_FLARE, 600.0, 150.0, 3),
                          (T_FLARE + 14, 260.0, 600.0, 10), (T_ROAR, 650.0, 260.0, 4)):
        V.eyes_glow(hb.ch, f, strength=s_, start=s0, dur=du)
    hb.life(F0, F1, seed=183012, amount=0.06, blinks=False, gaze=False)

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=tuple(D), turn=180.0)
    S7.axe_in_hand_from_start(a, F0)
    # топор в кулаке — как в конце s9_180 (там хват 70°), без автохвата: из этого
    # положения его подхватывает физика (grip.settle работает уже после build)
    ax = a.axe_hand
    ax["grip_free"] = 0
    q0 = (ax.rotation_quaternion.copy() if ax.rotation_mode == "QUATERNION"
          else ax.rotation_euler.to_quaternion())
    ax.rotation_mode = "QUATERNION"
    ax.rotation_quaternion = Quaternion((1.0, 0.0, 0.0), math.radians(70.0)) @ q0
    character.damage("1DEX1", [(F0, 3)], seed=95012)
    a.place(F0, tuple(D), turn=180.0)
    STANCE = fight._add(STAND, {**S9.WIDE, "arm_up.R": (-20, 0, -12),
                                "arm_lo.R": (-30, 0, 0), "chest": (6, 0, 0)})
    TENSE = ov(STANCE, {"arm_up.R": (-38, 0, -14), "arm_lo.R": (-52, 0, 0),
                        "chest": (10, 0, 0), "head": (-4, 0, 0)})
    a.pose(F0, STANCE)
    a.pose(T_FLARE + 5, TENSE, easing="EASE_OUT")              # вздрогнул от вспышки
    a.pose(T_STAND + 4, fight._add(TENSE, {"chest": (-2, 0, 0)}), easing="EASE_IN_OUT")
    # смотрит на обрубок (у Херобрина справа — у 1DEX1 слева), потом на топор
    a.pose(T_LOOK1 - 6, fight._add(TENSE, {"head": (0, 0, 0)}), easing="EASE_IN_OUT")
    a.pose(T_LOOK1, fight._add(TENSE, {"head": (10, 12, 0)}), easing="EASE_IN_OUT")
    a.pose(T_LOOK2 - 4, fight._add(TENSE, {"head": (6, 4, 0)}), easing="EASE_IN_OUT")
    # топор чуть приподнят у бедра, голова вниз-вправо — лезвие далеко от лица
    LOOK_AXE = ov(TENSE, {"arm_up.R": (-22, 0, -18), "arm_lo.R": (-56, 0, 0),
                          "head": (30, -18, 0), "chest": (12, -6, 0)})
    a.pose(T_LOOK2, LOOK_AXE, easing="EASE_IN_OUT")
    a.pose(T_TOSS - 12, fight._add(LOOK_AXE, {"head": (-14, 10, 0)}), easing="EASE_IN_OUT")
    # отбрасывает топор вправо на доски: замах поперёк корпуса — кисть наружу,
    # топор уходит из руки на середине взмаха (дальше — физика, после finish)
    WIND = ov(TENSE, {"arm_up.R": (-36, 0, 26), "arm_lo.R": (-56, 0, 0),
                      "chest": (8, 16, 0), "head": (2, -10, 0)})
    TOSS = ov(TENSE, {"arm_up.R": (-52, 0, -58), "arm_lo.R": (-14, 0, 0),
                      "chest": (6, -18, 0), "head": (4, -4, 0)})
    a.pose(T_TOSS - 6, WIND, easing="EASE_IN_OUT")
    a.pose(T_TOSS + 1, TOSS, easing="EASE_IN")
    a.pose(T_TOSS + 4, ov(STANCE, {"arm_up.R": (-34, 0, -30), "arm_lo.R": (-40, 0, 0),
                                   "chest": (6, -8, 0)}), easing="EASE_OUT")
    a.pose(T_TOSS + 10, ov(STANCE, {"arm_up.R": (-12, 0, -14), "arm_lo.R": (-14, 0, 0)}),
           easing="EASE_IN_OUT")
    FISTS = fight._add(fight.FISTS, {"chest": (2, 0, 0)})
    a.pose(T_FISTS, FISTS, easing="EASE_IN_OUT")
    a.pose(T_NECK[0], fight._add(FISTS, {"head": (0, 0, 16)}), easing="EASE_IN_OUT")
    a.pose(T_NECK[1], fight._add(FISTS, {"head": (0, 0, -16)}), easing="EASE_IN_OUT")
    a.pose(T_NECK[1] + 6, FISTS, easing="EASE_IN_OUT")
    sfx.at(T_NECK[0] + 1, "random/wood_click", obj=a.rig, vol=0.25, pitch=1.6)
    sfx.at(T_NECK[1] + 1, "random/wood_click", obj=a.rig, vol=0.25, pitch=1.4)
    # навстречу: короткий подшаг и ниже в стойку
    step = D + to_d * -0.25
    a.place(T_RUN + 2, tuple(D), turn=180.0)
    a.place(T_RUN + 8, tuple(step), turn=180.0, interp="BEZIER")
    sfx.mark(a.rig, T_RUN + 6, "step")
    a.pose(T_RUN + 8, fight._add(FISTS, {"drop": 0.5, "chest": (4, 0, 0)}), easing="EASE_OUT")
    a.face(F0, brows="angry", mouth=0.0, lids=0.35)
    a.face(T_FLARE + 3, brows="angry", mouth=0.2, lids=0.0)
    a.face(T_LOOK1, brows="up", mouth=0.0, lids=0.3)
    a.face(T_LOOK2 + 6, brows="angry", mouth=0.0, lids=0.4)
    a.face(T_FISTS, brows="angry", mouth=0.0, lids=0.2)
    a.face(T_ROAR + 2, brows="angry", mouth=0.3, lids=0.0)
    a.life(F0, F1, seed=183010, amount=0.2, blinks=True, gaze=False)

    hb.finish()
    a.finish()

    # ================= топор — на доски =================
    # отпускает в конце взмаха (кисть дальше всего), рука сразу уходит назад —
    # рукоять выходит из кулака за кадр
    free, rest = physics.release(ax, T_TOSS + 1, vel=(2.3, 0.7, 1.9), seed=183030)
    free["grip_skip"] = [f"{a.rig.name}:arm_lo.R"]     # рукоять выходит из бросившего кулака
    sc.frame_set(F1)
    axe_at = free.matrix_world.translation.copy()

    # ================= воронка схлопывается =================
    vc = Vector((K.x + 0.12, K.y + 0.95, Z + 1.75))
    S5.portal("WeakP", tuple(vc), 0.0, F0 - 40, f_close=T_FLARE + 2, radius=0.5, depth=0.5,
              spin=0.25, seed=180015, light=0.0, sound=False)
    fl = look.point("WeakP_flicker", tuple(vc + Vector((0, -0.3, 0))), color=(0.6, 0.25, 1.0),
                    power=120.0, radius=0.3)
    for f in range(F0, T_FLARE + 13, 2):
        k_ = 1.0 if f <= T_FLARE + 2 else max(0.0, 1.0 - (f - T_FLARE - 2) / 10.0)
        fl.data.energy = (60.0 + 120.0 * rnd.random()) * k_
        fl.data.keyframe_insert("energy", frame=f)
    particles.burst("WeakPGone", tuple(vc), T_FLARE + 10, kind="portal", count=18,
                    speed=(0.6, 1.8), life=(8, 18), size=(0.08, 0.03), gravity=0.0,
                    camera=view, seed=183020, radius=0.3)
    sfx.at(T_FLARE + 9, "random/fizz", pos=tuple(vc), vol=0.6, pitch=0.7)

    # ================= звук, брызги, дым из обрубка =================
    sfx.at(T_KNEE + 4, "step/wood3", obj=hb.rig, vol=0.6, pitch=0.8)
    sfx.at(T_STAND - 2, "step/wood1", obj=hb.rig, vol=0.6, pitch=0.8)
    sfx.at(T_ROAR, "mob/endermen/stare", obj=hb.rig, vol=0.7, pitch=0.6)
    sfx.at(T_RUN + 1, "synth/whoosh", obj=hb.rig, vol=0.4, pitch=0.8)
    S9.splash("HbPush", Vector((K.x, K.y - 0.3, Z)), T_KNEE + 5, count=10, seed=183021,
              view=view)
    for kk, gg in enumerate(range(F0, F1, 4)):
        sc.frame_set(gg)
        sp = stump.matrix_world.translation.copy()
        particles.burst(f"StumpSm{kk}", tuple(sp), gg, kind="dark_smoke", count=2,
                        speed=(0.2, 0.5), life=(18, 30), size=(0.12, 0.3), gravity=-0.8,
                        camera=view, seed=183040 + kk, radius=0.04)

    # ================= камеры =================
    # A: спереди-слева от Херобрина, низко, со стороны TNT — он встаёт
    pA = K + Vector((-1.25, -3.1, 0.7))
    look.camera_move(cams["A"], [
        (F0, tuple(pA), tuple(K + Vector((0.0, 0.0, 0.8))), 24),
        (T_KNEE, tuple(pA + Vector((0.05, 0.1, 0.05))), tuple(K + Vector((0.0, 0.0, 0.95))), 24),
        (CUT_B - 1, tuple(pA + Vector((0.1, 0.15, 0.2))), tuple(K + Vector((0.0, 0.0, 1.15))),
         25),
    ], shake=0.006, seed=CAM_SEED, ease="AUTO")
    S5.jolt(cams["A"], T_FLARE, amp=0.02, dur=6, seed=CAM_SEED + 1)
    # B: из-за его левого плеча — 1DEX1 убирает топор
    look.camera_move(cams["B"], [
        (CUT_B, tuple(K + Vector((0.8, 0.95, 1.75))), tuple(D + Vector((0.0, 0.0, 1.15))), 34),
        (CUT_C - 1, tuple(K + Vector((0.7, 0.75, 1.7))), tuple(D + Vector((0.0, 0.0, 1.25))),
         40),
    ], shake=0.005, seed=CAM_SEED + 2, ease="AUTO")
    # C: сбоку с востока, широко — рывок
    mid = K.lerp(D, 0.5)
    look.camera_move(cams["C"], [
        (CUT_C, tuple(mid + Vector((3.6, 0.5, 1.15))), tuple(mid + Vector((0.0, 0.3, 1.0))), 24),
        (F1, tuple(mid + Vector((3.4, 0.2, 1.1))), tuple(mid + Vector((0.0, -0.2, 1.0))), 25),
    ], shake=0.01, seed=CAM_SEED + 3, ease="AUTO")
    print(f"S9_183 Херобрин {tuple(round(c, 2) for c in K)} → {tuple(round(c, 2) for c in run_to)}, "
          f"1DEX1 {tuple(round(c, 2) for c in D)}; топор лёг в кадре {rest} в "
          f"{tuple(round(c, 2) for c in axe_at)}")
    _ = (tnt, math)
    return dict(frames=(F0, F1))
