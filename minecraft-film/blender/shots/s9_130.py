"""s9_130 · Рукоять (4 с = 96 кадров). Конец фазы 3 «Дно».

A (1–58): у самой травы, за топором: рука 1DEX1 ползёт по мокрой траве,
   ложится на рукоять и сжимает её (топор чуть приподнимается вместе с
   кистью — уже в руке). Музыка возвращается (монтаж).
B (59–96): сбоку, ниже пояса Херобрина: 1DEX1 лежит, топор в руке, тянет
   его к себе; над ним Херобрин медленно поднимает красный меч.
"""

from mathutils import Vector

from mcfilm import anim, character, fight, look, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_common as S9

F0, F1 = 1, 96
CUT_B = 59
T_REACH = 6                  # рука трогается
T_GRIP = 34                  # ладонь на рукояти
T_SQUEEZE = 40               # сжал: топор приподнялся
T_DRAG = (46, 70)            # тянет топор к себе по траве
T_RAISE = 64                 # Херобрин начинает поднимать меч
WIDE = S9.WIDE
HAND_UP = 0.11               # кисть на рукояти: центр кулака над началом топора (низ кулака — на траве)
DRAG_UP = 0.08               # топор на весу, пока тянет к себе


def build():
    env, cams, view = S9.setup(F0, F1, "AB", [F0, CUT_B], seed=130000, crater=True, rain=0.6)
    lie = Vector(S9.LIE_REST)
    tdir = Vector(S9.LIE_DIR)
    face = -tdir
    right = Vector((face.y, -face.x, 0.0))

    axe = S9.ground_axe("AxeGround")
    G = axe.matrix_world.translation.copy()             # рукоять (начало топора)

    # ================= 1DEX1 лежит =================
    p_bed = Vector((lie.x, lie.y, lie.z + 0.14))
    a = S7.dex(frame=F0, loc=tuple(p_bed), turn=S9.LIE_TURN)
    S7.axe_in_hand_from_start(a, F0)
    S5.key_visible(a.axe_hand, F0, False)
    a.free(F0, F1)
    a.place(F0, tuple(p_bed), turn=S9.LIE_TURN)
    a.tilt(F0, -90.0, 0.0)
    SPLAT = fight._add(anim.POSES["stand"], {
        "head": (-10, 0, 0), "arm_up.R": (-20, 0, 70), "arm_lo.R": (-10, 0, 0),
        "arm_up.L": (-24, 0, -64), "arm_lo.L": (-16, 0, 0),
        "leg_up.R": (-14, 0, -14), "leg_lo.R": (10, 0, 0),
        "leg_up.L": (-6, 0, 18), "leg_lo.L": (6, 0, 0)})
    LIE = fight._add(SPLAT, {"head": (4, -20, 0), "arm_up.R": (10, 0, -48),
                             "arm_up.L": (8, 0, 10), "leg_up.R": (-20, 0, 0),
                             "leg_lo.R": (30, 0, 0)})
    LOOK_AXE = fight._add(LIE, {"head": (-3, -37, 0), "arm_up.R": (-4, 0, -4),
                                "arm_lo.R": (-20, 0, 0)})
    a.pose(F0, LOOK_AXE)
    a.pose(T_GRIP, fight._add(LOOK_AXE, {"chest": (0, -6, 0), "head": (0, -2, 0)}),
           easing="EASE_IN_OUT")
    # взгляд — на Херобрина: подбородок к груди, левая рука упирается в траву
    a.pose(T_DRAG[0] + 10, fight._add(LIE, {"head": (24, -8, 0), "chest": (6, -4, 0),
                                            "arm_up.L": (-14, 0, -20),
                                            "leg_up.L": (-24, 0, 14), "leg_lo.L": (40, 0, 0)}),
           easing="EASE_IN_OUT")
    a.pose(F1, fight._add(LIE, {"head": (28, -6, 0), "chest": (8, -4, 0),
                                "arm_up.L": (-16, 0, -22),
                                "leg_up.L": (-34, 0, 14), "leg_lo.L": (56, 0, 0)}),
           easing="EASE_IN_OUT")
    a.look(F0, -1)
    a.look(T_DRAG[0] + 4, 0)
    a.face(F0, brows="angry", mouth=0.06, lids=0.2)
    a.face(T_GRIP - 2, brows="angry", mouth=0.0, lids=0.25)
    a.face(T_SQUEEZE, brows="angry", mouth=0.15, lids=0.35)        # стиснул зубы
    a.face(T_DRAG[0] + 8, brows="angry", mouth=0.0, lids=0.15)
    a.face(F1, brows="angry", mouth=0.0, lids=0.1)
    a.life(F0, F1, seed=130010, amount=0.3, blinks=False, gaze=False)
    character.damage("1DEX1", [(F0, 3)], seed=95012)

    # ================= Херобрин у ног: начинает поднимать меч =================
    p_stand = Vector(S9.HB_STAND)
    hb = S5.villain("herobrine", frame=F0, loc=tuple(p_stand), turn=S9.HB_STAND_TURN)
    HB_LOW = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-14, 0, -24),
                                              "arm_lo.R": (-20, 0, 0), "chest": (6, 0, 0),
                                              "head": (-4, 0, 0)})
    LOOM = fight._add(HB_LOW, {"head": (38, -4, 0), "chest": (10, 0, 0),
                               "arm_up.R": (-20, 0, -26)})
    RAISE0 = fight._add(HB_LOW, {"head": (30, 0, 0), "chest": (-4, 0, 0),
                                 "arm_up.R": (-120, 0, 30), "arm_lo.R": (-30, 0, 0),
                                 "arm_up.L": (-30, 0, 10)})          # меч — за правым плечом
    hb.pose(F0, fight._add(LOOM, {"head": (36, 2, 0), "arm_up.R": (-26, 0, -24)}))
    hb.pose(T_RAISE, fight._add(LOOM, {"head": (34, 0, 0)}), easing="EASE_IN_OUT")
    hb.pose(F1, RAISE0, easing="EASE_IN")
    hb.rig["grip_pref_R"] = [float(F0), 0.0, float(T_RAISE), 0.0, float(F1), -40.0]
    hb.face(F0, brows="angry", lids=0.3, mouth=0.0)
    V.eyes_glow(hb.ch, F0, strength=56.0, start=56.0, dur=1)
    V.eyes_glow(hb.ch, F1 - 10, strength=72.0, start=56.0, dur=10)
    hb.life(F0, F1, seed=130012, amount=0.05, blinks=False, gaze=False)

    hb.finish()
    a.finish(ground=False)
    # лёжа: голова на земле, а не в ней (корпус чуть наклонён от ног)
    up, ang = a.lie_contact(F0, F1)
    print(f"S9_130 лёжа: подъём {up * 100:.1f} см, наклон корпуса {ang:.1f}°")

    # ================= кисть: по траве к рукояти, сжать, потянуть =================
    import bpy
    sc = bpy.context.scene
    h0 = fight.hand_point(a, "R", T_REACH)
    g_hand = G + Vector((0, 0, HAND_UP))
    z_floor = S9.gz(G.x, G.y) + 0.13                    # кулак по траве, не в ней
    # куда тянет: к плечу, вдоль травы
    sc.frame_set(T_DRAG[1])
    sh = a.rig.matrix_world @ a.rig.pose.bones["arm_up.R"].head
    pull = (Vector((sh.x, sh.y, g_hand.z)) - g_hand)
    pull = pull.normalized() * min(0.16, pull.length * 0.4)

    def hand_t(f):
        if f <= T_GRIP:
            u = (f - T_REACH) / (T_GRIP - T_REACH)
            e = u * u * (3 - 2 * u)
            p = h0.lerp(g_hand, e)
            # дуга: чуть приподнять над травой посередине, но не ниже травы
            p.z = max(z_floor, p.z + 0.06 * 4 * e * (1 - e))
            return p
        if f <= T_SQUEEZE:
            u = (f - T_GRIP) / (T_SQUEEZE - T_GRIP)
            return g_hand + Vector((0, 0, 0.035 * u))
        if f <= T_DRAG[0]:
            return g_hand + Vector((0, 0, 0.035))
        u = min(1.0, (f - T_DRAG[0]) / (T_DRAG[1] - T_DRAG[0]))
        e = u * u * (3 - 2 * u)
        # тянет к себе, чуть на весу: кулак ближе к плечу — локоть сгибается
        # вниз, и без подъёма предплечье уходило в землю (до 8 см)
        return g_hand + pull * e + Vector((0, 0, 0.035 + DRAG_UP * e))
    frames = list(range(T_REACH, F1 + 1))
    # локоть — не ниже толщины руки над травой (лёжа «вниз» — в землю)
    el_floor = S9.gz(G.x, G.y) + 0.16
    miss = fight.reach(a, "R", frames, hand_t, ease_in=4, elbow_floor=el_floor)
    print(f"S9_130 кисть на рукояти: промах {miss:.3f} м")

    # топор — в кулак (без скачка): «дочерний» от кисти с кадра T_GRIP
    sc.frame_set(T_GRIP)
    pb = a.rig.pose.bones["hand.R"]
    par = a.rig.matrix_world @ pb.matrix
    con = axe.constraints.new("CHILD_OF")
    con.target = a.rig
    con.subtarget = "hand.R"
    con.inverse_matrix = par.inverted()
    con.influence = 0.0
    con.keyframe_insert("influence", frame=T_GRIP - 1)
    con.influence = 1.0
    con.keyframe_insert("influence", frame=T_GRIP)
    from mcfilm import tex
    for fc in tex.fcurves(axe):
        if "influence" in fc.data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    axe["grip_skip"] = [f"{a.rig.name}:arm_lo.R"]       # в его кулаке
    sc.frame_set(T_GRIP)
    drift = (axe.matrix_world.translation - G).length
    print(f"S9_130 топор в кулаке: скачок {drift:.4f} м")

    # звук
    sfx.at(T_REACH + 2, "step/wet_grass", obj=a.rig, vol=0.35, pitch=1.3)
    sfx.at(T_REACH + 14, "step/wet_grass", obj=a.rig, vol=0.3, pitch=1.2)
    sfx.at(T_GRIP, "item/armor/equip_diamond", obj=a.rig, vol=0.6, pitch=0.8)
    sfx.at(T_SQUEEZE, "item/axe/scrape", obj=a.rig, vol=0.25, pitch=0.7)
    sfx.at(T_DRAG[0] + 2, "step/wet_grass", obj=a.rig, vol=0.4, pitch=0.8)
    sfx.at(T_RAISE + 6, "entity/player/attack/sweep", obj=hb.rig, vol=0.25, pitch=0.5)

    # ================= камеры =================
    # A: у травы, за топором (со стороны от тела): кисть ползёт на нас
    to_body = (Vector((lie.x, lie.y, 0.0)) + tdir.xy.to_3d() * 1.1 - Vector((G.x, G.y, 0.0)))
    to_body = to_body.normalized()
    side = Vector((-to_body.y, to_body.x, 0.0))
    # (не вплотную: топор, кисть и рука до плеча — в кадре, лицо — за ними)
    cA0 = S9.ground(G - to_body * 1.05 + side * 0.4) + Vector((0, 0, 0.42))
    cA1 = S9.ground(G - to_body * 0.9 + side * 0.32) + Vector((0, 0, 0.4))
    look.camera_move(cams["A"], [
        (F0, tuple(cA0), tuple(G + to_body * 0.45 + Vector((0, 0, 0.12))), 32),
        (T_GRIP, tuple(cA0.lerp(cA1, 0.6)), tuple(G + to_body * 0.3 + Vector((0, 0, 0.1))), 35),
        (CUT_B - 1, tuple(cA1), tuple(G + to_body * 0.25 + Vector((0, 0, 0.12))), 36),
    ], shake=0.003, seed=130040, ease="AUTO")
    cd = cams["A"].data
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 2.0
    cd.dof.focus_distance = (G - cA0).length
    # B: слева от него, низко: он лежит на переднем плане, за ним (справа от
    # него) Херобрин поднимает меч
    mid = Vector((lie.x, lie.y, lie.z)) + tdir * 0.6
    cB = S9.ground(mid - right * 2.5 + tdir * 0.5) + Vector((0, 0, 0.45))
    look.camera_move(cams["B"], [
        (CUT_B, tuple(cB), tuple(mid.lerp(p_stand, 0.5) + Vector((0, 0, 0.75))), 24),
        (F1, tuple(cB - right * 0.15 + Vector((0, 0, -0.05))),
         tuple(mid.lerp(p_stand, 0.55) + Vector((0, 0, 0.95))), 24),
    ], shake=0.006, seed=130041, ease="AUTO")
    _ = env, view
    return dict(frames=(F0, F1))
