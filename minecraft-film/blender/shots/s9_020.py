"""s9_020 · Чурбан (9 с = 216 кадров).

A (1–74): сбоку: 1DEX1 приседает, левой рукой поднимает чурбан за край и
   ставит торцом на землю; встаёт, шаг — напротив чурбана.
B (75–150): низко спереди: он смотрит только на Херобрина (в камеру) и, не
   глядя вниз, одним ударом раскалывает чурбан пополам. Половинки по физике
   падают в стороны, щепки.
C (151–216): из-за плеча Херобрина: 1DEX1 медленно поднимает топор и
   наводит на него. Херобрин поднимает меч — вызов принят.
"""

import math

import bpy
from mathutils import Matrix, Quaternion, Vector

from mcfilm import anim, fight, look, particles, physics, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_common as S9

F0, F1 = 1, 216
CUT_B, CUT_C = 75, 151
T_CROUCH = (10, 26)
T_GRAB = 28                  # взял за край
T_SET = (28, 42)             # поднял торцом
T_UP = (46, 58)              # встал
T_STEP = (58, 70)            # шаг напротив чурбана
T_SW = 100                   # удар сверху (кадр раскола ищется по лезвию)
T_POINT = (162, 184)         # наводит топор
AXE_EDGE = Vector((0.20, 0.45, 0.0))     # середина лезвия (оси спрайта топора)
WIDE = S9.WIDE


