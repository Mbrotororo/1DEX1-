"""s9_030 · Навстречу (7 с = 168 кадров). Фаза 1 «Земля».

A (1–46): камера над самой травой рядом с ногами 1DEX1: стоят под ливнем —
   и он срывается с места, бежит, из-под ботинок летят брызги.
B (47–100): общий сбоку: оба бегут навстречу. Перед Херобрином
   раскрывается воронка — он ныряет в неё головой вперёд и пропадает
   прямо перед лицом 1DEX1, воронка схлопывается. 1DEX1 тормозит, скользя
   по мокрой траве.
C (101–168): 1DEX1 один под ливнем. Голова поворачивается влево-вправо,
   зрачки бегают. За спиной у него, в глубине кадра, тихо раскрывается
   вторая воронка.
"""

import math

from mathutils import Vector

from mcfilm import anim, fight, look, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_common as S9

F0, F1 = 1, 168
CUT_B, CUT_C = 47, 101
T_RUN = 34                   # оба срываются
T_POPEN = 34                 # воронка перед Херобрином
T_DIVE = 50                  # прыжок в неё
T_GONE = 58
T_BACK_OPEN = 146            # воронка у 1DEX1 за спиной (s9_040 — оттуда удар)
WIDE = S9.WIDE


def build():
    env, cams, view = S9.setup(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=93000, thunder=(120,))
    hb0, dx0, stop = S9.HB0, S9.DEX0, S9.DEX_STOP
    AX, SD = S9.AXIS, S9.SIDE
    t_hb = S9.heading(hb0, dx0)
    t_dx = S9.heading(dx0, hb0)

    # ================= Херобрин: разбег и нырок =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(hb0), turn=t_hb)
    hb.place(F0, tuple(hb0), turn=t_hb)
    HB_GUARD = fight._add(anim.POSES["stand"], {
        **WIDE, "arm_up.R": (-52, 0, -12), "arm_lo.R": (-56, 0, 0),
        "arm_up.L": (-24, 0, 20), "arm_lo.L": (-40, 0, 0),
        "chest": (18, 10, 0), "head": (-6, -6, 0),
        "leg_up.R": (14, 0, 0), "leg_lo.R": (16, 0, 0)})
    hb.pose(F0, HB_GUARD)
    hb.pose(T_RUN - 2, fight._add(HB_GUARD, {"chest": (24, 6, 0), "drop": 0.6}), easing="EASE_IN")
    p_take = S9.ground(hb0 + AX * 2.0)
    f_run = hb.walk(T_RUN, [tuple(hb0), tuple(p_take)], speed=5.5, hold_item=True, ease=0.2)
    # нырок головой вперёд: корпус ложится, руки вперёд, ноги вытянуты
    DIVE = fight._add(anim.POSES["stand"], {
        "arm_up.R": (-170, 0, 6), "arm_lo.R": (-6, 0, 0),
        "arm_up.L": (-170, 0, -6), "arm_lo.L": (-6, 0, 0),
        "head": (-30, 0, 0), "leg_up.R": (14, 0, 0), "leg_up.L": (8, 0, 0)})
    t0 = max(f_run, T_DIVE - 4)
    hb.pose(t0, fight._add(HB_GUARD, {"chest": (30, 0, 0), "drop": 1.0}), easing="EASE_IN")
    hb.place(T_DIVE - 1, tuple(p_take), turn=t_hb)
    hb.tilt(T_DIVE - 1, 0.0, 0.0)
    pd = S9.PORT_DIVE
    for k in range(1, T_GONE - T_DIVE + 2):
        u = k / (T_GONE - T_DIVE + 1)
        # ноги — на 1,1 м вперёд; руки и голова к T_GONE уже в воронке
        p = p_take.lerp(p_take + AX * 1.1, u)
        p.z += 0.45 * math.sin(math.pi * min(1.0, u * 1.3))
        hb.place(T_DIVE - 1 + k, tuple(p), interp="LINEAR")
    hb.tilt(T_DIVE + 4, 80.0, 0.0)
    hb.pose(T_DIVE + 3, DIVE, easing="EASE_OUT")
    hb.free(T_DIVE, T_GONE + 2)
    S5.hide_from(hb, T_GONE)
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.face(F0, brows="angry", lids=0.2, mouth=0.0)
    V.eyes_glow(hb.ch, F0, strength=28.0, start=28.0, dur=1)
    hb.life(F0, T_GONE, seed=93010, amount=0.05, blinks=False, gaze=False)
    S5.portal("DiveVortex", tuple(pd), S9.heading(pd, hb0), T_POPEN, f_close=T_GONE + 1,
              radius=1.25, depth=0.9, spin=0.45, seed=93011)
    particles.burst("HbIn", tuple(pd), T_GONE, kind="portal", count=18, speed=(1.0, 3.0),
                    life=(12, 22), size=(0.1, 0.04), gravity=0.0, camera=view, seed=93012)
    sfx.at(T_GONE, "portal/travel", pos=tuple(pd), vol=0.35, pitch=1.6, dur=1.2)
    sfx.at(T_DIVE, "entity/player/attack/sweep", obj=hb.rig, vol=0.4, pitch=0.7)

    # ================= 1DEX1: разбег, торможение, озирается =================
    a = S7.dex(frame=F0, loc=tuple(dx0), turn=t_dx)
    S7.axe_in_hand_from_start(a, F0)
    a.place(F0, tuple(dx0), turn=t_dx)
    GUARD = fight._add(anim.POSES["guard"], WIDE)
    POINTAXE = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-88, 0, -6),
                                                "arm_lo.R": (-4, 0, 0), "chest": (0, 10, 0),
                                                "head": (-6, -6, 0)})
    a.pose(F0, POINTAXE)
    a.pose(10, fight._add(POINTAXE, {"arm_up.R": (-2, 0, 0)}), easing="EASE_IN_OUT")
    a.pose(24, GUARD, easing="EASE_IN_OUT")
    a.pose(T_RUN - 3, fight._add(GUARD, {"chest": (26, 0, 0), "drop": 0.8}), easing="EASE_IN")
    # бежит до точки в 0,9 м ДО остановки и доскальзывает вперёд (к Херобрину)
    f_stop = a.walk(T_RUN, [tuple(dx0), tuple(S9.ground(stop + AX * 0.9))], speed=6.2,
                    hold_item=True, ease=0.15)
    # скользит, тормозя: корпус назад, нога вперёд
    SKID = fight._add(anim.POSES["crouch"], {
        "chest": (-6, 0, 0), "head": (6, 0, 0), "leg_up.L": (-40, 0, 0), "leg_lo.L": (20, 0, 0),
        "leg_up.R": (20, 0, 0), "leg_lo.R": (50, 0, 0),
        "arm_up.R": (-50, 0, -30), "arm_lo.R": (-40, 0, 0), "arm_up.L": (-40, 0, 40),
        "drop": 0.6})
    a.pose(f_stop, SKID, easing="EASE_OUT")
    a.place(f_stop + 8, tuple(stop), interp="BEZIER")
    a.pose(f_stop + 10, fight._add(SKID, {"chest": (6, 0, 0)}), easing="EASE_IN_OUT")
    a._loc = tuple(stop)
    a.pose(f_stop + 22, GUARD, easing="EASE_IN_OUT")
    S9.splash("Skid", stop + AX * 0.4, f_stop + 2, count=22, seed=93020, view=view)
    sfx.at(f_stop + 1, "dig/wet_grass", obj=a.rig, vol=0.9, pitch=0.9)
    sfx.at(f_stop + 5, "dig/wet_grass", obj=a.rig, vol=0.6, pitch=0.8)
    # бег: брызги под ногами
    for k, f in enumerate(range(T_RUN + 4, f_stop, 4)):
        p = S9.root(a, f)
        S9.splash(f"Run{k}", p, f, count=6, size=(0.08, 0.2), seed=93030 + k, view=view)
    # где он — озирается: голова влево-вправо, зрачки бегают
    look_keys = [(108, 0, 0), (118, 0, 38), (128, 0, 34), (136, 0, -40), (146, 0, -36),
                 (154, 0, 6), (162, 0, 22)]
    for f, hx, hy in look_keys:
        a.pose(f, fight._add(GUARD, {"head": (hx - 4, hy, 0), "chest": (4, hy * 0.25, 0)}),
               easing="EASE_IN_OUT")
    for f, s in ((112, 1), (120, 1), (126, 0), (132, -1), (140, -1), (148, 0), (152, 1),
                 (158, -1), (164, 1)):
        a.look(f, s)
    a.rig["grip_pref_R"] = [float(F0), 40.0, float(T_RUN), 0.0]
    a.face(F0, brows="angry", mouth=0.0, lids=0.1)
    a.face(T_RUN, brows="angry", mouth=0.4, lids=0.1)
    a.face(f_stop + 4, brows="up", mouth=0.1, lids=0.0)
    a.face(118, brows="angry", mouth=0.0, lids=0.15)
    a.life(F0, F1, seed=93021, amount=0.1, gaze=False)
    sfx.at(T_RUN, "entity/player/attack/sweep", obj=a.rig, vol=0.2, pitch=0.6)

    hb.finish()
    # в конце нырка (тело уже лёгло) ноги не задевают траву
    hb.lift_contact(T_DIVE, T_GONE, smooth=1)
    a.finish()

    # вторая воронка — у него за спиной, в глубине кадра C
    pb = S9.PORT_BACK
    S5.portal("BackVortex", tuple(pb), S9.heading(pb, stop), T_BACK_OPEN, radius=1.25,
              depth=1.5, spin=0.45, seed=93013, light=500.0)

    # ================= камеры (с +SIDE) =================
    keysA = []
    # A: низко за спиной 1DEX1 — впереди Херобрин, между ними открывается воронка
    for f in list(range(F0, CUT_B, 3)) + [CUT_B - 1]:
        p = S9.root(a, f)
        p.z = S9.gz(p.x, p.y)
        cam = p + AX * 2.6 + SD * 0.9 + Vector((0, 0, 0.9))
        cam.z = max(cam.z, S9.gz(cam.x, cam.y) + 0.5)
        keysA.append((f, tuple(cam), tuple(p - AX * 4.0 + Vector((0, 0, 1.0))), 24))
    look.camera_move(cams["A"], keysA, shake=0.02, seed=93040, ease="AUTO")
    mid = S9.MID
    look.camera_move(cams["B"], [
        (CUT_B, tuple(S9.pt(mid, along=-1.2, side=8.5, up=1.3)),
         tuple(S9.pt(mid, along=-1.2, up=1.0)), 24),
        (CUT_C - 1, tuple(S9.pt(mid, along=-0.6, side=8.0, up=1.25)),
         tuple(S9.pt(mid, along=-0.6, up=1.0)), 25),
    ], shake=0.012, seed=93041, ease="AUTO")
    # C: спереди-сбоку, по пояс; воронка за спиной — над его плечом
    look.camera_move(cams["C"], [
        (CUT_C, tuple(S9.pt(stop, along=-2.6, side=1.1, up=1.55)),
         tuple(S9.pt(stop, along=0.6, up=1.45)), 40),
        (F1, tuple(S9.pt(stop, along=-2.3, side=0.95, up=1.5)),
         tuple(S9.pt(stop, along=0.8, up=1.5)), 42),
    ], shake=0.01, seed=93042, ease="AUTO")
    _ = env
    return dict(frames=(F0, F1))
