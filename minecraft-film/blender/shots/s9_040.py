"""s9_040 · Засада (6 с = 144 кадра). Фаза 1 «Земля».

A (1–40): сбоку-спереди: за спиной у 1DEX1 воронка; из неё вылетает
   Херобрин — летит над травой, кулак вперёд. 1DEX1 чувствует, кувырок
   вперёд под ударом — кулак проходит над ним, Херобрин приземляется.
B (41–96): сбоку, двое: 1DEX1 разворачивается с ударом топора, Херобрин
   подставляет меч — сталь о сталь: искры, белая вспышка на весь кадр.
   Сцепились, давят друг на друга.
C (97–144): ближе, снизу: лица над скрещенным оружием; рывок — расходятся.
"""

import math

from mathutils import Vector

from mcfilm import anim, fight, look, particles, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_186 as P186
from shots import s9_common as S9

F0, F1 = 1, 144
CUT_B, CUT_C = 41, 97
T_OUT = 12                   # вылетел из воронки
T_ROLL = 17                  # 1DEX1 ныряет в кувырок
T_HB_LAND = 30
T_SLASH = 36                 # разворот с ударом
T_CLASH = 43
T_SPLIT = 128                # рывок — расходятся
WIDE = S9.WIDE


def build():
    env, cams, view = S9.setup(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=94000)
    AX, SD = S9.AXIS, S9.SIDE
    stop, pb = S9.DEX_STOP, S9.PORT_BACK
    t_dx = S9.heading(stop, S9.HB0)          # смотрит к −AXIS
    t_back = S9.near(t_dx + 180.0, t_dx)

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=tuple(stop), turn=t_dx)
    S7.axe_in_hand_from_start(a, F0)
    a.place(F0, tuple(stop), turn=t_dx)
    GUARD = fight._add(anim.POSES["guard"], WIDE)
    a.pose(F0, fight._add(GUARD, {"head": (-4, 22, 0), "chest": (4, 5, 0)}))
    a.pose(T_ROLL - 6, fight._add(GUARD, {"head": (-4, 30, 0), "chest": (4, 8, 0)}),
           easing="EASE_IN_OUT")
    a.look(T_ROLL - 8, 1)
    a.look(T_ROLL - 4, 0)
    a.face(T_ROLL - 5, brows="up", mouth=0.1, lids=0.0)
    f_r = a.roll(T_ROLL, dist=2.6, dur=14)
    p_r = Vector(a._loc)
    # из кувырка — разворот на 180° с ударом наотмашь
    a.place(T_SLASH - 2, turn=t_dx)
    a.place(T_CLASH, turn=t_back)
    a.swing(T_SLASH, "slash", base=GUARD, speed=1.2)
    # сцепка: правая вперёд на высоте плеча, топор продолжает руку (хват
    # grip_pref_R ниже) и давит в вертикальный клинок Херобрина
    BIND = fight._add(GUARD, {"arm_up.R": (-86, 0, 10), "arm_lo.R": (-22, 0, 0),
                              "arm_up.L": (-70, 0, -24), "arm_lo.L": (-50, 0, 0),
                              "chest": (16, -6, 0), "head": (-14, 0, 0),
                              "leg_up.L": (-26, 0, 0), "leg_lo.L": (20, 0, 0),
                              "leg_up.R": (24, 0, 0), "leg_lo.R": (10, 0, 0)})
    a.pose(T_CLASH + 2, BIND, easing="EASE_OUT")
    # давят друг на друга: покачивание вокруг сцепки (_add прибавляет к BIND —
    # раньше тут стояли целые углы, и корпус уходил вперёд на 34°, кисть с
    # топором — к лицу)
    for k, f in enumerate(range(T_CLASH + 10, T_SPLIT - 4, 8)):
        a.pose(f, fight._add(BIND, {"chest": (2 * (k % 2), 0, 0),
                                    "arm_lo.R": (4 - 4 * (k % 2), 0, 0)}), easing="EASE_IN_OUT")
    a.pose(T_SPLIT, fight._add(GUARD, {"chest": (-6, 0, 0), "head": (-6, 0, 0)}), easing="EASE_OUT")
    a.place(T_SPLIT - 1, tuple(p_r))
    p_end = S9.P40_DEX                        # отскок назад (от Херобрина, к −AXIS)
    a.place(T_SPLIT + 8, tuple(p_end))
    a.pose(F1, fight._add(GUARD, {"chest": (6, 0, 0)}), easing="EASE_IN_OUT")
    sfx.mark(a.rig, T_SPLIT + 4, "step")
    a.rig["grip_pref_R"] = [float(F0), 0.0, float(T_CLASH), 0.0, float(T_CLASH + 4), 95.0,
                            float(T_SPLIT - 2), 95.0, float(T_SPLIT + 4), 0.0]
    a.face(f_r, brows="angry", mouth=0.3, lids=0.1)
    a.face(T_CLASH + 4, brows="angry", mouth=0.6, lids=0.4)
    a.face(T_SPLIT + 6, brows="angry", mouth=0.1, lids=0.1)
    a.life(F0, F1, seed=94010, amount=0.1, gaze=False)

    # ================= Херобрин: из воронки — удар кулаком =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(S9.ground(pb)), turn=t_dx)
    S5.hide_from(hb, F0 + 1)
    S5.show_from(hb, T_OUT)
    p_land = S9.ground(stop - AX * 1.0)
    p_out = pb - Vector((0, 0, 1.05))                     # ноги, когда тело в воронке
    PUNCH = fight._add(anim.POSES["stand"], {
        "arm_up.L": (-92, 0, -6), "arm_lo.L": (0, 0, 0), "arm_up.R": (-20, 0, -40),
        "arm_lo.R": (-30, 0, 0), "chest": (-6, 18, 0), "head": (-36, 0, 0),
        "leg_up.R": (30, 0, 0), "leg_lo.R": (60, 0, 0), "leg_up.L": (10, 0, 0),
        "leg_lo.L": (20, 0, 0)})
    hb.pose(F0, PUNCH)
    n = T_HB_LAND - T_OUT
    for k in range(n + 1):
        u = k / n
        p = p_out.lerp(p_land, u)
        p.z = p_out.z + (p_land.z - p_out.z) * u * u
        hb.place(T_OUT + k, tuple(p), turn=t_dx, interp="LINEAR")
    hb.tilt(T_OUT, 62.0, 0.0)
    hb.tilt(T_HB_LAND - 6, 50.0, 0.0)
    hb.tilt(T_HB_LAND, 0.0, 0.0)
    hb.free(T_OUT, T_HB_LAND - 1)           # кадр посадки — уже на опоре
    HB_LANDP = fight._add(anim.POSES["crouch"], {"chest": (20, 0, 0), "head": (-14, 0, 0),
                                                 "arm_up.R": (-40, 0, -30), "arm_lo.R": (-40, 0, 0),
                                                 "arm_up.L": (-30, 0, 30), "drop": 0.4})
    hb.pose(T_HB_LAND, HB_LANDP, easing="EASE_IN")
    hb.place(T_HB_LAND + 6, tuple(S9.ground(p_land - AX * 0.5)), interp="BEZIER")
    p_hb = S9.ground(p_land - AX * 0.5)
    hb._loc = tuple(p_hb)
    t_hb = S9.heading(p_hb, p_r)
    hb.place(T_HB_LAND + 4, turn=t_dx)
    hb.place(T_CLASH - 2, turn=S9.near(t_hb, t_dx))
    HB_BLOCK = fight._add(anim.POSES["stand"], {
        **WIDE, "arm_up.R": (-84, 0, -2), "arm_lo.R": (-52, 0, 0),
        "arm_up.L": (-60, 0, 20), "arm_lo.L": (-60, 0, 0), "chest": (14, 8, 0),
        "head": (-14, 0, 0), "leg_up.R": (26, 0, 0), "leg_lo.R": (12, 0, 0),
        "leg_up.L": (-22, 0, 0), "leg_lo.L": (18, 0, 0)})
    hb.pose(T_CLASH - 2, HB_BLOCK, easing="EASE_OUT")
    for k, f in enumerate(range(T_CLASH + 6, T_SPLIT - 4, 8)):
        hb.pose(f, fight._add(HB_BLOCK, {"chest": (2 * ((k + 1) % 2), 0, 0)}),
                easing="EASE_IN_OUT")
    hb.pose(T_SPLIT, fight._add(HB_BLOCK, {"chest": (-4, 0, 0), "arm_up.L": (30, 0, 0)}),
            easing="EASE_OUT")
    hb.place(T_SPLIT - 1, tuple(p_hb))
    hb.place(T_SPLIT + 8, tuple(S9.P40_HB))
    hb.pose(F1, fight._add(HB_BLOCK, {"chest": (6, 4, 0)}), easing="EASE_IN_OUT")
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.face(F0, brows="angry", lids=0.2, mouth=0.2)
    hb.face(T_CLASH + 4, brows="angry", lids=0.4, mouth=0.0)
    V.eyes_glow(hb.ch, F0, strength=30.0, start=30.0, dur=1)
    V.eyes_glow(hb.ch, T_CLASH, strength=40.0, start=30.0, dur=3)
    V.eyes_glow(hb.ch, T_CLASH + 12, strength=26.0, start=40.0, dur=10)
    hb.life(T_HB_LAND, F1, seed=94011, amount=0.05, blinks=False, gaze=False)
    sfx.at(T_OUT, "portal/trigger", pos=tuple(pb), vol=0.5, pitch=1.6)
    sfx.at(T_OUT + 4, "entity/player/attack/sweep", obj=hb.rig, vol=0.7, pitch=0.8)
    sfx.at(T_HB_LAND, "damage/fallsmall", obj=hb.rig, vol=0.8)
    S5.portal("BackVortex", tuple(pb), S9.heading(pb, stop), -30, f_close=T_OUT + 8,
              radius=1.25, depth=1.5, spin=0.45, seed=93013, light=500.0, sound=False)
    particles.burst("HbOut", tuple(pb), T_OUT, kind="portal", count=20, speed=(1.5, 3.5),
                    life=(12, 22), size=(0.1, 0.04), gravity=0.0, camera=view, seed=94012)

    hb.finish()
    a.finish()

    # тела не входят друг в друга (check_bodies): в полёте над кувырком
    # Херобрин выше, в сцепке — дальше по оси (оружие всё ещё скрещено)
    import bpy
    from mcfilm import hitbox
    sc = bpy.context.scene
    P186._BODIES["bl"] = hitbox.boxes(hitbox.bodies())
    every = tuple(hb.rig.pose.bones.keys())

    def worst(f0, f1):
        o = 0.0
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            o = max(o, P186.depth(hb, every, a))
        return o

    up = 0.0
    for _ in range(6):
        o = worst(T_ROLL, T_HB_LAND - 2)
        if o <= 0.008:
            break
        P186.shift_from(hb, Vector((0.0, 0.0, o + 0.01)), T_OUT + 2, T_ROLL + 1,
                        back=(T_ROLL + 9, T_HB_LAND - 1))
        up += o + 0.01
    o_fly = o
    away_d = (p_hb - p_r).xy.to_3d().normalized()
    away = 0.0
    for _ in range(8):
        o = worst(T_CLASH - 4, T_SPLIT + 2)
        if o <= 0.008:
            break
        P186.shift_from(hb, away_d * (o + 0.01), T_HB_LAND + 2, T_CLASH - 4,
                        back=(T_SPLIT, T_SPLIT + 8))
        away += o + 0.01
    print(f"S9_040 Херобрин: над кувырком выше на {up:.3f} м (вход {o_fly:.3f}), "
          f"в сцепке дальше на {away:.3f} м (вход {o:.3f})")

    # брызги: кувырок, посадка Херобрина, шаги в сцепке
    S9.splash("RollIn", stop, T_ROLL + 3, count=14, seed=94020, view=view)
    S9.splash("RollOut", p_r, f_r - 6, count=14, seed=94021, view=view)
    S9.splash("HbLand", p_land, T_HB_LAND, count=22, seed=94022, view=view)
    # сталь о сталь — там, где сошлись лезвие топора и клинок
    # (после разведения тел: между кулаками, чуть выше — где сошлись лезвия)
    sc.frame_set(T_CLASH + 2)
    fist_a = a.rig.matrix_world @ a.rig.pose.bones["arm_lo.R"].tail
    fist_h = hb.rig.matrix_world @ hb.rig.pose.bones["arm_lo.R"].tail
    sc_p = fist_a.lerp(fist_h, 0.5) + Vector((0, 0, 0.3))
    S9.clash("Clash", sc_p, T_CLASH, seed=94023, view=view, flash=1.6)
    S9.white_flash(cams["B"], T_CLASH, hold=1, fade=9)
    for k, f in enumerate((70, 92, 112)):
        S9.clash(f"Grind{k}", sc_p + Vector((0, 0, 0.05 * k)), f, seed=94030 + k, view=view,
                 flash=0.3)
    sfx.at(T_SPLIT, "entity/player/attack/knockback", pos=tuple(sc_p), vol=0.6)

    # ================= камеры (с +SIDE) =================
    look.camera_move(cams["A"], [
        (F0, tuple(S9.pt(stop, along=-1.8, side=4.6, up=1.35)),
         tuple(S9.pt(stop, along=1.4, up=1.3)), 26),
        (CUT_B - 1, tuple(S9.pt(stop, along=-2.0, side=4.3, up=1.2)),
         tuple(S9.pt(stop, along=-0.6, up=0.9)), 26),
    ], shake=0.015, seed=94040, ease="AUTO")
    S5.jolt(cams["A"], T_OUT, amp=0.05, dur=8, seed=94041)
    mid = S9.ground(p_r.lerp(p_hb, 0.5))
    look.camera_move(cams["B"], [
        (CUT_B, tuple(S9.pt(mid, side=3.6, up=1.35)), tuple(mid + Vector((0, 0, 1.2))), 30),
        (CUT_C - 1, tuple(S9.pt(mid, along=0.2, side=3.2, up=1.3)),
         tuple(mid + Vector((0, 0, 1.25))), 32),
    ], shake=0.015, seed=94042, ease="AUTO")
    S5.jolt(cams["B"], T_CLASH, amp=0.08, dur=10, seed=94043)
    look.camera_move(cams["C"], [
        (CUT_C, tuple(S9.pt(mid, along=0.3, side=1.8, up=0.95)),
         tuple(mid + Vector((0, 0, 1.45))), 30),
        (F1, tuple(S9.pt(mid, along=0.2, side=2.2, up=1.0)),
         tuple(mid + Vector((0, 0, 1.35))), 28),
    ], shake=0.015, seed=94044, ease="AUTO")
    S5.jolt(cams["C"], T_SPLIT, amp=0.05, dur=8, seed=94045)
    _ = env, math
    return dict(frames=(F0, F1))