def build():
    env, cams, view = S9.setup(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=92000, thunder=(118,))
    sc = bpy.context.scene
    hb0, dx0 = S9.HB0, S9.DEX0
    t_hb = S9.heading(hb0, dx0)
    t_dx = S9.heading(dx0, hb0)
    AX, SD = S9.AXIS, S9.SIDE
    L, W = S9.LOG_LEN, S9.LOG_SIDE

    # ================= чурбан: где лёг в s9_010 =================
    q_lie, _ = S9.log_lying(AX)
    q_rest = Quaternion(SD, math.radians(90.0 * 15)) @ q_lie
    c_rest = S9.ground(S9.pt(dx0, along=-0.75)) + Vector((0, 0, W / 2))
    # поднимает левый край (−SIDE) — бревно встаёт на правый торец: поворот
    # вокруг нижнего ребра правого торца (ось — вдоль AXIS)
    piv = c_rest + SD * (L / 2) - Vector((0, 0, W / 2))

    def log_m(beta):
        r = Quaternion(AX, -math.radians(beta))
        c = piv + r @ (c_rest - piv)
        return Matrix.Translation(c) @ (r @ q_rest).to_matrix().to_4x4(), r

    m_up, _ = log_m(90.0)
    c_up = m_up.translation.copy()
    top = c_up.z + L / 2
    print(f"S9_020 чурбан стоит в ({c_up.x:.2f}, {c_up.y:.2f}), верх {top - S9.gz(c_up.x, c_up.y):.2f} м")

    def end_pt(f):
        """Левый верхний край, за который держит рука."""
        t = min(1.0, max(0.0, (f - T_SET[0]) / (T_SET[1] - T_SET[0])))
        t = t * t * (3 - 2 * t)
        _, r = log_m(90.0 * t)
        p0 = c_rest - SD * (L / 2 - 0.06) + Vector((0, 0, W / 2 + 0.02))
        return piv + r @ (p0 - piv)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(hb0), turn=t_hb)
    hb.place(F0, tuple(hb0), turn=t_hb)
    STANDP = fight._add(anim.POSES["stand"], {**WIDE, "chest": (4, 0, 0), "head": (-4, 0, 0),
                                              "arm_up.R": (-14, 0, -20), "arm_lo.R": (-20, 0, 0),
                                              "arm_up.L": (-4, 0, 10)})
    hb.pose(F0, fight._add(STANDP, {"head": (0, 0, 8)}))
    hb.pose(40, fight._add(STANDP, {"head": (8, 0, 10)}), easing="EASE_IN_OUT")
    hb.pose(96, fight._add(STANDP, {"head": (4, 0, 12)}), easing="EASE_IN_OUT")
    hb.pose(122, fight._add(STANDP, {"head": (-2, 0, 0), "chest": (-2, 0, 0)}), easing="EASE_OUT")
    hb.pose(160, fight._add(STANDP, {"head": (-4, 0, 0)}), easing="EASE_IN_OUT")
    HB_GUARD = fight._add(STANDP, {"arm_up.R": (-52, 0, -12), "arm_lo.R": (-56, 0, 0),
                                   "arm_up.L": (-24, 0, 20), "arm_lo.L": (-40, 0, 0),
                                   "chest": (8, 10, 0), "head": (-6, -6, 0),
                                   "leg_up.R": (14, 0, 0), "leg_lo.R": (16, 0, 0)})
    hb.pose(200, HB_GUARD, easing="EASE_IN_OUT")
    hb.pose(F1, fight._add(HB_GUARD, {"chest": (10, 10, 0)}), easing="EASE_IN_OUT")
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.face(F0, brows="angry", lids=0.5, mouth=0.15)
    hb.face(122, brows="angry", lids=0.2, mouth=0.0)
    V.eyes_glow(hb.ch, F0, strength=20.0, start=20.0, dur=1)
    V.eyes_glow(hb.ch, 196, strength=34.0, start=20.0, dur=8)
    hb.life(F0, F1, seed=92020, amount=0.06, blinks=False, gaze=False)
    sfx.mark(hb.rig, 194, "step")
    sfx.at(196, "entity/player/attack/sweep", obj=hb.rig, vol=0.3, pitch=0.6)

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=tuple(dx0), turn=t_dx)
    S7.axe_in_hand_from_start(a, F0)
    a.place(F0, tuple(dx0), turn=t_dx)
    GUARD = fight._add(anim.POSES["guard"], WIDE)
    RAISE = fight._add(GUARD, {"arm_up.R": (-34, 0, -14), "arm_lo.R": (-38, 0, 0),
                               "chest": (2, -8, 0), "head": (-6, 4, 0)})
    OUT = {"arm_up.R": (0, 0, 14)}              # топор чуть в сторону (как в конце s9_010)
    a.pose(F0, fight._add(RAISE, {"head": (-4, -2, 0), "chest": (4, 0, 0), **OUT}))
    a.pose(8, fight._add(RAISE, {"head": (28, 0, 0), "chest": (6, 0, 0), **OUT}),
           easing="EASE_IN_OUT")
    CROUCH = fight._add(anim.POSES["crouch"], {
        "chest": (50, 10, 0), "head": (-6, 0, 0),
        "arm_up.R": (-20, 0, -26), "arm_lo.R": (-44, 0, 0),
        "arm_up.L": (-50, 0, 10), "arm_lo.L": (-10, 0, 0), "drop": 0.45})
    a.pose(T_CROUCH[1], CROUCH, easing="EASE_IN_OUT")
    a.pose(T_SET[1], fight._add(CROUCH, {"chest": (-10, 0, 0), "drop": -0.1}),
           easing="EASE_IN_OUT")
    STANCE = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-18, 0, -8),
                                              "arm_lo.R": (-22, 0, 0), "head": (-4, 0, 0)})
    a.pose(T_UP[1], STANCE, easing="EASE_IN_OUT")
    sfx.mark(a.rig, T_STEP[0] + 4, "step")
    sfx.mark(a.rig, T_STEP[1] - 1, "step")
    a.pose(84, fight._add(STANCE, {"chest": (2, 0, 0), "head": (-6, 0, 0)}), easing="EASE_IN_OUT")
    a.pose(T_SW, fight._add(STANCE, {"chest": (4, 0, 0), "head": (-6, 0, 0)}),
           easing="EASE_IN_OUT")
    # хват по ходу: держит обух вверх, в ударе топор продолжает руку (лезвием вниз)
    a.rig["grip_pref_R"] = [float(F0), 30.0, float(T_CROUCH[0]), 0.0,
                            float(T_SW - 1), 0.0, float(T_SW + 6), 60.0, float(T_SW + 9), 100.0,
                            float(T_SW + 12), 105.0, float(T_SW + 26), 60.0, float(T_SW + 40), 0.0,
                            float(T_POINT[0]), 0.0, float(T_POINT[1]), 40.0]
    sw_end = a.swing(T_SW, "chop", base=STANCE)
    # чурбан низкий: удар уходит ниже обычного — присел, корпус вперёд
    LOW = fight._add(STANCE, {"chest": (34, 0, 0), "arm_up.R": (-36, 0, 18),
                              "arm_lo.R": (-4, 0, 0), "arm_up.L": (-32, 0, -16),
                              "arm_lo.L": (-6, 0, 0), "leg_up.R": (-34, 0, 0),
                              "leg_lo.R": (58, 0, 0), "leg_up.L": (-34, 0, 0),
                              "leg_lo.L": (58, 0, 0), "drop": 1.2})
    a.pose(T_SW + 11, LOW, easing="EASE_OUT")
    # не глядя: голова против наклона корпуса — взгляд на Херобрине
    for f, hx in ((T_SW + 6, -2.0), (T_SW + 9, -26.0), (T_SW + 11, -40.0)):
        a.pose(f, {"head": (hx, 0, 0)}, reset=False)
    hold = fight._add(LOW, {"chest": (-6, 0, 0), "head": (-34, 0, 0), "drop": -0.3})
    a.pose(sw_end, hold, easing="EASE_OUT")
    a.pose(sw_end + 14, hold, easing="EASE_IN_OUT")
    a.pose(146, fight._add(STANCE, {"head": (-6, 0, 0)}), easing="EASE_IN_OUT")
    POINTAXE = fight._add(STANCE, {"arm_up.R": (-86, 0, -6), "arm_lo.R": (-4, 0, 0),
                                   "chest": (0, 10, 0), "head": (-6, -6, 0)})
    a.pose(T_POINT[1], POINTAXE, easing="EASE_IN_OUT")
    a.pose(F1, fight._add(POINTAXE, {"arm_up.R": (-2, 0, 0)}), easing="EASE_IN_OUT")
    a.face(F0, brows="angry", mouth=0.05, lids=0.1)
    a.face(8, brows="angry", mouth=0.0, lids=0.4)
    a.face(T_UP[1], brows="angry", mouth=0.0, lids=0.1)
    a.face(T_SW + 10, brows="angry", mouth=0.3, lids=0.2)
    a.face(T_SW + 24, brows="angry", mouth=0.0, lids=0.1)
    a.life(F0, F1, seed=92021, amount=0.1, gaze=False)
    # пока поднимает — подшагивает вправо-вперёд за концом чурбана (иначе рука
    # не дотянется: верх вставшего чурбана уходит на 0,7 м вправо)
    p_grab = S9.ground(S9.pt(dx0, along=-0.28, side=-0.08))
    p_lift = S9.ground(S9.pt(dx0, along=-0.05, side=0.45))
    a.place(T_CROUCH[0], tuple(dx0))
    a.place(T_GRAB - 2, tuple(p_grab))
    a.place(T_SET[1], tuple(p_lift))
    sfx.mark(a.rig, T_CROUCH[0] + 8, "step")
    sfx.mark(a.rig, T_SET[0] + 6, "step")
    # шаг: место у кадра удара — пока черновое, ниже подгоняется по лезвию
    p_step = S9.ground(S9.pt(dx0, along=0.1, side=0.6))
    a.place(T_STEP[0], tuple(p_lift))
    a.place(T_STEP[1], tuple(p_step))

    hb.finish()
    a.finish()

    # ================= лезвие точно в чурбан =================
    axe = a.axe_hand

    def edge(f):
        sc.frame_set(f)
        return axe.matrix_world @ AXE_EDGE

    # кадр раскола — когда лезвие опускается к верху чурбана
    t_cut, best = None, 9.0
    for f in range(T_SW + 6, T_SW + 16):
        dz = edge(f).z - (top + 0.03)
        if dz <= 0.0:
            t_cut = f
            break
        if dz < best:
            best, t_cut = dz, f
    e = edge(t_cut)
    shift = Vector((c_up.x - e.x, c_up.y - e.y, 0.0))
    # сдвиг ног с кадра шага (вся поза — та же, лезвие сдвигается так же)
    p2 = p_step + shift
    p2.z = S9.gz(p2.x, p2.y)
    for f in (T_STEP[1],):
        a.place(f, tuple(p2))
    for fc in a._fc.values():
        fc.update()
    # кисть ведём так, чтобы лезвие пришло в верх чурбана и вошло в него
    goals = {t_cut - 1: top + 0.14, t_cut: top - 0.02, t_cut + 1: top - 0.07}
    for _it in range(4):
        want = {}
        for f, gzv in goals.items():
            e_f = edge(f)
            h_f = fight.hand_point(a, "R", f)
            want[f] = h_f + (Vector((c_up.x, c_up.y, gzv)) - e_f)
        fight.reach(a, "R", sorted(want), lambda f: want[f], ease_in=3)
    e2 = edge(t_cut)
    print(f"S9_020 раскол на {t_cut}: лезвие {e2.z - top:+.3f} м от верха, "
          f"мимо центра {(e2 - c_up).xy.length:.3f} м; шаг на {shift.length:.2f} м")

    # чурбан: лежит, левый край поднят рукой, стоит
    log = S9.log_chunk("GateLog")
    k = S9.Keyer(log)
    for f in range(F0, t_cut):
        t = min(1.0, max(0.0, (f - T_SET[0]) / (T_SET[1] - T_SET[0])))
        t = t * t * (3 - 2 * t)
        m, _ = log_m(90.0 * t)
        k(f, m)
    S5.key_visible(log, F0, True)
    S5.key_visible(log, t_cut, False)
    sfx.at(T_GRAB, "dig/wood", pos=tuple(c_rest), vol=0.3, pitch=1.2)
    sfx.at(T_SET[1], "dig/wood", pos=tuple(c_up), vol=0.7, pitch=0.8)
    # толкает край, пока чурбан не перевалит за середину (дальше он встаёт сам,
    # под своим весом) — дальше рука не дотянется из приседа, отпускает
    miss = fight.reach(a, "L", list(range(T_GRAB - 2, T_SET[0] + 9)), end_pt)
    print(f"S9_020 левая рука у края чурбана, промах {miss:.3f} м")

    # половинки разлетаются по физике
    ha, hb_ = S9.log_halves("GateLogHalf")
    r_up = m_up.to_quaternion()
    for half, sgn, sd in ((ha, -1, 1), (hb_, 1, 2)):
        off = r_up @ Vector((sgn * 2.5 / 16, 0, 0))
        S5.key_visible(half, F0, False)
        S5.key_visible(half, t_cut, True)
        kh = S9.Keyer(half)
        kh(t_cut - 1, Matrix.Translation(c_up + off) @ r_up.to_matrix().to_4x4())
        v0 = off.normalized() * 1.4 + Vector((0, 0, 0.6)) - AX * 0.3
        w0 = AX * (-sgn * 4.2) + Vector((0, 0, sgn * 0.6))
        rest = physics.simulate(half, t_cut, c_up + off, r_up, v0, w0, sound="dig/wood",
                                vol=0.6, seed=92030 + sd)
        print(f"S9_020 половинка {sgn:+d} легла к кадру {rest}")
    particles.burst("Chips", tuple(c_up + Vector((0, 0, L / 2))), t_cut, kind="chip",
                    count=14, speed=(1.0, 2.6), life=(10, 20), size=(0.07, 0.04),
                    gravity=-6.0, camera=view, seed=92031, radius=0.1)
    S9.splash("CutSplash", c_up, t_cut + 1, count=12, seed=92032, view=view)
    sfx.at(t_cut, "dig/wood", pos=tuple(c_up), vol=1.0, pitch=0.6)
    sfx.at(t_cut, "entity/player/attack/strong", pos=tuple(c_up), vol=0.8, pitch=0.9)

    # ================= камеры (с +SIDE) =================
    look.camera_move(cams["A"], [
        (F0, tuple(S9.pt(dx0, along=-0.7, side=3.9, up=1.2)),
         tuple(S9.pt(dx0, along=-0.5, side=0.3, up=0.75)), 32),
        (CUT_B - 1, tuple(S9.pt(dx0, along=-0.9, side=3.5, up=1.05)),
         tuple(S9.pt(p2, along=-0.4, up=0.8)), 32),
    ], shake=0.01, seed=92040, ease="AUTO")
    look.camera_move(cams["B"], [
        (CUT_B, tuple(S9.pt(c_up, along=-1.9, side=1.1, up=0.3)),
         tuple(S9.pt(p2, up=1.2)), 26),
        (CUT_C - 1, tuple(S9.pt(c_up, along=-1.75, side=1.0, up=0.28)),
         tuple(S9.pt(p2, up=1.1)), 26),
    ], shake=0.012, seed=92041, ease="AUTO")
    S5.jolt(cams["B"], t_cut, amp=0.04, dur=8, seed=92042)
    look.camera_move(cams["C"], [
        (CUT_C, tuple(S9.pt(hb0, along=-1.5, side=0.85, up=1.75)),
         tuple(p2 + Vector((0, 0, 1.0))), 44),
        (F1, tuple(S9.pt(hb0, along=-1.35, side=0.8, up=1.72)),
         tuple(p2 + Vector((0, 0, 1.15))), 48),
    ], shake=0.01, seed=92043, ease="AUTO")
    _ = env
    return dict(frames=(F0, F1))
