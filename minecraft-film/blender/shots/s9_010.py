"""s9_010 · Дровосек (9 с = 216 кадров). Начало сцены 9 «Один на один».

A (1–64): общий план сбоку, ливень, замок горит на горе. 1DEX1 поднимает
   голову и топор, брови сдвинуты.
B (65–112): Херобрин опускает меч, медленно наклоняет голову, смотрит на
   топор. У его ног — дубовый обломок ворот.
C (113–176): низко над травой у ног 1DEX1: Херобрин носком сапога пинает
   чурбан, тот катится через рёбра по мокрой траве и ложится у ног 1DEX1.
D (177–216): из-за плеча 1DEX1: Херобрин лениво рубит пустой рукой воздух —
   «ну, руби, дровосек».
"""

import math

from mathutils import Matrix, Vector

from mcfilm import anim, fight, look, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_common as S9

F0, F1 = 1, 216
CUT_B, CUT_C, CUT_D = 65, 113, 177
T_HEAD = (18, 34)            # 1DEX1 поднимает голову
T_RAISE = (36, 52)           # и топор
T_TILT = (74, 92)            # Херобрин наклоняет голову
T_KICK = 126                 # пинок
T_STOP = 178                 # чурбан лёг
T_CHOP = (186, 198)          # пустой рукой «рубит»
WIDE = S9.WIDE


