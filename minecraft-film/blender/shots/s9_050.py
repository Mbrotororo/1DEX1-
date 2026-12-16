"""s9_050 · Четыре удара (8 с = 192 кадра). Фаза 1 «Земля».

A (1–76): сбоку, двое: четыре быстрых удара — Херобрин режет, рубит сверху,
   1DEX1 отвечает наотмашь, Херобрин колет — всё отбито, искры. Херобрин
   теснит его.
B (77–130): ближе: Херобрин левой хватает 1DEX1 за запястье, выворачивает,
   вырывает топор и не глядя швыряет в сторону — топор кувыркается и падает
   в траву (физика).
C (131–192): удар ногой в прыжке в грудь: 1DEX1 отлетает, два кувырка назад,
   тормозит на одном колене и скользит по мокрой траве. Худи уже в грязи.
"""

import math

from mathutils import Vector

from mcfilm import anim, character, fight, look, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_common as S9

F0, F1 = 1, 192
CUT_B, CUT_C = 77, 131
T_B1, T_B2, T_B3, T_B4 = 8, 20, 34, 46     # начала ударов
F_GRAB, F_TAKE, F_THROW = 88, 98, 108
T_JUMP, T_KICK = 133, 140
WIDE = S9.WIDE


def build():
    env, cams, view = S9.setup(F0, F1, "ABC", [F0, CUT_B, CUT_C], seed=95000, thunder=(150,))
    AX, SD = S9.AXIS, S9.SIDE
    pd, ph = S9.P40_DEX, S9.P40_HB
    t_d = S9.heading(pd, ph)
    t_h = S9.heading(ph, pd)

    # ================= Херобрин =================
    hb = S5.villain("herobrine", frame=F0, loc=tuple(ph), turn=t_h)
    hb.place(F0, tuple(ph), turn=t_h)
    HB_ST = fight._add(anim.POSES["stand"], {
        **WIDE, "arm_up.R": (-52, 0, -12), "arm_lo.R": (-56, 0, 0),
        "arm_up.L": (-24, 0, 20), "arm_lo.L": (-40, 0, 0),
        "chest": (14, 8, 0), "head": (-10, -6, 0),
        "leg_up.R": (14, 0, 0), "leg_lo.R": (16, 0, 0)})
    hb.pose(F0, fight._add(HB_ST, {"chest": (6, 4, 0)}))
    # теснит: по полшага вперёд на каждый удар
    adv = [ph]
    for k, f in enumerate((T_B1 - 2, T_B2 - 2, T_B4 - 2)):
        p = S9.ground(adv[-1] - AX * 0.38)
        hb.place(f, tuple(adv[-1]))
        hb.place(f + 5, tuple(p))
        sfx.mark(hb.rig, f + 3, "step")
        adv.append(p)
    hb._loc = tuple(adv[-1])
    hb.swing(T_B1, "slash", base=HB_ST, speed=1.3)
    hb.swing(T_B2, "chop", base=HB_ST, speed=1.3)
    # третий — отбивает удар 1DEX1: клинок вертикально перед собой
    HB_PAR = fight._add(HB_ST, {"arm_up.R": (-66, 0, 26), "arm_lo.R": (-70, 0, 0),
                                "chest": (8, -10, 0)})
    hb.pose(T_B3 + 2, HB_PAR, easing="EASE_OUT")
    hb.pose(T_B3 + 10, HB_ST, easing="EASE_IN_OUT")
    hb.swing(T_B4, "thrust", base=HB_ST, speed=1.2)
    hb.pose(T_B4 + 14, HB_ST, easing="EASE_IN_OUT")

    # ================= 1DEX1 =================
    a = S7.dex(frame=F0, loc=tuple(pd), turn=t_d)
    S7.axe_in_hand_from_start(a, F0)
    a.place(F0, tuple(pd), turn=t_d)
    GUARD = fight._add(anim.POSES["guard"], WIDE)
    a.pose(F0, fight._add(GUARD, {"chest": (6, 0, 0)}))
    # топор вертикально справа-впереди (кулак у лица заводил лезвие в голову)
    PAR_R = fight._add(GUARD, {"arm_up.R": (-62, 0, 20), "arm_lo.R": (2, 0, 0),
                               "chest": (6, 16, 0), "head": (-4, -8, 0), "drop": 0.3})
    PAR_HI = fight._add(GUARD, {"arm_up.R": (-150, 0, 34), "arm_lo.R": (-52, 0, 0),
                                "arm_up.L": (-140, 0, -30), "arm_lo.L": (-60, 0, 0),
                                "chest": (4, 0, 0), "head": (-18, 0, 0),
                                "leg_up.R": (-26, 0, 0), "leg_lo.R": (44, 0, 0),
                                "leg_up.L": (-26, 0, 0), "leg_lo.L": (44, 0, 0), "drop": 0.9})
    PAR_L = fight._add(GUARD, {"arm_up.R": (-70, 0, 36), "arm_lo.R": (-40, 0, 0),
                               "chest": (8, -22, 0), "head": (-6, 10, 0)})
    hits = []
    i1 = T_B1 + 6
    a.pose(i1 - 3, PAR_R, easing="EASE_OUT")
    hits.append(i1)
    i2 = T_B2 + 7
    a.pose(i2 - 3, PAR_HI, easing="EASE_OUT")
    a.pose(i2 + 3, fight._add(PAR_HI, {"drop": 0.4}), easing="EASE_IN_OUT")
    hits.append(i2)
    a.pose(T_B3 - 2, GUARD, easing="EASE_IN_OUT")
    a.swing(T_B3, "slash", base=GUARD, speed=1.3)
    hits.append(T_B3 + 5)
    i4 = T_B4 + 4
    a.pose(i4 - 2, PAR_L, easing="EASE_OUT")
    a.pose(i4 + 8, GUARD, easing="EASE_IN_OUT")
    hits.append(i4)
    # отходит под натиском
    back = [pd]
    for f in (i1, i2, i4):
        p = S9.ground(back[-1] - AX * 0.3)
        a.place(f - 1, tuple(back[-1]))
        a.place(f + 5, tuple(p))
        sfx.mark(a.rig, f + 3, "step")
        back.append(p)
    a._loc = tuple(back[-1])
    a.pose(F_GRAB - 10, fight._add(GUARD, {"chest": (8, 0, 0)}), easing="EASE_IN_OUT")
    # рывок за запястье: 1DEX1 дёргает на полшага к Херобрину — и он
    # отшатывается назад, когда топор вырван
    to_hb = (Vector(adv[-1]) - Vector(back[-1])).xy.to_3d().normalized()
    a.place(F_GRAB + 1, tuple(back[-1]))
    a.place(F_TAKE - 1, tuple(S9.ground(Vector(back[-1]) + to_hb * 0.12)))
    a.place(F_TAKE + 10, tuple(back[-1]))
    sfx.mark(a.rig, F_TAKE - 3, "step")
    a.rig["grip_pref_R"] = [float(F0), 0.0]

    # ---- вырвал топор: Херобрин левой рукой за запястье ----
    # до запястья с 2 м не дотянуться: выпад вплотную (0,72 м между ногами —
    # иначе плечо дальше длины руки), после броска — шаг назад
    p_far = Vector(adv[-1])
    hb._loc = tuple(p_far)
    hb.place(F_GRAB - 9, tuple(p_far))
    # меч на время хвата — занесён над головой клинком назад (опущенный смотрел
    # вперёд и входил в 1DEX1; занесённый — угроза, пока левая вырывает топор);
    # вплотную головы сходились — шаг до 0,9 м (рука дотягивается до
    # запястья выставленной вперёд руки с топором)
    HB_ASIDE = fight._add(HB_ST, {"arm_up.R": (-118, 0, 12), "arm_lo.R": (56, 0, 0)})
    fight.disarm_poses(hb, a, F_GRAB, F_TAKE, side_a="L", side_b="R", base_a=HB_ASIDE,
                       base_b=fight._add(GUARD, {"chest": (-12, 0, 0), "head": (-6, 0, 0),
                                                 "arm_up.L": (30, 0, 0),
                                                 "arm_up.R": (35, 0, 0)}),
                       close=0.9)
    p_grab = Vector(hb._loc)
    # «не глядя швыряет в сторону»: рука сбоку внизу — вбок и вверх (замах за
    # плечо и от груди проносил топор сквозь голову, от бедра — сквозь таз)
    hb.pose(F_THROW - 7, fight._add(HB_ASIDE, {"arm_up.L": (14, 0, 20), "arm_lo.L": (30, 0, 0),
                                               "chest": (-2, -14, 0), "head": (0, 10, 0)}),
            easing="EASE_OUT")
    hb.pose(F_THROW - 3, fight._add(HB_ASIDE, {"arm_up.L": (24, 0, 40), "arm_lo.L": (40, 0, 0),
                                               "chest": (-2, -3, 0), "head": (0, 8, 0)}),
            easing="EASE_IN")
    hb.pose(F_THROW, fight._add(HB_ASIDE, {"arm_up.L": (24, 0, 80), "arm_lo.L": (40, 0, 0),
                                           "chest": (0, 7, 0), "head": (0, 6, 0)}),
            easing="EASE_IN")
    hb.pose(F_THROW + 8, HB_ASIDE, easing="EASE_IN_OUT")
    sfx.at(F_THROW - 2, "entity/player/attack/sweep", obj=hb.rig, vol=0.5, pitch=0.9)
    hb.pose(F_THROW + 14, HB_ST, easing="EASE_IN_OUT")
    hb.place(F_THROW + 6, tuple(p_grab))
    hb.place(T_JUMP - 3, tuple(p_far))
    hb._loc = tuple(p_far)
    sfx.mark(hb.rig, F_GRAB - 4, "step")
    sfx.mark(hb.rig, T_JUMP - 8, "step")
    a.face(F_TAKE, brows="up", mouth=0.4, lids=0.0)
    FISTS_ST = fight._add(fight.FISTS, {})
    a.pose(F_TAKE + 14, "idle", extra=FISTS_ST, easing="EASE_IN_OUT")
    a.pose(T_JUMP, "idle", extra=fight._add(FISTS_ST, {"chest": (4, 0, 0)}), easing="EASE_IN_OUT")

    # ---- удар ногой в прыжке ----
    ph2 = Vector(hb._loc)
    pk = S9.ground(ph2 - AX * 0.6)
    n_j = T_KICK + 6 - T_JUMP
    for k in range(n_j + 1):
        u = k / n_j
        p = ph2.lerp(pk, u)
        p.z = S9.gz(p.x, p.y) + 0.55 * math.sin(math.pi * u)
        hb.place(T_JUMP + k, tuple(p), interp="LINEAR")
    hb._loc = tuple(pk)
    hb.free(T_JUMP, T_KICK + 6)
    hb.pose(T_JUMP - 4, fight._add(HB_ST, {"drop": 1.0, "chest": (20, 0, 0)}), easing="EASE_IN")
    KICK = fight._add(HB_ST, {"chest": (-20, -6, 0), "head": (8, 0, 0),
                              "leg_up.R": (-100, 0, 4), "leg_lo.R": (-10, 0, 0),
                              "leg_up.L": (20, 0, 0), "leg_lo.L": (70, 0, 0),
                              "arm_up.L": (10, 0, -30), "arm_up.R": (-30, 0, 30)})
    hb.pose(T_KICK - 3, fight._add(KICK, {"leg_lo.R": (90, 0, 0)}), easing="EASE_OUT")
    hb.pose(T_KICK, KICK, easing="EASE_IN")
    hb.pose(T_KICK + 6, fight._add(HB_ST, {"drop": 0.8}), easing="EASE_OUT")
    hb.pose(T_KICK + 18, HB_ST, easing="EASE_IN_OUT")
    hb.pose(F1, fight._add(HB_ST, {"head": (-6, 0, 0), "chest": (10, 8, 0)}), easing="EASE_IN_OUT")
    sfx.at(T_KICK, "entity/player/attack/knockback", obj=a.rig, vol=1.0)
    sfx.at(T_KICK, "damage/hit2", obj=a.rig, vol=0.9)
    sfx.at(T_KICK + 6, "damage/fallsmall", obj=hb.rig, vol=0.6)
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.face(F0, brows="angry", lids=0.3, mouth=0.0)
    hb.face(F_TAKE, brows="angry", lids=0.5, mouth=0.15)
    V.eyes_glow(hb.ch, F0, strength=28.0, start=28.0, dur=1)
    V.eyes_glow(hb.ch, T_KICK - 2, strength=40.0, start=28.0, dur=3)
    V.eyes_glow(hb.ch, T_KICK + 20, strength=26.0, start=40.0, dur=14)
    hb.life(F0, F1, seed=95010, amount=0.05, blinks=False, gaze=False)

    # 1DEX1 отлетает: в воздухе на спину, два кувырка назад, колено, скольжение
    p0 = Vector(a._loc)
    a.place(T_KICK, tuple(p0), turn=t_d)
    fx, fy = a._fwd()
    fwd = Vector((fx, fy, 0.0))
    p_air = S9.ground(p0 - fwd * 2.4)
    for k in range(1, 11):
        u = k / 10
        p = p0.lerp(p_air, u)
        p.z = S9.gz(p.x, p.y) + 0.5 * math.sin(math.pi * u)
        a.place(T_KICK + k, tuple(p), interp="LINEAR")
    a._loc = tuple(p_air)
    a.free(T_KICK, T_KICK + 10)
    a.tilt(T_KICK, 0.0, 0.0)
    a.tilt(T_KICK + 5, -38.0, 0.0)
    a.tilt(T_KICK + 10, 0.0, 0.0)
    HIT = fight._add(fight.REACT["body"], {"arm_up.R": (-50, 0, 30), "arm_up.L": (-50, 0, -30),
                                           "leg_up.R": (-40, 0, 0), "leg_lo.R": (50, 0, 0),
                                           "leg_up.L": (-30, 0, 0), "leg_lo.L": (40, 0, 0),
                                           "drop": 0.0})
    a.pose(T_KICK + 2, HIT, easing="EASE_OUT")
    a.face(T_KICK, brows="sad", mouth=0.6, lids=0.8)
    f_r = S9.back_rolls(a, T_KICK + 10, n=2, dist=2.6, dur=10)
    KNEEL = fight._add(anim.POSES["kneel"], {"chest": (24, 0, 0), "head": (-26, 0, 0),
                                             "arm_up.L": (-40, 0, 20), "arm_lo.L": (-10, 0, 0),
                                             "arm_up.R": (-30, 0, -20), "arm_lo.R": (-60, 0, 0)})
    a.pose(f_r + 2, KNEEL, easing="EASE_OUT")
    p_r = Vector(a._loc)
    p_sl = S9.ground(p_r - fwd * 0.8)
    a.place(f_r, tuple(p_r))
    a.place(f_r + 10, tuple(p_sl), interp="BEZIER")
    a._loc = tuple(p_sl)
    a.pose(f_r + 14, fight._add(KNEEL, {"chest": (18, 0, 0)}), easing="EASE_IN_OUT")
    for k, f in enumerate(range(f_r + 16, F1, 6)):
        a.pose(f, fight._add(KNEEL, {"chest": (18 + (3 if k % 2 else 0), 0, 0)}),
               easing="EASE_IN_OUT")
    a.face(f_r + 2, brows="angry", mouth=0.3, lids=0.3)
    a.life(F0, F1, seed=95011, amount=0.1, gaze=False)
    character.damage("1DEX1", [(F0, 0), (T_KICK + 10, 1)], seed=95012)

    hb.finish()
    a.finish()
    # тела не входят друг в друга (check_bodies): Херобрин в хвате — дальше
    import bpy
    from mcfilm import hitbox
    from shots import s9_186 as P186
    sc = bpy.context.scene
    P186._BODIES["bl"] = hitbox.boxes(hitbox.bodies())
    every = tuple(hb.rig.pose.bones.keys())

    def worst(f0, f1):
        o = 0.0
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            o = max(o, P186.depth(hb, every, a))
        return o

    # вырвал — и сразу на шаг назад (замах наотмашь проносил руку с топором
    # сквозь 1DEX1); до рывка не двигаем — иначе рука не достаёт запястья
    away_d = (Vector(p_grab) - Vector(back[-1])).xy.to_3d().normalized()
    away = 0.25
    P186.shift_from(hb, away_d * away, F_TAKE, F_TAKE + 4, back=(F_THROW + 10, T_JUMP - 4))
    for _ in range(8):
        o = worst(F_TAKE + 1, F_THROW + 10)
        if o <= 0.008:
            break
        P186.shift_from(hb, away_d * (o + 0.01), F_TAKE, F_TAKE + 4,
                        back=(F_THROW + 10, T_JUMP - 4))
        away += o + 0.01
    o_grab = worst(F_GRAB - 8, F_TAKE)
    print(f"S9_050 Херобрин после рывка — назад на {away:.3f} м (вход {o:.3f}), "
          f"в хвате вход {o_grab:.3f}")
    # кувырки назад — по траве, а не сквозь неё (на полуобороте голова внизу)
    r_up = a.lift_contact(T_KICK + 10, f_r, snap=True)
    # прыжок Херобрина: присед на толчке и приземлении — ноги на траве
    hb.lift_contact(T_JUMP, T_KICK + 6, smooth=0)
    print(f"S9_050 кувырки назад по траве: поправка до {r_up * 100:.1f} см")

    # ---- топор: из руки Херобрина в его левую, выброшен в сторону ----
    twin, flying = fight.disarm(hb, a, a.axe_hand, F_GRAB, F_TAKE, side_a="L", side_b="R",
                                throw=(F_THROW, tuple(-SD * 1.0 - AX * 0.25 + Vector((0, 0, 0.35))),
                                       6.5), seed=95013, clear=0.30)
    if flying is not None:
        flying["grip_skip"] = [f"{hb.rig.name}:arm_lo.L"]     # вылетает из его кулака
        sc = __import__("bpy").context.scene
        sc.frame_set(F1)
        r = flying.matrix_world.translation
        print(f"S9_050 топор лёг в ({r.x:.2f}, {r.y:.2f}, {r.z:.2f})")
        m = flying.matrix_world
        print("S9_050 AXE_MW = " + repr(tuple(round(m[i][j], 4) for i in range(4) for j in range(4))))
    S9.splash("KickLand", p_air, T_KICK + 10, count=20, seed=95020, view=view)
    S9.splash("Slide", p_sl, f_r + 6, count=24, seed=95021, view=view)
    print(f"S9_050 1DEX1 на колене в ({p_sl.x:.2f}, {p_sl.y:.2f}), Херобрин в "
          f"({pk.x:.2f}, {pk.y:.2f})")

    # искры на каждом отбитом ударе
    for k, f in enumerate(hits):
        mid = Vector(S9.root(a, f)).lerp(S9.root(hb, f), 0.5) + Vector((0, 0, 1.4))
        S9.clash(f"Par{k}", mid, f, seed=95030 + k, view=view, flash=0.8)

    # ================= камеры (с +SIDE) =================
    m0 = S9.ground(Vector(pd).lerp(ph, 0.5) - AX * 0.4)
    look.camera_move(cams["A"], [
        (F0, tuple(S9.pt(m0, side=4.0, up=1.4)), tuple(m0 + Vector((0, 0, 1.25))), 28),
        (CUT_B - 1, tuple(S9.pt(m0, along=-0.5, side=3.6, up=1.3)),
         tuple(m0 + Vector((0, 0, 1.2)) - AX * 0.4), 28),
    ], shake=0.02, seed=95040, ease="AUTO")
    mB = S9.ground(Vector(back[-1]).lerp(ph2, 0.5))
    look.camera_move(cams["B"], [
        (CUT_B, tuple(S9.pt(mB, along=0.6, side=2.3, up=1.5)), tuple(mB + Vector((0, 0, 1.3))), 32),
        (CUT_C - 1, tuple(S9.pt(mB, along=0.4, side=2.6, up=1.45)),
         tuple(mB + Vector((0, 0, 1.2)) - SD * 0.8), 28),
    ], shake=0.015, seed=95041, ease="AUTO")
    mC = S9.ground(pk.lerp(p_sl, 0.5))
    look.camera_move(cams["C"], [
        (CUT_C, tuple(S9.pt(mC, along=1.0, side=4.8, up=1.0)),
         tuple(S9.pt(mC, along=1.0, up=1.0)), 24),
        (T_KICK + 12, tuple(S9.pt(mC, along=0.2, side=4.6, up=0.9)),
         tuple(S9.pt(mC, along=-0.6, up=0.6)), 24),
        (F1, tuple(S9.pt(mC, along=-0.6, side=4.2, up=0.8)),
         tuple(S9.pt(mC, along=-1.0, up=0.7)), 26),
    ], shake=0.02, seed=95042, ease="AUTO")
    S5.jolt(cams["C"], T_KICK, amp=0.08, dur=10, seed=95043)
    _ = env, twin
    return dict(frames=(F0, F1))
