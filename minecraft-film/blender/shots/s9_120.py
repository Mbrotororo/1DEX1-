"""s9_120 · Лицо (8 с = 192 кадра). Фаза 3 «Дно».

A (1–124): крупно лицо 1DEX1 сверху, со стороны ног: глаза полуприкрыты,
   медленно моргает, по лицу бьёт дождь, грудь тяжело ходит. Слышно, как
   стучит сердце. В монтаже (edit/part6.json) этот план режется вспышками
   памяти: Белый стучит по топору и по груди (s1_140), дракончик чихает
   (s8_010), яйцо прыгает в руки и Хранительница опускает посох (s6_060,
   s6_070) — обесцвеченные, без своих звуков.
B (125–192): у самой травы, из-за топора (рукоять размыта на переднем плане):
   глаза открываются, брови сходятся — он смотрит прямо на топор.
"""

from mathutils import Vector

from mcfilm import anim, character, fight, look, sfx
from mcfilm import villains as V
from shots import s5_common as S5
from shots import s7_common as S7
from shots import s9_common as S9

F0, F1 = 1, 192
CUT_B = 125
T_OPEN = 140                 # глаза открываются
T_TO_AXE = 156               # взгляд — на топор
WIDE = S9.WIDE


def build():
    env, cams, view = S9.setup(F0, F1, "AB", [F0, CUT_B], seed=120000, crater=True, rain=0.6)
    lie = Vector(S9.LIE_REST)
    tdir = Vector(S9.LIE_DIR)
    face = -tdir
    right = Vector((face.y, -face.x, 0.0))               # правая рука 1DEX1 (там топор)

    axe = S9.ground_axe("AxeGround")

    # ================= 1DEX1 лежит (как в конце s9_110) =================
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
    # голова почти неподвижна — только дыхание; в конце поворот к топору
    a.pose(F0, fight._add(LIE, {"head": (8, -6, 0), "chest": (3, 0, 0)}))
    a.pose(60, fight._add(LIE, {"head": (6, -2, 0), "chest": (2, 0, 0)}), easing="EASE_IN_OUT")
    a.pose(CUT_B - 1, fight._add(LIE, {"head": (4, 0, 0)}), easing="EASE_IN_OUT")
    a.pose(T_OPEN, fight._add(LIE, {"head": (4, -4, 0)}), easing="EASE_IN_OUT")
    a.pose(T_TO_AXE + 12, fight._add(LIE, {"head": (-2, -34, 0), "arm_up.R": (-4, 0, -6),
                                           "arm_lo.R": (-14, 0, 0)}), easing="EASE_IN_OUT")
    a.pose(F1, fight._add(LIE, {"head": (-3, -37, 0), "arm_up.R": (-4, 0, -4),
                                "arm_lo.R": (-20, 0, 0)}), easing="EASE_IN_OUT")
    a.look(F0, 0)
    a.look(T_TO_AXE, -1)
    # тяжёлые веки: медленные моргания, глаза почти закрыты; потом открываются
    for f, lids, brows in ((F0, 0.62, "sad"), (18, 1.0, "sad"), (28, 0.68, "sad"),
                           (52, 0.7, "sad"), (64, 1.0, "sad"), (80, 0.74, "sad"),
                           (98, 0.78, "sad"), (110, 1.0, "sad"), (124, 0.8, "sad"),
                           (CUT_B, 0.9, "sad"), (T_OPEN - 4, 1.0, "sad"),
                           (T_OPEN + 6, 0.3, 0), (T_TO_AXE, 0.2, "angry"),
                           (F1, 0.15, "angry")):
        a.face(f, brows=brows, mouth=0.28 if f < T_OPEN else 0.06, lids=lids)
    a.life(F0, F1, seed=120010, amount=0.35, blinks=False, gaze=False)
    character.damage("1DEX1", [(F0, 3)], seed=95012)
    # сердце: медленно, потом чаще, когда открываются глаза
    beats = [12, 44, 76, 106, 134, 150, 164, 176, 188]
    for f in beats:
        sfx.at(f, "synth/thud", obj=a.rig, vol=0.32, pitch=0.55)
        sfx.at(f + 6, "synth/thud", obj=a.rig, vol=0.2, pitch=0.5)

    # ================= Херобрин: стоит у ног (на всякий случай в кадре) =========
    p_stand = Vector(S9.HB_STAND)
    hb = S5.villain("herobrine", frame=F0, loc=tuple(p_stand), turn=S9.HB_STAND_TURN)
    HB_LOW = fight._add(anim.POSES["stand"], {**WIDE, "arm_up.R": (-14, 0, -24),
                                              "arm_lo.R": (-20, 0, 0), "chest": (6, 0, 0),
                                              "head": (-4, 0, 0)})
    LOOM = fight._add(HB_LOW, {"head": (38, -4, 0), "chest": (10, 0, 0),
                               "arm_up.R": (-20, 0, -26)})
    hb.pose(F0, LOOM)
    hb.pose(F1, fight._add(LOOM, {"head": (36, 2, 0), "arm_up.R": (-26, 0, -24)}),
            easing="EASE_IN_OUT")
    hb.rig["grip_pref_R"] = [float(F0), 0.0]
    hb.face(F0, brows="angry", lids=0.3, mouth=0.0)
    V.eyes_glow(hb.ch, F0, strength=56.0, start=56.0, dur=1)
    hb.life(F0, F1, seed=120012, amount=0.05, blinks=False, gaze=False)

    hb.finish()
    a.finish(ground=False)
    # голова лежит на земле, а не в ней (корпус чуть наклонён от ног)
    up, ang = a.lie_contact(F0, F1)
    print(f"S9_120 лёжа: подъём {up * 100:.1f} см, наклон корпуса {ang:.1f}°")

    # ================= камеры =================
    import bpy
    bpy.context.scene.frame_set(F0)
    rig = a.rig
    hd = rig.pose.bones["head"]
    neck = rig.matrix_world @ hd.head
    top = rig.matrix_world @ hd.tail
    head_c = neck.lerp(top, 0.5)
    # лицо смотрит вверх: центр лица — на четверть головы выше центра
    face_c = head_c + Vector((0, 0, 0.12))
    # A: сверху, со стороны ног — лицо «прямо», дождь летит мимо в траву
    cA0 = face_c - tdir * 0.78 + right * 0.18 + Vector((0, 0, 0.62))
    cA1 = face_c - tdir * 0.66 + right * 0.15 + Vector((0, 0, 0.55))
    look.camera_move(cams["A"], [
        (F0, tuple(cA0), tuple(face_c), 45),
        (CUT_B - 1, tuple(cA1), tuple(face_c + tdir * 0.02), 48),
    ], shake=0.004, seed=120040, ease="AUTO")
    # B: у травы, за топором: рукоять в расфокусе, лицо в фокусе
    p_axe = axe.matrix_world.translation.copy()
    to_face = (face_c - p_axe).xy.to_3d().normalized()
    # (выше руки, что лежит между топором и лицом: взгляд идёт поверх плеча)
    cB = S9.ground(p_axe - to_face * 0.45) + Vector((0, 0, 0.58))
    look.camera_move(cams["B"], [
        (CUT_B, tuple(cB), tuple(face_c + Vector((0, 0, -0.02))), 50),
        (F1, tuple(cB + to_face * 0.1 + Vector((0, 0, 0.01))),
         tuple(face_c + Vector((0, 0, -0.02))), 55),
    ], shake=0.003, seed=120041, ease="AUTO")
    for nm, c_p in (("A", cA0), ("B", cB)):
        cd = cams[nm].data
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = 2.2 if nm == "B" else 3.2
        cd.dof.focus_distance = (face_c - c_p).length
    print(f"S9_120 лицо в {tuple(round(v, 2) for v in face_c)}; топор в "
          f"{tuple(round(v, 2) for v in p_axe)}, до лица {(face_c - p_axe).length:.2f} м")
    _ = env, view
    return dict(frames=(F0, F1))