def build():
    env, cams, view = S9.setup(F0, F1, "ABCD", [F0, CUT_B, CUT_C, CUT_D], seed=91000,
                               thunder=(40,))
    hb0, dx0 = S9.HB0, S9.DEX0
    t_hb = S9.heading(hb0, dx0)
    t_dx = S9.heading(dx0, hb0)

    # ================= чурбан =================
    n_q = 15
    end = S9.pt(dx0, along=-0.75)
    start = end - S9.AXIS * (n_q * S9.LOG_SIDE)
    start = S9.ground(start)
    log = S9.log_chunk("GateLog")
    q0, _ = S9.log_lying(S9.AXIS)
    key = S9.Keyer(log)
    c0 = start + Vector((0, 0, S9.LOG_SIDE / 2))
    key(F0, Matrix.Translation(c0) @ q0.to_matrix().to_4x4())
    key(T_KICK - 1, Matrix.Translation(c0) @ q0.to_matrix().to_4x4())
    rest = S9.roll_box(log, T_KICK, T_STOP, start, S9.AXIS, n_q, hop=(9, 0.35), view=view,
                       seed=91010)
    print(f"S9_010 чурбан лёг в ({rest.x:.2f}, {rest.y:.2f}, {rest.z:.2f}), "
          f"до 1DEX1 {((rest - dx0).xy).length:.2f} м")
    S9.splash("KickSplash", start, T_KICK, count=16, seed=91011, view=view)
    sfx.at(T_KICK, "entity/player/attack/strong", pos=tuple(start), vol=0.7, pitch=0.8)
    sfx.at(T_KICK, "dig/wood", pos=tuple(start), vol=0.9, pitch=0.7)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(hb0), turn=t_hb)
    hb.place(F0, tuple(hb0), turn=t_hb)
    STANDP = fight._add(anim.POSES["stand"], {**WIDE, "chest": (4, 0, 0), "head": (-4, 0, 0),
                                              "arm_up.R": (-14, 0, -20), "arm_lo.R": (-20, 0, 0),
                                              "arm_up.L": (-4, 0, 10)})
    POINT = fight._add(STANDP, {"arm_up.R": (-84, 0, -4), "arm_lo.R": (-4, 0, 0),
                                "chest": (0, -10, 0), "head": (-2, 6, 0)})
    hb.pose(F0, POINT)
    hb.pose(14, fight._add(POINT, {"arm_up.R": (2, 0, 0)}), easing="EASE_IN_OUT")
    hb.pose(30, STANDP, easing="EASE_IN_OUT")
    hb.pose(T_TILT[0], fight._add(STANDP, {"head": (2, 0, 0)}), easing="EASE_IN_OUT")
    TILT = fight._add(STANDP, {"head": (16, -8, 16), "chest": (2, 0, 4)})
    hb.pose(T_TILT[1], TILT, easing="EASE_IN_OUT")
    hb.pose(104, fight._add(TILT, {"head": (4, 0, 0)}), easing="EASE_IN_OUT")
    # пинок: смотрит на чурбан, отводит ногу, носком — вперёд
    hb.pose(T_KICK - 12, fight._add(STANDP, {"head": (24, 0, 6), "chest": (6, 0, 0)}),
            easing="EASE_IN_OUT")
    WIND = fight._add(STANDP, {"leg_up.R": (28, 0, 0), "leg_lo.R": (44, 0, 0),
                               "chest": (4, 0, 0), "head": (20, 0, 4),
                               "arm_up.L": (-20, 0, 18)})
    hb.pose(T_KICK - 5, WIND, easing="EASE_IN_OUT")
    KICK = fight._add(STANDP, {"leg_up.R": (-58, 0, 0), "leg_lo.R": (6, 0, 0),
                               "chest": (-8, 0, 0), "head": (8, 0, 0),
                               "arm_up.L": (-30, 0, 24), "arm_up.R": (10, 0, -30)})
    hb.pose(T_KICK, KICK, easing="EASE_IN")
    hb.pose(T_KICK + 8, fight._add(STANDP, {"leg_up.R": (-20, 0, 0), "leg_lo.R": (10, 0, 0),
                                            "head": (0, 0, 0)}), easing="EASE_OUT")
    hb.pose(T_KICK + 18, fight._add(STANDP, {"head": (-2, 0, 4)}), easing="EASE_IN_OUT")
    sfx.mark(hb.rig, T_KICK + 14, "step")
    # «ну, руби»: пустая левая рука дважды лениво рубит воздух
    UP = fight._add(STANDP, {"arm_up.L": (-150, 0, 14), "arm_lo.L": (-34, 0, 0),
                             "head": (-2, 0, 10), "chest": (-2, 6, 0)})
    DOWN = fight._add(STANDP, {"arm_up.L": (-46, 0, 8), "arm_lo.L": (-12, 0, 0),
                               "head": (2, 0, 10), "chest": (6, -4, 0)})
    hb.pose(T_CHOP[0] - 8, UP, easing="EASE_IN_OUT")
    hb.pose(T_CHOP[0], DOWN, easing="EASE_IN")
    hb.pose(T_CHOP[1] - 6, UP, easing="EASE_IN_OUT")
    hb.pose(T_CHOP[1], DOWN, easing="EASE_IN")
    hb.pose(F1, fight._add(STANDP, {"head": (0, 0, 8)}), easing="EASE_IN_OUT")
    for f in T_CHOP:
        sfx.at(f - 2, "entity/player/attack/weak", obj=hb.rig, vol=0.35, pitch=0.8)
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.face(F0, brows="angry", lids=0.3, mouth=0.0)
    hb.face(T_TILT[1], brows="angry", lids=0.45, mouth=0.1)
    hb.face(T_CHOP[0], brows="angry", lids=0.5, mouth=0.15)
    V.eyes_glow(hb.ch, F0, strength=20.0, start=20.0, dur=1)
    V.eyes_glow(hb.ch, T_KICK, strength=28.0, start=20.0, dur=6)
    V.eyes_glow(hb.ch, T_KICK + 20, strength=20.0, start=28.0, dur=12)
    hb.life(F0, F1, seed=91020, amount=0.06, blinks=False, gaze=False)

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=tuple(dx0), turn=t_dx)
    S7.axe_in_hand_from_start(a, F0)
    a.place(F0, tuple(dx0), turn=t_dx)
    GUARD = fight._add(anim.POSES["guard"], WIDE)
    a.pose(F0, fight._add(GUARD, {"chest": (10, 0, 0), "head": (22, 0, 0)}))
    a.pose(T_HEAD[0], fight._add(GUARD, {"chest": (12, 0, 0), "head": (24, 0, 0)}),
           easing="EASE_IN_OUT")
    a.pose(T_HEAD[1], fight._add(GUARD, {"chest": (4, 0, 0), "head": (-6, 0, 0)}),
           easing="EASE_IN_OUT")
    RAISE = fight._add(GUARD, {"arm_up.R": (-34, 0, -14), "arm_lo.R": (-38, 0, 0),
                               "chest": (2, -8, 0), "head": (-6, 4, 0)})
    a.pose(T_RAISE[1], RAISE, easing="EASE_IN_OUT")
    # топор держит чуть в сторону: когда смотрит вниз, голова не идёт в лезвие
    OUT = {"arm_up.R": (0, 0, 14)}
    a.pose(T_KICK + 20, fight._add(RAISE, {"head": (6, 0, 0), **OUT}), easing="EASE_IN_OUT")
    # чурбан катится к нему: смотрит вниз на него — и снова в упор
    a.pose(T_STOP - 6, fight._add(RAISE, {"head": (30, 0, 0), "chest": (6, 0, 0), **OUT}),
           easing="EASE_IN_OUT")
    a.pose(T_STOP + 8, fight._add(RAISE, {"head": (28, 0, 0), "chest": (6, 0, 0), **OUT}),
           easing="EASE_IN_OUT")
    a.pose(T_CHOP[0] + 4, fight._add(RAISE, {"head": (-4, 0, 0), **OUT}), easing="EASE_IN_OUT")
    a.pose(F1, fight._add(RAISE, {"head": (-4, -2, 0), "chest": (4, 0, 0), **OUT}),
           easing="EASE_IN_OUT")
    a.rig["grip_pref_R"] = [float(F0), 0.0, float(T_RAISE[1]), 30.0]
    a.face(F0, brows="sad", mouth=0.0, lids=0.4)
    a.face(T_HEAD[1], brows="angry", mouth=0.0, lids=0.15)
    a.face(T_STOP, brows="angry", mouth=0.0, lids=0.3)
    a.face(T_CHOP[1], brows="angry", mouth=0.05, lids=0.1)
    a.life(F0, F1, seed=91021, amount=0.1, gaze=False)
    sfx.at(T_RAISE[0] + 4, "entity/player/attack/sweep", obj=a.rig, vol=0.25, pitch=0.7)

    hb.finish()
    a.finish()

    # ================= камеры (все с +SIDE) =================
    mid = S9.MID
    look.camera_move(cams["A"], [
        (F0, tuple(S9.pt(mid, side=11.0, up=1.5)), tuple(mid + Vector((0, 0, 1.1))), 26),
        (CUT_B - 1, tuple(S9.pt(mid, along=0.4, side=9.8, up=1.4)),
         tuple(mid + Vector((0, 0, 1.15))), 27),
    ], shake=0.01, seed=91030, ease="AUTO")
    look.camera_move(cams["B"], [
        (CUT_B, tuple(S9.pt(hb0, along=3.0, side=1.5, up=1.5)),
         tuple(hb0 + Vector((0, 0, 1.45))), 38),
        (CUT_C - 1, tuple(S9.pt(hb0, along=2.7, side=1.4, up=1.4)),
         tuple(hb0 + Vector((0, 0, 1.3))), 40),
    ], shake=0.012, seed=91031, ease="AUTO")
    cC = S9.pt(dx0, along=0.4, side=1.7, up=0.32)
    look.camera_move(cams["C"], [
        (CUT_C, tuple(cC), tuple(hb0 + Vector((0, 0, 0.7))), 34),
        (T_KICK + 4, tuple(cC), tuple(hb0 + Vector((0, 0, 0.45))), 34),
        (T_KICK + 30, tuple(cC + Vector((0, 0, 0.05))), tuple(S9.pt(rest, along=-3.0, up=0.2)),
         30),
        (CUT_D - 1, tuple(cC + Vector((0, 0, 0.1))), tuple(rest + Vector((0, 0, 0.35))), 28),
    ], shake=0.012, seed=91032, ease="AUTO")
    S5.jolt(cams["C"], T_STOP - 2, amp=0.02, dur=6, seed=91033)
    look.camera_move(cams["D"], [
        (CUT_D, tuple(S9.pt(dx0, along=2.6, side=1.35, up=2.0)),
         tuple(hb0 + Vector((0, 0, 1.15))), 46),
        (F1, tuple(S9.pt(dx0, along=2.4, side=1.3, up=1.95)),
         tuple(hb0 + Vector((0, 0, 1.2))), 48),
    ], shake=0.01, seed=91034, ease="AUTO")
    _ = env, math
    return dict(frames=(F0, F1))
